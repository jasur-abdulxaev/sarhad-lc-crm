# R42 — sun’iy profil dry-run dalili

2026-11-27. Faol D24 ko‘lami guruh, dars, davomat va coin. Bu mashq importning profil fayli hamda preview tayyorgarligini tekshiradi. R42 real import va ochilish qoldig‘i qarori egasi ko‘lamni qayta ochgach ko‘riladi.

## Nima sinaldi

1. [Mapping namunasi](https://github.com/jasur-abdulxaev/sarhad-lc-crm/blob/37ddfefbe95a120d045a646f22693f27dcf33443/import/mapping.example.yaml) va [offline normalizer](https://github.com/jasur-abdulxaev/sarhad-lc-crm/blob/37ddfefbe95a120d045a646f22693f27dcf33443/scripts/normalize_import.py) nomzod branchdan lokalga olindi. UTF-8 BOM, nuqta-vergul, almashgan ustun tartibi, Latin/Kirill, mahalliy telefon va ikki profilga bir xil sun’iy vasiy telefoni qabul qilindi. Majburiy format uchun qarz/avans qiymatlari 0.
2. Takroriy ichki kod 3-qatorda rad etildi. Yaroqsiz fayl uchun canonical chiqish yaratilmagan.
3. Docker PostgreSQL 18.7 ajratilgan benchmark bazasida joriy main `b568071` ishlatildi. Migratsiyadan keyin sun’iy admin bilan `python manage.py import_students <synthetic.csv> --actor synthetic-preview-admin` ishlatildi. Natija preview, yangi 2, mavjud 0, qarz 0, avans 0. O‘quvchi, audit, invoice va payment jadvalida yozuv 0. QA konteyneri to‘xtatildi va volume saqlandi.

Ushbu dalil faqat o‘quvchi profillariga tegishli. Manba sxemasi, guruh yoki dars mappingi, mavjud ledger bilan real reconciliation, apply va rollback uchun alohida dalil talab qilinadi. Nomzod branchdagi moliyaviy variantlar [muhokama qaydi](https://github.com/jasur-abdulxaev/sarhad-lc-crm/blob/37ddfefbe95a120d045a646f22693f27dcf33443/docs/DECISIONS.md) sifatida saqlanadi.

## Egasi keyin kelishadigan bandlar

- Manba ustunlari, kesish sanasi, vakolatli operator va fayl saqlanadigan joy.
- Boshlang‘ich qoldiq siyosati. Ko‘rib chiqish uchun mavjud tavsiya — profil va ochilish ledger yozuvini alohida tasdiqlash. D24 doirasida bu faqat keyingi muhokama bandi.
- D24 mustaqil qabuli, tashqi staging va [pilot boshlash dalillari](../pilot/PILOT_PLAN.md).
