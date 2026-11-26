# R41 — joriy main bilan lokal tekshiruv

2026-11-26. PR #11 branchi main `75e758b` bilan normal merge orqali moslandi. Tarix qayta yozilmadi. Hujjat konflikti ikkala tomondagi qaydlarni saqlab yechildi. D25 pip’siz runtime va joriy core regressiyalar ishlatildi.

Agent avtomatlashtirilgan HTTPS client va SQL metadata/probe bilan bajardi. Bu mustaqil inson qabuli emas. Yakuniy suite181/181 (34,105 s), build/Ruff/drift/deploy va nested env absence probe PASS.

## Muhit chegarasi

Yangi Compose project, yangi `sarhad_bench_` bazasi, 384 sun’iy o‘quvchi/16 guruh/8 teacher, qo‘shimcha sun’iy admin. Faqat `127.0.0.1:18087` va `127.0.0.1:18447`. Caddy local konfiguratsiyasi `tls internal`, tashqi ACME/DNS ishlatilmadi. Lokal CA sertifikati faqat test client contextiga berildi, host trust store o‘zgartirilmadi. Env fayl ignored `.local/`da, qiymatlar logga chiqarilmadi. Sinovda tanlangan env qiymatlari shell override’laridan himoyalash uchun processga ham aniq o‘rnatildi.

## Amalda o‘tgan tekshiruvlar

| Tekshiruv | Actual natija |
| --- | --- |
| Yangi DB migratsiyasi | Faqat sarhad_migrator bilan migrate; runtime/migrator/backup superuser, createdb, createrole, replication, bypassrls flaglari false |
| Runtime vakolati | Coin INSERT mumkin, audit/migration write cheklovlari bor, schema CREATE yo‘q. Student ALTER TABLE rad etildi |
| Egalik | Coin ledger jadvali migratorniki, runtime egasi emas |
| Backup roli | SELECT 384 student o‘tdi; INSERT privilege yo‘q |
| TLS va endpointlar | Ishonilgan lokal CA bilan healthz/readyz/login 200, HSTS/nosniff mavjud, Server header yo‘q |
| Login va sessiya | Haqiqiy admin va teacher parol loginlari o‘tdi; Secure/HttpOnly session cookie |
| Davomat | Teacher bugungi belgi 302, eski version retry 409 |
| Coin | Award 100 va bir xil key retry bitta entry, runtime role orqali ishladi |
| Sovg‘a | Admin yaratish/redeem/cancel, wallet render 100 → 20 → 100, stock1 qaytdi. Cancellation retry yozuvni ko‘paytirmadi |
| Scope/CSRF | Foreign group404, CSRF token’siz POST403, teacher finance/payroll/CSV va cancellation403 |
| Ledger | 3 coin entry, award/redeem/cancel uchun 3 request va 3 audit; wallet100 ledgerga teng |
| Forwarded header | Ishonilmagan loopback peer’dan X-Forwarded-Proto=https e’tiborsiz, login HTTPSga redirect qilindi |
| DB uzilishi | Faqat shu sinov DB konteyneri to‘xtatilganda readyz503 va umumiy unavailable JSON, sanitized warning |
| Tiklanish | Shu DB qayta yoqilgach readyz200ga qaytdi, volume va sintetik yozuvlar saqlandi |

## Build context himoyasi

Maxfiy bo‘lmagan marker bilan eski Docker ignore `deploy/.env`ni image’ga ko‘chirishi tasdiqlandi. D26 bo‘yicha recursive env/private-directory ignore qo‘shildi. `deploy/.env` va `deploy/r41-probe.env` markerlari bilan qayta buildda `/app` ichida env fayli yo‘q. Markerlar tozalandi, haqiqiy secret ishlatilmadi. CI shu absence checkni har buildda bajaradi.

## Dalil va qayta bajarish

Buyruqlar — Docker build, Ruff, migration drift, deploy check, PostgreSQL suite. [Compose](../../deploy/docker-compose.prod.yml) uchun `config --quiet`, `up -d --wait db`, `run --rm -T migrate`, sun’iy seed va `up -d --wait app proxy`. Lokal CA bilan HTTPS client, DB role metadata va runtime transaction ichida DDL denial probe bajarildi. DB outage/recovery sinovi alohida script bilan o‘tdi. Birinchi outage helper chaqiruvidagi quoting xatosi tuzatildi; shu xato ilova nuqsoni deb qayd qilinmadi.

Yakunida `docker compose ... down` **-v ishlatmasdan** bajarildi. Faqat shu noyob QA projectining konteyner/tarmoqlari olib tashlandi, DB va Caddy volume’lari saqlandi. Mavjud 8002 training muhitiga tegilmadi.

Bu lokal prod-like dalil. Tashqi staging, DNS/ACME, monitoring alertlari, offsite restore, RPO/RTO, egasi va adminning mustaqil qabuli hali ochiq. Deploy/auth/CI o‘zgarishi egasi tomonidan PR #11 uchun aniq tasdiqlandi, merge91fc7ae.
