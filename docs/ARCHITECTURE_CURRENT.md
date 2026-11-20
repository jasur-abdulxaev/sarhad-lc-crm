# Sarhad LC SRM — amaldagi arxitektura

**2026-11-20, Asia/Tashkent · Git `main` · joriy arxitektura va tanqidiy ko‘rik.**

Sarhad bir o‘quv markazining xodimlar, guruhlar, darslar, davomat, coin, to‘lov va hisobot ishlarini yuritadigan tizim. Ushbu hujjat amaldagi kodni tasvirlaydi. Mahsulot qoidalari [PROJECT_SPEC.md](../PROJECT_SPEC.md)da, dastlabki texnik taklif [ARCHITECTURE.md](ARCHITECTURE.md)da, reliz va sinov dalillari [STATUS.md](STATUS.md)da.

2026-11-20 ko‘rigida kelgusi dars ro‘yxati a’zolik o‘zgarganda eskirib qolishi tasdiqlandi va tuzatildi. 9-bo‘lim tuzatish chegarasini hamda hali hal qilinadigan qarorlarni ko‘rsatadi.

## 1. Tizim xaritasi

```mermaid
flowchart LR
    B["Brauzer: superadmin, admin yoki o‘qituvchi"]
    D["Django monolit: URL, middleware, view va form"]
    S["Servislar va ruxsatli so‘rovlar"]
    P[("PostgreSQL")]
    H["Django templates, CSS va forms.js"]
    B -->|"GET / POST, sessiya cookie, CSRF"| D
    D --> S
    S -->|"ORM, tranzaksiyalar va DB cheklovlari"| P
    D --> H
    H -->|"HTML, fayllar va CSV"| B
```

| Qatlam | Amaldagi tarkib |
| --- | --- |
| Runtime | Python 3.13.18 konteynerda, Django 5.2.19, PostgreSQL 18.7 va psycopg 3.3.9 |
| Web | Gunicorn 27.0.1 va WSGI, Django HTML templates, oddiy JavaScript, CSS, WhiteNoise |
| Brauzer amallari | Ko‘p amallar oddiy GET va CSRF himoyali POST. Oylik jurnal bir katakni yoki coin yozuvini `fetch` bilan yuborib, qaytgan server HTMLidan tegishli bo‘lakni yangilaydi |
| Arxitektura chegarasi | Bir Django ilovasi. Lokal Docker’da bitta PostgreSQL serverida asosiy, training va benchmark bazalari alohida. Jadval va moliyaviy hisob amallari xodim so‘rovi bilan bajariladi |
| Kirish nuqtalari | [config/urls.py](../config/urls.py), [config/settings.py](../config/settings.py), [config/wsgi.py](../config/wsgi.py), [Dockerfile](../Dockerfile), [compose.yaml](../compose.yaml) |

## 2. Modullar va mas’uliyat

| Modul | Nima uchun javob beradi | Kodga kirish nuqtasi |
| --- | --- | --- |
| `accounts` | Xodim hisobi, login, majburiy parol almashishi, bloklash, sessiyani bekor qilish, rolga mos menyu | [policies.py](../accounts/policies.py), [services.py](../accounts/services.py), [middleware.py](../accounts/middleware.py) |
| `academics` | Kurs, xona, guruh, o‘quvchi, davriy biriktirishlar, dars jadvali, davomat va akademik tarix | [models.py](../academics/models.py), [services.py](../academics/services.py), [selectors.py](../academics/selectors.py), [lessons.py](../academics/lessons.py) |
| Guruh ish maydoni | Admin uchun guruh sozlash va tarix. O‘qituvchi uchun oylik jurnal, coin va o‘z guruhiga tegishli akademik amallar | [group_workspace.py](../academics/group_workspace.py), [teacher_workspace.py](../academics/teacher_workspace.py), [learning.py](../academics/learning.py) |
| `billing` | Tarif va chegirma, muzlatish, oylik invoice, to‘lov, ajratma, avans va qaytarish | [invoicing.py](../billing/invoicing.py), [services.py](../billing/services.py), [models.py](../billing/models.py) |
| `gamification` | Coin hamyoni va tarixi, guruh reytingi, sovg‘alar, topshirish va qaytarish | [selectors.py](../gamification/selectors.py), [services.py](../gamification/services.py), [models.py](../gamification/models.py) |
| `reporting` | Teacher foizi, maosh hisobi, haqiqiy chiqimlar, oylik hisobot, saqlangan nusxa va CSV | [payroll.py](../reporting/payroll.py), [reports.py](../reporting/reports.py), [models.py](../reporting/models.py) |

