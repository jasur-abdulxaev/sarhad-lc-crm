# Teacher guruh ish maydoni — 2026-11-18

Teacher guruh ekranida o‘z guruhlari orasida almashish, bugungi dars tanlash, har o‘quvchi yonida davomat/coin qoldig‘i/bugun teacher bergan coin va inline award bor. Parent kontakt ochiladigan oddiy matn, tel tugmasi yo‘q. Coin AJAX faqat coin qismini yangilaydi, saqlanmagan davomat tanlovi yo‘qolmaydi; no-JS oddiy POST fallback bor. Har ikki yozish mavjud transaction/audit/idempotency/authorization servislaridan foydalanadi. Coin dars sanasiga bog‘lanmagan. Tarix alohida ko‘rish uchun mavjud; finance/payroll chiqmaydi.

## Tekshiruv

133 PostgreSQL testi20.241s PASS; lint/drift/deploy PASS. Teacher workspace inline attendance/coin3/history/unsaved attendance preservation, parent contact va 320/390/768/1440 layout PASS; teacher6 sahifa regression va parent contacts regression PASS. Faqat synthetic training yozuvlari. Migration yo‘q. Training/stage yangilandi.

## Davom etish

Teacher: Mening guruhlarim → guruh → Bugungi dars. Har o‘quvchi yonida yo‘qlama tanlanadi; Davomatni saqlash alohida. + Coin berish ochilib miqdor/sabab kiritiladi. Coin hamyonda va tarixda tekshiriladi; dars bo‘lmasa ham ishlaydi. Ota-ona kontakti ochib ko‘riladi. Boshqa sana uchun darslar tarixi faqat ko‘rish imkonini beradi.

O02 user guided mashq davomida; yordamsiz acceptance pending, P7 yopilmadi. Rasm reference sifatida olindi; tashqi dizayn, salary/price va boshqa funksiyalar ko‘chirilmagan.
