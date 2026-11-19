# Baza va sanalar auditi — 2026-11-19

Bu lokal muhitning amaliy tekshiruvi. Production yoki markazning haqiqiy ma’lumotlari import qilingani tasdiqlanmagan. Audit sanasi Asia/Tashkent.

## Bazalar amalda alohida

| Muhit | O‘quvchi | Dars | Holat |
| --- | --- | --- | --- |
| Asosiy lokal `sarhad` | 6 | 40 | Lokal development; production emas |
| Training, localhost:8001 | 14 | 179 | Demo va mashq uchun ajratilgan baza |
| Bench, localhost:8443 | 1000 | 600 | Sun’iy yuklama ma’lumotlari |

Har uchalasida migration pending=0, unvalidated constraint=0, disabled custom trigger=0, invalid davomat mark=0, schedule weekday/date mismatch=0. `verify_integrity.inspect` pul allocation/refund/invoice, coin ledger/hamyon/reversal va payroll position/share reconciliation PASS. Bu biznesdagi kirimlar haqiqiy cheklar bilan solishtirilgan degani emas.

## Sanalarning manbasi va vaqt

`LessonSession.local_date` — bazada saqlangan dars kuni. Admin haftalik jadval yaratganda tanlangan hafta kunlari va inclusive sana oralig‘i bo‘yicha sessionlar yaratiladi; oy sarlavhasi darslarni shu oyga filtrlaydi. Har kalendar kun uchun taxminiy dars yaratilmaydi. Demo seed ham yozuv yaratadi, ammo bu markazning haqiqiy jadvali emas. Audit hech qanday qayta seed bajarmadi.

`academics.lessons.tashkent_today()` server vaqtini Asia/Tashkentga o‘giradi. App 2026-11-19 11:23–11:24 +05; PostgreSQL 06:23–06:24 UTC: bir xil vaqt. Trainingda19-noyabrga2 dars saqlangan. Teacher demo guruhining brauzerdagi4 sana/vaqt ustuni DBdan olingan tartiblangan4 yozuv bilan aynan tengligi tekshirildi. Kecha/ertaga/payload bilan sana almashtirish va23:59:59→00:00:00 backend testlari PASS. Ochiq sahifa yarim tunda avtomatik yangilanmasa ham eski sanaga yozishni backend rad etadi.

## Backup/tiklash

2026-11-19 yangi asosiy-lokal snapshot → dump → alohida yangi restore bazasi →39 model jadvalining SHA256 fingerprintlari teng → migration/login/integrity PASS. Asosiy baza ustiga restore qilinmadi. Drill25.945s; restore20.767s. Natija ignored `.local/backups/restore-20261119T062448Z-b156626c2a19.result.json`; dump hash `9b764e4b94440e6f28ba2e03643bf0b4058763d14adf804deab239ad28bf32c6`. Bu aynan asosiy lokal baza drilli; training/production offsite restore da’vosi emas.

## Real ishga tushirishni bloklaydigan masalalar

1. Uchala runtime ulanishida `rolsuper/rolcreatedb/rolcreaterole=true`. Lokal ish muhiti shunday qurilgan. Production uchun alohida cheklangan app roli va alohida migration/backup roli tayyorlanib tekshirilishi kerak. Hozirgi credentiallarni productionga ko‘chirish mumkin emas.
2. Asosiy lokal va training DEBUG=true. Stage DEBUG=false, ammo alohida bench bazasi va oldingi image; tashqi production emas. Training yangilandi, stage bu sessiyada yangilanmadi.
3. `fsync/full_page_writes=on`; archive_mode=off. Yangi lokal dump/restore tasdiqlandi; avtomatik, tashqi, monitoringli production backup/PITR hali o‘rnatilgani tasdiqlanmagan. Git DB backup emas.
4. Asosiy lokalda1, trainingda7, benchda1000 studentning parent_contact maydoni bo‘sh. Eski/demo yozuvlar avtomatik taxminiy kontakt bilan to‘ldirilmadi. Haqiqiy guruhga biriktirishdan oldin admin ma’lumotni to‘ldiradi.
5. Hosting/domain/HTTPS va production rol/config, real import/reconciliation va O02 adminning yordamsiz acceptance mashqi hali qolgan. P7/P8 tugallangan deb belgilanmadi.

## Tekshiruv doirasi

138 PostgreSQL testi30.934s PASS; muhit belgisi o‘zgarishidan so‘ng accounts/workspace25 test PASS. Register brauzer testi4 viewport PASS (sahifa ichki scroll, autosave/readback, sababsiz coin, bugungi/jami yangilanish, foreign404). Django deploy settings check, migration drift, ruff va diff check PASS. Deploy check runtime superuser/offsite backup/real biznes qabulini tekshirmaydi. To‘liq yangi security pentest yoki yangi yuklama benchmarki bajarilmadi; avvalgi benchmark tarixiy dalil.

Sinov banneri training/login va kabinetda aniq ko‘rinadi. Asosiy baza read-only tekshirildi; browser yozuvlari faqat trainingga, test suite alohida test bazasiga, restore alohida yangi bazaga yozdi. Credential/real shaxsiy ma’lumot logga yoki hisobotga ko‘chirilmadi.

Kod: e87eca9be969b9732e5cf11535baa782bfb3cef2, lokal codex/teacher-workspace-ux; remote push/PR/CI bu auditda bajarilmadi.