Moliyaviy oqim `academics → billing → reporting` bo‘yicha ketadi. Maoshga to‘lovning qaysi invoicega ajratilgani va shu invoicedagi darslarning teacher ma’lumoti kerak. `gamification` o‘quvchi va guruhga tayanadi, coin hisobini o‘zida yuritadi. Hisobot davomat, to‘lov, maosh va coin ma’lumotlarini o‘qiydi.

## 3. Rollar va ma’lumotga kirish

| Amal | Superadmin | Admin | O‘qituvchi |
| --- | --- | --- | --- |
| Xodim hisobi | Admin va teacher yaratish, boshqarish | Faqat teacher yaratish, boshqarish | O‘z profili va paroli |
| Kurs, xona, guruh, o‘quvchi, jadval | Boshqaradi | Boshqaradi | Faol biriktirilgan guruh va o‘z darslarini ko‘radi |
| Bugungi davomat | Belgilaydi yoki sabab bilan tuzatadi | Belgilaydi yoki sabab bilan tuzatadi | O‘z darsida o‘sha kuni belgilaydi va o‘zgartiradi |
| O‘tgan sana davomati | Sabab bilan tuzatadi | Sabab bilan tuzatadi | Ko‘rish uchun |
| Coin | Beradi, tuzatadi, sovg‘a yuritadi | Beradi, tuzatadi, sovg‘a yuritadi | O‘z faol guruhidagi faol o‘quvchiga istalgan kuni beradi |
| Baholar, material havolalari, imtihonlar | O‘qituvchi bo‘limi 403 | O‘qituvchi bo‘limi 403 | O‘z faol guruhida ishlaydi. Baholar va imtihonlar uchun o‘z darsi tekshiriladi |
| To‘lov, chegirma, maosh, hisobot, CSV | Kiradi | Kiradi | Server 403 qaytaradi |

- O‘qituvchi doirasi har so‘rovda faol xodim, faol guruh va amaldagi `TeachingAssignment` asosida aniqlanadi. Dars so‘rovida darsdagi teacher ham tekshiriladi.
- O‘ziga tegishli o‘quvchilar uchun kerakli ism va ota-ona kontakti uzatiladi. O‘quvchining shaxsiy telefoni, ichki izohlar, narx va moliya o‘qituvchi ko‘rinishiga uzatilmaydi. Tarixiy roster satriga amaldagi kontakt yoki coin vakolati avtomatik berilmaydi.
- Login/parol Django tomonidan yuritiladi. Login urinishlari hisob va IP bo‘yicha PostgreSQL cheklovlariga ega. Sessiya versiyasi parol reseti va bloklashdan keyin eski kirishni bekor qiladi. Oxirgi faol superadminni bloklash taqiqlangan.
- Sessiya cookie `HttpOnly` va `SameSite=Lax`. `DEBUG=0` konfiguratsiyasida secure cookie, HTTPS redirect va HSTS yoqiladi. Kirilgan sahifalar va eksportlar `private, no-store`.
- Kirilmagan foydalanuvchi login sahifasiga yo‘naltiriladi. Rol cheklovi odatda 403, doiradan tashqari obyekt 404, xato forma 400, eskirgan versiya yoki idempotency ziddiyati 409. CSRF 403 qaytaradi.

## 4. Ma’lumotlar modeli

