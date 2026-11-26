# Adminning mustaqil sinov mashqi

Bu faqat alohida sun’iy mashq bazasi. Haqiqiy o‘quvchi, telefon, kelishuv yoki to‘lov kiritmang.
Mashq natijasini haqiqiy foydalanuvchi bajargandan keyingina O02 PASS deb yozamiz.

## Joriy besh kunlik mashq

D24 uchun [besh mashq va natija shakli](acceptance/CORE_HANDOVER.md)dan foydalaning. U admin va teacherning joriy ko‘lamdagi mustaqil qabuli uchun tayyorlangan.

D24 bo‘yicha admin guruh va darsni tayyorlaydi, teacher davomat va coinni sinaydi, admin sovg‘a topshirishni va qaytarishni sinaydi. To‘liq O02dagi invoice, refund va maosh mashqlari keyingi qabul uchun saqlanadi. Bugungi mashq natijasini [CORE-1–CORE-5 bo‘yicha](ACCEPTANCE.md#besh-kunlik-asosiy-oqim-qabuli) qayd qiling.

## Kirish

- Manzil: http://127.0.0.1:8002/ . Ajratilgan lokal O02 mashq muhiti.
- Login/parol: training operatori bergan `training-admin`. Operator uchun reset buyruqlari [texnik sinov jadvalida](acceptance/UAT_MATRIX.md).
- `training-owner` superadmin; dastlabki mashq uchun admin yetarli.
- Har urinish boshida qisqa belgi tanlang, masalan `N20A`. Uni yangi teacher logini, kurs, xona, guruh, o‘quvchi kodi va sovg‘a nomiga qo‘shing. Oldingi urinish yozuvlari saqlanadi.
- “Hisobot va maosh”da joriy oy uchun sof tushum, xarajat, maosh to‘lovi va sof pul harakatini yozib oling. Oxirida shu raqamlarga nisbatan farqni tekshirasiz.
- Qiyin joyda ekran nomi va xato matnini yozib qo‘ying. Parol yubormang.

## 1. Markazni tayyorlash

1. Admin bilan kiring. “Xodimlar”da `sinov-teacher` yarating. Vaqtinchalik parolni o‘zingiz tanlang va maxfiy saqlang.
2. “Kurslar”da `Sinov kursi`, oylik narx `500000` yarating.
3. “Xonalar”da `Sinov xona`, sig‘im `20` yarating.
4. “Guruhlar”da `Sinov guruhi` oching. Shu kursni, sig‘im 20, narx 500000, boshlanish sanasi sifatida bugunni va “Faol” holatini tanlang. Dars kunlarida bugun va ertaga mos hafta kunlarini belgilang.
5. Guruh kartasidagi “O‘qituvchi tanlash” orqali `sinov-teacher`ni bugundan biriktiring.
6. “O‘quvchilar”da `SINOV-001`, ism `Sinov o‘quvchisi` yarating, ota yoki onadan bittasining sun’iy sinov telefoni va kontakt egasining ism-familiyasini to‘ldiring; o‘quvchining o‘z telefoni ixtiyoriy. Haqiqiy kontakt kiritmang.
7. Guruh kartasidagi keyingi “O‘quvchi qo‘shish” qadamida o‘quvchini bugundan qo‘shing. Yangi o‘quvchini shu forma ichidagi havoladan yaratib qaytish ham mumkin. Qidiruv orqali guruh/o‘quvchini qayta toping.

## 2. Teacher va davomat

1. Chiqib teacher bilan kiring, talab qilingan yangi maxfiy parolni belgilang.
2. “Mening guruhlarim”dan o‘z guruhingizni oching. “Davomat va coin” jurnalida o‘quvchi satriga 100 kiriting va “Coin” tugmasini bosing (ekran o‘quvchisidagi nomi “Coin berish”). Dars hali yaratilmagan bo‘lsa ham jami coin 100 bo‘lishini tekshiring.
3. `/billing/` va `/reports/`ni manzil satrida oching:403, pul yoki maosh ko‘rinmasin.
4. Admin bilan qayta kiring. “Darslar va davomat”da bugun va ertaga ikkita alohida dars yarating. Yangi guruh va xonani tanlang. O‘qituvchi guruh biriktiruvidan olinadi. Ikkalasiga 09:00–10:00 vaqtini kiriting.
5. Teacher bilan guruh jurnaliga qayting. O‘quvchining bugungi sana katagida ✓ (Keldi) tugmasini bosing. Sahifani yangilab saqlanganini ko‘ring. Belgilangan katak ustiga kursor olib boring yoki klaviatura bilan fokuslang va ↶ (“Belgini bekor qilish”) orqali belgini tozalang. Endi × (Kelmadi) tugmasini bosing va saqlanganini tekshiring. Yakunda belgini yana bekor qilib, ✓ orqali “Keldi”ni qaytaring.
6. Ertangi sana ustunidagi katak faqat ko‘rish uchun bo‘lsin. Teacherning o‘zi yangi dars yoki begona guruh boshqara olmasin.

Bu sun’iy hisobda oy uchun faqat shu ikki dars rejalashtirilgan. Haqiqiy ishda butun oy jadvali to‘liq kiritilishi shart.

## 3. Hisob va to‘lov

1. Admin → “To‘lovlar” → shu enrollment → tarif/chegirma: joriy oyning birinchi sanasidan shu oyga500000 va10% chegirma, sabab bilan.
2. “Invoice hisoblash”: joriy oyning birinchi sanasi. Preview: gross500000, chegirma50000, net450000. Tekshirib tasdiqlang.
3. Invoice orqali 200 000, so‘ng 250 000 so‘m to‘lov qabul qiling. Har safar to‘lov usuli va haqiqiy vaqt maydonini to‘ldiring. Qarz 0 bo‘lsin.
4. Ikkinchi to‘lov qaydidan 50 000 so‘mni qaytaring. Qaytarish vaqti va sababini kiriting. Invoice qarzi 50 000 so‘mga qaytadi, avvalgi to‘lov qaydi tarixda turadi.

## 4. Sovg‘a

1. Admin “Coin va mukofotlar”da `Sinov daftar`, narx 80 coin, qoldiq 1 bo‘lgan faol sovg‘a yaratsin. O‘zgarish sababiga sinov yozuvi ekanini kiriting.
2. Shu o‘quvchiga bir dona topshirilganini sabab bilan qayd eting. Balans 20, qoldiq 0 bo‘lsin.
3. Topshirishni sabab bilan bekor qiling. Balans 100, qoldiq 1 bo‘lsin. Yana bekor qilish qo‘shimcha coin yoki qoldiq bermasin.

## 5. Maosh va hisobot

1. “Hisobot va maosh” → teacher foizlari bo‘limida shu teacherga birinchi dars sanasidan 30% belgilang. Kelishuv sababiga sinov yozuvi ekanini kiriting.
2. “Maosh hisobini yangilash”ni bosing. Shu teacherning sof ajratilgan 400 000 so‘m tushumdan ulushi 120 000 so‘m bo‘lsin.
3. “Xarajat/maosh to‘lovi”da teacherga 100 000 so‘m maosh to‘lovi, so‘ng 10 000 so‘m xarajat kiriting. Har ikkisiga kategoriya, sabab va to‘lov vaqtini kiriting.
4. Joriy oy hisobotida boshida yozib olgan raqamlarga nisbatan sof tushum 400 000, maosh to‘lovi 100 000, xarajat 10 000 va sof pul harakati 290 000 so‘mga oshganini tekshiring. Yangi teacherning qolgan ulushi 20 000 so‘m bo‘lsin.
5. Sabab bilan snapshot saqlang va CSVni yuklang. CSV va ekrandagi jami summalarni solishtiring.
6. Teacher bilan qayta kiring: o‘z maoshi/foizi va CSV eksportiga ham403 qaytsin.

## Natijani qaytarish

[Qabul qaydi](acceptance/ACCEPTANCE_LOG.md) nusxasini to‘ldiring. Maxfiy parol yoki haqiqiy ma’lumot qo‘shmang.

- Qaysi bosqichlarni o‘zingiz bajardingiz:1–5.
- Yordamsiz yakunlandi / to‘xtagan ekran va xato matni.
- Yakuniy qarz 50 000 so‘m, balans 100 coin, sovg‘a qoldig‘i 1, teacher ulushi qoldig‘i 20 000 so‘m va sof pul harakati farqi +290 000 so‘mga tengmi?
- Tushunarsiz tugma, atama yoki ortiqcha qadam bormi?

Foydalanuvchining amaldagi natijasi hali olinmagan. Avtomatik brauzer tekshiruvi bu mashqning o‘rnini bosmaydi.

Guruhning yangilangan ko‘rinishi: [Guruh ish maydoni](GROUP_WORKSPACE.md). Darslar alohida “Jadval va davomat”, oldingi biriktirishlar “Tarix”, tahrir/arxiv esa “Guruh sozlamalari”da.
