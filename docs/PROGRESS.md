# Auditdan keyingi ishlar

## 2026-11-26 — R41 monitoring

PR #12 main’da. JSON request logi, Sentry allowlist, HTTPS readiness probe va alert qoidalari joriy main bilan tekshirildi. [Dalil va ishga tushirish tartibi](ops/ALERTS.md). Tashqi operator sinovi ochiq.

## 2026-11-26 — R41/PR #11 current-main refresh

- Natija — main75e758b normal merge orqali kiritildi, tarix qayta yozilmadi. Faqat hujjat konfliktlari, ikkala tarix saqlandi. Docker pip’siz runtime bilan181/181 (34,105 s), build/Ruff/drift/deploy PASS.
- Lokal real HTTPS — yangi sun’iy384/16/8 Compose, Caddy internal CA va loopback portlar. Real admin/teacher login, Secure/HttpOnly sessiya, runtime coin retry va attendance409, CSRF403/foreign404/teacherfinance403. Sovg‘a/reversal100→20→100,3coin ledger/request/audit,stock1.
- Rollar/readiness — runtime/migrator/backup flaglari cheklangan, ledger egasi migrator, runtime ALTER rad, backup SELECT384 va INSERT privilege yo‘q. Ishonilmagan forwarded proto e’tiborsiz. DB outage readyz503 umumiy JSON/log, restart200. Dastlabki private helper quoting xatosi alohida script bilan tuzatildi.
- Yangi himoya — nonsecret deploy/.env marker image’ga tushishi topildi. D26 recursive env/private-directory Docker ignore va CI image absence guard. deploy/.env va r41-probe.env markerlari bilan qayta build PASS; haqiqiy secret ishlatilmadi. Markerlar tozalandi.
- Buyruqlar — Docker build, Ruff, drift/deploy, test --noinput --keepdb, Compose config --quiet/up --wait db/run migrate/up app proxy; CA-trusted HTTPS client, DB privilege metadata, transactiondagi runtime DDL denial, DB stop/restart. Down -v’siz bajarildi, volumelar saqlandi. Mavjud training8002 o‘zgarmadi.
- Git — branch chore/r41-prod-like, mavjud PR #11 yangilanadi. Deploy/auth/CIga tegishi sabab egasi review’i kerak. Tashqi server/DNS/ACME va real ma’lumotga tegilmadi. Keyingi qadam — CI/review va shifrlangan backup PR #12ni yangi asosga moslash.


## 2026-11-26 — D19 runtime packaging va PR #20 merge

- Natija — builder/venv ajratildi, runtime pip/setuptools/ensurepip va package_index.py yo‘q. Bo‘sh Trivy ignore. CVE-2025-47273 istisnosini olib tashlash branchda tayyor, main’ga merge uchun review kerak. D25 qarori docs/DECISIONS.md’da, dalillar docs/RUNTIME_PACKAGING.md’da.
- Tekshiruv — Docker build, Ruff, drift/deploy va yangi PostgreSQL18.7da178/178 (38,806 s). Yangi runtime’da real GunicornHTTPS/CSRF smoke:384/16/8,240dars,attendance302/409,49ledger/request/audit va wallet teng,CSRF403/foreign404/teacherfinance403. Pinlar va ilova mantiqi o‘zgarmadi.
- Skan — Trivy0.76.2, DB UpdatedAt2026-11-26T01:07:25Z, ignore bo‘sh, --ignore-unfixed doirasida HIGH/CRITICAL0, CVE-2025-47273 0, jami fixable0. Third-party SBOM/vendor severity warninglar va scan chegaralari hujjatda saqlandi.
- Buyruqlar — docker build, runtime importlib/file check, ruff check, makemigrations --check --dry-run, check --deploy --fail-level WARNING, test --noinput --keepdb, yangi DBda benchmark_core_http.main(), docker image save va Trivy image --input. QA to‘xtatildi, DB saqlandi. Host global paketlari o‘zgartirilmadi.
- Git — PR #20 ko‘rib chiqilib squash merge f36c98c, main CI45770561581 success. Joriy branch fix/runtime-packaging-cve. CI workflowga tegishi sabab katta promptdagi review qoidasi qo‘llanadi. Keyingi qadam — yangi PR/CI va egasi review’i. Mustaqil inson qabuli va tashqi infra shartlari ochiq.


