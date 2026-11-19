# Adminning mustaqil sinov mashqi

Bu faqat alohida sun’iy mashq bazasi. Haqiqiy o‘quvchi, telefon, kelishuv yoki to‘lov kiritmang.
Mashq natijasini haqiqiy foydalanuvchi bajargandan keyingina O02 PASS deb yozamiz.

## Kirish

- Manzil: http://127.0.0.1:8001/ . Oddiy lokal mashq muhiti, production emas.
- Login/parol: ignored `.local/training-credentials.json` ichidagi `training-admin`.
- `training-owner` superadmin; dastlabki mashq uchun admin yetarli.
- Qayta seed hisoblarni yoki yozuvlarni almashtirmaydi. Qiyin joyda to‘xtab, ekran nomi/xato matnini yozib qo‘ying; parol yubormang.

## 1. Markazni tayyorlash

1. Admin bilan kiring. “Xodimlar”da `sinov-teacher` yarating. Vaqtinchalik parolni o‘zingiz tanlang va maxfiy saqlang.
2. “Kurslar”da `Sinov kursi`, oylik narx `500000` yarating.
3. “Xonalar”da `Sinov xona`, sig‘im `20` yarating.
4. “Guruhlar”da `Sinov guruhi`, shu kurs, sig‘im20, narx500000, boshlanish bugun va holat “Faol” bo‘lsin.
5. Guruh kartasidagi “O‘qituvchi tanlash” orqali `sinov-teacher`ni bugundan biriktiring.
6. “O‘quvchilar”da `SINOV-001`, ism `Sinov o‘quvchisi` yarating, ota yoki onadan bittasining sun’iy sinov telefoni va kontakt egasining ism-familiyasini to‘ldiring; o‘quvchining o‘z telefoni ixtiyoriy. Haqiqiy kontakt kiritmang.
7. Guruh kartasidagi keyingi “O‘quvchi qo‘shish” qadamida o‘quvchini bugundan qo‘shing. Yangi o‘quvchini shu forma ichidagi havoladan yaratib qaytish ham mumkin. Qidiruv orqali guruh/o‘quvchini qayta toping.

## 2. Teacher va davomat

1. Chiqib teacher bilan kiring, talab qilingan yangi maxfiy parolni belgilang.
2. “Mening guruhlarim”dan o‘z guruhingizni oching. “Davomat va coin” jurnalida o‘quvchi satriga 100 kiriting va “+ Coin”ni bosing. Dars hali yaratilmagan bo‘lsa ham jami coin 100 bo‘lishini tekshiring.
3. `/billing/` va `/reports/`ni manzil satrida oching:403, pul yoki maosh ko‘rinmasin.
4. Admin bilan qayta kiring. “Darslar va davomat”da bugun09:00–10:00 va ertaga09:00–10:00 ikkita alohida dars yarating.
5. Teacher bilan guruh jurnaliga qayting. O‘quvchining bugungi sana katagida ✓ (Keldi) tugmasini bosing. Sahifani yangilab saqlanganini ko‘ring. × (Kelmadi) tugmasini, keyin ↶ (Belgini olib tashlash) tugmasini bosib, har bir holat saqlanganini tekshiring. Yakunda ✓ tugmasi bilan “Keldi”ni qaytaring.
6. Ertangi sana ustunidagi katak faqat ko‘rish uchun bo‘lsin. Teacherning o‘zi yangi dars yoki begona guruh boshqara olmasin.

Bu sun’iy hisobda oy uchun faqat shu ikki dars rejalashtirilgan. Haqiqiy ishda butun oy jadvali to‘liq kiritilishi shart.

## 3. Hisob va to‘lov

1. Admin → “To‘lovlar” → shu enrollment → tarif/chegirma: joriy oyning birinchi sanasidan shu oyga500000 va10% chegirma, sabab bilan.
2. “Invoice hisoblash”: joriy oyning birinchi sanasi. Preview: gross500000, chegirma50000, net450000. Tekshirib tasdiqlang.
3. Invoice orqali200000, so‘ng250000 to‘lov qabul qiling. Qarz0 bo‘lsin.
4. Ikkinchi receipt ichida50000 refund qayd eting. Invoice qarzi50000ga qaytsin; eski receipt o‘zgarmasin.

## 4. Sovg‘a

1. Admin “Coin va mukofotlar”da `Sinov daftar`, narx80coin, qoldiq1 yaratsin.
2. Shu o‘quvchiga bir dona haqiqatan topshirilgan deb qayd eting. Balans20, qoldiq0 bo‘lsin.
3. Topshirishni sabab bilan bekor qiling. Balans100, qoldiq1 bo‘lsin. Yana bekor qilish qo‘shimcha coin/stock bermasin.

## 5. Maosh va hisobot

1. “Hisobot/maosh” → teacher foizlari: shu teacherga bugundan30% kelishuv kiriting.30% faqat mashq qiymati.
2. “Maosh hisobini yangilash”: sof ajratilgan tushum400000dan ulush120000 bo‘lsin.
3. “Xarajat/maosh to‘lovi”da teacherga100000 haqiqiy payout, so‘ng10000 sun’iy xarajat kiriting.
4. Hisobot: net receipts400000, payout100000, xarajat10000, sof pul harakati290000. Teacherning qolgan ulushi20000.
5. Sabab bilan snapshot saqlang va CSVni yuklang. CSV va ekrandagi jami summalarni solishtiring.
6. Teacher bilan qayta kiring: o‘z maoshi/foizi va CSV eksportiga ham403 qaytsin.

## Natijani qaytarish

Shu shaklda yozing; maxfiy parol yoki haqiqiy ma’lumot qo‘shmang:

- Qaysi bosqichlarni o‘zingiz bajardingiz:1–5.
- Yordamsiz yakunlandi / to‘xtagan ekran va xato matni.
- Yakuniy qarz50000, coin100, stock1, teacher qoldiq20000, cash290000 mosmi?
- Tushunarsiz tugma, atama yoki ortiqcha qadam bormi?

Foydalanuvchining amaldagi natijasi hali olinmagan. Avtomatik brauzer tekshiruvi bu mashqning o‘rnini bosmaydi.

Guruhning yangilangan ko‘rinishi: [Guruh ish maydoni](GROUP_WORKSPACE.md). Darslar alohida “Jadval va davomat”, oldingi biriktirishlar “Tarix”, tahrir/arxiv esa “Guruh sozlamalari”da.
