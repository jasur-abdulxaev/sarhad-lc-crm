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
3. Shu image va DB sozlamalarida `python manage.py shell -c "from scripts.benchmark_core import main; main()"` bajaring.
4. JSON natijasini saqlang. Bazaga qayta yozish/o‘chirish o‘rniga keyingi urinish uchun yangi ajratilgan DB yarating.
5. Sinov konteynerlarini to‘xtating. DB yoki volume o‘chirish talab qilinmaydi.

Skript bo‘sh DBda faqat sun’iy akademik fixture yaratadi. Teacher hisoblarining paroli ishlatilmaydigan holatda, request clientlari test sessiyasi orqali autentifikatsiya qilinadi. Coin va attendance o‘zgarishlari haqiqiy view/service transactionlaridan o‘tadi. Pul yozuvi yaratilmaydi.

Docker build, Ruff, drift, deploy check va PostgreSQL suite 173/173 (28,764 s) o‘tdi. Mustaqil admin/teacher qabuli [alohida shaklda](acceptance/CORE_HANDOVER.md) ochiq qoladi.

## 2026-11-26 — ko‘rikdagi ikki P2 tuzatishi

HTTP amallar `assert` ichidan chiqarildi. Natija tekshiruvlari explicit exception orqali bajariladi, shu sabab `python -O manage.py shell -c "from scripts.benchmark_core import main; main()"` ham retry, jurnal GET va yaxlitlikni tekshiradi. Modulni import qilish benchmarkni avtomatik boshlamaydi.

Fresh DB himoyasi barcha model jadvallarini ko‘radi. Faqat migrate yaratadigan `auth.permission` va `contenttypes.contenttype` kataloglari istisno. Room, Reward yoki CoinCategoryning yakka yozuvi ham fixture yaratishdan oldin rad etiladi. Shu uch holat, fresh migrated DB va optimized processdagi so‘rov/error tekshiruvi regressiyalar bilan qoplanadi.

Tekshiruv — PostgreSQL 18.7 to‘liq 178/178 (28,177 s), Docker build, Ruff, drift va deploy check PASS. Yarim tun regressiyasidagi login sessiyasi testning muzlatilgan vaqtida yaratiladi, login redirecti davomat muvaffaqiyati deb qabul qilinmaydi.

26-noyabrda oddiy va optimized chaqiruvlar alohida yangi benchmark bazalarida bajarildi. Profil 384/16/8, 240 dars, har oqimda 48 sample. 25-noyabrdagi 224 darsli natija tarixiy, to‘g‘ridan-to‘g‘ri tezlashish taqqoslanishi emas.

| Rejim | Jurnal GET p95 | Coin POST + jurnal GET p95 | Yaxlitlik |
| --- | --- | --- | --- |
| Oddiy Python | 1031,19 ms | 1021,83 ms | Attendance 302/409, bitta retry yozuvi, 49 ledger/request/audit, wallet teng |
| Python `-O` | 931,16 ms | 944,59 ms | Attendance 302/409, bitta retry yozuvi, 49 ledger/request/audit, wallet teng |

Besh yangi regressiya `academics/test_core_benchmark.py`da. Optimized subprocess testi 6 POST va 7 GET bajarilganini, jurnal reload xatosida benchmark rad etilishini tekshiradi. Mustaqil Room/Reward/CoinCategory guard sinovlari haqiqiy PostgreSQL test bazasida bajarildi, oldingi yozuvlar saqlanishi va seed chaqirilmasligi tekshirildi.
