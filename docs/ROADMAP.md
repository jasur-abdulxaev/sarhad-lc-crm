# Ishlab chiqish bosqichlari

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