## 2026-11-26 — CORE-7 Gunicorn HTTPS benchmark

- Natija — yangi lokal benchmark DBlarda Gunicorn 27.0.1, DEBUG=0, haqiqiy loopback HTTPS, 384/16/8 profil, 240 dars. 2×10 dastlabki jurnal/coin+jurnal p95 516,62/1833,05 ms, takroriy 443,49/517,53 ms. 4×5 taqqoslash 234,86/483,46 ms. Har oqimda 48 sample. Barcha urinishlar docs/CORE_GUNICORN_PERFORMANCE.md’da saqlandi, production SLA tasdiqlanmadi.
- Yaxlitlik/xavfsizlik — uchala urinishda attendance302/409 va bitta audit, coin retry bitta yozuv, 49 entry/request/award audit va wallet tengligi. Haqiqiy CSRF403, foreign group404, teacher finance/export403. Login va brauzer render vaqti o‘lchanmadi, tayyor test sessiyalari xotirada.
- Sabab — oldingi Django HTTP test-client o‘lchovidan haqiqiy Gunicorn/TLS request profiliga o‘tish. 4×5 faqat tajriba varianti, Docker defaultiga o‘zgarish kiritilmadi.
- Buyruqlar — Docker build, Ruff, makemigrations --check --dry-run, check --deploy --fail-level WARNING, test --noinput --keepdb, yangi benchmark bazalarda migrate va manage.py shell orqali benchmark_core_http.main() hamda main(workers=4, threads=5).
- Tekshiruv — PostgreSQL178/178 (30,388 s), build/Ruff/drift/deploy PASS. Yakuniy skript Ruff va haqiqiy HTTPS urinishlaridan o‘tdi. TLS fayllari vaqtinchalik konteyner katalogida, secret yoki session repoga/logga chiqarilmadi. Child Gunicorn va QA konteynerlari to‘xtatildi, DBlar saqlandi.
- Git — baza 266a4fc, branch chore/core-gunicorn-benchmark. Keyingi qadam — PR/CI ko‘rigi, haqiqiy server quvvatiga mos uzoqroq tashqi staging profili va D24 inson qabuli. To‘lov rivojlantirilishi pauzada.


## 2026-11-26 — pauzadan davom, PR #18 ikki P2 tuzatishi

- Natija — barcha HTTP amallar assertdan tashqarida, result validation `-O`da ham ishlaydi. Fresh DB guard barcha model jadvallarini tekshiradi, faqat migratsiya yaratgan Permission/ContentType kataloglari istisno. Import benchmarkni avtomatik boshlamaydi.
- Regressiya — Room-only, Reward-only, CoinCategory-only DBlar seed oldidan rad etildi va yozuv saqlandi. Fresh migrated DB qabul qilindi. Optimized subprocess 6 POST/7 GET va reload xatosida rad etishni tasdiqladi.
- Qo‘shimcha — eski yarim tun testi real login vaqtiga bog‘liq sessiya eskirishi sabab yiqildi. Login muzlatilgan vaqtda yaratiladi, redirect manzili va attendance auditi tekshiriladi. Coin redirectidagi student anchor ham aniq tekshiriladi. Ilova mantiqi o‘zgarmadi.
- Buyruqlar — Docker build, `ruff check .`, `makemigrations --check --dry-run`, `check --deploy --fail-level WARNING`, `test --noinput --keepdb`, ikkita yangi benchmark DBda migrate va oddiy/`-O` manage.py shell orqali `from scripts.benchmark_core import main; main()`.
- Tekshiruv — yakuniy PostgreSQL 18.7 suite 178/178 (28,177 s), build/Ruff/drift/deploy PASS. 384/16/8 profil va 240 dars. Oddiy jurnal/coin+jurnal p95 1031,19/1021,83 ms. Optimized 931,16/944,59 ms. Har oqimda 48 sample, ikkala rejimda attendance 302/409 va 49 ledger/request/audit mos, walletlar ledgerga teng. Django test-client o‘lchovi, production SLA emas.
- Git — oldingi checkpoint `46071a5`, branch `chore/core-load-check`, mavjud PR #18 yangilanadi. QA konteynerlari to‘xtatildi, DBlar saqlandi. To‘lov rivojlantirilishi pauzada, inson qabuli ochiq. Keyingi qadam — yangi CI, PR ko‘rigi va Gunicorn bahosi.


