# Sarhad LC CRM — topshirib olish auditi

Sana: 2026-11-22, Asia/Tashkent. Tekshirilgan `main` — `ca19f7f77a9e984134ea9c9bcf56a2780301f85c`, `git ls-remote` bilan GitHub `main`ga teng. Ishchi katalogda auditdan avval `scripts/verify_teacher_workspace.py`, `static/app.css` va `templates/academics/teacher_register.html` tahrirlangan. 21-noyabr pilot tuzatishlari `codex/pilot-audit`dagi `e05426a` va `aa3d96a`da. Pilot tarmog‘i alohida dalil sifatida ko‘rildi, joriy `main`ga qo‘shilmagan. Quyidagi «tekshirilmagan» belgisi auditda amalda tasdiqlanmagan holatni bildiradi.

## 0. Stek va bajarilgan tekshiruvlar

- Bitta filial uchun xodim, guruh, jadval, davomat, rag‘bat va moliyani boshqaruvchi server-rendered veb monolit. Python 3.13 (`.python-version`), Docker Python 3.13.18 digest bilan, Django 5.2.19, PostgreSQL 18.7, Django ORM/migrations, psycopg va psycopg-binary 3.3.9. Templates, CSS va vanilla JavaScript. Frontend bundle, alohida REST API, Redis, message broker va HTMX dependency aniqlanmadi.
- `requirements.txt`da WhiteNoise 6.12.0, asgiref 3.13.0, sqlparse 0.6.1, tzdata 2026.6 va Ruff 0.17.5. Server manifestida Gunicorn 27.0.1 va packaging 26.3. Brauzer manifestida Playwright 1.65.2 va greenlet 3.5.6. Exact pinlar bor. Ruff Python 3.13 va E4/E7/E9/F to‘plamini tekshiradi. Domenlar alohida Django app, odatiy tuzilma `urls/views/forms/models/services`, SQL amallari migratsiyalarda. Compose lokal DB/runner/training/bench uchun, GitHub Actions lint, Django checks, migratsiya, static va test uchun.

| Tekshiruv | Natija |
| --- | --- |
| Windows, mavjud `.venv` | `pip check`: `No broken requirements found.` Django: `ImportError: no pq wrapper available.` Psycopg binary sababi `DLL load failed while importing pq: An Application Control policy has blocked this file.` Python fallback uchun `libpq library not found`. Django keyin `ModuleNotFoundError: No module named 'psycopg2'` bilan to‘xtadi. |
| Windows, yangi vaqtinchalik Python 3.13.15 muhiti | `pip install -r requirements.txt` barcha 8 pin bilan o‘tdi. Psycopg importi yana aynan Application Control xatosini berdi. |
| Docker build | Dastlab `failed to connect to the docker API ... dockerDesktopLinuxEngine ... The system cannot find the file specified.` Docker Desktop ishga tushgach `docker compose --profile tools build runner` o‘tdi. Build dependency/static qatlamlari keshdan olindi. |
| Linux image va alohida sun’iy PostgreSQL 18.7 | Python 3.13.18, `pip check`, Ruff, Django `check`, `makemigrations --check --dry-run` (`No changes detected`), toza `migrate`, `check --deploy --fail-level WARNING` va bo‘sh bazada `verify_integrity` (`41 table fingerprints checked`) o‘tdi. `node --check static/forms.js` ham o‘tdi. |
| Gunicorn HTTP smoke | Ishga tushish jarayonidagi birinchi so‘rov `curl: (52) Empty reply from server` qaytardi. Workerlar tayyor bo‘lgach `/health/live/`, `/health/ready/`, `/login/`, `/static/app.css` → 200, anonim `/` → 302 va login. |
| Toza `HEAD`, Linux/PostgreSQL | `Ran 154 tests in 37.787s`, `OK`. Git arxivi vaqtinchalik katalogdan read-only mount qilindi. |
| Joriy ishchi nusxa, Linux/PostgreSQL | `Ran 154 tests in 32.963s`, `FAILED (failures=1)`. `test_month_register_history_and_plain_contact` → `AssertionError: False is not true : Couldn't find '+ Coin' in the following response`. Qolgan 153 test o‘tdi. |
| Ikki domen regressiyasi, sun’iy baza | Orqaga sanalangan refund keyingi ajratmaga 50 000 UZS reversal yozdi. Ayirilgan coin qonuniy qaytarilgach reconciliation `Ledger integrity failed: coin-reversal:<id>` qaytardi. Ikkala probe bitta rollback tranzaksiyasida bajarildi. |