```mermaid
erDiagram
    COURSE ||--o{ GROUP : "kurs"
    GROUP ||--o{ TEACHING_ASSIGNMENT : "biriktirish"
    USER ||--o{ TEACHING_ASSIGNMENT : "o‘qituvchi"
    STUDENT ||--o{ ENROLLMENT : "a’zolik"
    GROUP ||--o{ ENROLLMENT : "a’zolik"
    GROUP ||--o{ LESSON_SCHEDULE : "haftalik qoida"
    ROOM ||--o{ LESSON_SCHEDULE : "rejadagi xona"
    LESSON_SCHEDULE |o--o{ LESSON_SESSION : "ixtiyoriy qoida"
    GROUP ||--o{ LESSON_SESSION : "dars"
    ROOM ||--o{ LESSON_SESSION : "xona"
    USER ||--o{ LESSON_SESSION : "darsdagi teacher"
    LESSON_SESSION ||--o{ SESSION_ROSTER : "davomat"
    STUDENT ||--o{ SESSION_ROSTER : "ro‘yxat"
    LESSON_SESSION ||--o| LESSON_EXAM : "imtihon"
    GROUP ||--o{ STUDY_MATERIAL : "material havolasi"
    ENROLLMENT ||--o{ INVOICE : "oylik hisob"
    STUDENT ||--o{ PAYMENT : "tushum"
    PAYMENT ||--o{ ALLOCATION : "ajratma"
    INVOICE ||--o{ ALLOCATION : "ajratma"
    PAYMENT ||--o{ REFUND : "pul qaytarish"
    ALLOCATION ||--o{ ALLOCATION_REVERSAL : "ajratmani qaytarish"
    INVOICE ||--o{ INVOICE_ADJUSTMENT : "hisob tuzatishi"
    STUDENT ||--o| COIN_WALLET : "hamyon"
    COIN_WALLET ||--o{ COIN_ENTRY : "coin tarixi"
    REWARD ||--o{ REDEMPTION : "sovg‘a topshirish"
    USER ||--o{ SALARY_AGREEMENT : "maosh foizi"
```

| Sohasi | Muhim obyektlar va invariantlar |
| --- | --- |
| Akkaunt | `User`, `SecurityEvent`, `LoginThrottle`. Xavfsizlik amali va operativ biznes auditi alohida |
| O‘quv markazi | `Course`, `Room`, `Group`, `Student`, `TeacherProfile`. O‘quvchi kodi va tegishli nomlar unikallikka ega. Ota-ona kontakti yangi biriktirishda tekshiriladi |
| Vaqtli aloqa | `TeachingAssignment`, `Enrollment`. Yakun sanasi davrga kiradi. PostgreSQL GiST cheklovi ustma-ust davrlarni bloklaydi. Sig‘im yozuvi guruh qatori locki bilan tekshiriladi |
| Jadval va dars | `LessonSchedule` bitta hafta kuni uchun qoida. `LessonSession` sana, mahalliy boshlanish/tugash vaqti, xona va teacher saqlaydi. `SessionRoster` bir dars va bir o‘quvchi uchun yagona |
| Akademik qo‘shimchalar | `SessionRoster.grade` va `exam_score` alohida 0–100 ball. `LessonExam` darsga bittadan. `StudyMaterial` guruhga tegishli HTTP/HTTPS havola. Avvalgi mavzu `LessonSession.topic`da tarix sifatida qolgan |
| Billing | `BillingTerms`, `EnrollmentFreeze`, `Invoice`, `InvoiceAdjustment`, `Payment`, `Allocation`, `Refund`, `AllocationReversal`, `IdempotencyRecord`. Invoice bir enrollment va oyga yagona. To‘lov bir necha invoicega ajratilishi, invoice bir necha to‘lovdan qoplanishi mumkin |
| Coin | `CoinWallet`, `CoinEntry`, `CoinCategory`, `Reward`, `Redemption`, `CoinRequest`. Hamyon balansi ledger yig‘indisiga teng. Sovg‘a topshirishda nom/narx nusxasi saqlanadi, coin va qoldiq bir tranzaksiyada o‘zgaradi |
| Maosh va hisobot | `SalaryAgreement`, `PayrollSource`, `PayrollLine`, `PayrollPosition`, `CashEntry`, `ReportSnapshot`. Hisoblangan ulush va amalda to‘langan pul alohida. Hisobot nusxasi oy, versiya, fingerprint va formula bilan saqlanadi |
| Audit | `AuditEvent` kim, qaysi obyekt, qachon va qanday amal bajarganini saqlaydi. Parol, credential va to‘liq maxfiy profil payloadi auditga yozilmaydi |

O‘quv va hisobot kalendari `Asia/Tashkent`ga tayangan. Darsda `local_date` va mahalliy vaqt maydonlari ishlatiladi. Pul, coin va boshqa hodisalarning aniq vaqti timezone-aware timestampda saqlanadi. Pul qiymatlari butun UZS, coin butun birlik; foiz hisobida yaxlitlash qoidasi aniq.

