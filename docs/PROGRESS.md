# Auditdan keyingi ishlar

2026-11-23. Avtonom navbat yakunlandi. 14 banddan 9 tasi bajarildi va 5 tasi aniq to‘siq bilan qayd etildi. [Audit](AUDIT.md) · [Bosqichlar rejasi](ROADMAP.md) · [Yakuniy hisobot](FINAL_REPORT.md)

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
- [ ] R21 — bloklangan. [O02 mashqi](ADMIN_PRACTICE.md) uchun haqiqiy admin mustaqil ishlashi va natijani qayd qilishi kerak.

## Stage 3

- [x] R30 — forma xatolari umumiy helperga, dars scope selektorga ko‘chirildi. Xato statuslari va xabarlar regressiyasi, Docker build va 168/168 test o‘tdi.
- [ ] R31 — bloklangan. 1 000 o‘quvchi, 50 guruh, 20 parallel foydalanuvchida dastlab coin POST+redirect p95 1,25 s. Birinchi prototipda parallel test yiqildi. Tuzatilgan prototipda 169/169 va integrity 59 so‘rov/1,13 s o‘tdi, ammo Windows mijozida coin p95 1,55 s va report 2,02 s, Linux mijozida coin 1,66 s va report 3,59 s bo‘ldi. Maqsadlar 1 s va 2 s. Prototip kodining lokal tahrirlari qaytarildi.

## Stage 4

- [ ] R40 — image skani bloklangan. GitHub CI workflow `9c93c99`da yuborildi. Build, 168/168 test, uch rolning Edge smoke sinovi va 13 pin uchun PyPI tekshiruvi o‘tdi. Trivy mirrorida DNS xatosi, GHCR orqali deadline, ECR orqali EOF bo‘ldi. Hosted skan natijasi tasdiqlanmagan.
- [ ] R41 — tashqi stage bloklangan. Lokal build, 169/169 test, sanitizatsiyalangan readiness/access log, 41 fingerprint, MFA login va ikki image bilan rollback smoke o‘tdi. Lokal restore va tekshiruv 7,6 s. Tashqi monitoring, shifrlangan offsite backup, retention va RPO/RTO dalili hostingga bog‘liq.
- [ ] R42 — bloklangan. Production pilot uchun R21, R31, R40 va R41 yopilishi, haqiqiy manba mappingi va production kirishi kerak.

ALL TASKS DONE
