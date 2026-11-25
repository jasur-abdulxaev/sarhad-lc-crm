# CORE-6 — asosiy oqim yuklama bazasi

2026-11-25, Asia/Tashkent. Ilova bazasi `90d36a3`. Faqat yangi ajratilgan lokal PostgreSQL 18.7 va sun’iy ma’lumot. Ilova mantiqi o‘zgartirilmadi.

## Profil va natija

384 o‘quvchi, 16 guruh, 8 teacher, 224 dars. Har guruhda 24 o‘quvchi va joriy oydagi darslar ro‘yxati. 8 parallel teacher, har oqimda 6 so‘rov, har o‘lchovda 48 sample.

| Amal | p50 | p95 | Eng katta |
| --- | --- | --- | --- |
| Teacher oylik jurnal GET | 669,94 ms | 926,17 ms | 983,44 ms |
| Coin POST va jurnal GET birga | 1144,08 ms | 1359,98 ms | 1501,50 ms |

O‘lchov Django HTTP test clientida bitta Python processning parallel threadlari orqali olingan. DB, middleware, authorization, view va template ishlaydi. Login vaqtini, tarmoqni, TLSni, brauzer renderini yoki Gunicorn process taqsimotini o‘lchamaydi. CSRF alohida regressiya suite’da tekshiriladi, bu benchmark clienti CSRFni majburlamaydi. Bu production SLA yoki tashqi staging qabul dalili emas.

Tarixiy R31dagi coin POST + yengil coin sahifasi uchun 1 s mezoni ushbu og‘ir oylik jurnal oqimining vaqtiga to‘g‘ridan-to‘g‘ri tenglashtirilmaydi. Jurnalga qaytish bilan 1,360 s bazaviy natija qayd etildi. Keyingi performance bahosi haqiqiy Gunicorn/tarmoq profilida shu yo‘l va ma’lumot hajmi bilan qilinadi, keyin zarur optimallashtirish tanlanadi.

## Parallel yozish va yaxlitlik

- Bitta lesson/versionga bir vaqtda ikki belgi — HTTP 302 va 409. Bitta attendance audit, belgi `present`.
- Bitta coin key bilan parallel retry — ikki javob 302, bitta ledger/request/audit.
- Keyingi 48 awarddan so‘ng 49 coin entry, 49 idempotency qaydi va 49 award auditi. Har hamyon balansi ledger yig‘indisiga teng.
- Shu bazada benchmarkni qayta boshlash rad etildi. Mavjud ma’lumot o‘zgarmadi.
- Dastlabki operator chaqiruvida mos bo‘lmagan benchmark DB nomini settings himoyasi rad etdi. Nom konfiguratsiyadagi qat’iy formatga moslangach sinov bajarildi.

## Qayta bajarish

Operator faqat yangi lokal PostgreSQL konteyneri va ichki Docker tarmog‘ini ishlatadi. DBni host portiga chiqarmang. Production yoki training credentiallarini yuklamang. Baza bo‘sh va nomi `sarhad_bench_` hamda 12 ta hex belgidan iborat bo‘lsin. `SARHAD_ISOLATED_DB_KIND=bench`, vaqtinchalik `DJANGO_SECRET_KEY` va faqat shu konteynerning PG sozlamalari beriladi.

1. Joriy koddan Docker image yarating.
2. Shu bo‘sh bazaga `python manage.py migrate --noinput` bajaring.
3. Shu image va DB sozlamalarida `python manage.py shell -c "exec(open('scripts/benchmark_core.py').read())"` bajaring.
4. JSON natijasini saqlang. Bazaga qayta yozish/o‘chirish o‘rniga keyingi urinish uchun yangi ajratilgan DB yarating.
5. Sinov konteynerlarini to‘xtating. DB yoki volume o‘chirish talab qilinmaydi.

Skript bo‘sh DBda faqat sun’iy akademik fixture yaratadi. Teacher hisoblarining paroli ishlatilmaydigan holatda, request clientlari test sessiyasi orqali autentifikatsiya qilinadi. Coin va attendance o‘zgarishlari haqiqiy view/service transactionlaridan o‘tadi. Pul yozuvi yaratilmaydi.

Docker build, Ruff, drift, deploy check va PostgreSQL suite 173/173 (28,764 s) o‘tdi. Mustaqil admin/teacher qabuli [alohida shaklda](acceptance/CORE_HANDOVER.md) ochiq qoladi.
