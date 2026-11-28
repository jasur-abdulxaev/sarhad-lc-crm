# D24 — asosiy oqimni mustaqil qabul qilish

Faol ko‘lam — guruhlar, darslar, davomat va coin/gamifikatsiya. Ushbu mashq besh kunlik topshirish uchun. To‘liq O02 va production P8 qabuli alohida ochiq qoladi.

## Tayyorlash

- Operator faol lokal training manzilini (2026-11-27 sessiyasida `http://127.0.0.1:8003/`) tekshiradi va sun’iy hisoblarni shaxsan beradi. Login/parollarni bu qaydga yozmang.
- Admin va teacher alohida brauzer yoki private oynada kiradi. Loopback training faqat shu kompyuterda ochiladi. Shu kompyuterda mobil viewport bilan tekshirib, natijada viewportni yozing. Haqiqiy telefon sinovini vakolatli staging manzilida qayd qiling.
- Urinish uchun noyob belgi tanlang, masalan `CORE-A01`. Guruh, o‘quvchi kodi va sovg‘a nomiga shu belgini qo‘shing. Faqat sun’iy ism va kontakt ishlating.
- Sana serverning Asia/Tashkent sanasi. Telefon soatini o‘zgartirib natijani tasdiqlamang.
- Boshlanish va tugash vaqtini, ko‘rsatilgan yordamni, xato bo‘lsa sahifa/amalni qayd qiling. Qabulni aynan ishni bajargan inson belgilaydi.

## Beshta mashq

| ID | Bajaruvchi va amal | Kutilgan natija |
| --- | --- | --- |
| CORE-1 | Admin mavjud sun’iy kurs/xona asosida yangi faol guruh yaratadi. Kamida bir dars kunini tanlaydi, teacher biriktiradi, yangi sun’iy o‘quvchi va ota/ona kontaktini kiritib enrollment qiladi | Guruhni qidirib topadi. Teacher faqat o‘z guruhini, yangi o‘quvchini va ruxsat etilgan kontaktni ko‘radi |
| CORE-2 | Admin guruhga bugun va ertaga dars yaratadi. Keyin shu xona/teacher vaqtiga kesishuvchi dars kiritib ko‘radi | Ikki dars saqlanadi. Kesishuvchi vaqt rad etiladi, avvalgi darslar saqlanadi |
| CORE-3 | Teacher lokal mashqda shu kompyuterdagi mobil viewportda, staging mashqida telefonda bugungi davomatni belgilaydi va sahifani yangilab tekshiradi. Belgini tozalab qayta belgilaydi. Ertangi katak va begona guruhni tekshiradi | Bugungi holat saqlanadi. Ertangi katak read-only. Begona guruh va admin jadval amallari rad etiladi |
| CORE-4 | Teacher dars yaratilishidan oldin yoki dars bo‘lmagan guruhda 100 coin beradi. Sababsiz va 101 coin ayirishni sinaydi, keyin sabab bilan 5 coin ayiradi. Admin **Coin va mukofotlar → Sovg‘a yaratish** orqali urinish belgisidagi faol sovg‘a ochadi (80 coin, qoldiq 1, sabab kiritiladi). Uni o‘sha o‘quvchiga topshiradi va **Topshirish tarixi**dan sabab bilan bekor qiladi | Award darsga bog‘lanmaydi. Sababsiz yoki balansdan ortiq ayirish rad etiladi. Balans 100 → 95 → 15 → 95, stock 1 → 0 → 1, reyting 100. Tarixda sabab, muallif va miqdor ko‘rinadi |
| CORE-5 | Teacher moliya, maosh, CSV va admin sovg‘a amallarini ochib ko‘radi | Teacher sovg‘ani bekor qila olmaydi. `/billing/`, `/reports/`, `/reports/export.csv`, `/reports/payroll/` 403. Javobda moliyaviy ma’lumot yo‘q |

CORE-1 tugagach, 100 coin berish qadamini CORE-2dan oldin bajaring. Shunda dars hali yaratilmagan bo‘ladi. 100 coin berishda sabab kategoriyasi ixtiyoriy. CORE-4ga qaytganda ayirishdan davom eting. Coin reytingi sof hamyon balansiga teng bo‘lishi shart emas. Takroriy so‘rovlar va yarim tun chegarasi avtomatik regressiyalar bilan dalillanadi, inson mashqida texnik so‘rovni soxtalashtirish talab qilinmaydi.

## Natija shakli

- Sana/vaqt (Asia/Tashkent)
- Urinish belgisi va muhit manzili
- Sinov qilingan reliz yoki commit (operator to‘ldiradi)
- Admin va teacherning ichki identifikatori
- Boshlanish/tugash vaqti
- Olingan yordam

| ID | O‘tdi / yiqildi / bajarilmadi | Actual natija | Muammo yoki issue | Bajaruvchi tasdig‘i |
| --- | --- | --- | --- | --- |
| CORE-1 | | | | |
| CORE-2 | | | | |
| CORE-3 | | | | |
| CORE-4 | | | | |
| CORE-5 | | | | |

- Egasi qarori — qabul / shartli / rad
- Shart, mas’ul va qayta sinov sanasi
- Egasi tasdig‘i

Bloklovchi nuqson — oqim tugamaydi, ruxsatsiz amal yoki balans/tarix buzilishi. Major — asosiy amal uchun yordam yoki workaround kerak. Minor — natijani buzmaydigan matn/joylashuv muammosi. Issuega maxfiy ma’lumot, parol yoki haqiqiy kontakt qo‘shmang.

## Avtomatik dalil va ochiq ishlar

[Qabul mezonlari](../ACCEPTANCE.md), [joriy dalil](../STATUS.md), [sessiya natijasi](../SESSION_LOG.md). Avtomatik rehearsal mustaqil admin/teacher tasdig‘ining o‘rnini bosmaydi.

Mustaqil mashq uchun admin va teacher, keyin egasi qabuli kerak. Hosting/domen/offsite saqlov, tashqi staging monitoringi, production restore va pilot kelishuvi keyingi P8 gate’lari bo‘lib qoladi. Haqiqiy ma’lumot importi joriy D24 mashqiga kirmaydi.
