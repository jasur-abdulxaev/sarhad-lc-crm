# Operatsion runbook

## Deploy

1. Egasi release SHA, GitHub CI, PR review va o‘tgan staging smoke dalilini tekshiradi. Operator oxirgi backup markerini, migratsiya mosligini va oldingi image digestini qayd qiladi.
2. Stagingga tasdiqlangan SHA image va faqat sun’iy fixture tushadi. Admin login, readiness va jadvalni tekshiring.
3. Productionda GitHub Environment tasdig‘i, semver tag va mos staging digest bilan deploy qilinadi. Egasi routing va aloqa navbatchisini biladi.
4. Deploydan so‘ng readiness, login sahifasi, 5xx, p95 va DB/backup signallarini tekshiring. O‘tmagan band incident sifatida qayd etiladi.

## Rollback

Oldingi digest joriy sxemada stagingda tekshirilgan bo‘lsin. Release state faylidan digestni tekshiring va rollback buyrug‘ini ishga tushiring. Readiness va qabul smoke’ni qaytaring. Mos kelmaydigan sxemada forward fix yoki alohida restore varianti egasiga beriladi. Moliyaviy yozuvlar reversal orqali tuzatiladi.

## Backup va restore

Har kuni checksum marker, backup heartbeat va saqlash muddatini kuzating. Restore rehearsal alohida host va yangi bazada bajariladi. Hash, 41 fingerprint, migratsiya, login, readiness, elapsed vaqt va operator ismi qayd qilinadi. Tashqi recovery oynasi tasdiqlangan RPO/RTO bilan solishtiriladi.

## Incidentning birinchi 15 daqiqasi

| Vaqt | Mas’ul | Amal |
| --- | --- | --- |
| 0–5 daqiqa | Navbatchi operator | Alertni tan olish, simptom, Asia/Tashkent vaqti, request ID va ta’sirni qayd etish. Buzilgan rol yoki mutationni chegarlash. |
| 5–10 daqiqa | Operator va agent | So‘nggi reliz, readiness/DB, disk, backup marker va Sentry error turini tekshirish. Qaytarish variantini tanlash. |
| 10–15 daqiqa | Egasi va operator | Statusni admin/teachergacha yetkazish, rollback yoki qo‘lda jarayon bo‘yicha qaror, keyingi xabar vaqtini belgilash. |

Blocker — moliyaviy farq, ma’lumot sizishi, ko‘pchilik login yoki davomatni ishlata olmasligi. Major — asosiy oqim qisman ishlamaydi va vaqtinchalik yo‘l bor. Minor — cheklangan UI yoki hujjat muammosi.

Aloqa zanjiri operator → Jasurbek → ta’sirlangan admin/teacher. Moliyaviy farqda yozuvlar vaqtincha muzlatilib, jurnal va ledger o‘qish rejimida solishtiriladi. Owner faktor yo‘qolsa vakolatli operator secret store’da seedni almashtiradi, owner sessiyalarini bekor qiladi va yangi loginni egasi tasdiqlaydi.

## Incidentdan keyingi qayd

- Vaqt oralig‘i va ta’sir doirasi
- Dalil, reliz SHA/digest va request ID
- Sabab, restore yoki reversal amali
- O‘lchangan RPO/RTO va tekshirilgan oqim
- Oldini olish vazifasi, egasi, due date va issue havolasi

[Operatsiyalar](../OPERATIONS.md) · [P8 qabul](../ACCEPTANCE.md)
