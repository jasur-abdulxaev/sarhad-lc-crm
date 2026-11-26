# CORE-7 — Gunicorn orqali HTTPS yuklama o‘lchovi

2026-11-26, Asia/Tashkent. Ilova bazasi `266a4fc`. Faqat yangi lokal PostgreSQL 18.7 benchmark bazalari, sun’iy ma’lumot va ichki Docker tarmog‘i ishlatildi.

## Muhit

Gunicorn 27.0.1, Django DEBUG=0, PostgreSQL persistent connections, vaqtinchalik self-signed sertifikat, faqat konteyner ichidagi `https://127.0.0.1:8765`. Host port ochilmadi. Sertifikat ishonchi tizimga o‘rnatilmadi. Faqat shu qat’iy loopback manzil uchun client certificate verification o‘chirilgan.

384 o‘quvchi, 16 guruh, 8 teacher, 240 dars. Har guruhda 24 o‘quvchi. 8 parallel client, har oqimda 48 sample. Tayyor sun’iy test sessiyalari faqat xotirada ishlatiladi. Login va brauzer render vaqti o‘lchanmaydi. Haqiqiy TCP/HTTPS, middleware, CSRF, authorization, Gunicorn workerlar, DB va template ishlaydi.

## Barcha urinishlar

| Urinish | Worker × thread | Jurnal GET p95 | Coin POST + jurnal GET p95 | Combined max |
| --- | --- | --- | --- | --- |
| Dastlabki | 2 × 10 | 516,62 ms | 1833,05 ms | 2175,79 ms |
| Alohida timing bilan takror | 2 × 10 | 443,49 ms | 517,53 ms | 586,97 ms |
| Worker taqqoslash | 4 × 5 | 234,86 ms | 483,46 ms | 494,45 ms |

| Ajratilgan write phase | 2 × 10 p95 | 4 × 5 p95 |
| --- | --- | --- |
| Coin POST | 281,50 ms | 249,76 ms |
| Coin’dan keyingi jurnal GET | 273,66 ms | 267,70 ms |

Har bir urinish yangi DBda bajarildi. Dastlabki sekin javoblar ham saqlandi. 2×10 takroridagi farq lokal o‘lchov o‘zgaruvchanligini ko‘rsatadi. 48 sample asosida production SLA yoki barqaror 1 s yozish mezoni tasdiqlanmadi. Worker tanlovi uchun haqiqiy server quvvati, uzoqroq profil va tashqi staging o‘lchovi kerak. 4×5 faqat lokal taqqoslash varianti, Docker defaulti 2×10 saqlandi.

[CORE-6 test-client natijalari](CORE_PERFORMANCE.md) boshqa process/connection profilida olingan. Joriy raqamlar dastur optimallashtirishining before/after dalili sifatida ishlatilmaydi.

## Yozish va xavfsizlik

Uchala urinishda quyidagilar o‘tdi:

- Parallel bitta attendance version — 302/409, bitta audit va saqlangan `present`.
- Parallel bitta coin key — ikki 302, bitta yozuv. Keyingi 48 awarddan so‘ng 49 ledger/request/award audit. Har wallet ledger yig‘indisiga teng.
- Haqiqiy HTTPS POSTda CSRF token olib tashlanganda 403. Qo‘shimcha coin yozilmadi.
- Begona guruh 404, teacher billing/report/payroll/export manzillari 403.

Session token, CSRF token va TLS kalitlari natija JSON yoki repoga yozilmaydi. Gunicorn child process guruhi finally blokida to‘xtatiladi. Vaqtinchalik TLS fayllari tozalanadi. QA konteynerlari to‘xtatildi, DB/volume o‘chirilmadi.

## Qayta bajarish

Faqat yangi lokal PostgreSQL konteyneri va ichki Docker tarmog‘ida ishlating. Baza nomi `sarhad_bench_` va 12 hex belgi, `SARHAD_ISOLATED_DB_KIND=bench`, `DJANGO_DEBUG=0`, vaqtinchalik `DJANGO_SECRET_KEY` va shu konteynerga tegishli PG sozlamalari kerak. Production/training credentiallarini yuklamang. Skript fresh DB himoyasini CORE-6dan qayta ishlatadi.

1. Joriy koddan Docker image yarating va yangi DBga migrate bajaring.
2. Shu image ichida `python manage.py shell -c "from scripts.benchmark_core_http import main; main()"` bajaring. Default — 2×10.
3. 4×5 uchun boshqa yangi DBda `python manage.py shell -c "from scripts.benchmark_core_http import main; main(workers=4, threads=5)"` bajaring.
4. Natija JSONini saqlang, keyin konteynerlarni to‘xtating. DB/volume drop talab qilinmaydi.

Docker build, Ruff, migration drift, deploy check va to‘liq PostgreSQL suite 178/178 (30,388 s) o‘tdi. Haqiqiy HTTPS benchmark uch marta bajarildi. Ilova mantiqi yoki production konfiguratsiyasi o‘zgarmadi. [Mustaqil inson qabuli](acceptance/CORE_HANDOVER.md) ochiq qoladi.
