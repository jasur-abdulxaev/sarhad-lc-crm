# O‘qituvchi kabinetini ko‘rib sinash

2026-11-17. Faqat lokal sun’iy training muhiti: http://127.0.0.1:8001/ .

Login `preview-teacher`; parol ignored `.local/teacher-preview.json`da. Admin hisobidan chiqib, teacher bilan kiring. Credentiallarni Git/Notionga ko‘chirmang.

1. Bosh sahifada bugungi guruh, vaqt va xona ko‘rinadi. “Davomatni ochish” orqali o‘quvchilarni belgilang va saqlang.
2. “Mening guruhlarim” → guruh: o‘quvchilar va yaqin darslar. Faqat o‘ziga biriktirilgan guruh ochiladi.
3. “Darslar va davomat”: Bugun/Barcha darslar tanlovi. Kecha va ertaga davomat faqat ko‘rish uchun; backend ham sanani serverdagi Asia/Tashkent bilan tekshiradi.
4. “Coin berish”: o‘quvchi, miqdor, sabab. Dars bo‘lmagan kuni ham beriladi. Natija hamyon, oy reytingi va coin tarixida ko‘rinadi.
5. “Mening profilim”: ism, login, rol, vaqt mintaqasi va parolni almashtirish. Ism/login/guruh biriktirishini admin o‘zgartiradi.

Teacher uchun to‘lov, qarz, maosh va hisobot ekranlari yo‘q; to‘g‘ridan-to‘g‘ri URL ham403. Begona guruh/o‘quvchi/dars404. D11 bo‘yicha ota-ona telefoni va kontakt egasining ism-familiyasi o‘z guruhidagi teacherga oddiy matn ko‘rinadi. O‘quvchining o‘z telefoni va ichki izohi yopiq; qo‘ng‘iroq tugmasi yo‘q.

## Lokal demo tayyorlash

`scripts/seed_teacher_preview.py` faqat `SARHAD_ISOLATED_DB_KIND=training` bazada ishlaydi. Ikki sun’iy teacher, har biriga alohida guruh va3 o‘quvchi, kecha/bugun/ertaga darslari yaratadi. Reserved hisob collision bo‘lsa to‘xtaydi; mavjud foydalanuvchi mashqini yoki parollarni reset qilmaydi. Bu real onboarding/import emas. Teacher demo ma’lumotlari `Teacher demo` nomi bilan ajratilgan, admin mashqidagi o‘z yozuvlaringiz saqlangan.

`scripts/verify_teacher_preview.py` faqat shu izolyatsiyalangan bazada brauzer testi:6 sahifa desktop1440/mobile390, bugungi davomat save/readback, kecha/ertaga disabled, coin5 va tarix, finance/staff403, foreign objects404, private values/overflow yo‘q. Sun’iy demo coin yozuvi test davomida qo‘shiladi.

Bu avtomatik tekshiruv O02dagi haqiqiy adminning yordamsiz mashqini yakunlamaydi.