## 2026-11-25 — CORE-6 jurnal yuklamasi va parallel yozish

- Natija — 384/16/8 sun’iy profil, 224 dars, 8 parallel teacher, har oqimda 48 sample. Jurnal GET p95 926,17 ms. Coin POST va jurnal GET p95 1359,98 ms. Bitta Python processdagi Django HTTP test client o‘lchovi, production SLA emas.
- Yaxlitlik — bitta katakka parallel yozish 302/409 va bitta attendance audit. Parallel bir xil coin key bitta yozuv yaratdi. 49 entry, 49 request, 49 award auditi, barcha hamyonlar ledgerga teng. Nonempty DB guard PASS.
- Sabab — tarixiy moliyaviy yuklama profilidan alohida, joriy D24 jurnal oqimi va retry chegaralarini o‘lchash. `scripts/benchmark_core.py` va `docs/CORE_PERFORMANCE.md` qayta bajarish uchun saqlandi.
- Buyruqlar — `docker build`, `ruff check .`, `makemigrations --check --dry-run`, `check --deploy --fail-level WARNING`, `test --noinput --keepdb`, yangi benchmark DBda migrate va manage.py shell orqali benchmark. Mos bo‘lmagan dastlabki DB nomi settings himoyasida rad etildi, qat’iy formatga moslangach bajarildi.
- Tekshiruv — PostgreSQL 18.7 to‘liq 173/173 (28,764 s), barcha checks PASS. Yakuniy skript Ruff va real benchmarkdan o‘tdi. QA konteynerlari to‘xtatildi, DB saqlandi. Ilova mantiqiga tuzatish kiritilmadi.
- Git — baza `90d36a3`, branch `chore/core-load-check`. Keyingi qadam — PR ko‘rigi va haqiqiy Gunicorn profilidagi performance bahosi. Mustaqil admin/teacher va egasi qabuli ochiq.


## 2026-11-25 — CORE-5 yig‘ma topshirish rehearsal

- Natija — yangi sun’iy PostgreSQLda Edge admin 1366×900 va teacher 390×844 orqali guruh, assignment, enrollment, darsdan tashqari 100 coin, bugun/ertaga dars, bugungi davomat readback, ertangi read-only, sovg‘a/reversal 100 → 20 → 100 va finance/CSV 403 o‘tdi. Brauzer oltita PASS qaydi chiqardi.
- Sabab — main’dagi asosiy oqimlarni birgalikda tekshirish va D24 inson qabulini amaldagi tor ko‘lam bilan aniq ajratish.
- Buyruqlar — `docker build -t sarhad-core5-check:local .`, ajratilgan PostgreSQLda `ruff check .`, `python manage.py makemigrations --check --dry-run`, `python manage.py check --deploy --fail-level WARNING`, `python manage.py test --noinput --keepdb`, yangi training bazasida migrate/seed_o02 va `node .local/core-write-smoke.cjs`.
- Tekshiruv — Docker/PostgreSQL 18.7, 173/173 (34,386 s), barcha checks PASS. Training parollari faqat vaqtinchalik process xotirasida uzatildi. QA konteynerlari to‘xtatildi, sun’iy DB saqlandi. Uchta yo‘riqnoma faylining nisbiy havolalari tekshirildi.
- Git — baza `0c3560c`, branch `chore/core-handover`. Egasi tasdiqlagan PR #16 main’ga squash merge qilindi, head CI 45661076240 success.
- Topshirish — `docs/acceptance/CORE_HANDOVER.md` besh mashq va bo‘sh inson natija jadvalini beradi. ADMIN_PRACTICE va ACCEPTANCE_LOG joriy shaklga havola qiladi.
- Ochiq — mustaqil admin/teacher natijasi va egasi qabuli. Agent rehearsal’i O02 yoki P8ni yopmadi. Keyingi qadam — inson mashqi, qayd etilgan nuqson bo‘lsa kichik fix.