## 5. Asosiy ish oqimlari

### Guruh va jadval

Admin kurs, xona, teacher va guruhni tayyorlaydi. Teacher va o‘quvchi guruhga davr bilan bog‘lanadi. Bitta dars yoki bir necha hafta kuni tanlanib jadval tuziladi. Har tanlangan kun uchun qoida, tanlangan davr uchun real dars satrlari yaratiladi. Bitta kesishuv butun yaratish tranzaksiyasini bekor qiladi. Xona, teacher va guruh kesishuvlari PostgreSQL advisory lock ostida tekshiriladi. Bekor qilingan dars va uning o‘rnini bosuvchi dars bog‘lanib saqlanadi.

Dars yaratilganda ro‘yxat shu sanaga mos a’zolardan tuziladi. Yangi a’zolik ertangi va keyingi rejalashtirilgan darslarga qo‘llanadi. A’zolik yakuni ertaroq sanaga ko‘chirilsa, undan keyingi darslardan faqat shu o‘quvchining natijasi kiritilmagan satrlari chiqariladi. O‘zgargan dars versiyasi oshadi. Bugungi va o‘tgan kunlar, bekor qilingan darslar hamda yozilgan davomat, baho va imtihon natijalari saqlanadi.

### Davomat va o‘qituvchi jurnali

O‘qituvchi guruh → oy → dars sanasini ochadi. Jurnal ustunlari tanlangan oyning haqiqiy kalendar kunlari bo‘yicha tuziladi. Amaldagi dars o‘z sanasi ustunida vaqt bilan ko‘rsatiladi. **Keldi** va **Kelmadi** tanlovlari saqlangach rangli holatga aylanadi. O‘qituvchi darsning o‘sha kuni belgini bekor qilib, qayta belgilashi mumkin. Dars yo‘q katak tire bilan ko‘rinadi. Server yozish paytida foydalanuvchi, guruh, dars, roster va Toshkent sanasini qayta tekshiradi. `LessonSession.version` eskirgan formaning ustidan yozishini to‘xtatadi. Audit belgilash va bekor qilishda oldingi hamda keyingi holatni saqlaydi.

Avvalgi `late` ko‘rinishda Keldi, `excused` Kelmadi hisobiga kiradi. Asl ma’lumot va avval saqlangan hisobot nusxalari saqlanadi. Yangi foiz — Keldi / (Keldi + Kelmadi), belgilanmagan darslar to‘liqlikda alohida sanaladi. Bekor dars hisobdan chiqadi. Mavzu havolasi va eski `topics` sahifasi olib tashlangan.

Baholar va imtihon natijalari dars kunidan boshlab roster bo‘yicha kiritiladi. Kelgusi imtihonga oldindan nom berish mumkin. Materiallar guruh darajasida qo‘shiladi, tahrirlanadi va arxivlanadi. Ularning manzili oddiy HTTP/HTTPS havola sifatida saqlanadi.

### Coin va sovg‘a

O‘qituvchi faol guruh va o‘quvchini tanlaydi, miqdorni yuboradi. Saqlash dars yoki davomat kuniga bog‘lanmaydi. Coin berishda sabab majburiy emas, qaytarish va tuzatishda sabab talab qilinadi. Hamyon va ledger o‘zgarishi birga saqlanadi. Sovg‘a topshirish hamyon va qoldiqni birga kamaytiradi. Bekor qilish asl yozuv bilan bog‘langan reversal yaratadi. Oylik guruh reytingi o‘sha oyda berilgan coin va uning reversallaridan tuziladi; teng ball teng o‘rinda. Sovg‘aga sarflash reytingni tushirmaydi.

### Hisob, to‘lov va qaytarish

Tarif/chegirma va muzlatish enrollmentga bog‘langan. Hisob asosi — oylik tarif × hisobga tushadigan darslar / oy uchun asl rejalashtirilgan darslar. Yakuniy proratsiya va foiz chegirmasi half-up bilan butun so‘mga olinadi. O‘rniga o‘tilgan dars asl oyda bir marta hisoblanadi. Darsga kelgan-kelmaganlik narxni avtomatik o‘zgartirmaydi.

