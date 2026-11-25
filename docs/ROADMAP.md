# Ishlab chiqish bosqichlari

## Besh kunlik asosiy oqim rejasi

Ishchi taqvim 2026-11-25–29, Asia/Tashkent. 25-noyabr birinchi kun sifatida hisoblandi. D24 bo‘yicha faol topshirish mezoni quyidagi to‘rtta oqim. To‘liq P8 production gate’lari keyingi reja uchun saqlanadi.

| Kun | Vazifa | Egasi | Tugadi mezoni |
| --- | --- | --- | --- |
| 25-noyabr | Qat’iy ko‘lam, test bazasi va guruh oqimi | Agent | Talablar yozilgan, kurs/xona/guruh, assignment va enrollment sinovi dalillangan |
| 26-noyabr | Dars jadvali | Agent | Yakka va haftalik dars, collision, bekor qilish va o‘rnini qoplash sinovdan o‘tgan |
| 27-noyabr | Davomat | Agent, teacher | Bugungi jurnal mobil ekranda ishlaydi, kecha/ertaga va begona guruh serverda rad etiladi |
| 28-noyabr | Coin va gamifikatsiya | Agent, admin/teacher | Darsdan tashqari award, sababli ayirish, retry, hamyon, reyting va sovg‘a/reversal sinovdan o‘tgan |
| 29-noyabr | Yig‘ma tekshiruv va topshirish | Agent, Jasurbek, admin/teacher | PostgreSQL va CI yashil, sun’iy admin/teacher walkthrough qayd qilingan va egasi qabul qilgan |

