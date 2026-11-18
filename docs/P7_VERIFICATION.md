# P7 — lokal tekshiruv va davom etish

Sana: 2026-11-17. P7 hali yopilmagan: haqiqiy adminning yordamsiz mashqi alohida qabul mezoni. P8/production/real import boshlanmagan.

## Muhitlar

- Asosiy lokal DB o‘zgartirib almashtirilmaydi. Restore, training va bench alohida yangi bazalar.
- Hostdagi psycopg DLL Windows Application Control tomonidan bloklangan. Siyosat o‘zgartirilmadi; Django tekshiruvlari Linux Docker runner orqali bajarildi.
- Docker: 12 logical CPU, 3932835840 byte xotira. Stage: Gunicorn 4 worker × 5 thread, DEBUG=0, PostgreSQL18.7, lokal HTTPS8443. Bu tashqi hostingdagi staging yoki production emas.
- Training: http://127.0.0.1:8001/; faqat sun’iy ma’lumot. Hisoblar ignored `.local/training-credentials.json`da. Ma’lumotni saqlash uchun mavjud bazani qayta seed qilmang.

```powershell
docker compose up -d db
docker compose build runner
docker compose run --rm runner python manage.py test --noinput
docker compose run --rm runner ruff check .
docker compose run --rm runner python manage.py makemigrations --check --dry-run
docker compose run --rm -e DJANGO_DEBUG=0 runner python manage.py check --deploy --fail-level WARNING
# Faqat birinchi marta yangi sun’iy bazalar tayyorlash:
.venv/Scripts/python.exe scripts/prepare_validation.py training
.venv/Scripts/python.exe scripts/prepare_validation.py bench
docker compose up -d training
```

Stage uchun ignored `.local/tls/cert.pem` va `key.pem` (localhost/127.0.0.1 SAN) talab etiladi. Sertifikat lokal self-signed; OS trust store o‘zgartirilmaydi. Key/dump/credential yoki `.env` Gitga qo‘shilmaydi. Stage runtime bazasi `_bench_<12hex>`, training `_training_<12hex>` nomiga mos kelmasa start rad etiladi.

## UI

Yagona yon menyu, joriy bo‘lim belgisi, mobil ochiladigan menyu, ixcham jadvallar, bo‘sh ro‘yxat yo‘riqnomasi, forma yordam matni, login va bosh sahifa yangilandi. Asl Sarhad raster logotipi saqlandi. Kurs — yo‘nalish, guruh — teacher/o‘quvchi/jadval biriktiriladigan obyekt ekanligi izohlandi. Foydalanish holati selecti yangi guruh uchun ochiqlikni bildiradi; eski tarix o‘chmaydi. Kursdagi narx o‘z-o‘zidan invoice yaratmaydi. Teacher menyusiga moliya qo‘shilmaydi, serverdagi vakolatlar saqlangan.

Hisobot HTML ro‘yxatlari sahifalangan (o‘quvchi50/guruh25); CSV va immutable snapshot barcha yozuvlarni saqlaydi. Payroll batch lookup va report aggregate so‘rovlari ortiqcha takrorlanishni kamaytiradi; tarixiy hisob formulasi o‘zgarmaydi.

## Restore dalili

`scripts/verify_restore.py`: exported PostgreSQL snapshot bilan pg_dump; **yangi** `sarhad_restore_323c5d3ecafa` bazaga pg_restore; barcha39 model jadvalining tartiblangan qator fingerprintlari teng; pul/coin/payroll reconciliation, migration check va tiklangan sun’iy owner login PASS. Source saqlangan. Restore64.779s, butun drill92.929s. Dump SHA256 `11f795eeed98d7eb461ab6dec12ec87d18ebf2fc63182ddd10f6c6d58f7ed388`. Bu production RTO/RPO yoki offsite backup dalili emas. Arxiv va to‘liq manifest ignored `.local/backups/`da.

## Tekshiruv

- 115 PostgreSQL testi PASS (course inactive/history regressiyasi va3 integrity/guard regressiyasi bilan).
- `scripts/verify_ui_browser.py`:9 sahifa1440 va390 viewportda HTTP200, viewport overflow yo‘q, kurs status/izoh, qisqa textarea va mobil menyu PASS; academic/financial yozuv kiritmaydi.
- Lint, migration drift va deploy settings PASS.
- Performance:1000 o‘quvchi/50 guruh/20 teacher/20 parallel; har route va coin yozishga120 sample. Oxirgi toza o‘lchov PASS: students p95=202.98ms, billing512.63ms, reports1527.17ms; coin POST+redirect645.13ms. Har route120 sample. Read p95<2s, write p95<1s. Oldingi urinishlar threshold FAIL bo‘lgan, ularni PASS deb hisoblamang.
- Benchmark secure/HttpOnly session, HSTS/nosniff/no-store, teacher finance/export403 va CSRF403ni tekshiradi. Lokal self-signed HTTPS uchun faqat benchmark klientida sertifikat tekshiruvi o‘chirilgan.
- O02 admin mashqi **PENDING**. User o‘zi bajaradi. Avvalgi UI bo‘yicha noaniqlik feedbacki olindi; avtomatik browser sinovi inson mashqini almashtirmaydi. [Ssenariy](ADMIN_PRACTICE.md).

## Runtime manbalari

Versiyalar ushbu sessiyada rasmiy manbalardan tekshirildi: [Gunicorn27.0.1](https://pypi.org/project/gunicorn/), [WhiteNoise6.12.0](https://pypi.org/project/whitenoise/), [packaging26.3](https://pypi.org/project/packaging/). Container Python3.13.18 base image digestga pin qilingan; bu supply-chain audit yoki avtomatik yangilash mavjudligini anglatmaydi.

## Ulanish sozlamasi

WSGI DEBUG=0 uchun DB ulanishi60 sekund qayta ishlatiladi, health-check yoqilgan; DEBUG=1 da eski0 holati saqlanadi. Bu qo‘shimcha servis/pool talab qilmaydi. [Django5.2 persistent connections](https://docs.djangoproject.com/en/5.2/ref/databases/#persistent-connections). Stage4×5 worker/thread va training2×10 ulanishlari uchun DB sig‘imi hisobga olinadi. ASGIga o‘tilsa ulanish strategiyasi qayta ko‘riladi.

## Remote CI

GitHub CI44076352628 completed/success, commit eaed4c7612ffdcc322ab6d4468889585af768bf8: `Ran 115 tests in 16.975s`; lint/migrations/production static/deploy checks PASS.

## 2026-11-18 — kritik review yakuni

120 test va parallel report read regressiyasi PASS. Bugungi236 sahifalik cheklangan crawl, UX/teacher tekshiruvlari va oxirgi yuklama dalili [CRITICAL_REVIEW.md](CRITICAL_REVIEW.md)da. P95 students392.39ms/billing724.57ms/reports1674.31ms/coin POST+redirect692.94ms, lokal4×5 HTTPS20parallel profil PASS. Oldingi FAIL urinishlar ham qayd etilgan. O02 inson mashqi hanuz pending.

Remote CI44245651490 completed/success, report kod9c5b3fa682bf88c40e3cd5523068b5fee8539345;120 test va lint/migration/static/deploy tekshiruvlari PASS.