Invoice avval hisoblanadi va fingerprint bilan tasdiqlanadi. To‘lov receipt sifatida yoziladi. Ajratilgan summa qarzni kamaytiradi, ortiqcha qismi avans bo‘lib qoladi. Refund avval avansni, so‘ng oxirgi ajratmalarni qaytaradi; qarz kerak bo‘lsa qayta ochiladi. Oldingi invoice va ledger yozuvlari ustidan yozish o‘rniga tuzatish yoki reversal qo‘shiladi.

### Maosh va oylik hisobot

Teacher uchun foiz davri belgilanadi. Maosh invoicega ajratilgan real tushumdan, invoice o‘zida saqlagan eligible darslar va ularning teacher/foiz davri bo‘yicha hisoblanadi. Ajratilmagan avans maosh manbasi bo‘lib qolmaydi. Refund va qayta baholash farqni yangi satrda aks ettiradi. Foiz yetishmasa hisoblash tranzaksiyasi rad etiladi. To‘lanadigan qoldiqdan haqiqiy maosh to‘lovi alohida `CashEntry`ga yoziladi.

Live oylik hisobot bir xil PostgreSQL o‘qish holatidan yig‘iladi. Interfeys va CSV bitta hisobot tanasidan foydalanadi. Saqlangan nusxa o‘sha oy bo‘yicha alohida versiya. CSV formula sifatida talqin qilinadigan ism va kodlarni matn sifatida himoyalaydi. Joriy formula `management-month-v2`.

## 6. Asosiy URL va kod nuqtalari

| Sahifa yoki amal | Amaldagi URL |
| --- | --- |
| Kirish, parol, xodimlar | `/login/`, `/password/`, `/staff/`, `/staff/create/` |
| Markaz, jadval, dars | `/center/groups/`, `/center/students/`, `/center/lessons/`, `/center/lessons/<uuid>/` |
| Xona va sana filtri | `/center/lessons/?date=YYYY-MM-DD&room=<uuid>`, tezkor `?day=today` |
| O‘qituvchi jurnali | `/center/teaching/groups/`, `/center/teaching/groups/<uuid>/?month=YYYY-MM` |
| O‘quv bo‘limlari | Jurnal manzilidagi `learning/grades/`, `learning/materials/`, `learning/exams/` |
| Hisob va to‘lov | `/billing/`, `/billing/invoices/new/`, `/billing/payments/new/` |
| Coin va sovg‘a | `/coins/`, `/coins/groups/<uuid>/`, `/coins/history/`, `/coins/redeem/` |
| Hisobot va audit | `/reports/`, `/reports/export.csv`, `/reports/payroll/`, `/center/audit/` |
| Servis holati | `/health/live/`, `/health/ready/` |

Forma validatsiyasi va ruxsatni o‘zgartirishda avval view, keyin servis va DB cheklovlarini tekshirish kerak. Template tugmasini yashirish POST amalini yopmaydi. Jurnal uchun [teacher_register.html](../templates/academics/teacher_register.html) va [forms.js](../static/forms.js) birga ko‘riladi.

## 7. Tranzaksiya, audit va tarix

- **Bir vaqtdagi yozish.** Jadval advisory lock ishlatadi. Davomat dars va roster satrlarini lock qiladi. Pul talablari o‘quvchi va aloqa satrlarini, coin talablari hamyon va tegishli guruh yoki sovg‘ani servis darajasida lock qiladi.
- **Qayta yuborish.** Pul, coin va tegishli moliyaviy amallarda so‘rov kaliti actor va amal bo‘yicha saqlanadi. Bir xil payload qaytadan yozuv ochmaydi, o‘zgargan payload ziddiyat beradi. Davomatda sessiya versiyasi ishlatiladi.
- **Tarix.** [Billing](../billing/migrations/0005_history_guards.py), [coin](../gamification/migrations/0002_ledger_immutable.py) va [reporting](../reporting/migrations/0003_finance_history_guards.py) jadvallarida DB triggerlari tarixni UPDATE/DELETE orqali o‘zgartirishni cheklaydi. Xato qaytarish yoki signed correction orqali izohlanadi.
- **Tekshirish.** [verify_integrity](../billing/management/commands/verify_integrity.py) ledger va balanslar o‘rtasidagi moslikni tekshiradi. [verify_restore.py](../scripts/verify_restore.py) zaxirani yangi bazaga tiklab solishtiradi.

## 8. Muhitlar, sinov va topshirish

