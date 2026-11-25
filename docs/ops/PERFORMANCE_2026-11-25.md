# P8 QA va ishlash — 2026-11-25

Ajratilgan lokal HTTPS. Gunicorn 4 worker × 5 thread, PostgreSQL 18.7. Sun’iy 1 000 o‘quvchi, 50 guruh, 20 teacher, 20 parallel klient. Har amal uchun 120 sample.

| Route | p95 | Mezon | Natija |
| --- | ---: | ---: | --- |
| O‘quvchilar | 166,63 ms | <2 000 ms | O‘tdi |
| To‘lovlar | 741,56 ms | <2 000 ms | O‘tdi |
| Hisobot | 1 023,17 ms | <2 000 ms | O‘tdi |
| Coin POST + redirect | 713,92 ms | <1 000 ms | O‘tdi |

CPU, disk, tarmoq va hajm tashqi targ‘ibotda qayta o‘lchanadi. Eng uzun coin namunasi 1 086,81 ms. p95 bo‘yicha regressiya aniqlanmadi.

## SQL tekshiruvi

`profile_synthetic_queries.py` benchmark DBda uchta GET so‘rovidagi Django SQL soni va tanlangan SELECT rejalarini yig‘di. O‘quvchilar 4, billing 8, reports 26 so‘rov. Invoice oy filtri 1 000 qator, seq scan + sort, 1,178 ms. Bitta invoice allocation indekstdan, 0,181 ms. Coin wallet indekstdan, 0,086 ms. Hozirgi sun’iy hajmda ushbu rejalar uchun yangi indeks asoslanmadi. Katta yoki ko‘p oylik tashqi dataset uchun xuddi shu tekshiruv qaytariladi.

## Takrorlash

1. Boshqa Compose project name, ajratilgan lokal DB va test TLS fayllari bilan `docker compose up -d --wait db`, `docker compose build runner`.
2. `python scripts/prepare_validation.py bench` va `docker compose --profile stage up -d stage`. `scripts/benchmark_stage.py` faqat loopback HTTPS va sun’iy bench fixture qabul qiladi. Linux klientini stage network namespace ichida ishga tushiring.
3. Faqat shu ajratilgan bench DBga `SARHAD_ISOLATED_DB_KIND=bench` va `python manage.py shell -c "exec(open('scripts/profile_synthetic_queries.py', encoding='utf-8').read())"` bilan SQL profiling.
4. `python manage.py test billing.tests.ParallelBillingTests gamification.tests --noinput --keepdb` alohida QA bazasida. U takroriy payment, coin award/deduction, zaxira va ledger yozuvlarini tekshiradi. Uzilgan coin javobining retry dalili R14da saqlangan.

Benchmark va SQL konteynerlari yakunda to‘xtatildi. [R14 va R31 tarixi](../PROGRESS.md) · [CI brauzer smoke](../../scripts/verify_ci_browser.py)