Bu sessiyada autentifikatsiyali brauzer matritsasi, katta yuklama, to‘liq restore, haqiqiy admin mashqi, tashqi staging va production tekshirilmagan. Ularning tarixiy dalili alohida [P7](P7_VERIFICATION.md), [baza auditi](DATABASE_AUDIT.md) va pilot tarmog‘ida bor. 21-noyabr pilot tarmog‘idagi 47/48 natijada O02 ochiq qolgan.

## 1. Loyiha xaritasi va arxitektura

| Qism | Mas’uliyat, kirish nuqtalari va dependency |
| --- | --- |
| `manage.py`, `config/` | CLI va Gunicorn `config.wsgi:application`; settings, middleware, URL dispatcher. `/health/live/` jarayonni, `/health/ready/` DB ulanishini tekshiradi. |
| `accounts/` | `/login/`, `/password/`, `/staff/`, dashboard, profil. Custom User, rol, session version, PostgreSQL login throttle va SecurityEvent. `policies.py` boshqaruv decoratorini beradi. Dashboard dars read modelini chaqiradi. |
| `academics/` | `/center/`; akademik ma’lumot, assignment/enrollment, jadval/session/roster, davomat, baho/imtihon/material. `services.py` va `lessons.py` yozuvlarni, `selectors.py` teacher projectionlarini yuritadi. `teacher_workspace.py` gamification orqali coin ham beradi. |
| `billing/` | `/billing/`; tarif, chegirma, freeze, invoice, qisman to‘lov, avans, refund, adjustment. `invoicing.py` academics dars va enrollmentidan hisoblaydi, `services.py` tranzaksiyalarni yuritadi. |
| `gamification/` | `/coins/`; faol academics scope asosida hamyon/jurnal, reyting, award, deduction, katalog, redemption va reversal. |
| `reporting/` | `/reports/` va `export.csv`; academics, billing va payroll manbalaridan hisobot, CSV va snapshot. `payroll.py` dars snapshoti va kelishuvdan ulush hisoblaydi, cash amallarini yuritadi. |
| `templates/`, `static/`, `scripts/` | HTML va progressive enhancement, Sarhad brend asseti, mahalliy sinov/backup/benchmark skriptlari. Brauzer dev/test dependency hisoblanadi. |

Oddiy oqim `URL → middleware → role/object scope → Django Form → service/ORM → PostgreSQL → HTML/redirect`. Pul va coin yozuvida servis lock, idempotency va auditni bir transactionda bajaradi. Report va CSV bitta hisob natijasiga asoslanadi. Arxitektura loyiha hajmiga mos. Views orasidagi private helper importlari va academics/coin modullari orasidagi bog‘lanish uni saqlashni qiyinlashtiradi (A09).

## 2. Funksiyalar holati

`Done` kod va tegishli avtomatik dalil borligini bildiradi. `Partial`da chiqarish sharti yoki chekka holat ochiq. `Missing` uchun amaldagi yo‘l topilmadi. Mustaqil `Stub` funksiyasi aniqlanmadi.

