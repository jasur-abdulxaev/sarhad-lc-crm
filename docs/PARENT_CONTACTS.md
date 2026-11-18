# Ota-ona kontakti — D11

2026-11-18 foydalanuvchi tasdiqladi:

- O‘quvchi yaratish/tahrir va yangi guruhga biriktirish uchun **ota yoki onaning telefon raqami** hamda **kontakt egasining ism-familiyasi** majburiy.
- Teacher o‘ziga biriktirilgan faol guruhidagi o‘quvchining shu ikki maydonini ro‘yxat/profilda o‘qiydi. O‘quvchining o‘z telefoni, ichki izohi va moliyaviy maydonlari ochilmaydi; begona student/group404, finance403.
- Kontaktlar oddiy matn. Qo‘ng‘iroq tugmasi, tel link yoki sayt orqali qo‘ng‘iroq xizmati yo‘q.

Telefon7–15 raqam, ixtiyoriy boshlang‘ich+ va odatiy bo‘shliq/qavs/defis bilan kiritiladi; mamlakatga qattiq bog‘lanmagan. Bu raqam amalda ishlashini tekshiruvchi tashqi servis emas. Ism-familiya bo‘sh bo‘lishi mumkin emas.

## Eski yozuvlar va migratsiya

Migration0005 parent_contact_name maydonini tarixiy yozuvlarga bo‘sh qiymat bilan qo‘shadi; ism yoki telefon taxmin qilib to‘ldirilmaydi. Eski parent_contact qiymati saqlanadi. Legacy erkin matn raqam sifatida valid bo‘lmasa teacher projectioniga chiqmaydi; admin asl qiymatni ko‘radi va tuzatadi. Mavjud enrollments o‘chirilmaydi. Yangi enrollmentda kontakt to‘liq bo‘lmaguncha backend rad etadi.

Admin student list/detailda yetishmayotgan kontaktni ko‘radi. Biriktirish formasida tanlangan legacy student uchun **Kontaktni to‘ldirish** ochiladi, tahrirdan keyin shu guruhning biriktirish formasiga qaytadi; enrollment alohida tasdiqlanadi.

Migrationdan oldin ignored lokal training dump olindi (162222 byte, SHA256 b5061f0579784f094bc690e96553ee333de9d779da547335e20ea4e43d9a1954); bu yangi arxiv restore qilinmadi. Main/training/bench migration0005 muvaffaqiyatli qo‘llandi, training/stage image yangilandi. Dump/contact/credentiallar GitHub yoki qaydlarga yuklanmaydi.

## Tekshiruv

127 PostgreSQL testi PASS (16.856s): required name/phone, invalid phone, legacy preservation/enrollment blocking/edit roundtrip, own-teacher contact whitelist, foreign contact denial va legacy freeform filtering. Lint/drift/deploy PASS. Training ledger integrity39 model PASS.

`scripts/verify_parent_contact.py`: admin required fields→student→enrollment, teacher plain parent contacts/no tel links, student own phone/notes hidden, foreign404/finance403 va320/390/1440 overflow yo‘qligi PASS. `verify_group_workspace.py` end-to-end guruh4 holat×4 viewport regression ham PASS. Hammasi alohida sun’iy trainingda; real kontakt kiritilmaydi.

O02 user yo‘riqnoma bilan mashq davomida, yordamsiz acceptance pending; P7 to‘liq yopilmagan. Production/real import yo‘q.

Remote CI44265526341 completed/success, kod03164d76ed6d86a5f1b39a9201fdd688ba5f0517:127 test, lint/migration/static/deploy PASS.