Parallel texnik ish besh kunlik oqim uchun blocker bo‘lsagina ustuvor olinadi. Moliyaviy qabul va importga qaytish egasi qaroriga bog‘liq. [Qabul mezonlari](ACCEPTANCE.md#besh-kunlik-asosiy-oqim-qabuli)

## P8 rejasi va qabul

[Joriy reja, egalar, vaqt va tugadi mezonlari](STATUS.md#2026-11-25--p7dan-p8ga-otish-rejasi) hamda [har vazifaning joriy holati](STATUS.md#r-vazifalari-va-p8-qabul-holati) STATUSda yuritiladi. [PROGRESS](PROGRESS.md) avvalgi o‘lchov va sinovlarni saqlaydi.

P8ga kirish O02 mustaqil admin mashqi, tashqi staging va alert sinovi, shifrlangan offsite restore, yozilgan RPO/RTO, muvaffaqiyatli real dry-run va nol reconciliation farqi, kelishilgan guruh va pilot mezonlariga bog‘liq. Pilotdan keyin egasi qabulni tasdiqlaydi. D19 bo‘yicha istisno yoki uning olib tashlanishi reliz tekshiruvida dalillanadi.

## 2026-11-22 — audit ish paketining tarixiy rejasi

[Audit](AUDIT.md) asosidagi yangi R vazifalari quyidagi P0–P8 tarixini davom ettiradi. Reja tasdiqlangach, bir vaqtda bitta vazifa bajariladi. Har vazifadan keyin build/test, [progress](PROGRESS.md) va Conventional Commit taklifi beriladi. Har bosqich yakunida davom etish ko‘rsatmasi kutiladi. Stek yoki yangi kutubxona alohida tasdiqlanadi.

### Stage 0 — ishga tushirish to‘siqlari

| ID | Daraja | Vazifa | Fayllar | Hajm | Bog‘liqlik | Qabul mezoni |
| --- | --- | --- | --- | --- | --- | --- |
| R00 | Medium | A12. Docker-first start | `README.md`, `docs/OPERATIONS.md`, zarur bo‘lsa `.github/workflows/ci.yml` | S | — | Toza checkout va sun’iy PostgreSQLda build, migrate, Gunicorn, login/ready 200 va test ishga tushadi. Windows Application Control cheklovida Docker yo‘li ishlaydi. |
| R01 | Medium | A03. Jurnal UI va testini moslash | `templates/academics/teacher_register.html`, `academics/test_teacher_workspace.py`, `scripts/verify_teacher_workspace.py`, `static/app.css` | S | R00 | Uchta avvalgi lokal tahrir ko‘rib chiqiladi. Accessible coin tugmasi, 320/390/768/1440 px brauzer tekshiruvi va PostgreSQL suite o‘tadi. |

### Stage 1 — relizni to‘sayotgan buglar va xavfsizlik

| ID | Daraja | Vazifa | Fayllar | Hajm | Bog‘liqlik | Qabul mezoni |
| --- | --- | --- | --- | --- | --- | --- |
| R10 | High | A01. Refund sanasi va tarixiy hisob | `billing/services.py`, `billing/tests.py`, `reporting/reports.py`, `reporting/payroll.py`, `reporting/tests.py`, `docs/DECISIONS.md` | L | R01, backdated refund siyosati | Refund o‘zidan keyingi effective allocationga reversal yaratmaydi. Rad etish yoki boshqa hisoblash siyosati tasdiqlanadi. Oy cutoffida avans, qarz, CSV, payroll va reconciliation mos. Tarixiy nomuvofiqliklar read-only hisobotda aniqlanadi; tuzatish tasdiqlangan reversal/correction orqali. |
| R11 | High | A02. Deduction reversal bilan restore | `billing/management/commands/verify_integrity.py`, `billing/test_integrity.py`, `gamification/tests.py`, `scripts/verify_restore.py` | M | R10 | `e05426a` diffi ko‘rib chiqiladi. Qonuniy deduction reversal o‘tadi, noto‘g‘ri sign/wallet/kind rad etiladi. Yangi bazaga restore, migrations, 41 fingerprint va login o‘tadi. |
| R12 | High | A07. Superadmin MFA va login throttle | `accounts/views.py`, `accounts/services.py`, `accounts/tests.py`, `config/settings.py`, `docs/OPERATIONS.md` | L | R11, MFA va recovery tanlovi | Stage’da superadmin login va recovery, proxy ortida ishonchli client IP va throttle, disable/resetda sessiya bekor bo‘lishi tekshiriladi. Teacher/admin vakolatlari saqlanadi. |
| R13 | High | A06. DB rollari va HTTPS | `config/settings.py`, `.env.example`, `compose.yaml`, `docs/OPERATIONS.md`, `accounts/tests.py` | M | R12, stage proxy/DB kirishi | Stage app roli `NOSUPERUSER/NOCREATEROLE/NOCREATEDB`; migrator va backup alohida. Runtime tarix triggerlarini o‘zgartira olmaydi. TLS, readiness, secure cookie, role/export deny testlari o‘tadi. |
| R14 | Medium | A04/A05/A08. Parallel edit, snapshot va coin retry | `academics/learning.py`, `academics/test_learning.py`, `reporting/views.py`, `reporting/tests.py`, `static/forms.js`, `scripts/verify_teacher_workspace.py` | M | R13 | Bir xil material versiyasining parallel tahririda bitta saqlash va 409. Yaroqsiz yoki yo‘q snapshot UI/CSVda kelishilgan 4xx. Javob yo‘qolgach bir xil coin yuborish bitta ledger yozuvi bilan yakunlanadi. Pilot diffi va joriy UI uyg‘un. |

### Stage 2 — qolgan asosiy funksiyalar va qabul

| ID | Daraja | Vazifa | Fayllar | Hajm | Bog‘liqlik | Qabul mezoni |
| --- | --- | --- | --- | --- | --- | --- |
| R20 | Medium | A13. Excel/daftar importi va reconciliation | `academics/management/commands/`, `billing/management/commands/`, tegishli testlar, `docs/OPERATIONS.md` | L | R14, ustun mappingi va ledger manbasi tasdiqlanishi | Sun’iy faylda dry-run, qator xatolari, duplicate detection, takroriy import, rollback, o‘quvchi/qoldiq yig‘indisi sinovdan o‘tadi. Haqiqiy manba alohida ruxsat bilan. |
| R21 | Medium | A13. O02 mustaqil admin qabul mashqi | `docs/ADMIN_PRACTICE.md`, `docs/ACCEPTANCE.md`, `docs/STATUS.md` | M | R20, mustaqil admin | Admin yozma yo‘riqnoma bilan sun’iy muhitda oqimni yordamsiz bajaradi. Natija va qayta mashq sharti qayd qilinadi. |

### Stage 3 — arxitektura va kontensiya

| ID | Daraja | Vazifa | Fayllar | Hajm | Bog‘liqlik | Qabul mezoni |
| --- | --- | --- | --- | --- | --- | --- |
| R30 | Low | A09. View/service chegaralari | `academics/teacher_workspace.py`, `academics/views.py`, `academics/learning.py`, `academics/lessons.py`, `academics/selectors.py` | M | R14 (texnik), R21 mustaqil qabul P8da | Private view dependency uziladi. HTTP status, teacher projection, authorization va transaction xatti-harakati saqlanadi. Billing/coin takrori bir xil shartnoma dalillansa umumlashtiriladi. |
| R31 | Medium | A10. Payroll va integrity xarajatini o‘lchash | `reporting/payroll.py`, `reporting/reports.py`, `billing/management/commands/verify_integrity.py`, `scripts/benchmark_stage.py` | M | R30 | 1000 student/50 guruh/20 parallel profilda list p95 <2 s va yozish p95 <1 s. Payroll lock va reconciliation query count o‘lchanadi. Muammo dalillansa optimallashtiriladi va hisob tengligi test qilinadi. |

### Stage 4 — regressiya, kuzatuv va chiqarish

| ID | Daraja | Vazifa | Fayllar | Hajm | Bog‘liqlik | Qabul mezoni |
| --- | --- | --- | --- | --- | --- | --- |
| R40 | Medium | A11/A14. CI, dependency va brauzer | `.github/workflows/ci.yml`, `Dockerfile`, `requirements*.txt`, `scripts/verify_*`, `docs/ACCEPTANCE.md` | M | R31 | Toza build, migrations, advisory/image scan, role va asosiy browser smoke avtomatik. Pin yangilash sababi va regressiya dalili bor. |
| R41 | High | A06/A11/A13. Staging, monitoring, backup/rollback | `config/settings.py`, `accounts/views.py`, `scripts/verify_restore.py`, `docs/OPERATIONS.md`, `README.md` | L | R40, hosting, backup joyi va retention | Sog‘liq, 5xx/DB va backup alertlari tekshiriladi. Tashqi shifrlangan nusxadan restore va rollback o‘lchanadi. RPO/RTO kelishiladi. README joriy qarorlarga mos. |
| R42 | High | P8. Nazoratli production pilot va topshirish | `docs/ACCEPTANCE.md`, `docs/OPERATIONS.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md` | L | R41, production va haqiqiy import ruxsati | Nazorat guruhida login, guruh, davomat, coin, to‘lov va hisobot smoke o‘tadi. Import reconciliation, rollback dalili va O02 bor. Egasi topshirishni tasdiqlaydi. |

## Tarixiy P0–P8 rejasi

Sana: 2026-11-14. Bu ketma-ket reja; vaqt/budjet majburiyati emas. Har bosqichdan so‘ng demo, tegishli test, docs/STATUS.md va sessiya qaydi yangilanadi. GitHub Issues ochilsa shu IDlar bilan bog‘lanadi; ikki mustaqil tracker yaratilmaydi.

| ID | Bosqich va vazifalar | Dependency | Qabul mezoni |
| --- | --- | --- | --- |
| P0 | Talablar, brand, tadqiqot, integratsiyalar | Yo‘q | Hujjatlar o‘qiladi, yangi repo va hub manzillari tekshirilgan; ilova yo‘qligi aniq |
| P1 | Django skeleti, PostgreSQL, config, login/logout, uch rol, CSRF, bloklash, CI | P0 | Toza checkoutdan lokal start; role/object deny test; secret repoda yo‘q; migrations/test CI |
| P2 | Teacher, kurs, xona, guruh, o‘quvchi va enrollment CRUD/arxiv | P1 | Admin butun ro‘yxat oqimini bajaradi; teacher begona profilga kira olmaydi; validation/duplicate test |
| P3 | Recurring jadval, session roster, collision, davomat, audit | P2 | Bugun/kecha/ertaga/midnight va jadval o‘zgarish ssenariylari o‘tadi; telefon demo |
| P4 | Tarif, discount, invoice, payment allocation, credit/refund | P2 | 500k/10%/partial/refund misoli reconciliation; duplicate va parallel payment test; teacher 403 |
| P5 | Coin ledger, sabab kategoriyasi, hamyon, guruh reytingi, sodda shop | P2 | Dars bo‘lmagan kuni award; concurrent redeem stock/balance to‘g‘ri; reversal izchil |
| P6 | Oylik boshqaruv hisoboti, CSV, xarajat; individual foizli payroll (period/refund qoidalari kelishilgach) | P3–P5 | CSV/UI teng; oy chegarasi/refund/credit hisobi mos; teacherda yashirin API/export ham yopiq |
| P7 | UX yakun, regression, staging, backup/restore, admin mashqi | P1–P6 | Real PostgreSQL testlari, xavfsizlik va restore checklist, admin yordamsiz walkthrough |
| P8 | Production joylash, smoke, pilot va topshirish | P7 va production qarorlari | Kirish→guruh→davomat→coin→to‘lov→hisobot zanjiri haqiqiy muhitda ishlaydi; rollback tayyor |

## Tarixiy P0 ish paketi

Foydalanuvchi 2026-11-14 kuni avval mukammal reja va analoglarni o‘rganishni tanladi. [PLANNING](PLANNING.md) P0.1–P0.6 paketlari, yozma ekran oqimlari, talablar bog‘lanishi va modul gate’larini belgilaydi. P0 to‘liq yopilmagan; P1–P8 boshlanmagan.

## P1 ish paketi (bajarilgan dalil STATUSda)

1. Supported Python/Django/PostgreSQL versiyalarini rasmiy manbadan tekshir; lock va `.env.example` (faqat placeholder) yarat.
2. Config va accounts modulini yarat; custom user modelni birinchi migrationdan oldin tanla.
3. PostgreSQL lokal konteyner konfiguratsiyasi, migrations, health endpoint, xavfsiz development settings.
4. SUPERADMIN/ADMIN/TEACHER enum, permission service, active user tekshiruvi va teacher scope helper.
5. Login/logout, CSRF va session revoke; superadmin yaratish CLI faqat secretni interaktiv/secure envdan olsin.
6. Minimal dashboard va role routing; avtomatik moliya access testlari uchun deny placeholder.
7. CI lint + PostgreSQL test + migration drift check. READMEga amalda sinalgan start buyruqlarini yoz.

## Har vazifaning umumiy Done sharti

- Talab IDsi va chegarasi aniq; bugungi demo bilan dalillangan.
- Server validation va negative authorization testlari bor.
- DB constraint va transactionga ehtiyoj tekshirilgan; relevant parallel test bor.
- Loading/empty/error/conflict holatlari va mobil asosiy yo‘l ishlaydi.
- Migration oldingi ma’lumotni buzmaydi; seed faqat sun’iy.
- Lint/test natijasi aniq yozilgan, ochiq buglar yashirilmagan.
- Commit/PR va status/session qaydi saqlangan; Notion faqat readbackdan so‘ng delivered.

## Release gate

P0 hujjat natijasi P1–P8 bajarilgan degani emas. Hosting, domain, billing/maosh siyosati, maxfiylik, coin reward zaxirasi va admin kontakti pilotdan oldin kelishiladi. Birinchi pilot taklifi: sun’iy ma’lumot → bitta nazorat guruhi → markaz; aniq davomiylik va guruhni egasi tanlaydi. Eski yozuvlar yo‘qotilmaydi, qo‘lda daftar vaqtincha reconciliation manbasi bo‘ladi.

## 2026-11-14 — P2dan P3ga o‘tish

P1 checkpoint remote CI success bilan qayta tekshirildi. P2ning lokal CRUD/scope/history/duplicate/concurrency va browser tekshiruvlari o‘tdi; remote CI dalili STATUSga yozilgach P3 boshlanadi. Teacher profilining kontakt/izohi management-only; teacher scoped projectionga pul maydoni kirmaydi. Biriktirish sanalari inclusive, guruhda bir davrga bitta teacher. Xona va vaqt collisionlari P3ga tegishli, P2da tayyor deb belgilanmaydi.