| Funksiya | Holat | Dalil |
| --- | --- | --- |
| Login/logout, parol almashtirish, bloklash, sessiya bekor qilish | Done | [Accounts view](../accounts/views.py), [middleware](../accounts/middleware.py), [test](../accounts/tests.py) |
| Superadmin/admin/teacher, xodim yaratish/reset | Done | [Policies](../accounts/policies.py), [services](../accounts/services.py) |
| Superadmin MFA | Missing | [Production talabi](../PROJECT_SPEC.md#6-ishlash-maxfiylik-va-xizmat-sifati), [login](../accounts/views.py#L38) |
| Kurs/xona/guruh/student CRUD, arxiv, qidiruv/sahifalash | Done | [Academics views](../academics/views.py), [test](../academics/tests.py) |
| Teacher assignment, enrollment, ota-ona kontakti | Done | [Services](../academics/services.py), [teacher projection](../academics/selectors.py), [D11](DECISIONS.md) |
| Bir martalik/haftalik jadval, collision, cancel/makeup, kelgusi roster | Done | [Dars servisi](../academics/lessons.py), [test](../academics/test_lessons.py) |
| Bugungi davomat, eski davomatni boshqaruv tuzatishi, oylik jurnal | Done | [Dars servisi](../academics/lessons.py#L146), [workspace](../academics/teacher_workspace.py), [test](../academics/test_teacher_workspace.py) |
| Baholar, imtihon, material havolalari | Partial | [Learning](../academics/learning.py), [test](../academics/test_learning.py). Material parallel tahriri ochiq. |
| Tarif/chegirma/freeze, invoice preview/proratsiya va reprice | Done | [Invoicing](../billing/invoicing.py), [test](../billing/tests.py) |
| To‘lov, qisman allocation/avans, refund va adjustment | Partial | [Billing services](../billing/services.py), [test](../billing/tests.py). Effective date nuqsoni A01. |
| Coin berish/ayirish, hamyon/tarix/reyting, katalog, sovg‘a va reversal | Partial | [Services](../gamification/services.py), [test](../gamification/tests.py). Ledger operatsiyalari bor, release reconciliation A02 va joriy jurnal testi A03 ochiq. |
| Payroll kelishuv/ulush/correction, payout/expense, oylik report/snapshot/CSV | Partial | [Payroll](../reporting/payroll.py), [report](../reporting/reports.py), [test](../reporting/tests.py). Refund sanasi ta’siri A01, snapshot xato yo‘li bo‘yicha test qamrovi A05. |
| Operativ va moliyaviy audit | Done | [Academics audit](../academics/services.py), [billing finalization](../billing/services.py), [immutable trigger](../billing/migrations/0005_history_guards.py) |
| Sog‘liq endpointlari, CI, lokal backup/restore va admin qo‘llanmasi | Partial | [Health](../accounts/views.py), [CI](../.github/workflows/ci.yml), [restore](../scripts/verify_restore.py), [admin mashqi](ADMIN_PRACTICE.md). Tashqi backup/monitoring va O02 ochiq. |
| Excel/daftar importi, tashqi staging/production, haqiqiy pilot va topshirish | Missing | [MVP qabul](../PROJECT_SPEC.md#7-mvp-chegarasi-va-qabul), [operatsiyalar](OPERATIONS.md), [qabul](ACCEPTANCE.md). Amaldagi seed skriptlari sun’iy. |

## 3–12. Topilmalar va tekshirish shartlari

Og‘irlik ta’sirga qarab qo‘yildi. Auditda `Critical` darajadagi nuqson tasdiqlanmadi. `High` topilmalar relizdan oldin yopilishi kerak.

| ID | Daraja | Dalil, ta’sir va tekshirish sharti |
| --- | --- | --- |
| A01 | High | [billing/services.py:121](../billing/services.py#L121) refund sanasini receipt bilan solishtiradi, allocationlarni joriy qoldiq va yaratilish tartibi bo‘yicha qaytaradi. Sun’iy sinovda oldingi oyda qabul qilingan avans joriy oyda ajratildi, oldingi oyga yozilgan refund o‘sha keyingi ajratmani qaytardi. Hisobot [reporting/reports.py:53](../reporting/reports.py#L53)da reversallarni refund sanasi, payroll [reporting/payroll.py:157](../reporting/payroll.py#L157)da ulushni shu sana bilan oladi. Oldingi oylik qarz/avans va ulush siljishi mumkin. Qabul sinovi oy chegarasida mavjud bo‘lmagan ajratmaga reversal yozilmasligi va report/CSV/payroll mosligini tekshirsin. |
| A02 | High | [billing/management/commands/verify_integrity.py:32](../billing/management/commands/verify_integrity.py#L32) faqat `earn`/`redeem` qaytarilishini tan oladi. [gamification/services.py:137](../gamification/services.py#L137) D14 deduction reversalni qonuniy yaratadi. Sun’iy award → deduction → admin reversal → integrity tekshiruvi qayta bajarilganda yolg‘on xato tasdiqlandi. Restore reliz mezoni bekorga yiqiladi. `e05426a`da tegishli tuzatish bor. |
| A03 | Medium | Joriy ishchi nusxada [teacher_register.html:69](../templates/academics/teacher_register.html#L69) tugmasi `Coin`, accessible nomi `Coin berish`. [test_teacher_workspace.py:122](../academics/test_teacher_workspace.py#L122) eski `+ Coin`ni kutadi. Butun suite 1 xato bilan yakunlandi; ayni `HEAD` 154/154. Qabulda tasdiqlangan UI va ikkala test mos bo‘lsin. |
| A04 | Medium | [academics/learning.py:81](../academics/learning.py#L81) materialni transactiondan oldin o‘qiydi va versiyani lock olmasdan tekshiradi. Bir versiyani ochgan ikki qonuniy tahrir bir xil `version+1` bilan yozilishi mumkin. Manba kodi asosida aniqlandi, parallel repro bajarilmadi. PostgreSQL parallel testda bitta saqlash, qolganida 409 va bitta audit yozuvi kutiladi. |
| A05 | Low | [reporting/views.py:31](../reporting/views.py#L31) snapshot UUID tekshiruvini ORMga qoldiradi. [HTML](../reporting/views.py#L42) va [CSV](../reporting/views.py#L59) handlerlari `ValidationError`ni 400ga aylantiradi, mavjud bo‘lmagan obyekt 404 bo‘ladi. Joriy testlarda shu ikkala holatning HTML/CSV juftligi uchun alohida dalil topilmadi. Bu 500 nuqsoni sifatida tasdiqlanmadi. |
| A06 | High | [config/settings.py:40](../config/settings.py#L40), [compose.yaml:50](../compose.yaml#L50) va [OPERATIONS.md](OPERATIONS.md). Production app/migrator/backup rollari, ishonchli HTTPS proxy va readiness siyosati qabul qilinmagan. 19-noyabrda lokal rollar superuser bo‘lgan. Joriy tashqi runtime vakolatlari, offsite backup va RPO/RTO tekshirilmagan. |
| A07 | High | [accounts/views.py:38](../accounts/views.py#L38) parol asosida login qiladi, superadmin uchun tasdiqlangan MFA yo‘li topilmadi. Cookie, CSRF, Django hash validatorlari va session version himoyasi bor. [accounts/services.py:15](../accounts/services.py#L15) throttle `REMOTE_ADDR`ga qaraydi; reverse proxy ortida ishonchli mijoz IP chegarasi va eski bucketlarni tozalash siyosati auditda topilmadi. |
| A08 | Medium | [static/forms.js:142](../static/forms.js#L142) jurnalda boshqaruvlarni vaqtincha o‘chiradi, xatoda tarixni tekshirtiradi. Server idempotency saqlaydi, ammo reload yangi kalit yaratadi. Ulanish javobdan oldin uzilganda operator uchun bir xil so‘rovni qaytarish oqimi ishonchli tekshirilmagan. `e05426a`da nomzod va brauzer sinovi bor. |
| A09 | Low | [academics/teacher_workspace.py:19](../academics/teacher_workspace.py#L19), [academics/lessons.py:134](../academics/lessons.py#L134), [billing/services.py:51](../billing/services.py#L51) va [gamification/services.py:31](../gamification/services.py#L31). Views private `_errors` helperi orqali ulanadi, lesson/selector orasida kech import bor; billing/coin idempotency shartnomalari turlicha. Mavjud scope, error va idempotency semantikasini regression bilan saqlab, faqat isbotlangan takrorni ajratish kerak. |
| A10 | Medium | [reporting/payroll.py:119](../reporting/payroll.py#L119) sync barcha studentlarni lock qiladi va tarixni xotiraga yig‘adi. [verify_integrity.py:17](../billing/management/commands/verify_integrity.py#L17) yozuvlar bo‘yicha alohida aggregate ishlatadi. Tarix o‘sishi bilan block/memory va N+1 xavfi. Live reportda repeatable-read, pagination va agregatlar bor, joriy kontensiya/p95 tekshirilmagan. |
| A11 | Medium | [accounts/views.py:28](../accounts/views.py#L28) DB xatosini umumiy 503ga aylantiradi. Appga xos diagnostika, alert va production migration readiness qoidasi topilmadi. [CI](../.github/workflows/ci.yml)da browser, dependency/image advisory va deploy/rollback pipeline yo‘q. |
| A12 | Medium | [README.md:32](../README.md#L32) Windows venv yo‘lini birinchi beradi. Bu hostda yangi muhitda ham drayver bloklandi, Docker yo‘riqnomasi [P7](P7_VERIFICATION.md)da tarqalgan. Build cache ishladi; butun image to‘liq keshsiz qayta qurilishi tekshirilmagan. |
| A13 | Medium | [PROJECT_SPEC.md:119](../PROJECT_SPEC.md#L119), [ACCEPTANCE.md](ACCEPTANCE.md) va [OPERATIONS.md](OPERATIONS.md). O02 yordamsiz walkthrough, import mapping/reconciliation va ma’lumot saqlash muddati ochiq. Ota-ona kontakti D11 bo‘yicha teacherga faqat o‘z joriy doirasida beriladi; READMEda eski talqin, haftalik kunlar va coin sababi bo‘yicha ham eski matn bor. |
| A14 | Low | [requirements.txt](../requirements.txt), [requirements-server.txt](../requirements-server.txt), [Dockerfile](../Dockerfile) va [compose.yaml](../compose.yaml). Ruff runtime imagega ham kiradi. PostgreSQL minor tag, CI actionlar major tag bilan pinlangan; OS paketi va Python wheel hashlar lock qilinmagan. Dependency yangilash va image OS/CVE skani avtomatlashmagan. |

### Xavfsizlik va ma’lumot yaxlitligi

URL konfiguratsiyalari va ularga bog‘langan view decoratorlari ko‘rildi. Ochiq yo‘llar login, health va static. Logout POST va global CSRFdan o‘tadi. Qolgan boshqaruv handlerlari `management_required`, teacher handlerlari `login_required` va obyekt scope bilan ishlaydi. Billing/report HTML va CSV backendda yopilgan; teacher projectionida tuition, ichki izoh va studentning shaxsiy telefoni olinmaydi. Ota-ona ism/telefoni D11 istisnosi. Teacher davomatda serverning Toshkent kalendarini tekshiradi, coin esa faol assignment/enrollmentga qaraydi. Existing suite foreign scope, CSRF, blocked account, midnight va finance/export denial ssenariylarini qamraydi. Har endpointni barcha rollar bilan dinamik tekshirish bu sessiyada bajarilmadi.

ORM va tekshirilgan SQL joylari ko‘rildi. Snapshot identifikatori SQLga qo‘yilishdan oldin cheklangan formatga tekshiriladi. Template autoescape, cheklangan material URL sxemalari va CSV katak sanitizatsiyasi mavjud. `form_fields.html` help textni `safe` qiladi, ko‘rilgan qiymatlar forma ta’riflaridan keladi. CORS middleware yoki cross-origin API topilmadi. Joriy tracked `.env` va `.local` yo‘q, build kontekstidan chiqarilgan. CI va static build placeholderlari ko‘rildi. To‘liq Git tarixi secret skani, runtime log redaction va penetration test tekshirilmagan.

ORM model/migratsiya drift yo‘q. `btree_gist` overlap cheklovlari, biznes FK, unique/check va mutable o‘zgarishlar uchun row locklar bor. Billing/coin/reporting triggerlari operatsion tarix tahriri va o‘chirishini cheklaydi. Idempotency, rollback va parallel yozuv testlari mavjud. Bugungi smoke tekshiruvi yangi bazaga, oldingi realga yaqin migratsiya va restore esa tarixiy dalillarga tayandi. Har indeksning ishlatilishi va `EXPLAIN` tekshirilmagan.

### Interfeys, test va dependency chegarasi

Asosiy interfeys Django HTML formalar va CSV download. 302 muvaffaqiyatdan keyingi qaytish, 400 validatsiya, 403 rol/CSRF, 404 obyekt scope, 409 eskirgan versiya ishlatiladi. Inline davomat ayrim xatolarni JSONda qaytaradi. O‘zbekcha label, keyboard focus, status matni, mobil menyu va cheklangan jadval scroll kodi bor. Yangi accessibility matritsasi tekshirilmagan. Birinchi regressiya sinovlari refundning oy chegarasi, restore deduction reversal, material parallel tahriri va yo‘qolgan javobdan keyingi coin retry bo‘lsin.

Versiyalar bo‘yicha Django 5.2.19 rasmiy noyabr security reliziga mos. PostgreSQL 18.7 va Gunicorn 27.0.1 release manbalari ko‘rildi. GitHub Advisory API Django, psycopg, WhiteNoise, Gunicorn va sqlparse pinlari uchun natija qaytarmadi. OSV batch so‘rovi 15 soniyada timeout bo‘ldi. Qolgan paketlar, browser binari va base OS uchun to‘liq zaiflik qamrovi tekshirilmagan. `pip check` compatibility natijasi, zaiflik skani emas. [Django security relizi](https://www.djangoproject.com/weblog/2026/nov/03/security-releases/) · [PostgreSQL versiya siyosati](https://www.postgresql.org/support/versioning/) · [Gunicorn relizlari](https://github.com/benoitc/gunicorn/releases)

## Production tayyorgarligi — 62/100

Ishga tushirish 11/15, asosiy funksiyalar 16/20, xavfsizlik 12/20, hisob va yaxlitlik 12/20, test/ekspluatatsiya 8/15, real topshirish 3/10. Lokal monolit ishlaydi va toza `main` testlari yashil. Refund davri, restore tekshiruvi, MFA, production DB rollari va nazoratli admin/import qabul mezonlari chiqarishni to‘sib turibdi. [Tasdiqlash uchun reja](ROADMAP.md) · [Vazifalar ro‘yxati](PROGRESS.md)
