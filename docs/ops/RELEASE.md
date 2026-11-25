# R41 reliz va rollback

1. PR tekshiruvlari yashil va deploy/CI o‘zgarishlari egasi ko‘rigidan o‘tgan bo‘lsin. Main CI aniq SHA uchun success bo‘lgach staging workflow image’ni yig‘adi va shu image’ni Trivy bilan skan qiladi.
2. Egasi GHCR package ruxsatlarini, `SARHAD_PUBLISH_ENABLED`, `SARHAD_STAGING_ENABLED`, staging runner va `/etc/sarhad/staging.env`ni tayyorlaydi. Workflow SHA tagini publish qiladi. Stagingda migratsiya va TLS/ready/login/jadval smoke o‘tgach ayni digest `staged-<sha>` nomini oladi.
3. Production Environment `production` uchun required reviewer va deployment branch `main` cheklovlarini egasi oldindan tekshiradi. `SARHAD_PRODUCTION_ENABLED` faqat shu sozlamalar va backup tekshiruvidan keyin yoqiladi.
4. Tasdiqlangan main commitiga `v0.x.y` annotated tag bog‘lang. Manual production workflow’da shu tagni kiriting. Stagingda muvaffaqiyatli bo‘lgan digestni, backup markerini va migratsiya mosligini reviewda tekshiring. Production smoke o‘tgach image semver tagi qo‘yiladi.
5. Release runner Docker registry uchun faqat o‘qish huquqiga ega bo‘lsin. `SARHAD_RELEASE_STATE_DIR` ichida joriy/oldingi digest yoziladi. `SARHAD_SMOKE_URL` ishonchli HTTPS origin va `SARHAD_DOMAIN` bilan bir xil host bo‘lsin. Staging uchun sun’iy admin login/password env’dan olinadi. Production smoke login sahifasini ko‘rish bilan cheklanadi.

Rollbackdan oldin yangi sxema bilan oldingi image’ni stagingda sinang. `SARHAD_ROLLBACK_SCHEMA_COMPATIBLE=yes bash scripts/rollback.sh` oldingi digestni ishga tushiradi. Migration orqaga yurmaydi. Agar oldingi kod yangi sxemada ishlamasa, vakolatli reviewda forward fix yoki alohida restore yo‘li tanlanadi. Deploy muvaffaqiyatsiz bo‘lsa oldingi tasdiqlangan digest state faylida saqlanadi. [Migratsiya tartibi](MIGRATIONS.md)
