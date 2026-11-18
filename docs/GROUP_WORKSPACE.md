# Guruh ish maydoni — soddalashtirilgan oqim

2026-11-18. Foydalanuvchi yangi guruh kartasida jadval, biriktirish va tarix aralashib ketganini ko‘rsatdi. Yangi ko‘rinish shu real feedback asosida qurildi.

## Admin uchun

- Yangi guruhda bitta keyingi qadam: **o‘qituvchi → o‘quvchilar → jadval**. O‘qituvchisiz jadval CTA ko‘rsatilmaydi.
- O‘quvchi qo‘shish formasida “Yangi o‘quvchi yaratish” bor. Saqlangach shu guruhga qaytadi va o‘quvchi tanlangan turadi; biriktirish alohida Saqlash bilan tasdiqlanadi.
- Tayyor guruhda yuqorida o‘qituvchi, o‘quvchi/sig‘im, oylik tarif va davrning qisqa ko‘rinishi bor.
- Kundalik bo‘limlar: **O‘quvchilar · Jadval va davomat · Tarix**. Avvalgi teacher/student davrlari kundalik ro‘yxatga aralashmaydi. Tarixdagi yozuvlar saqlangan.
- Tahrirlash/arxivlash “Guruh sozlamalari” ichida. Arxivlashning sabab/version/server tekshiruvi o‘zgarmagan.
- Draft guruh jadvaldan oldin faollashtirishga yo‘naltiriladi. Bloklangan teacher bo‘lsa uning hisob holatiga havola beriladi. Arxivlangan/yakunlangan guruhda tayyorlash oqimi chiqmaydi.
- Kelajakda boshlanadigan guruh uchun biriktirishlar guruh boshlanish sanasiga ko‘rsatiladi va bu sana yozib qo‘yiladi.

## Sana va mobil qulaylik

Native kalendar OS/brauzerga qarab mm/dd/yyyy ko‘rsatishi mumkin; uni majburan boshqa formatga o‘zgartirdik deb da’vo qilinmaydi. Sana maydoni ostida **Tanlangan sana:18.11.2026** kabi aniq dd.mm.yyyy preview bor. Serverga ISO sana yuboriladi, vaqt mintaqasi va biznes hisoblari o‘zgarmagan. JavaScript bo‘lmasa native sana maydoni ishlayveradi.

Guruh kartasi320/390/768/1440px uchun tekshirildi. Mobil tablar ekranga sig‘adi; jadvallar o‘z konteynerida scroll qiladi, butun sahifa kengaymaydi. Summalar o‘qish uchun guruhlangan. Sidebar scrollbar ingichkalashtirildi.

## Dalil va chegaralar

- 124 umumiy PostgreSQL testi PASS; keyingi draft/arxiv holati bilan academics42 test PASS. History/current ajratilishi, history rowlari saqlanishi, teacher403 va student create→explicit enrollment handoff regressiyalari bor.
- `scripts/verify_group_workspace.py`: alohida sun’iy trainingda teacher→group→yangi student→enrollment→bitta dars jadvali zanjiri PASS. Empty/students/schedule/history holatlari4×4 viewportda, date preview, settings, JS errors/overflow yo‘qligi PASS. Test o‘zining UX sinov yozuvlarini yaratadi, foydalanuvchi yaratgan yozuvlarni o‘zgartirmaydi.
- Mavjud UX targeted,9 asosiy sahifa va6 teacher sahifa regressionlari PASS. Migrations/deploy/lint PASS.
- Pul/coin/payroll formulasi yoki backend role/object authorization o‘zgarmadi; teacher management group tablariga403 oladi.
- O02 inson admin mashqi hanuz pending. Hozir foydalanuvchi yo‘riqnoma asosida mashq va UI feedback bermoqda; bu yordamsiz acceptance PASS sifatida belgilanmaydi.

Remote CI44262011563 completed/success, kod d4b29c062ee2413639685bcd26a5c2cf33a8dbec:124 test, lint/migration/static/deploy PASS. Training integrity39 model PASS.
