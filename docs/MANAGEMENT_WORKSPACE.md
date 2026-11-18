# Admin va superadmin guruh ish maydoni — 2026-11-18

Admin va superadmin guruhida Davomat va coin asosiy bo‘limi: bugungi dars tanlash, yo‘qlama, har o‘quvchi hamyoni va inline coin. Uchta tab saqlandi; student edit/coin correction ochiladigan Tahrirlashda, tarif va enrollment yakunlash O‘quvchilarni boshqarishda. Guruh sozlamalari/jadval/tarix avvalgi vakolatlari bilan saqlandi. Bo‘sh coin kategoriyasi yashirildi. Shared kundalik template teacher bilan bir xil oqimni beradi, ammo management endpoint teacherga GET/POST403. Admin davomat sababi majburiy; oldingi darsni sababli tahrirlash mavjud audited endpoint orqali. Coin transaction/audit/idempotency saqlandi, AJAX saqlanmagan yo‘qlamani yo‘qotmaydi.

## Qulay oqim

Guruhlar → guruh → Davomat va coin. Bugungi darsni tanlang, yo‘qlamani belgilang, sabab yozib Davomatni saqlashni bosing. Student yonidagi +Coin berishda faqat miqdor/sabab kerak; kategoriya mavjud bo‘lsa ixtiyoriy ko‘rinadi. Dars bo‘lmagan kuni ham faol guruh/studentga coin beriladi.

Kam ishlatiladigan boshqaruv: Tahrirlash → student yoki coin correction; O‘quvchilarni boshqarish → tarif/to‘lov/enrollment yakunlash. Dars va coin tarixi → oldingi davomat yoki coin tarix/reversal. Jadval va davomat tabida jadval yaratish va darslar; Tarix tabida dated assignments/enrollments. Admin tayinlash faqat superadminda qoladi.

## Dalil

136 PostgreSQL testi22.140s, lint/drift/deploy PASS. Admin/superadmin attendance sababli save, missing reason400, coin idempotent replay, wrong-group/future/inactive/teacher deny va past correction regression PASS. Management browser inline attendance/coin/unsaved choices/edit-tariff-history, superadmin page va 320/390/768/1440 expanded controls PASS; group setup E2E4 states x4 viewports va teacher workspace regression PASS. Synthetic training only. Training/stage yangilandi, migration yo‘q.

O02 user guided mashqi davomida, yordamsiz acceptance pending; P7 yopilmadi. Production/real import yo‘q.
