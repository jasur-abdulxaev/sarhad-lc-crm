# Sarhad LC CRM

O‘quv markazni boshqarish: guruhlar, xonalar, davomat, oylik to‘lov, chegirma va coin rag‘batlantirish.

![Sarhad Learning Center](assets/brand/sarhad-logo-4k-white.png)

Brend: [3840×3840 logotip](assets/brand/sarhad-logo-4k-white.png), [foydalanish va kelib chiqish](assets/brand/README.md).

**Holat, 2026-11-20.** Modme kuzatuvidagi 1–10-bandlar [PR #8](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/8) orqali `main`ga qo‘shilgan. P7 doirasida [O02 mustaqil admin mashqi](docs/ADMIN_PRACTICE.md) ochiq. [Training muhiti](http://127.0.0.1:8001/) va [joriy tekshiruvlar](docs/STATUS.md) mavjud. Production va haqiqiy ma’lumotlar importi ochiq.

Operator uchun [runbook](docs/ops/RUNBOOK.md) va [P8 topshirish ro‘yxati](docs/handover/HANDOVER_CHECKLIST.md). Kundalik asosiy oqim [admin](docs/users/ADMIN_GUIDE.md) va [teacher](docs/users/TEACHER_GUIDE.md) qo‘llanmalarida.

## Joriy topshirish ko‘lami

2026-11-25 qarori bo‘yicha darslar, guruhlar, davomat va coin/gamifikatsiya besh kunlik faol topshirish doirasida. To‘lov va moliyaviy rivojlantirish egasi qayta ochguncha pauzada. [Joriy holat](docs/STATUS.md) · [Besh kunlik reja](docs/ROADMAP.md#besh-kunlik-asosiy-oqim-rejasi) · [Qabul mezonlari](docs/ACCEPTANCE.md#besh-kunlik-asosiy-oqim-qabuli)

## O‘qish tartibi

2026-11-23 avtonom sessiya yakuni [PROGRESS.md](docs/PROGRESS.md)da. Lokal build, restore va smoke natijalari qayd etilgan. Yuklama, mustaqil admin mashqi, image skani va tashqi staging production pilotidan oldin yopiladi.

1. [PROJECT_SPEC.md](PROJECT_SPEC.md) — to‘liq talablar va biznes qoidalari.
2. [docs/ROADMAP.md](docs/ROADMAP.md) — bajarish bosqichlari, vazifalar va qabul mezonlari.
3. [docs/ARCHITECTURE_CURRENT.md](docs/ARCHITECTURE_CURRENT.md) — amaldagi modullar, ma’lumotlar modeli, rollar va ish oqimlari.
4. [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md) — asosiy sinov ssenariylari.
5. [docs/RESEARCH.md](docs/RESEARCH.md) — o‘rganilgan mahsulotlar va qarorlar asoslari.
6. [docs/OPERATIONS.md](docs/OPERATIONS.md) — admin bilan ishlash, reliz va tiklash tartibi.
7. [docs/DECISIONS.md](docs/DECISIONS.md) — taxminlar va aniqlashtiriladigan qarorlar.
8. [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md) — GitHub, Obsidian va Notion manzillari.

## Joriy yo‘nalish

2026-11-14 kungi so‘rov bo‘yicha avval [batafsil reja](docs/PLANNING.md) va [mahsulotlar tadqiqoti](docs/RESEARCH.md) ko‘rib chiqiladi. P0ning keyingi modullarga tegishli savollari ochiq. Foydalanuvchining davom ettirish ko‘rsatmasi bilan P1 qurildi. Bitta filial, 400 tadan kam o‘quvchi, 10 tadan kam teacher; daftar + Exceldan migratsiya kerak. Kurs to‘lovi ham, teacher maoshi ham qamrovda; maosh har teacher uchun individual foizda, amalda tushgan puldan; period/refund chekka qoidalari ochiq.

## Tarixiy P1 boshlang‘ich topshirig‘i

> AGENTS.md va README.md dagi hujjatlarni o‘qi. docs/ROADMAP.md dagi 1-bosqichni bajar: loyiha skeleti, lokal ishga tushirish, PostgreSQL, kirish va uch rolni serverda tekshirish. PROJECT_SPEC.md dagi tasdiqlangan qoidalarni saqla. Taklif etilgan stackdan foydalan; birinchi bosqichga to‘sqinlik qilmaydigan ochiq biznes savollari uchun ishni to‘xtatma. Natijani haqiqiy test bilan tekshir, docs/STATUS.md ni yangila va loyiha sessiyasini Obsidian/Notion tartibida saqla. Keyingi bosqichni boshlashdan oldin joriy bosqich qabul mezonlarini yakunla.

Hujjatlardagi barcha pul/coin misollari sun’iy; haqiqiy o‘quvchi ma’lumotlarini repoga kiritmang. Muddat, budjet, production domeni va hosting tanlanmagan.

## Lokal ishga tushirish (PowerShell va Docker)

Docker Desktop Linux konteynerlari rejimida ishlayotgan bo‘lsin. Ilova va PostgreSQL Compose orqali ishga tushadi. Lokal brauzer sinoviga Python 3.13 va Edge kerak.

Yangi nusxada `.env` yarating. Buyruq mavjud sozlamani saqlaydi:

```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
```

Fayldagi `DJANGO_SECRET_KEY` va `PGPASSWORD` placeholderlarini alohida tasodifiy lokal qiymatlarga almashtiring. `DJANGO_DEBUG=1` lokal HTTP uchun. `PGPORT` band bo‘lsa, `.env`da boshqa bo‘sh host portini tanlang. Runner DBga Compose tarmog‘ida ulanadi.

```powershell
docker compose up -d --wait db
docker compose build runner
docker compose run --rm runner python manage.py migrate --noinput
docker compose run --rm runner python manage.py bootstrap_owner
docker compose run --rm -d --name sarhad-local-web --publish 127.0.0.1:8000:8000 runner
```

`bootstrap_owner` faqat birinchi ishga tushirishda kerak va parolni interaktiv oladi. Superadmin admin yaratadi, admin teacher yaratadi. Yangi xodim birinchi kirishda parolini almashtiradi.

Gunicorn tayyor bo‘lgach, ikkala so‘rov ham HTTP 200 qaytaradi:

```powershell
(Invoke-WebRequest -Uri http://127.0.0.1:8000/health/ready/).StatusCode
(Invoke-WebRequest -Uri http://127.0.0.1:8000/login/).StatusCode
```

Brauzerda [Sarhad LC CRM](http://127.0.0.1:8000/)ni oching. Lokal server logi `docker logs sarhad-local-web` orqali ko‘rinadi. Ish tugagach `docker stop sarhad-local-web` va `docker compose stop db` bilan xizmatlarni to‘xtating. PostgreSQL volume saqlanadi.

```powershell
docker compose run --rm runner python manage.py test --noinput
docker compose run --rm runner python manage.py makemigrations --check --dry-run
docker compose run --rm runner ruff check .
docker compose run --rm -e DJANGO_DEBUG=0 runner python manage.py check --deploy --fail-level WARNING
```

Windows’dagi Application Control `psycopg` DLLni bloklasa, yuqoridagi runner buyruqlari orqali davom eting. Lokal Python yo‘lini ishlatish uchun Python 3.13 venv yarating, `requirements.txt`ni o‘rnating va PostgreSQL drayveri yuklanishini tekshiring. Modul bo‘limlaridagi `scripts/dev.ps1` buyruqlariga Docker muqobili `docker compose run --rm runner python manage.py <amal>`.

### Sun’iy demo va Edge sinovi

```powershell
docker compose run --rm runner python manage.py shell -c "exec(open('scripts/seed_demo.py', encoding='utf-8').read())"
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-browser.txt
.\.venv\Scripts\python.exe scripts/verify_browser.py
```

Demo parollari ignored `.local/demo-credentials.json`ga tasodifiy yaratiladi. Sinov yangi sun’iy teacher hisobini yaratib bloklaydi. Demo seed va brauzer yozuvlari sun’iy bazada bajariladi. `seed_demo` qayta ishga tushirilganda mavjud hisoblar saqlanadi.

Framework manbalari (2026-11-14 tekshirildi): [Django support](https://www.djangoproject.com/download/), [Python compatibility](https://docs.djangoproject.com/en/5.2/releases/5.2/), [PostgreSQL support](https://www.postgresql.org/support/versioning/). Dependencylar `requirements.txt`da aniq pin qilingan.

## Markaz ma’lumotlari (P2)

Admin dashboardidan kurslar → xonalar → o‘qituvchilar → guruhlar → o‘quvchilar oqimini bajaring. Guruh kartasida teacher biriktirish va o‘quvchi qo‘shish amallari bor. Ro‘yxatlar qidiruv, holat filtri va 25 tadan sahifalash bilan ishlaydi. Arxiv yozuvlarni o‘chirmaydi.

Biriktirishning oxirgi sanasi ham faol kun hisoblanadi. Teacher almashganda eski davrni yakunlab, keyingi kundan yangi teacher biriktiring. Enrollment ham alohida tarixiy davrlar bilan yuritiladi; turli guruhlarda o‘qish mumkin. Student statusini o‘zgartirish enrollment sanasini avtomatik o‘zgartirmaydi; guruhdan chiqishda tegishli davrni ham yakunlang.

Teacher “Mening guruhlarim”da faqat server sanasiga mos faol biriktirishlarni ko‘radi. Narx, kontakt, ota-ona kontakti va ichki izoh teacher ko‘rinishiga uzatilmaydi. Davomat/coin keyingi bosqichlarda ulanadi. Xona guruh egasi sifatida emas, P3 dars jadvaliga biriktiriladi.

P2 migratsiyasi PostgreSQL `btree_gist` extensionini o‘rnatadi. Production migration roli uchun extension yaratish vakolati yoki administrator tomonidan oldindan o‘rnatish talab qilinadi; runtime foydalanuvchiga doimiy superuser berilmaydi.

P2 brauzer sinovi (faqat lokal sun’iy bazada, server ishlayotganida):

```powershell
.\.venv\Scripts\python.exe scripts/verify_academics_browser.py
```

## Darslar va davomat (P3)

“Darslar va davomat” → alohida dars yoki haftalik jadval yarating. Haftaning har kuni uchun alohida qoida kiritiladi; jadval sanalari majburiy va oralig‘i ko‘pi bilan 366 kun. Barcha darslar bir transactionda yaratiladi: bitta collision bo‘lsa butun jadval rad etiladi. Xona, teacher va guruh to‘qnashuvlari tekshiriladi; qo‘shni vaqtlar ruxsat.

Jadvalni almashtirish faqat ertadan va sabab bilan: eski kelajakdagi belgilanmagan darslar cancelled holatida saqlanadi, yangi qoida alohida yoziladi. Bugungi va eski roster, vaqt va davomat qayta yozilmaydi. O‘quvchini biriktirish yoki davrini qisqartirish kelgusi rejalashtirilgan darslarning ro‘yxatiga tatbiq etiladi. Teacher biriktiruvi o‘zgarsa, mavjud darsdagi teacher jadvalni almashtirish orqali yangilanadi.

Bekor qilish → yangi dars yaratishdagi “O‘rniga o‘tiladigan bekor dars” orqali makeup bog‘lanadi. Bitta bekor darsga bitta makeup; tarix o‘chirilmaydi. Teacher bugungi o‘z darsi rosterini belgilaydi; boshqa kun read-only va backend ATTENDANCE_DATE_LOCKED bilan rad etadi. Admin o‘tgan/bugungi davomatni sabab bilan tuzatadi; kelajakka hech kim belgilamaydi. Eski version 409; bulk atomik.

Faqat lokal sun’iy bazada, server ishlayotganida:

```powershell
.\scripts\dev.ps1 shell -c "exec(open('scripts/seed_lessons_demo.py', encoding='utf-8').read())"
.\.venv\Scripts\python.exe scripts/verify_lessons_browser.py
```

Brauzer skripti demo-teacher uchun 14:00–15:00 va ertadan haftalik 16:00–17:00 darslarini yaratadi; bu vaqtlar oldindan band bo‘lmasin. Qayta ishga tushirish mavjud darslarni o‘chirmaydi.

## To‘lov va hisoblar (P4)

Admin “To‘lovlar” bo‘limida o‘quvchi/guruhni tanlaydi, oylar oralig‘iga tarif va bitta turdagi chegirma kiritadi. “Invoice hisoblash” → oyning birinchi sanasi → preview → tasdiqlash. Oyning to‘liq dars jadvali kiritilgan bo‘lsin; nol darsda invoice rad etiladi. Darslar bo‘yicha proratsiya va foiz chegirmasi butun UZS half-up; fixed discount proratsiya summasidan oshmaydi. Ko‘chirilgan dars asl oyda bir marta hisoblanadi.

“O‘qishni muzlatish” ikkala chegara sanasidagi darslarni bepul qiladi. Enrollment/guruh tarixi va o‘rin saqlanadi; boshqa guruhlarga ta’sir qilmaydi. Oldin invoice chiqarilgan bo‘lsa “Hisobni qayta ko‘rib chiqish” → sabab → tasdiqlash orqali farq yoziladi. Asl invoice va yangi hisob asosi saqlanadi. Tarif/freeze xatosi tarixni o‘chirmasdan bekor qilish/almashtirish bilan tuzatiladi.

“To‘lov qabul qilish”da receipt, usul, Toshkent sanasi/vaqti va ixtiyoriy invoice tanlanadi; qarzdan ortgani avans. “Avansni invoicega ajratish” yangi pul tushumi emas. Refund avval avansdan, keyin oxirgi allocationlardan qaytaradi va qarzni qayta ochadi. Invoice kamaytirilganda ortiqcha allocation avansga aylanadi; naqd pul qaytgan deb hisoblanmaydi. Ichki receipt davlat fiskal cheki emas. Due-date bo‘sh bo‘lsa overdue yo‘q; to‘lov coin bermaydi.

Barcha billing sahifalari teacher uchun serverda403; read response no-store/private. Pul yozuvlari transaction/audit/idempotency bilan; bir kalit boshqa payload uchun409. PostgreSQL triggerlari invoice/payment/allocation/refund/adjustment tarixining UPDATE/DELETE amallarini rad etadi. Tarif va freeze faqat tarixni saqlab deactivate qilinadi.

Faqat lokal sun’iy demo bazada:

```powershell
.\scripts\dev.ps1 shell -c "exec(open('scripts/seed_billing_demo.py', encoding='utf-8').read())"
.\.venv\Scripts\python.exe scripts/verify_billing_browser.py
```

Seed12 ta sun’iy tarixiy dars yaratadi; haqiqiy import emas. Demo secretlari ignored lokal faylda qoladi.

## Coin va mukofotlar (P5)

“Coin va mukofotlar” → guruh → faol o‘quvchi → musbat butun coin va sabab. Dars, davomat oynasi, tuition qarzi yoki muzlatish bu amal uchun talab emas; teacherning joriy assignmenti, enrollment va student faol bo‘lsin. Award vaqti serverdan; mijoz sanasi yo‘q. Bir kalit qayta yuborilsa bitta yozuv, o‘zgargan payload409.

Sabab kategoriyalari va tavsiya miqdorini admin yaratadi; avtomatik default reward siyosati yo‘q. Kategoriyasiz ham sababli award mumkin. Texnik himoya: bir so‘rovda1–1 milliard coin, teacherda60 yangi award/minut; kunlik coin summasi cheklanmagan. Eng katta10 award boshqaruvda tekshirish signali sifatida ko‘rinadi, yashirin blok emas.

Admin sovg‘a narxi/qoldig‘ini kiritadi; haqiqatan topshirganda coin va stock bir transactionda kamayadi. Narx va nom snapshoti saqlanadi. Bekor qilish coin va stockni aynan bir marta qaytaradi. Award reversal ham append-only: sarflangan awarddan tuzatish qarzi hosil bo‘lsa, faqat boshqaruv raw manfiy balansni ko‘radi. Teacher balansda0 ko‘radi va keyingi awardni bera oladi; yangi redemption balans yetmaguncha rad etiladi.

Reyting: joriy Toshkent oyida guruhdagi earn minus o‘sha earnning reversali; redeem/admin adjustment kirmaydi. Teng score bir xil o‘rin (1,1,3). Teacher faqat joriy doirasidagi faol o‘quvchilarni va o‘z award tarixini ko‘radi; maxfiy profil va pul maydonlari projectionga kirmaydi. Coin ledger va redemptionlar DBda UPDATE/DELETEdan himoyalangan.

Faqat lokal sun’iy bazada:

```powershell
.\scripts\dev.ps1 shell -c "exec(open('scripts/seed_coins_demo.py', encoding='utf-8').read())"
.\.venv\Scripts\python.exe scripts/verify_coins_browser.py
```

Seed dars yaratmaydi; admin demo sovg‘a yaratib, teacher100coin beradi, admin80coinlik sovg‘a topshirib bekor qiladi. Bu production reward siyosati emas.

## Boshqaruv hisobotlari va maosh (P6)

“Hisobot/maosh” faqat admin/superadmin uchun. Teacher hatto o‘z foizi, maoshi yoki CSVga kira olmaydi. Avval individual foiz kelishuvlarini dars sanalariga mos kiriting; eski foiz overwrite qilinmaydi. Almashtirishda davrni yakunlab, keyingi kundan yangi kelishuv kiriting.

“Maosh hisobini yangilash” billing manbalarini idempotent qayta ishlaydi. Invoicega ajratilgan real tushum eligible asl darslarga bo‘linadi; dars teacher snapshoti va sana foizi qo‘llanadi. Makeup asl teacherda qoladi. Foiz yoki lesson snapshot yetishmasa butun sync rad etiladi; partial payroll chiqmaydi. Yangi manbalar hali qayta ishlanmagan bo‘lsa report ogohlantiradi; payoutdan oldin sync avtomatik bajariladi.

Har sourcega immutable maosh satrlari va before/after/foiz/dars snapshotlari bor. Refund, invoice reprice yoki kelajak foiz almashishi farqi yangi correction satridir; asl ulush/payout o‘zgarmaydi. Avans invoicega keyin ajratilsa o‘sha allocation oyiga kiradi. Pul receipt bilan darhol ajratilgan bo‘lsa received_at oyiga kiradi. Rounding aniq ratsional va largest-remainder usulida; tafsilot D09da.

“Xarajat/maosh to‘lovi” faqat haqiqiy pul chiqqanda. Hisoblangan ulush avtomatik cash xarajat emas. To‘lov hali berilmagan ulushdan oshmaydi; pul haqiqatda qaytsa alohida reversal. Xarajat/payout, payroll journal va report snapshotlar PostgreSQL UPDATE/DELETEdan himoyalangan.

Oy chegaralari Asia/Tashkent `[oy boshi,keyingi oy boshi)`. Live billed invoice oyiga; cash payment/refund/expense/payout haqiqiy sanasiga. Qarz invoice billing_month<=tanlangan oy uchun, shu davrgacha ma’lum adjustment va effective allocation/reversal bilan; avans alohida. Keyin kiritilgan eski sanali hujjatlar live o‘tmish natijasini yangilashi mumkin. Saqlangan nusxalar o‘zgarmaydi; yangi sabab yangi versiya yaratadi. Report bir repeatable-read DB snapshotida yig‘iladi.

CSV aynan shu report bodydan; snapshot CSVsi ham o‘sha saqlangan bodydan. Formula boshlovchi ism/kodlar apostrof bilan himoyalanadi. Bu buxgalteriya sof foydasi deb atalmaydi. Performance profili, staging/restore va real import P7da hali tekshirilmagan.

Faqat lokal sun’iy bazada:

```powershell
.\scripts\dev.ps1 shell -c "exec(open('scripts/seed_reporting_demo.py', encoding='utf-8').read())"
.\.venv\Scripts\python.exe scripts/verify_reporting_browser.py
```

Demo12 dars/2 teacher/200000 real-simulyatsiya receipt yaratadi;30% va50% faqat sun’iy sinov, production kelishuv emas. Oldingi allocation sanalari faqat idempotency dalili bo‘lsa migrationda backfill qilinadi; noma’lum manba sanasi taxmin qilinmaydi va payrollni bloklaydi.