## 2026-11-25 — CORE-4 coin HTTP qabul regressiyasi

- Natija — award, sababli ayirish, sovg‘a va cancellation HTTP zanjiri qayta yuborilgan so‘rovlarda bir martalik. Balans 100 → 95 → 15 → 95, reyting 100, stock 1 → 0 → 1. Yakunda to‘rtta ledger, request va audit yozuvi. Teacher cancellation 403, sababsiz/ortiqcha ayirish 400, o‘zgartirilgan award retry 409.
- Sabab — servis/parallel sinovlariga qo‘shimcha sifatida normal formalar orasidagi integratsiyani dalillash. Qabul jadvali test nomlariga bog‘landi.
- Buyruqlar — `docker build`, `ruff check .`, `python manage.py makemigrations --check --dry-run`, `python manage.py check --deploy --fail-level WARNING`, `python manage.py test --noinput --keepdb`.
- Natija — Docker/PostgreSQL 18.7, 173/173 (31,765 s), barcha tekshiruvlar PASS. Alohida sun’iy QA bazasi saqlandi, konteyner to‘xtatildi. Ilova mantiqi o‘zgarmadi.
- Git — baza `d94df4c`, branch `fix/core-coin-acceptance`. PR #15 foydalanuvchi tasdig‘i bilan main’ga qo‘shildi, head CI 45659270000 success. CORE-4 uchun alohida PR va CI kuzatiladi.
- Ochiq — mustaqil admin/teacher mashqi va egasi qabuli. Keyingi qadam — yig‘ma asosiy oqim topshirish va inson mashqining natijasini olish.


## 2026-11-25 — CORE-3 HTTP yarim tun regressiyasi

- Natija — ochiq jurnalning eski davomatini yarim tundan keyin soxta client sana bilan yozish/tozalash rad etildi. Belgi, versiya va audit soni saqlandi. Keyingi kunda coin berish o‘tdi.
- Sabab — mavjud service testi yonida normal HTTP entry point regressiyasini qoplash.
- Tekshiruv — Docker build, Ruff, drift, deploy check va PostgreSQL 18.7 `python manage.py test --noinput --keepdb` 172/172 (33,985 s). Alohida sun’iy QA bazasi, konteyner yakunda to‘xtatildi.
- Git — baza `bd026f2`, branch `fix/core-attendance-boundaries`. Ilova mantiqiga tuzatish talab qilinmadi.
- Keyingi qadam — mustaqil teacher walkthrough va coin/gamifikatsiya qabul jadvali.

## 2026-11-25 — training merge va dars jadvali

