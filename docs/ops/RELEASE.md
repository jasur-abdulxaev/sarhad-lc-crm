# R41 reliz va rollback

1. PR tekshiruvlari yashil va deploy/CI o‘zgarishlari egasi ko‘rigidan o‘tgan bo‘lsin. Main CI aniq SHA uchun success bo‘lgach staging workflow image’ni yig‘adi va shu image’ni Trivy bilan skan qiladi.
2. Egasi GHCR package ruxsatlarini, `SARHAD_PUBLISH_ENABLED`, `SARHAD_STAGING_ENABLED`, staging runner va `/etc/sarhad/staging.env`ni tayyorlaydi. Workflow SHA tagini publish qiladi. Stagingda migratsiya va TLS/ready/login/jadval smoke o‘tgach ayni digest `staged-<sha>` nomini oladi.
3. Production Environment `production` uchun egasi kamida bitta required reviewer va faqat `main` branchini ruxsat qiluvchi custom deployment rule o‘rnatadi. `SARHAD_PRODUCTION_ENABLED` shu sozlamalar va backup tekshiruvidan keyin yoqiladi.
4. Tasdiqlangan main commitiga `v0.x.y` annotated tag bog‘lang. Manual production workflow’da shu tagni kiriting. Stagingda muvaffaqiyatli bo‘lgan digestni, backup markerini va migratsiya mosligini reviewda tekshiring. Production smoke o‘tgach image semver tagi qo‘yiladi.
5. Release runner Docker registry uchun faqat o‘qish huquqiga ega bo‘lsin. `SARHAD_RELEASE_STATE_DIR` ichida joriy/oldingi digest yoziladi. `SARHAD_SMOKE_URL` ishonchli HTTPS origin va `SARHAD_DOMAIN` bilan bir xil host bo‘lsin. Staging uchun sun’iy admin login/password env’dan olinadi. Production smoke login sahifasini ko‘rish bilan cheklanadi.

Rollbackdan oldin yangi sxema bilan oldingi image’ni stagingda sinang. `SARHAD_ROLLBACK_SCHEMA_COMPATIBLE=yes bash scripts/rollback.sh` oldingi digestni ishga tushiradi. Migration orqaga yurmaydi. Agar oldingi kod yangi sxemada ishlamasa, vakolatli reviewda forward fix yoki alohida restore yo‘li tanlanadi. Deploy muvaffaqiyatsiz bo‘lsa oldingi tasdiqlangan digest state faylida saqlanadi. [Migratsiya tartibi](MIGRATIONS.md)


Staging runner `curl`, Python va Docker Compose talab qiladi. Workflow HTTP orqali GitHub main SHAni deploydan oldin qayta tekshiradi. Health smoke TLS, status va readiness JSONni tekshiradi. Faqat sun’iy staging loginining o‘sha origin ichidagi dashboardga 302 javobiga ruxsat beriladi. Production workflow staged digestdagi OCI revision labelini release tag commitiga solishtiradi.

Smoke muvaffaqiyatsiz bo‘lsa yangi konteyner ishga tushgan bo‘lishi mumkin. `current` oxirgi tasdiqlangan digest bo‘lib qoladi. Sxema mosligini stagingda tekshirgach `SARHAD_ROLLBACK_SCHEMA_COMPATIBLE=yes bash scripts/rollback.sh recover` bilan shu `current` digestni tiklang. Muvaffaqiyatli relizdan avvalgi versiyaga qaytish uchun `bash scripts/rollback.sh` ishlatiladi. Ikkala rejim ham digestni lock ichida tanlaydi.

Lokal tekshiruvda `bash scripts/test_release_flow.sh` buyruq almashtirgichlari bilan deploy, smoke xatosi, lock, recover va rollback holatlarini tekshiradi. Docker Compose ichida PostgreSQL va Caddy lokal CA bilan `python scripts/smoke_deploy.py` staging hamda production rejimida 127.0.0.1’ga ulandi. Sun’iy login va dars sahifasi staging rejimida o‘tdi. Bular GHCR, haqiqiy runner yoki tashqi muhit deployini qamramaydi.

[2026-11-27 lokal image almashtirish va rollback dalili](LOCAL_ROLLBACK_2026-11-27.md).


### Production tasdiq tekshiruvi

Workflow registrydan image olishdan oldin GitHub API orqali Environment, reviewer va yagona `main` qoidasini tekshiradi. Operator GitHub’da Production Environment tasdig‘ini bergach, runner ayni workflow run va Environment identifikatoriga mos approval yozuvini tekshiradi. API ma’lumoti mavjud bo‘lmasa deploy bloklanadi. Bitta workflow run ichidagi tasdiq tarixida urinish raqami berilmagani uchun xatodan keyin yangi workflow dispatch ishlating.

Private repoda required reviewers imkoniyati GitHub rejasiga bog‘liq. Egasi mavjud rejada shu funksiyani tekshiradi. [Environment qoidasini sozlash](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [Workflow tasdiq tarixi API](https://docs.github.com/en/rest/actions/workflow-runs#get-the-review-history-for-a-workflow-run)

Operator dalili uchun staging/boshqaruv muhitida Environment va approve/reject oqimini tekshiring. Lokal release review `python -m unittest scripts.test_production_gate` orqali API shakllari bilan himoya shartlarini tekshiradi.