| Muhit | Vazifasi | Bu hujjat tayyorlangandagi dalil |
| --- | --- | --- |
| Asosiy lokal · `127.0.0.1:8000` | Asosiy lokal ilova va baza | Readiness `ready` |
| Training · `127.0.0.1:8001` | Alohida sun’iy ma’lumotlar, admin mashqi va Edge E2E | Readiness `ready` |
| Lokal bench · `127.0.0.1:8443` | Ajratilgan benchmark bazasi va HTTPS yuklama profili | Compose’da profil bor, yozish paytidagi `docker compose ps`da ishlayotgani ko‘rinmadi |
| Production | Markazning real ishlatish muhiti | Hosting, import, zaxira va tashqi reliz ochiq |

[GitHub CI](../.github/workflows/ci.yml) Ruff, Django check, migratsiya drift, bo‘sh PostgreSQL bazaga migratsiya, statik fayllarni yig‘ish, testlar va deploy sozlamalarini tekshiradi. O02 uchun haqiqiy adminning mustaqil natijasi qolgan. Backup, brauzer va eng so‘nggi regressiya dalillari [DATABASE_AUDIT.md](DATABASE_AUDIT.md) hamda [STATUS.md](STATUS.md)da.

GitHub kod va hujjatlar uchun, PostgreSQL amaldagi ma’lumot uchun, Obsidian loyiha xulosasi uchun, Notion loyiha markazi va sessiya qaydlari uchun ishlatiladi. Tafsilotlar [INTEGRATIONS.md](INTEGRATIONS.md)da.

## 9. Tanqidiy ko‘rik va ochiq qarorlar

| Ko‘rib chiqiladigan qaror | Hozirgi dalil | O‘zgarish joyi |
| --- | --- | --- |
| Nazoratga yo‘naltirilgan ekranlar | Jurnal soddalashtirilgan. Baholar, imtihonlar va material havolalari alohida bo‘limlarda | [teaching_group.html](../templates/academics/teaching_group.html), [learning.py](../academics/learning.py) |
| Guruh tarkibi va kelgusi darslar | Avval tayyor dars ro‘yxati a’zolik o‘zgargach eskirib qolardi. Kelgusi rejalashtirilgan darslar uchun tuzatildi. Bugungi darsga kech biriktirish uchun alohida oqim ko‘zda tutilmagan | [lessons.py](../academics/lessons.py), [services.py](../academics/services.py), [test_lessons.py](../academics/test_lessons.py) |
| Teacher almashishi | Mavjud dars teacherini qoida almashtirish bilan yangilash mumkin. O‘qituvchini avtomatik almashtirish dars tarixiga va invoice asosidagi maoshga ta’sir qiladi. Biznes qarori ochiq | [lessons.py](../academics/lessons.py), [payroll.py](../reporting/payroll.py) |
| Schedule yuklama va chegaralar | Hozir yaratilish tranzaksiyalari global jadval lockidan o‘tadi. Ko‘p administratorli bir vaqtdagi yuklama uchun dalil qayta o‘lchanishi mumkin | [lessons.py](../academics/lessons.py), [benchmark_stage.py](../scripts/benchmark_stage.py) |
| Production PostgreSQL vakolati | Oldingi lokal auditda runtime superuser bo‘lgan. Productionda runtime, migratsiya va backup rollari bo‘yicha qaror ochiq | [DATABASE_AUDIT.md](DATABASE_AUDIT.md), [OPERATIONS.md](OPERATIONS.md) |
| Real import va tiklash | Lokal restore tekshirilgan. Haqiqiy ma’lumotlarni solishtirish, production backup va tiklash tartibi ochiq | [ROADMAP.md](ROADMAP.md), [OPERATIONS.md](OPERATIONS.md) |
| Admin topshiruvi | Texnik ssenariylar sinovdan o‘tgan. O02 mustaqil mashq natijasi ochiq | [ADMIN_PRACTICE.md](ADMIN_PRACTICE.md), [ACCEPTANCE.md](ACCEPTANCE.md) |

### O‘z taklifingizni qayd qilish

| O‘zgartiriladigan oqim | Kimga ta’sir qiladi | Saqlanishi kerak bo‘lgan qoida | Qabul ssenariysi |
| --- | --- | --- | --- |
| … | … | … | … |