Foydalanuvchi tasdig‘i bilan [PR #10](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/10) squash merge qilindi. Merge commit `c1dd42d`. PRning `e5088d2` commitiga [CI 45657239996](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45657239996) success. Lokal main fast-forward qilindi va origin bilan tengligi tasdiqlandi.

Dars jadvali uchun Docker/PostgreSQL 18.7da `python manage.py test academics.test_lessons --noinput --keepdb` 21/21 (1,699 s) o‘tdi. Yakka/haftalik darslar, collision, bekor qilish va makeup, roster tarixi, sana/obyekt ruxsatlari va parallel slot sinovlari mavjud. Docker build, Ruff, migration drift va deploy check ham o‘tdi. Training konteynerlari healthy.

Keyingi qadam — davomat va coin bo‘yicha mustaqil foydalanuvchi walkthrough qaydi. D24 besh kunlik ko‘lam davom etadi.

## 2026-11-25 — R21/O02 training tayyorgarligi

[Texnik matritsa](acceptance/UAT_MATRIX.md), [qabul qaydi](acceptance/ACCEPTANCE_LOG.md), birinchi kun qo‘llanmasi va GitHub issue formasi qo‘shildi. Besh oqimning avtomatik sinovi va 171/171 lokal PostgreSQL testi o‘tdi. Reset yangi sun’iy bazani faollashtirdi, avvalgi 40 o‘quvchili bazani va PostgreSQL konteynerini saqladi. Mustaqil admin qabuli kutilmoqda.

## Joriy holat — 2026-11-25

Har bir R vazifasining egasi, holati, dalili va keyingi qadami [STATUS jadvalida](STATUS.md#r-vazifalari-va-p8-qabul-holati). [Roadmap](ROADMAP.md#p8-rejasi-va-qabul) qabul mezonlarini belgilaydi. 25-noyabr auditida Docker/PostgreSQL 18.7da 170/170 qayta o‘tdi. [Audit, buyruqlar va CI](SESSION_LOG.md#2026-11-25--1-bosqich-p8-tayyorgarlik-auditi)

## Tarixiy dalillar — 2026-11-22–24

2026-11-24. 14 banddan 11 tasi bajarildi. R21, R41 va R42 tashqi qabul shartlariga bog‘liq. R31 yuklama va R40 image skani yopildi. [Audit](AUDIT.md) · [Bosqichlar rejasi](ROADMAP.md) · [Yakuniy hisobot](FINAL_REPORT.md)

## Avtonom ish boshlanishi

- Keep-awake jarayoni bitta nusxada ishlayotgani tasdiqlandi. Uchta AC quvvat sozlamasi muvaffaqiyatli qo‘llandi.
- GitHub zaxira tegi `backup/pre-autopilot-20261122-1301` yuborildi. Checkpoint `d5c30e5`.
- Boshlang‘ich Docker build, dependency check, Ruff, migratsiya, deploy check va **154/154** PostgreSQL testi o‘tdi. Test bazasi alohida, hostga port ochilmagan.

## Bajarilgan tahlil

- [x] Phase 0 — stek, install, build, start va mavjud testlar tekshirildi.
- [x] Phase 1 — kod va release tayyorgarligi auditi, ikki sun’iy domen regressiyasi.
- [x] Phase 2 — roadmap va qabul mezonlari yozildi.

## Stage 0

- [x] R00 — Docker-first start — 2026-11-22 bajarildi. Toza `ca19f7f` Git nusxasi va yangi PostgreSQL 18.7 volume: build/static, migratsiya, interaktiv owner bootstrap, Gunicorn live/ready/login/static 200, 154/154 test, Ruff, migration drift va deploy check o‘tdi. Paket o‘rnatish qatlami keshdan olindi. Commit taklifi `docs: document Docker-first local setup`.
- [x] R01 — Jurnal UI va test mosligi — 2026-11-22 bajarildi. Django testi `Coin berish` accessible nomini va `Coin` matnini tekshiradi. Edge 320/390/768/1440 px’da maydon/tugma hizalanishi, 0 rad etilishi, coin berish/ayirish, balans, davomat va begona guruh 404 o‘tdi. PostgreSQL 154/154, build, Ruff, migration drift, deploy check va JS sintaksisi o‘tdi. Commit taklifi `fix: align teacher journal coin controls and tests`.

## Stage 1

- [x] R10 — refund va ajratma vaqt tartibi. Docker build, Ruff, migratsiya/deploy va PostgreSQL 155/155 o‘tdi. Toshkent oy chegarasi, credit, refund va payroll regressiyasi o‘tdi.
- [x] R11 — 157/157 test. Qonuniy deduction reversali tanildi; noto‘g‘ri amount, wallet va kind rad etildi. Yangi sun’iy bazaga restore, 41 fingerprint, migrate check va owner login o‘tdi.
- [x] R12 — production superadmin TOTP va operator recovery. Build va PostgreSQL 159/159 o‘tdi. Takroriy kod, eski sessiya va recovery tekshirildi; proxy chegarasi R13da tekshiriladi.
- [x] R13 — 162/162 test, alohida PostgreSQL migrator/runtime/backup rollari, TLS readiness 200, secure cookie va teacher CSV 403 tasdiqlandi. Runtime schema yaratish, trigger va truncate huquqiga ega emas.
- [x] R14 — 2026-11-23. 164/164 test va Docker build o‘tdi. Parallel material tahririda bitta 302, bitta 409 va bitta audit. Snapshot HTML/CSV 400/404. Edge’da javob yo‘qolgach bir xil coin kaliti va miqdori qayta yuborildi, balans bir marta oshdi.

## Stage 2

- [x] R20 — 2026-11-23. CSV dry-run, atomik yozish, qayta import, duplicate/rollback va ledger balanslari sun’iy ma’lumot bilan tekshirildi. Docker build va PostgreSQL 167/167 o‘tdi. Haqiqiy manba bo‘yicha mapping R42ga bog‘liq.
- [ ] R21 — 2026-11-24 mashqqa tayyor. Training joriy kodga yangilandi, accounts.0002 migratsiyasi o‘tdi. Ready/login HTTP 200, Django check va 41 jadval integrity PASS. Qo‘llanmadagi coin tugmasi va davomatni bekor qilish tartibi tuzatildi. [O02 mashqi](ADMIN_PRACTICE.md)ning haqiqiy admin natijasi kutilmoqda.

## Stage 3

- [x] R30 — forma xatolari umumiy helperga, dars scope selektorga ko‘chirildi. Xato statuslari va xabarlar regressiyasi, Docker build va 168/168 test o‘tdi.
- [x] R31 — 2026-11-24. 1 000 student/50 guruh/20 parallel profilda har route uchun 120 sample. Linux HTTPS mijozida students p95 178,95 ms, billing 720,07 ms, report 1422,31 ms, coin POST+redirect 638,33 ms. Integrity agregatlari guruhlandi: 59 query/0,519 s. Oldingi o‘lchov 6,359 s va query logger chegarasiga yetgan. Payroll no-op 13 query/0,095 s, 3 lock query/0,004 s. Docker build va 170/170 test o‘tdi. Avvalgi FAIL natijalari tarixiy SESSION_LOG va FINAL_REPORTda saqlanadi.

## Stage 4

- [x] R40 — 2026-11-24. Pip 26.3 va D19 bo‘yicha faqat CVE-2025-47273 uchun muddatli istisno. GitHub CI 45334594884 to‘liq success: PostgreSQL test, browser smoke, dependency va image scan. Zaif PackageIndex moduli yo‘qligi CI assertida tekshiriladi.
- [ ] R41 — tashqi stage bloklangan. Lokal build, 169/169 test, sanitizatsiyalangan readiness/access log, 41 fingerprint, MFA login va ikki image bilan rollback smoke o‘tdi. Lokal restore va tekshiruv 7,6 s. Tashqi monitoring, shifrlangan offsite backup, retention va RPO/RTO dalili hostingga bog‘liq.
- [ ] R42 — bloklangan. Production pilot uchun R21, R31, R40 va R41 yopilishi, haqiqiy manba mappingi va production kirishi kerak.

2026-11-24: GitHub CI 45334594884 success. R21, R41, R42 uchun tashqi qabul kutiladi.

## 2026-11-25 — R41 prod-like asos

Caddy lokal CA, readiness va PostgreSQLning runtime/migrator/backup rollari sun’iy bazada sinaldi. Uch HTTPS manzil 200, runtime ALTER rad etildi. Docker QA 173/173. [Server tayyorgarligi](ops/SERVER_SETUP.md). Offsite backup, alert va CI/CD qabul dalillari ochiq.
