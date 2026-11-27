# R41 — lokal image almashtirish va rollback

2026-11-27, Asia/Tashkent. Ajratilgan Docker Compose loyihasi, sun’iy PostgreSQL 18.7, localhost Caddy ichki CA va Gunicorn. Nomzod image toza main `b6c6829`dan qurildi.

| Image | Lokal Docker ID |
| --- | --- |
| Avvalgi R41, `sarhad-r41-refresh:local` | `sha256:a09ed8347fdb3ab71cb16185d78dd18df17040339d2fd37bacf7129346db71c6` |
| Nomzod, `sarhad-r41-rollback-current:local` | `sha256:be59e137cf707edce014704d0274ac8767928d5cbdd2664e4749a57fe47d70b3` |

1. Yangi DB avvalgi image migratori bilan tayyorlandi. 384 sun’iy o‘quvchi, 16 guruh, 8 teacher, bitta davomat va +100 coin yozuvi yaratildi. Lokal CA bilan HTTPS readiness, sun’iy admin login va darslar sahifasi o‘tdi.
2. Nomzod migratori `No migrations to apply` qaytardi. `docker compose up -d --wait --no-deps app` orqali ilova konteyneri nomzodga almashtirildi. Ishlayotgan konteyner image IDsi tekshirildi. HTTPS smoke qayta o‘tdi.
3. Xuddi shu Compose buyrug‘i bilan avvalgi image tiklandi. Migratsiya qaytarilmadi. Image ID va HTTPS smoke o‘tdi. Almashtirish va smoke **36,414 s** davom etdi.
4. Uch holatda ham `python manage.py verify_integrity --json` muvaffaqiyatli chiqdi. Academics va gamificationning 19 jadvali bo‘yicha qator soni va fingerprintlar aynan mos keldi. PostgreSQL konteyneri bir xil qoldi. QA steki `docker compose down` bilan to‘xtatildi, volume’lar saqlandi.

Bu lokal Compose image almashtirish sinovi. GHCR orqali digest olish, self-hosted runner, tashqi staging, operatorning tiklash vaqti va qabul dalillari alohida tekshiriladi. [Reliz tartibi](RELEASE.md)
