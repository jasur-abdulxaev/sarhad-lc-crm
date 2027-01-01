# Joriy holat

## Keyingi asosiy ishlar (2027-01-01 holatiga)

**1. Haqiqiy ma’lumotni tayyorlash**
- Egasi: guruhlar, narxlar, dars jadvali, o‘qituvchilar foizi. O‘quvchilar ro‘yxati Excel’da (ism familiya, guruh, ota-ona ismi, raqami, oylik narx, qachongacha to‘lagan). GitHub’ga va chatga emas.
- Boshlandi (2027-01-01): egasi internetdagi saytga kirita boshladi. Lokal bazaga kiritilmaydi, u yerda namuna ma’lumot bor.
- O‘quvchi o‘sha kungi dars tugagach kiritilsa, u kungi davomatga tushmaydi, lekin birinchi hisobga kiradi. Ro‘yxat darsdan oldin kiritilsin.
- Sayt tomoni tayyor: ro‘yxatdan kiritish (D68), oylik hisob hammaga birdaniga (D69), guruhga login va takrorlanmaydigan parol (D70, D71).

**2. Internetga chiqarish** (D48)
- Bajarildi (2026-12-29, D90): Workers Paid, D1 baza, sinov sayti haqiqiy Cloudflare’da ochildi, bazasi bo‘sh.
- Bajarildi (2026-12-29): egasi hisobi va bot tokeni.
- Egasi: `.com` domen. Keyin sayt, bot va BotFather’dagi Main App manzili almashtiriladi.
- Bajarildi (2026-12-29): haqiqiy Cloudflare’da coin poygasi (bir paytdagi 10 xariddan bittasi o‘tdi), nusxa va tiklash mashqi, tez parol usuli (D91)
- Bajarildi (2026-12-30): jadval bo‘yicha birinchi tungi nusxa 01:00 da to‘liq olindi (2 qism, 1,67 MB).
- Bajarildi (2026-12-30): sahifalar yengillashdi. Logotip 5,6 MB o‘rniga 31 KB, dizayn fayllari va sovg‘a rasmlari telefonda 1 yil saqlanadi. Do‘kon birinchi ochilishda 0,7 MB, keyingi sahifalar uchun fayl qayta yuklanmaydi.
- Ishlab chiqish, keyingi ish: ko‘p o‘quvchi bir vaqtda kirgandagi tezlikni alohida sinov saytida o‘lchash. Parol tekshiruvi paytida boshqalar navbat kutadi, shuning uchun butun guruhga parol tarqatishdan oldin qilinadi.
- Ishlab chiqish: to‘lov sahifalaridagi «Invoice», «reference», «Teacher» so‘zlarini o‘zbekchalash.
- Joylashdan oldin `main` yangilanadi: ikki sessiya bir vaqtda joylasa, keyingisi oldingisini bosib ketadi.

**3. Telegram botni ulash**
- Bajarildi (2026-12-29): bot ulandi, chatlar ro‘yxatida OPEN tugmasi bor, botga yozish ishlaydi.
- Bajarildi (2027-01-01, D98): egasi profilida Telegramni uladi, sinov xabari keldi. Tungi nusxa olinmasa yoki sovg‘a buyurtma qilinsa, bot yozadi.
- Haqiqiy telefonda sinaladi: kirish, profil rasmi, raqam yuborish, eslatma, do‘st havolasi (`startapp`), qo‘ng‘iroq tugmasi, minusli klaviatura, orqaga tugmasi.

**4. Ishga tushirishdan oldingi tekshiruvlar**
- Ota-onalar rozilik bergan (egasining so‘zi, 2026-12-29; hujjat ko‘rilmagan).
- Savol va o‘yin matnlari agent tomonidan to‘liq o‘qildi va tuzatildi (2026-12-30, D96). O‘qituvchi ko‘rigi tavsiya, e’longa to‘siq emas. «Guruhlar darajasi» to‘ldiriladi.
- Sinov: avval bitta o‘qituvchi va bitta guruh bir hafta ishlatadi, keyin butun markaz (taklif).

**5. Keyinroq**
- Duel (D49), administrator qo‘ng‘iroq qilishi uchun faol mehmonlar ro‘yxati, markazda oylik ochiq musobaqa (oxirgi ikkitasi taklif, egasi hali tasdiqlamagan).
- Boshqa tumandagi maktablar qo‘shiladimi: egasi hal qiladi.
- 2027-yil yanvar: repo yana yopiladi.

## 2026-12-29 — Internetdagi ilova to‘ldirildi

Qarorlar D92–D95, PR 172–176.

- **To‘ldirish (D92):** bitta tugma 5 ta fan, savollar va 30 ta sovg‘ani kiritadi. Egasi bosdi, 11 ta o‘yinning hammasi ochildi.
- **Sovg‘a (D93):** soni yozilmaydi, buyurtma «Buyurtmalar» bo‘limiga tushadi. Rasm mualliflari ko‘rsatilmaydi, egasi rasmlarni keyin bittadan almashtiradi.
- **Telegram xabari (D94):** administrator va egasi profilidan ulanadi, har bir buyurtma ularga boradi. Haqiqiy buyurtma bilan hali sinalmagan, chunki o‘quvchi kiritilmagan.
- **Eslatma (D95):** kuniga ikki mahal.
- **Mehmonlar:** ro‘yxatda faollik, fan, daraja va oxirgi kirish. Ilova tepasi Telegram tugmalaridan pastda turadi.

## 2026-12-28 (kechqurun) — Nishonlar olti bosqichli

Qarorlar D75–D77. Tizim hostingga qo‘yilmagan, lokal sayt o‘chiq.

- **Nishonlar:** Bronza, Kumush, Oltin, Yoqut, Olmos, Afsona. Har birida o‘z rangli, harakatli rasmi bor, yangi bosqich tabrik bilan chiqadi. Mehmonlarga 5 ta, Sarhad o‘quvchisiga 9 ta nishon.
- **Umumiy toifa (D77):** faol kun, javob, o‘yin, vazifa, dars, imtihon, coin va do‘st bitta mehnat baliga yig‘iladi. Eng yuqorisiga eng tirishqoq bola ham kamida 10 oyda yetadi. Olmos va Afsona faqat Sarhad o‘quvchisiga.
- **Fikrlar (D89):** administrator menyusi va bosh sahifasida yangi fikrlar soni.
- **Maktablar jangi (D88):** XP va coin birga, hafta va umumiy reyting, faqat jang ichida.
- **Faqat XP va coin (D87):** mehnat bali yashirildi, toifada foiz ko‘rinadi.
- **Do‘stlar nishoni (D86):** 5, 10, 20, 50 ta do‘st; o‘quvchi bo‘lgan do‘st uchun +2 coin.
- **Do‘stga yuborish (D85):** Telegram chatlar ro‘yxati ochiladi, havola nusxalanmaydi.
- **Profilda nishonlar (D84):** eng zo‘r 4 ta nishonning rasmi, bosilsa hammasi.
- **O‘yin tushuntirishlari (D83):** har o‘yin oldidan qanday o‘ynalishi, soddalashgan To‘rt guruh va Misol tuzish (oldingi Nishon son).
- **O‘yin levellari (D82):** 10 ta o‘yinda 5 tadan level va yulduzlar, reyting uchun alohida Musobaqa.
- **Til o‘yinlari (D81):** Kun so‘zi, Xatoni top, Gap tuzish. Jami 11 ta o‘yin, avval fan tanlanadi. Matnlarni o‘qituvchilar hali ko‘rmagan.
- **Yangi o‘yinlar (D80):** To‘rt guruh, Nishon son va Vaqt chizig‘i. Voqea va guruhlar ro‘yxatini o‘qituvchilar hali ko‘rib chiqmagan.
- **Yurak (D79):** jon 10 bo‘lakchali bitta yurakda ko‘rinadi, bosilsa batafsil holat oynasi chiqadi.
- **Mehmon jonlari (D78):** mashq ko‘pi bilan yarim jon oladi, xatosizi kuniga 3 marta bepul, yarim jon 45 daqiqada qaytadi.
- **Ilova tekshirildi:** o‘quvchi, mehmon va o‘qituvchi sahifalari lokal ochildi, topilgan mayda ko‘rinish kamchiliklari tuzatildi.
- **Sinalmagan:** haqiqiy telefon va Telegram, kuchsiz telefonda harakat silliqligi.

## 2026-12-28 — To‘liq tekshiruv va 11 ta tuzatish

Butun loyiha tanqidiy tekshirildi, topilgan 11 ta kamchilik tuzatildi. Qarorlar D71–D74. Tizim hostingga qo‘yilmagan, lokal sayt hozir o‘chiq.

- **Ketgan o‘quvchi va yopilgan guruh (D72):** «Markazdan ketdi» bitta amal, hisob o‘qilgan darslarga qarab kamayadi, keyingi oylarniki 0.
- **Parol (D71, D73):** `sarhad` va 6 raqam, o‘quvchilar orasida takrorlanmaydi.
- **Hisobot va maosh (D74):** «Kim qancha coin berdi» jadvali, foizi yo‘q o‘qituvchi boshqalarning maoshini to‘xtatmaydi.
- **Cloudflare (D73):** birinchi ega, nusxadan tiklash va nusxa olinmaganda ogohlantirish kodi tayyor.
- **GitHub:** `main` himoyalangan, uchta tekshiruv yashil bo‘lmasa birlashtirib bo‘lmaydi.
- **Sinalmagan:** haqiqiy Cloudflare va Telegram. Guruhni yopish brauzerda oxirigacha bosilmagan, yangi sahifalar tungi rejim va telefon o‘lchamida ko‘rilmagan.
- **Docker’dagi lokal sayt** keyingi safar yoqilganda avval `migrate` kerak (`portal` 0011).
- **Keyin:** eski server kodi (`deploy/`, `scripts/`) Cloudflare sinovdan o‘tgach o‘chiriladi. Repo yopilganda `main` himoyasi qayta tekshiriladi.

## 2026-12-25 (kechqurun) — Telegram ilovada o‘qituvchi bo‘limi

Qarorlar D65–D67. Tizim lokal ishlaydi, hostingga qo‘yilmagan.

- **Kirish sahifasi:** «Yangi foydalanuvchi», «Sarhad o‘quvchisi» va pastda kichik «O‘qituvchiman». Mehmon profilida «Hisobdan chiqish», natijalari yo‘qolmaydi.
- **O‘qituvchi bo‘limi:** saytdagi login va parol. Guruhlar katta tugma, ichida bitta ro‘yxat: davomat, coin, ota-onaga qo‘ng‘iroq. Hamma belgilangach «Tayyor» saqlab, guruhlarga qaytaradi. Davomat faqat dars kuni o‘zgaradi, darsi yo‘q kuni faqat coin.
- **Coin:** bitta raqam maydoni va «Coin» tugmasi, 5 qo‘shadi, -3 ayiradi. Sayt va ilova bitta bazadan o‘qiydi.
- **Do‘st taklifi (D65):** o‘quvchiga 1 coin, mehmonga to‘la jon. **Eslatma** olovni aytadi va ilovani ochadi. Kunlik savollar kun vazifalariga qo‘shiladi.
- **To‘lov:** kalendar oy qoldi. Hamma o‘quvchi oy boshidan to‘laydigan qilib o‘tkaziladi, har kimga alohida to‘lov kuni qilinmaydi (egasi qarori).

- **Qisqa xabar va profil rasmi (D67):** «Saqlandi» bir ko‘rinib yo‘qoladi. O‘qituvchi va o‘quvchining rasmi Telegramdan avtomatik olinadi. Haqiqiy rasm bot ulangach sinaladi.
- **Sinalmagan:** haqiqiy telefon va Telegram (qo‘ng‘iroq tugmasi, minusli klaviatura, orqaga tugmasi).
- **Keyinroq:** haqiqiy o‘quvchilar ro‘yxati lokal papkaga qo‘yilgach, ommaviy import.

## 2026-12-25 — Mini App hammaga ochiq, o‘qituvchi ulushi, dars jadvali

Tizim lokal ishlaydi, hali hostingga qo‘yilmagan. Qarorlar D48–D64 da, `docs/DECISIONS.md`.

- **Mini App (D49–D57, D59, D61, D62):** markazda o‘qimaydigan mehmonlarga ham ochiq. Savollar va daraja testi, o‘yinlar, maktablar jangi, reyting, do‘st taklifi uchun mukofot bor. Mehmon o‘quvchi bo‘lsa, yutuqlari saqlanadi. 12 oy kirmagan mehmon o‘chiriladi. Eslatma kuniga bir marta, odamning o‘z vaqtida boradi. Raqamni tasdiqlash va hisobni o‘chirish alohida.
- **O‘qituvchi (D60, D63):** faqat o‘z guruhlari, to‘lovlari va ulushini ko‘radi («Oyligim»). Foizni administrator hisob ochilganda bir marta kiritadi, keyin faqat egasi o‘zgartiradi.
- **Dars jadvali (D64):** soatlik to‘r 08:00–20:00, ustunlarda xonalar, har fanga bitta rang. Ko‘rinishlar: Kun, Toq kunlar, Juft kunlar, Hafta (yakshanba bilan), Ro‘yxat. Formalar ish vaqtidan tashqari darsni qabul qilmaydi.
- **Hosting (D48):** Worker, bitta Durable Object (SQLite) va D1 dagi tungi nusxa. Kod va CI tekshiruvi tayyor, haqiqiy Cloudflare’da sinalmagan.
- **Sinalmagan:** haqiqiy telefon, haqiqiy Telegram bot (raqam yuborish, eslatmalar), Cloudflare jadvali.
- **Egasidan kutilmoqda:** Workers Paid, bot tokeni, `.com` domen, bolalar raqami va ota-ona roziligi bo‘yicha huquqiy tekshiruv, o‘qituvchilarning savollarni ko‘rib chiqishi, haqiqiy guruh va narxlar, sovg‘alarning haqiqiy soni.
- **Repo:** vaqtincha ochiq, 2027-yil yanvarda yana yopiladi.

## 2026-12-22 — O‘quvchi Mini App’i (D42) va Cloudflare yo‘nalishi (D43)

- **Mini App:** `/app/` da sovg‘alar do‘koni, coinlar va almashtirish. O‘quvchi ID va CRM yaratgan parol bilan kiradi, CRM’ga kira olmaydi.
- **Administrator:** o‘quvchi sahifasida parol yaratadi, sovg‘aga rasm qo‘yadi, buyurtmani topshiradi yoki bekor qiladi.
- **Ketgan o‘quvchi:** coin 1 oy muzlaydi, keyin `expire_frozen_coins` yopadi.
- **Telegram bot:** kod va testlar tayyor. Haqiqiy bot tokeni va HTTPS domen bilan hali sinalmagan.
- **Kunlik ish:** `expire_frozen_coins` ni har kuni yurituvchi jadval hosting bilan birga sozlanadi, hozir yo‘q.
- **Avvalgi PR’lar (#98–#104):** kurs va xona jadvallari, CI bir marta ishlashi, bitta formada guruh, o‘qituvchi va jadval, nom takrorlanganda tushunarli xabar, ishorali bugungi coin, dars vaqti to‘qnashuvi himoyasi, boshidan oxirigacha sinov.
- **Reyting (D45):** Mini App’da guruh va o‘z fani bo‘yicha oylik reyting.
- **Dizayn (D46):** Mini App liquid glass uslubida.
- **Testlar:** PostgreSQL 244/244, Ruff toza.
- **Keyingi qadam:** Cloudflare sinov muhiti, keyin bot tokeni bilan sinov.

## 2026-12-21 — Admin ishini soddalashtirish va bog‘langan formalar

Egasi so‘rovlari bo‘yicha (PR #90–#96):
- **Domen (D41, PR #90):** `.com` domeni Cloudflare’dan olinadi. Avval faqat DNS (proxy o‘chiq), Caddy TLS sertifikatini o‘zi oladi.
- **Darslar (PR #91):** kunlar bo‘yicha guruhlangan jadval. Bugun, kelgusi va o‘tgan darslar uchun alohida tablar bor, xona va sana bo‘yicha filtrlash mumkin.
- **Hisobot (PR #91):** davomat va coin bo‘limlari raqamli kartalar va ulush chizig‘i bilan ko‘rsatiladi.
- **Coin sahifalari (PR #92):** jadvallar, oylik ko‘rsatkichlar va guruh reytingi.
- **Admin menyusi (PR #93):** 13 bo‘limdan 8 taga qisqardi:
  - kundalik ish: Bosh sahifa, Darslar, Guruhlar, O‘quvchilar;
  - pul: To‘lovlar, Qarzdorlar;
  - markaz: O‘qituvchilar, Sozlamalar.
  - Kurslar, xonalar, coin, hisobot, xodimlar va tarix **Sozlamalar** sahifasiga ko‘chdi.
  - To‘lovlar sahifasi tablarga bo‘lindi: To‘lovlar, Oylik hisoblar, Tariflar.
- **Admin profili (PR #94):** to‘g‘ri sarlavha, rasm kesish oynasi faqat rasm tanlanganda chiqadi, akkaunt kartasi tartiblandi.
- **O‘quvchi ID’si (PR #95):** tizim o‘zi beradi (`SLC-00001`, `SLC-00002`, …), admin kiritmaydi.
  - Mavjud ID’lar va import o‘zgarmagan.
  - Bir vaqtda yaratishda PostgreSQL qulfi bir xil raqam chiqishiga yo‘l qo‘ymaydi.
  - Migratsiya yo‘q.
- **Bog‘langan formalar (PR #96):**
  - Guruh yaratishda o‘qituvchi tanlanadi, bo‘sh narx kurs narxidan olinadi.
  - O‘quvchi yaratishda guruhni tanlash mumkin, o‘quvchi darhol guruhga qo‘shiladi.
  - Yaratish va biriktirish bitta tranzaksiyada bajariladi: biriktirish rad etilsa, hech narsa yaratilmaydi.
  - Kurslar va xonalar ro‘yxatida "Tahrirlash" havolasi bor.
- **Kurslar:** fanlar kurs bo‘ladi (Ingliz tili, Matematika, Ona tili, Turk tili, Tarix). IELTS, CEFR va Milliy sertifikat narxi farq qilmasa guruh nomida yoziladi, farq qilsa alohida kurs ochiladi.
- **Testlar va CI:** PostgreSQL 213/213, CI yashil.
- **Keyingi qadam:**
  - Kurslar va Xonalar sahifalarining dizayni;
  - Contabo’ga joylash (VPS IP kutilmoqda).

## 2026-12-21 — Liquid glass va owner sahifalari

- **Uslub (PR #87):** egasi uch variantni localda solishtirdi: hozirgi, yumshoq soya va liquid glass. **Liquid glass** tanlandi.
  - Owner va admin sahifalari: xira shisha kartalar, yon panel va navbar, fonda Sarhad qizili, ko‘k va iliq sariq ranglarning yengil aralashmasi.
  - Kunduzgi va tungi rejimda ishlaydi.
  - Teacher paneli tekis ko‘rinishda qoldi.
- **Owner sahifalari (PR #88, D40 asosida):**
  - **Guruh sahifasi:** owner faqat o‘quvchilar ro‘yxatini ko‘radi. Sozlamalar, coin, davomat, o‘quvchi qo‘shish va jadval tuzish tugmalari yo‘q.
  - **Qarzdorlar:** "To‘lov qabul qilish" tugmasi yo‘q.
  - **Amallar tarixi:** oddiy o‘zbekcha yozuvlar ("Davomat saqlandi"), xodim ismi va roli; ID raqamlar ko‘rsatilmaydi.
  - Owner’ning server huquqlari o‘zgarmagan.
- **Testlar va CI:** PostgreSQL 209/209, CI yashil.
- **Keyingi qadam:** admin panelini egasi bilan ko‘rib chiqish.

## 2026-12-21 — Owner va admin paneli, rollar taqsimoti

Egasi teacher panelini namuna qilib owner va admin panellarini soddalashtirishni so‘radi (PR #85):
- **Yon panel:** owner va admin uchun ham teacher’dagidek ingichka (104 px).
- **Bosh sahifa:**
  - 4 ta raqam: faol o‘quvchilar va guruhlar, bu oy tushgan pul, qarzdorlar va jami qarz, belgilanmagan davomat.
  - Bugungi darslar jadvali; bugun dars bo‘lmasa keyingi dars kuni chiqadi.
- **Rollar (D40, egasi tasdiqladi):** owner nazorat qiladi — hisobot va maosh, qarzdorlar, guruh, o‘quvchi va o‘qituvchilarni ko‘rish, xodimlar, tarix. Kundalik ish (darslar, coin, kurs, xona, to‘lov qabul qilish) admin menyusida. Server huquqlari o‘zgarmagan.
- **Sahifalar:** ixcham sarlavha va filtrlar.
- **Hisobot:** jadvallar, summalar xonalab ajratilgan (`12 000 000`).
- **Pagination:** yagona komponent, raqamli sahifalar bilan.
- **Tuzatish:** faqat ochiq bo‘lim yonadi ("Qarzdorlar" ochilganda "To‘lovlar" endi yonmaydi).
- **Yozuvlar:** "Invoice" va "Teacher" o‘zbekchaga o‘girildi.
- **Ko‘lam:** moliya mantig‘iga tegilmadi, faqat ko‘rinish o‘zgardi.

PostgreSQL 206/206, Ruff toza, CI yashil. [Sessiya dalili](SESSION_LOG.md#2026-12-21--owner-va-admin-paneli).

## 2026-12-20 — O‘qituvchi kabineti va jurnal dizayni

Egasi so‘rovlari bo‘yicha (PR #76–#83):
- **O‘qituvchi kabineti:** ism, familiya va telefonni o‘zi o‘zgartiradi. Kvadrat rasm yuklaydi (kesish va kattalashtirish bor), rasm navbarda dumaloq ko‘rinadi.
- **Navbar:** shishasimon yopishqoq navbar, kattaroq logotip, shishasimon "Chiqish" tugmasi. Sana olib tashlandi.
- **Guruh sahifasi:** sarlavha bitta qatorda: guruh nomi, daraja belgisi, o‘qituvchi ismi. Chap karta va Davomat bir chiziqdan boshlanadi.
- **Davomat:**
  - 10 ta o‘quvchi ko‘rinadi, qolgani jadval ichida skroll qilinadi. Sanalar va coin sarlavhasi tepada qotib turadi.
  - Coin bor yoki yo‘qligidan qat’i nazar qator balandligi bir xil.
  - Sanalar va coin ustunlari orasida bilinar-bilinmas chiziqlar.
  - Tushuntirish yozuvlari olib tashlandi.
  - Info karta bilan bitta shrift o‘lchamlari.
- **Butun ilova:** ingichka, mavzuga mos skroll chiziqlari. Tungi rejim jurnal ranglari moslashtirildi. Orqaga qaytish tugma ko‘rinishida.
- **Sinab ko‘rilib, qaytarilgan:** liquid-glass sarlavha (egasi ma’qullamadi).

PostgreSQL 204/204, Ruff toza. [Sessiya dalili](SESSION_LOG.md#2026-12-20--oqituvchi-kabineti-va-jurnal-dizayni).

## 2026-12-19 — Jurnal, fasl animatsiyasi, kun/tun rejimi va dizayn tekshiruvi

Egasi so‘rovlari bo‘yicha (PR #69–#74):
- **Tor ekran:** o‘qituvchi yon paneli endi 900 px dan tor ekranda sahifani yopmaydi.
- **To‘lov nuqtasi:** uchinchi rang qo‘shildi, to‘q sariq — qisman to‘langan. Nuqta jurnaldagi ismlar oldida ham chiqadi.
- **Davomat sarlavhasi:** `Joriy « ‹ dek 2026 › »` va coin ustunlarini yashiradigan "Coinlar" kaliti.
- **Fasl animatsiyasi:** navbarda faslga qarab qor, gul, kapalak yoki barg; kattaroq va tezroq qilingan.
- **Kun/tun rejimi:** navbardagi ☀/☾ tugmasi, tanlov brauzerda saqlanadi.
- **Coin:** jurnalda bitta maydon; `-3` yozilsa ayiriladi, alohida "−" tugmasi olib tashlandi.
- **Dizayn tekshiruvi:** owner, admin va teacher sahifalari kunduzgi va tungi rejimda, 1280 px va 375 px o‘lchamda avtomatik tekshirildi (kontrast, bosish maydoni, yorliqlar, gorizontal siljish). Topilgan kontrast kamchiliklari va kartalar chetidagi chiziqlar tuzatildi.

PostgreSQL 200/200, Ruff toza. [Sessiya dalili](SESSION_LOG.md#2026-12-19--jurnal-fasl-animatsiyasi-va-tungi-rejim).

## 2026-12-19 — Qarzdorlar ro‘yxati va to‘lov belgisi

D39 bo‘yicha `Qarzdorlar` sahifasi (`/billing/debtors/`, faqat boshqaruv): o‘quvchi, guruh, umumiy qarz, oylar, muddati o‘tganmi, ota-ona kontakti. Guruh ro‘yxatlarida (teacher jurnali, Baholar va boshqa bo‘limlar, teacher profili, admin guruh sahifasi) ism yonida yashil yoki qizil nuqta. Teacherga summa ko‘rsatilmaydi. PostgreSQL 199/199, Ruff toza.

## 2026-12-19 — O‘qituvchi uchun ixcham yon panel va profil bosh sahifasi

Egasi qarori: o‘qituvchi interfeysi maksimal sodda bo‘lishi kerak. Yon panel 104 px: tepada logotip, u profilga olib boradi; ostida faqat o‘qituvchining guruhlari. O‘qituvchining bosh sahifasi (`/`) endi profil: chapda hisob kartasi, o‘rtada bugungi darslar va guruhlar (sanalar, jadval, o‘quvchi soni), o‘ngda tanlangan guruhning o‘quvchilari telefonlari bilan va “Guruhga o‘tish”. Admin va egasi menyusi o‘zgarmagan. Telefonda (900 px dan tor) avvalgi ochiladigan menyu ishlaydi. PostgreSQL 198/198, Ruff toza.

## 2026-12-18 — O‘qituvchi guruh sahifasi: ikki ustunli tuzilish

Egasi so‘rovi bo‘yicha guruh jurnalidagi guruhlar qatori olib tashlandi, chunki guruhlar yon menyuda allaqachon bor. Chapda guruh kartasi: kurs, dars vaqti va xonasi (haftalik jadval yo‘q bo‘lsa keyingi dars), o‘quvchilar soni va sig‘im, sanalar, o‘quvchilar ro‘yxati ota-ona telefoni bilan. O‘ngda bo‘lim tablari va jurnal. Jurnal qatorlari ixchamlashtirildi: telefonlar chap kartaga ko‘chdi, coin katagi bitta qatorda. Narx yoki to‘lov ma’lumoti teacherga ko‘rsatilmaydi. 1280 px dan tor ekranda karta jurnal ostiga tushadi. PostgreSQL 198/198, Ruff toza.

## 2026-12-18 — Brauzerdagi ko‘rik: darslar ro‘yxati, admin bosh sahifasi, coin tugmasi

Egasi so‘rovi bilan ilova lokal sun’iy bazada teacher, admin va mobil (375 px) ko‘rinishda qo‘lda ko‘rildi. Tuzatildi: darslar ro‘yxati endi bugundan boshlanadi, o‘tgan darslar alohida bo‘limda eng yangisidan ko‘rinadi va davomati belgilanmagan dars ogohlantirish bilan ajratiladi (avval ro‘yxat eng eski darsdan boshlanardi, o‘tgan darslar “Rejalashtirilgan” bo‘lib turardi); admin bosh sahifasidagi “sozlash” kartasi faqat birinchi darsgacha chiqadi, undan keyin bugungi darslar soni va oxirgi 30 kundagi belgilanmagan davomat ko‘rsatiladi; tor ekranda teacher jurnalida “Coin ustuniga” tugmasi; 8 sahifaga brauzer sarlavhasi. PostgreSQL 198/198, Ruff toza. [Sessiya dalili](SESSION_LOG.md#2026-12-18--brauzerdagi-korik).

## 2026-12-14 — PR’siz 3 branch ko‘rildi

Egasi so‘rovi bilan uchta eski branch main bilan solishtirildi. `chore/p8-security-regression` dan moliya route’lari matritsasi testi (teacher barcha billing va hisobot sahifalarida 403), oylik rejalashtirilgan CI skani, oylik Dependabot (bittadan PR) va D37/D38 bilan yangilangan [xavfsizlik ko‘rigi](ops/SECURITY_REVIEW.md) olindi; eskirgan profil skripti va 25-noyabr hujjatlari olinmadi. `chore/p8-notes-sync` olinmadi: Obsidian/Notion yetkazish outbox va Notion ulanishi orqali ishlaydi, skript alohida Notion tokenini talab qiladi. `feat/r42-import-rehearsal` D24 bo‘yicha R42 moliyaviy importi pauzada bo‘lgani uchun egasi R42 ni ochguncha saqlanadi. [Sessiya dalili](SESSION_LOG.md#2026-12-14--prsiz-branchlar-korigi).

## 2026-12-14 — D38: baho muddati, o‘tgan sana va xavfsizlik loglari

Egasi qarori bilan teacher bahoni dars kunidan keyin 7 kun ichida o‘zgartira oladi, o‘quvchini guruhga o‘tgan sana bilan qo‘shish taqiqlandi, production’da `django.security` hodisalari shaxsiy ma’lumotsiz JSON qator bo‘lib yoziladi. Yangi 3 test, PostgreSQL 195/195, Ruff va drift toza. [D38 qarori](DECISIONS.md#d38--baho-muddati-otgan-sana-bilan-qoshish-va-xavfsizlik-loglari-2026-12-14) · [Sessiya dalili](SESSION_LOG.md#2026-12-14--d38-siyosat-qarorlari).

## 2026-12-14 — PR #58 main’da

[PR #58](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/58) (kontrast, 11px minimal shrift, mobil jurnal, bosish maydonlari, coin sahifa sarlavhalari) CI 4/4 yashil bo‘lgach egasi buyrug‘i bilan squash merge qilindi: `00a9a8a`. Ilova xulqi o‘zgarmadi, yangi kutubxona yo‘q. Egasida: hosting va tashqi staging, O02/CORE-1–5 qabul, offsite restore, alert qabul qiluvchisi, siyosat savollari va PR’siz 3 branch bo‘yicha qaror.

## 2026-12-14 — PR #57 main’da, UI kontrast va mobil tuzatishlari

[PR #57](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/57) (login cheklovi, D37) CI 4/4 yashil bo‘lgach egasi buyrug‘i bilan squash merge qilindi: `c58d13a`. CI topgan glibc va util-linux CVE’lari runtime image’da shu PRda yangilandi. `feat/ui-polish` branchida kulrang matn kontrasti WCAG AA darajasiga (5,2:1+) ko‘tarildi, 10px yozuvlar 11px bo‘ldi, mobil jurnalda qidiruv va sarlavha tuzatildi, kichik havolalarga bosish maydoni berildi. Yangi kutubxona yo‘q. [Sessiya dalili](SESSION_LOG.md#2026-12-14--ui-kontrast-va-mobil-tuzatishlari).

## 2026-12-14 — To‘liq tekshiruv, login cheklovi va papka tartibi

Egasi so‘rovi bilan loyiha to‘liq tekshirildi. Main GitHub bilan teng (`a08c1d8`), PostgreSQL 187/187, Ruff, drift va deploy check o‘tdi. Kod ko‘rigida asosiy qoidalar buzilmagani tasdiqlandi, bitta o‘rta xato topildi: IP bo‘yicha login bloki umumiy Wi-Fi’dagi barcha xodimlarni to‘xtatishi mumkin edi. `fix/login-throttle-hardening` branchida tuzatildi, teacher coin tarixi joriy guruhlar bilan cheklandi, `ALLOWED_HOSTS` bo‘sh joylari tozalandi va Django 5.2.20 ga ko‘tarildi. PostgreSQL 192/192. [D37 qarori](DECISIONS.md#d37--login-cheklovi-chegaralari-2026-12-14) · [Sessiya dalili](SESSION_LOG.md#2026-12-14--toliq-tekshiruv-va-login-cheklovi). Worktree’lar `D:\Development\Projects\Sarhad\worktrees` ga ko‘chirildi. Egasida: PR ko‘rigi va merge, hosting, staging, O02, siyosat savollari.

## 2026-12-08 — Hisobot va lokal server

Egasi so‘rovi bilan loyiha holati yig‘ildi va lokal server 127.0.0.1:8000 da joriy kod bilan ishga tushirildi; ready/login 200, uch sun’iy rol kirishi o‘tdi. Kod o‘zgarmadi. Hujjat PR #56 main’ga qo‘shildi. [Sessiya dalili](SESSION_LOG.md#2026-12-08--loyiha-hisoboti-lokal-server-va-pr-56). Keyingi qadam — hosting tanlovi va tashqi staging (egasi), O02 mashqi.

## 2026-12-05 — ARM (arm64) serverlar uchun release image

Staging relizi endi bitta multi-arch tegni nashr qiladi: amd64 va arm64 image alohida quriladi, har biri Trivy bilan skanlanadi va aynan skanlangan image'lar bitta indexga birlashtiriladi. Bu Oracle Cloud Always Free kabi ARM hostlarda staging qilish imkonini beradi. PR CI ham arm64 build, aarch64 smoke va skanni bajaradi. Lokal QEMU’da arm64 build, lokal registry’da index birlashtirish, `staged-` tegi digestini saqlash va production tekshiruvidagi revision label o‘qilishi tasdiqlandi. [PR #55](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/55) PR CI 6/6 yashil bo‘lgach egasi tasdig‘i bilan 2026-12-06 main’ga squash merge qilindi: `1209efa`. [Sessiya dalili](SESSION_LOG.md#2026-12-05--arm64-release-image). Obsidian va Notion hubga event `sarhad-lc-8badd59fedc619d6` yozildi. Hosting tanlovi va tashqi staging egasida ochiq.

## 2026-12-04 — D36: bugungi roster va 100 coin chegarasi

Egasi qarori bilan bugun qo‘shilgan o‘quvchi bugungi, hali tugamagan darslar rosteriga qo‘shiladi. Bir martalik coin berish 1–100 ga cheklandi. Teacher faqat o‘z guruhida coin ayirishi va vorissiz biriktirishdan keyingi darslarni admin belgilashi joriy xulq sifatida tasdiqlandi. [D36 qarori](DECISIONS.md#d36--bugungi-roster-coin-berish-chegarasi-va-teacher-doirasi-2026-12-04) · [Sessiya dalili](SESSION_LOG.md#2026-12-04--d36-bugungi-roster-va-coin-chegarasi).

## 2026-12-04 — Teacher almashuvida kelgusi darslar yangi teacherga o‘tadi

Teacher almashtirilganda oldindan yaratilgan, belgilanmagan darslar eski teacherda qolib, yangi teacher davomat qila olmasdi. [PR #52](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/52) egasi tasdig‘i bilan main’ga squash merge qilindi: `4b8c9e6`. Kesishuv bo‘lsa biriktirish rad etiladi va audit yoziladi. CI topgan runtime `zlib1g` CVE-2026-85091 ham shu PRda yangilandi. Ajratilgan PostgreSQL 186/186, Ruff, drift, deploy check va PR CI (test, advisory-scan) yashil. [Sessiya dalili](SESSION_LOG.md#2026-12-03--teacher-almashuvida-kelgusi-darslarni-kochirish). Obsidian va Notion hubga event `sarhad-lc-d429da3300e45739` yozildi. Siyosat savollari va tashqi staging ochiq.

## 2026-11-29 — Prometheus alertini qabul qiluvchiga yo‘naltirish

Alertmanager webhook konfiguratsiyasi qo‘shildi. Lokal sinov qabul qiluvchisi eskirgan backup signali uchun firing va tiklangan signal uchun resolved oldi. PostgreSQL 184/184. [D35 qarori](DECISIONS.md#d35--alertlarni-operator-webhookiga-yonaltirish-2026-11-29). Tashqi alert oluvchisi va staging ochiq.

## 2026-11-29 — D34 deploy PR merge vakolati

`deploy/` konfiguratsiyasi PR’lari ko‘rik va yashil CI’dan keyin agent tomonidan squash merge qilinadi. Production relizining Environment tasdig‘i amal qiladi. [D34 qarori](DECISIONS.md#d34--deploy-konfiguratsiyasi-prlarini-mustaqil-merge-qilish-2026-11-29).

## 2026-11-29 — Backup monitoring signalini ulash

Muvaffaqiyatli systemd backupdan keyin Node Exporter uchun oxirgi vaqt metrikasi yoziladi. Lokal systemd va Prometheus tekshiruvlari o‘tdi. [D33 qarori](DECISIONS.md#d33--backup-muvaffaqiyat-metrikasini-node-exporter-orqali-uzatish-2026-11-29). Tashqi collector va alert yetkazilishi ochiq.

## 2026-11-29 — Compose backup va restore sinovi

PR #47dagi Compose backup xizmati sun’iy PostgreSQL bazasidan age arxiv va SHA-256 markerini lokal MinIO’ga yukladi. Boshqa PostgreSQL konteyneriga 3,453 soniyada tiklandi. 41 fingerprint, migratsiya, login va readiness o‘tdi. [Sinov dalili](SESSION_LOG.md#2026-11-29--compose-backup-va-restore-sinovi). Tashqi serverda timer, alert yetkazilishi va haqiqiy offsite sinovi ochiq.

## 2026-11-29 — R41 backup timerini reliz muhitiga bog‘lash

Backup timeri staging yoki production relizining o‘z Compose loyihasi va DB tarmog‘iga bog‘landi. systemd va Compose tekshiruvlari ikkala instans uchun o‘tdi. Bitta himoyalangan tmpfs bilan backup konteyneri sun’iy DBga muvaffaqiyatli ulandi. [D32 qarori](DECISIONS.md#d32--backup-jadvalini-reliz-muhitiga-boglash-2026-11-29). Tashqi backup marker va heartbeat sinovi ochiq.

## 2026-11-29 — Birinchi staging reliziga tayyorgarlik

Bo‘sh PostgreSQL 18.7 bazasidan boshlab migratsiya, owner MFA, staging adminining vaqtinchalik parolini almashtirishi va HTTPS smoke lokalda o‘tdi. [Birinchi reliz tartibi](ops/RELEASE.md#bosh-staging-bazasida-birinchi-reliz) tayyor. GitHub private repoda Environment 0, runner 0 va reliz flaglari yoqilmagan. Tashqi staging uchun Linux host, DNS va runner ulanishi kutilmoqda.

## 2026-11-29 — R41 runtime libzstd1 xavfsizlik yangilanishi

PR #45 CI’dan CVE-2026-124851 aniqlandi. Nomzod runtime image Debian `libzstd1` paketining `1.5.4+dfsg2-5+deb12u1` versiyasini oladi. PostgreSQL 184/184, Ruff, migration drift va deploy check o‘tdi. [Runtime dalili](RUNTIME_PACKAGING.md#2026-11-29--bookworm-libzstd1-xavfsizlik-yangilanishi).

## 2026-11-28 — Coin so‘rovida 5xx javobidan keyingi qayta urinish

Teacher jurnalida coin so‘rovi 5xx qaytarsa, bir xil miqdor va idempotency kaliti bilan qayta yuborish ko‘rsatiladi. Sun’iy 503dan keyin hamyon faqat bir marta o‘zgardi. PostgreSQL’da bitta coin, so‘rov va audit yozuvi tasdiqlandi. Coin oqimiga tegishli tuzatish uchun [PR #44](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/44) egasi ko‘rigidan o‘tdi.

## 2026-11-28 — Joriy ustuvorlik tasdiqlandi

Egasi dars jadvali, yo‘qlama (Keldi/Kelmadi) va coin oqimlarini joriy ustuvorlik deb tasdiqladi. Ajratilgan PostgreSQL’da 184/184 test o‘tdi. Keyingi ish — mustaqil mashqda aniqlangan to‘siqlarni shu oqimlar bo‘yicha yopish. [D31 qarori](DECISIONS.md#d31--jadval-yoqlama-va-coin-ustuvorligi-2026-11-28).

## 2026-11-28 — D24 brauzer mashqi va R41 lokal restore

Agent D24ning beshta mashqini sun’iy trainingda Edge orqali bajardi. PostgreSQL 2 dars, 1 davomat, 95 coin va sovg‘a qoldig‘i 1ni tasdiqladi. R41 lokal reliz/rollback, Prometheus va shifrlangan MinIO nusxasidan tiklash o‘tdi. Restore 5,28 s, 41 fingerprint mos. [Sessiya dalili](SESSION_LOG.md#2026-11-28--d24-brauzer-mashqi-va-r41-lokal-restore). Mustaqil qabul, tashqi staging, monitoring yetkazilishi va haqiqiy offsite restore ochiq.

## 2026-11-28 — D24 operator regressiyasi

Ajratilgan PostgreSQL’da CORE-1–CORE-5ga tegishli 90/90 test va to‘liq 184/184 test o‘tdi. [Qayd](SESSION_LOG.md#2026-11-28--d24-operator-regressiyasi) guruh, jadval, davomat, coin va ruxsat dalillarini bog‘laydi. Lokal training tayyor. Mustaqil admin/teacher va egasi qabuli ochiq.

## 2026-11-28 — CORE-4 sovg‘a tayyorgarligi

Trainingdagi boshlang‘ich coin katalogida faol sovg‘a yo‘q. [CORE-4](acceptance/CORE_HANDOVER.md#beshta-mashq) admin uchun sovg‘a yaratish, topshirish va qaytarish tartibini ko‘rsatadi. Adminning uchala sahifasi ochildi, teacherga uchalasi ham 403 qaytardi. PostgreSQL 184/184 o‘tdi. Admin va teacherning mustaqil natijasi va egasi qabuli ochiq.

## 2026-11-28 — D24 training qayta ishga tushirildi

Docker Desktop va kechagi ajratilgan training loyihasi tiklandi. [Readiness](http://127.0.0.1:8003/readyz/), oltita sun’iy login, admin va teacher ruxsatlari tekshirildi. [Mashq tartibi](acceptance/CORE_HANDOVER.md) mobil viewport va darsdan oldingi coin qadami uchun aniqlashtirildi. Mustaqil admin/teacher natijasi va egasi qabuli ochiq.

## 2026-11-27 — D24 lokal training 8003 da tayyor

D24 — operator sozlashi va HTTP tekshiruvi yakunlandi. [Lokal training](http://127.0.0.1:8003/) ajratilgan PostgreSQL 18.7 va sun’iy fixture bilan ishlaydi. Oltita hisobga kirish, adminning guruh, dars, coin va audit sahifalari, teacherning ikki biriktirilgan jurnali tekshirildi. Begona jurnal 404, moliya, CSV, maosh va audit 403. [Sessiya dalili](SESSION_LOG.md#2026-11-27--d24-lokal-training-8003).
Keyingi qadamni admin va teacher bajaradi. [CORE-1–CORE-5](acceptance/CORE_HANDOVER.md#beshta-mashq) natijalari va egasi qabuli ochiq. Tashqi staging uchun server, domen va SSH hali tayyorlanmagan.

## 2026-11-27 — Production guard main’da, tashqi staging egasida

[PR #36](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/36) egasi tasdig‘i bilan `2e417f9` commitida main’ga qo‘shildi. [Release review](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/46009528881) va [PR CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/46009528643) yashil. GitHub API’da staging/production Environment yo‘q, repo runnerlar 0, release flaglari o‘chiq. [Operator tartibi](handover/HANDOVER_CHECKLIST.md#tashqi-stagingni-boshlash-tartibi) tayyor. Staging, alert, offsite restore, O02 va egasi qabuli ochiq.

## 2026-11-27 — R41 production tasdiq himoyasi lokal tekshirildi

Production workflow Environment, required reviewer va faqat main shartini tekshiradi. Deploydan oldin joriy workflow run tasdig‘i tekshiriladi. Lokal 5/5 gate testi va release rehearsal o‘tdi. Repo API himoyani tasdiqlamagani uchun read-only preflight bloklandi. [Reliz tartibi](ops/RELEASE.md). GitHub sozlamalari va tashqi approval sinovi egasida.


## 2026-11-27 — R41 lokal image rollback dalili

Ajratilgan PostgreSQL va Caddy HTTPS’da avvalgi → joriy → avvalgi image ishladi. Migratsiya o‘zgarishi topilmadi, DB konteyneri va 19 asosiy jadval fingerprinti bir xil. Rollback va HTTPS smoke 36,414 s. [Dalil](ops/LOCAL_ROLLBACK_2026-11-27.md). Tashqi GHCR, staging va operator qabuli ochiq.

[PR #35](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/35) runtime PAM yangilanishi main `fb06812`. Lokal Trivy tuzatishi mavjud High/Critical 0, PostgreSQL 184/184, Gunicorn health o‘tdi. [Dalil](RUNTIME_PACKAGING.md).

## 2026-11-27 — R42 nomzodida sun’iy rollback mashqi

Nomzod `37ddfef`da PostgreSQL rollback 6/6 va offline mapping 2/2 o‘tdi. Takroriy apply/rollback yozuvni ko‘paytirmadi. Moliyaviy tarixli profil bloklandi. [Dalil](migration/R42_SYNTHETIC.md#nomzod-branchda-rollback-mashqi). Keyingi qadam manba sarlavhalari, kesish sanasi va qoldiq siyosatini aniqlash.

## 2026-11-27 — R42 sun’iy profil preview dalili

R42 nomzodidagi offline mapping 2 sun’iy profilni normallashtirdi va takroriy kodni rad etdi. Joriy main’dagi preview yangi 2, mavjud 0 natijani berdi. Ajratilgan PostgreSQL’da o‘quvchi/audit/invoice/payment yozuvlari 0 qoldi. [Dalil](migration/R42_SYNTHETIC.md). R42 real import va qoldiq siyosati D24 bo‘yicha ochiq, moliyaviy ko‘lam pauzada.

## 2026-11-27 — D24 operator hisoboti lokal tekshirildi

Ajratilgan training/benchmark bazasida `d24_pilot_report` bir guruh va sana uchun davomat hamda coin yaxlitligi sanoqlarini chiqaradi. Sun’iy PostgreSQL’da o‘z kuni va keyingi tuzatish, clearing, bo‘sh/bekor qilingan dars, boshqa guruhdagi coin va balans nomuvofiqligi sinaldi. Ajratilmagan muhit va kelgusi sana rad etildi. [Operator tartibi](pilot/PILOT_PLAN.md#suniy-muhitda-operator-hisoboti). Mustaqil D24 va tashqi P8 qabuli ochiq.


## 2026-11-27 — D24 pilot rejasi va qabul dalillari

[PR #28](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/28) asosiy oqim dalilini main’ga qo‘shdi. Keyingi ish — mustaqil D24 mashqi va operatorning staging dalillarini bir xil mezonlarda yig‘ish. [Pilot rejasi](pilot/PILOT_PLAN.md) egasi ko‘rigi uchun tayyor. Faol pilot boshlanmagan. D24 qabul natijasi, staging, offsite restore va egasi qarori ochiq.

## 2026-11-27 — D24 asosiy oqimi Edge’da qayta tekshirildi

Lokal trainingdan ajratilgan yangi sun’iy PostgreSQL bazasida guruh, o‘quvchi, biriktirish, dars jadvali, davomat va coin oqimi o‘tdi. Dars kesishishi, sababsiz va balansdan ortiq coin ayirish rad etildi. Hamyon 100 → 95 → 15 → 95. PostgreSQL’da 2 dars, 1 tasdiqlangan davomat va 4 coin yozuvi mos. Teacher moliya, CSV va maosh yo‘llari 403. [Sessiya dalili](SESSION_LOG.md) · [Main CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45886417055).

Mustaqil mashq muhiti 8002 da qoladi. Admin va teacher o‘z [natijalarini](acceptance/CORE_HANDOVER.md#natija-shakli) qayd etadi. P7/P8 inson va tashqi qabul mezonlari ochiq.

## 2026-11-27 — D24 mustaqil mashq uchun training tayyor

Lokal [training](http://127.0.0.1:8002/) `e64eac1` asosida yangi sun’iy baza bilan ishga tushdi. [Main CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45885733661) yashil. Docker healthcheck va migratsiya readiness o‘tdi. HTTP preflightda admin guruh/dars/coin/audit sahifalarini ochdi. Teacher o‘zining ikki jurnalini ochdi, begona jurnal 404, moliya/CSV/audit 403 qaytardi. Avvalgi training bazalari saqlandi.

Keyingi qadam — admin va teacher [CORE-1–CORE-5](acceptance/CORE_HANDOVER.md#beshta-mashq)ni mustaqil bajarib, o‘tgan va to‘xtagan qadamlarni qayd etadi. Bu preflight faqat kirish va tayyorgarlik dalili. D24 inson qabuli, to‘liq O02 va tashqi P8 shartlari ochiq.

## 2026-11-27 — R41 release main’da, operator topshirishi tayyor

[PR #25](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/25) egasi tasdig‘i bilan `94ccf2e` commitida main’ga qo‘shildi. [Release review](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45884277165), [PR CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45884277001) va [push CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45884254848) yashil. [Main CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45885190873) ham yashil. [Staging delivery](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45885421119) o‘tkazib yuborildi, publish va deploy bo‘lmadi. Operator tartibi, admin/teacher qo‘llanmalari va P8 topshirish ro‘yxati tayyor. [Operatsion runbook](ops/RUNBOOK.md) · [Topshirish ro‘yxati](handover/HANDOVER_CHECKLIST.md).

## 2026-11-27 — R41 release va rollback lokal tekshirildi

Monitoring PR #24 egasi tasdig‘i bilan main’ga qo‘shildi. Merge `2d852d7`. Release branchda actionlint, yangi va eskirgan main SHA sinovi, migration gate, confirm/lock/rollback/recover mashqi, Compose TLS smoke va PostgreSQL 184/184 o‘tdi. [Reliz tartibi](ops/RELEASE.md). Keyingi qadam CI va egasi tasdig‘i. Tashqi staging, production Environment va runnerlar egasida.


## 2026-11-26 — Ish egasi so‘rovi bilan pauzada

R41 monitoring [PR #24](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/24)da saqlandi. Tekshirilgan kod `06052e7`, PostgreSQL 184/184, [PR CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45835686732) va [push CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45835659583) yashil. Pauza commiti faqat hujjatlarni yangilaydi. Main `db5a7f5`, PR ochiq.

Davom etish nuqtasi — egasi qaytgach PR #24 ko‘rigi va tasdig‘i, keyin R41 release va rollback mashqi. Tashqi staging, offsite restore, alert yetkazilishi va O02 qabuli ochiq.

## 2026-11-26 — R41 monitoring lokal sinovdan o‘tdi

Backup PR #12 main’da. Monitoring PostgreSQL 184/184 (65,080 s), Ruff, drift va deploy checkdan o‘tdi. Django 500 eventida maxfiy markerlar chiqmasligi tasdiqlandi. Prometheus to‘rtta alert, Blackbox config va uchta Loki ifodasi lokal tekshirildi. [Dalil va buyruqlar](ops/ALERTS.md). Keyingi qadam CI va deploy o‘zgarishlari uchun egasi ko‘rigi. Tashqi collector, DSN va alert delivery ochiq.


## 2026-11-26 — R41 shifrlangan backup va restore lokal sinovi

[PR #12](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/12) joriy main bilan moslandi. Backup image PostgreSQL 18 mijoz vositalariga o‘tdi. Lokal PostgreSQL va MinIO drill 384 sun’iy o‘quvchi, 16 guruh, 8 teacher, 240 dars hamda davomat va coin yozuvlaridan olindi. Restore 41 fingerprint, migratsiya, login va readiness bo‘yicha o‘tdi. Trivy eski image’da tuzatishi mavjud 85 High/Critical topilmani, yangisida 0 ta topilmani ko‘rsatdi. [Dalil](ops/DR_DRILL_2026-11-26.md).

Keyingi qadam PR CI va egasi ko‘rigi. Tashqi offsite restore, retention hamda RPO/RTO qabuli va O02 ochiq.

## 2026-11-26 — R41 backup va restore rejasi

PR #12 joriy main bilan moslanadi. Agent backup image skanini solishtiradi, ajratilgan PostgreSQL va lokal S3 muhitida sun’iy dars/davomat/coin ma’lumotlarini shifrlab tiklaydi, so‘ng Ruff, migratsiya, deploy va CI natijalarini qayd qiladi. Tashqi offsite va RPO/RTO qabuli egasida.


## 2026-11-26 — R41 asos PR #11 egasi tasdig‘i bilan merge qilindi

[PR #11](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/11) egasi aniq tasdiqlagach squash merge qilindi: `91fc7ae18cf5f91ce38ec39c9be4b39fac90811d`. Tekshirilgan head `23044dd` uchun [PR CI45775255974](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45775255974) va [push CI45775249701](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45775249701) success. Merge daraxti head bilan teng, lokal main fast-forward qilindi.

Main’da Caddy/TLS konfiguratsiyasi, runtime/migrator/backup rollari, migration readiness va nested env image guard faol. 181/181 va lokal HTTPS/role/recovery dalillari [lokal hisobot](ops/LOCAL_VALIDATION_2026-11-26.md)da. Tashqi staging, DNS/ACME, monitoring/offsite backup va mustaqil inson qabuli hali ochiq. Keyingi agent ishi — PR #12 encrypted backup/restore’ni yangi main bilan moslash.


## 2026-11-26 — R41/PR #11 lokal tekshiruvdan o‘tdi

Mavjud chore/r41-prod-like branch main75e758b bilan normal merge orqali moslandi. Hujjatlar ikkala tarixni saqlab yechildi. Yangi pip’siz runtime bilan PostgreSQL181/181 (34,105 s), build/Ruff/drift/deploy PASS. [Batafsil lokal dalil](ops/LOCAL_VALIDATION_2026-11-26.md).

Yangi sun’iy384/16/8 Compose muhitida migrator/schema ownership, runtime DDL denial, backup SELECT-only, ishonilgan Caddy CA HTTPS, real admin/teacher login va Secure/HttpOnly sessiya o‘tdi. Coin retry/attendance409, CSRF403/foreign404, teacher finance/export403, sovg‘a/reversal wallet100→20→100 va ledger/request/audit tengligi tasdiqlandi. DB stop readyz503 va sanitized JSON/log, restart readyz200. QA konteyner/tarmoqlari down(-v’siz), volume saqlandi. Mavjud training8002 o‘zgarmadi.

Maxfiy bo‘lmagan nested env marker image’ga tushishi topildi va tuzatildi. Recursive Docker ignore va CI image-absence guard qo‘shildi, deploy/.env hamda deploy/r41-probe.env qayta buildda yo‘q. D26 qarori yozildi, haqiqiy secret bilan probe bajarilmadi.

PR #11 deploy/auth/CI o‘zgarishlari sabab egasi review’iga qoladi. Bu agentning lokal prod-like dalili, tashqi staging/ACME, backup/monitoring, RPO/RTO va mustaqil inson qabuli ochiq.

## 2026-11-26 — D19 istisnosi main’da yopildi

Egasi aniq tasdiqlagach [PR #21](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/21) squash merge qilindi: `c5b53687eeec1f8377711916548dbcda37e7d89d`. Tekshirilgan head `f1460e8` uchun [PR CI45771458080](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45771458080) va [push CI45771404456](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45771404456) success. Merge daraxti tekshirilgan headga teng, lokal main origin bilan fast-forward qilindi.

CVE-2025-47273 istisnosi main’dan olib tashlandi. `.trivyignore.yaml` bo‘sh. D25 runtime packaging qarori faol, D19ning 2027-01-24 muddati tarixiy qayd sifatida saqlanadi. Runtime absence check, 178/178, GunicornHTTPS va fixable HIGH/CRITICAL0 dalillari [RUNTIME_PACKAGING](RUNTIME_PACKAGING.md)da. O02, tashqi staging/backup va pilot qabul shartlari ochiq. Keyingi agent ishi — mavjud R41 staging PR’ini joriy main bilan lokal moslik tekshiruvi.


## D19 — istisnosiz runtime image tayyor, review kerak

2026-11-26. `fix/runtime-packaging-cve` branchda avvalgi 46a0ea9 yechimi joriy kodda qayta tekshirildi. Dependency installation builderga ajratildi, runtime pip/setuptools/ensurepip va package_index.py yo‘qligi tasdiqlandi. `.trivyignore.yaml` bo‘sh, pinlar o‘zgarmadi. [D25 qarori](DECISIONS.md#d25--build-packaging-faqat-builderda-2026-11-26) va [tekshiruv dalili](RUNTIME_PACKAGING.md).

Yangi image’da PostgreSQL178/178 (38,806 s), build/Ruff/drift/deploy va Gunicorn/HTTPS/CSRF smoke PASS. Trivy0.76.2 bugungi DB bilan: fixable HIGH/CRITICAL0, targeted CVE0, jami fixable0. Trivy warning va scan chegaralari hujjatda saqlandi. Runtime’da pip install o‘rniga yangi image build qilinadi. Host global paketlari o‘zgarmadi.

CI workflow o‘zgargani sabab userning katta promptidagi qoida bo‘yicha review kerak. Bu branch main’ga merge bo‘lmaguncha D19 main’da faol. Inson qabuli, tashqi staging/backup va P8 shartlari ochiq.

[PR #20](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/20) ko‘rik va ikkala yashil CI’dan keyin squash merge qilindi. Main `f36c98c6377008e1079515fd2475835ee6cf73f6`, [main CI45770561581](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45770561581) success. Tekshirilgan head `da33b98`.

## CORE-7 — Gunicorn HTTPS o‘lchovi bajarildi

2026-11-26. `chore/core-gunicorn-benchmark` branchda [haqiqiy HTTPS o‘lchovi](CORE_GUNICORN_PERFORMANCE.md) bajarildi. Yangi sun’iy PostgreSQL DBlar, 384/16/8 profil, 240 dars, DEBUG=0, Gunicorn 27.0.1, 8 parallel client, 48 sample/oqim. Faqat konteyner loopback HTTPS, login va brauzer render vaqti kirmaydi.

2×10 dastlab jurnal/coin+jurnal p95 516,62/1833,05 ms bo‘ldi. Alohida POST/GET timing bilan takrorida 443,49/517,53 ms, 4×5 taqqoslashda 234,86/483,46 ms chiqdi. Barcha natijalar saqlandi. Lokal o‘zgaruvchanlik bor, production SLA va barqaror 1 s mezoni tasdiqlanmadi. Docker defaulti 2×10 saqlandi.

Uchala urinishda attendance302/409, coin retry bir martalik, 49 ledger/request/audit va wallet yig‘indilari mos. Haqiqiy CSRF403, begona guruh404 va teacher moliya/CSV403 o‘tdi. Session/TLS kalitlari faqat xotira/vaqtinchalik konteyner faylida. QA konteynerlari to‘xtatildi, DB saqlandi. Build, Ruff, drift/deploy va PostgreSQL 178/178 (30,388 s) PASS. PR ko‘rigi, tashqi stagingning uzoqroq profili va mustaqil inson qabuli ochiq.

## 2026-11-26 — PR #18 ko‘rikdan o‘tdi va merge qilindi

Egasi ko‘rib chiqib, yaxshi bo‘lsa merge qilishga ruxsat berdi. Ikki P2 tuzatishi, fresh DB guard, optimized HTTP amallar va regressiyalar qayta ko‘rildi. Muhim ochiq kamchilik topilmadi. [PR #18](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/18) squash merge qilindi: `abfe363006bb59b64b79149983c5ae3e88038f16`.

Tekshirilgan head `9b4a15ab6453d6655fb6f4b64d8bd537088e813a`. [PR CI 45766712762](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45766712762) va [push CI 45766707442](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45766707442) success. Merge daraxti tekshirilgan head bilan `git diff --exit-code` orqali tengligi tasdiqlandi. Lokal PostgreSQL 178/178 va oddiy/optimized benchmark dalillari [CORE_PERFORMANCE](CORE_PERFORMANCE.md)da. Lokal main origin/main’ga fast-forward qilindi. Ushbu qayd faqat hujjat o‘zgarishi.

Keyingi texnik qadam — ayni oqimni Gunicorn orqali o‘lchash. Mustaqil admin/teacher, egasi qabuli va P8 tashqi gate’lari ochiq. To‘lov rivojlantirilishi pauzada.


## 2026-11-26 — PR #18dagi ikki P2 tuzatildi

Egasi ko‘rsatmasi bilan ish davom ettirildi. `chore/core-load-check` branch va PR #18da HTTP so‘rovlari `assert`dan ajratildi, barcha tekshiruvlar optimized rejimda ham exception bilan bajariladi. Fresh DB guard migrate yaratgan ikki katalogdan tashqari barcha model jadvallarini tekshiradi. Room/Reward/CoinCategory yakka yozuvlari rad etilishi, fresh migrated DB va optimized subprocess regressiyalari qo‘shildi.

To‘liq Docker/PostgreSQL 18.7 suite **178/178 (28,177 s)**, build, Ruff, migration drift va deploy check PASS. Eski yarim tun testidagi sessiya muddati muammosi tuzatildi: login muzlatilgan vaqtda ochiladi, haqiqiy redirect va audit tekshiriladi. Ilova authorization yoki davomat qoidalari o‘zgarmadi.

Ikkita yangi sun’iy benchmark DBda 384/16/8 profil, 240 dars va har oqimda 48 sample. Oddiy Python: jurnal p95 1031,19 ms, coin+jurnal 1021,83 ms. `-O`: jurnal p95 931,16 ms, coin+jurnal 944,59 ms. Ikkalasida attendance 302/409, bitta coin retry yozuvi, 49 ledger/request/audit va wallet tengligi tasdiqlandi. QA konteynerlari to‘xtatildi, DBlar saqlandi. Bu Django test-client bazasi, production SLA emas. [Batafsil natija](CORE_PERFORMANCE.md#2026-11-26--korikdagi-ikki-p2-tuzatishi).

PR #18 ochiq, yangi head uchun CI kuzatiladi. Merge hali tasdiqlanmagan. Keyingi texnik qadam — shu oqimni Gunicorn orqali o‘lchash. Mustaqil admin/teacher va egasi qabuli ochiq. To‘lov rivojlantirilishi pauzada.

## 2026-11-25 — egasi so‘rovi bilan vaqtincha pauza

Ish foydalanuvchi so‘rovi bilan shu nuqtada to‘xtatildi. Kodga yangi tuzatish kiritilmadi. Faol branch `chore/core-load-check`, [PR #18](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/18) ochiq va merge qilinmagan. Ko‘rilgan kod `e9cc1de3368be83f97fef8b0cc84042dfe94175b`, uning [CI 45664881431](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45664881431) success. Main `90d36a3fc438aa332e0d1414685a18ca6c763977`.

Davom etish nuqtasi — PR #18dagi ikki P2ni tuzatish. `scripts/benchmark_core.py`dagi HTTP amallarni `assert` ichidan ajratish, bo‘sh baza himoyasini Room/Reward/CoinCategory kabi mustaqil jadvallar uchun kengaytirish. Optimized Python chaqiruvi va shu jadvallardagina ma’lumot bo‘lgan bazalarda guard sinovlari kerak. Keyin joriy head uchun Ruff, PostgreSQL, drift, deploy va CI, so‘ng PR ko‘rigi. Merge hali tasdiqlanmagan.

173/173 va benchmark natijalari tarixiy tekshiruv dalili sifatida saqlanadi. Coin+jurnal p95 1359,98 ms Django test client bazasi, production SLA emas. Keyingi texnik bosqich — haqiqiy Gunicorn o‘lchovi. Mustaqil admin/teacher va egasi qabuli ochiq. To‘lov ishlari pauzada. Tashqi resurs yoki real ma’lumotga tegilmadi. Ushbu pauza checkpointi faqat hujjat o‘zgarishi, yangi CI natijasi alohida kuzatiladi.


## CORE-6 — jurnal yuklamasi va parallel yozish

2026-11-25. `chore/core-load-check` branchda [izolyatsiyalangan benchmark](CORE_PERFORMANCE.md) bajarildi. 384 sun’iy o‘quvchi, 16 guruh, 8 teacher, 224 dars, 8 parallel request clienti. Har oqimda 48 sample. Jurnal GET p95 926,17 ms, coin POST + jurnal GET p95 1359,98 ms. O‘lchov bitta Python processda Django HTTP test clienti bilan, tarmoq/TLS/login/Gunicorn taqsimotisiz. Production SLA tasdiqlanmadi, bu keyingi server bahosi uchun baza.

Bitta katak versiyasiga parallel yozish 302/409, bitta audit. Bitta coin kaliti retryida bitta yozuv. 49 entry/request/award auditi va hamyon yig‘indilari mos. Bo‘sh bo‘lmagan benchmark DB rad etildi. Docker build, Ruff, drift, deploy check va PostgreSQL 173/173 (28,764 s) PASS. Ilova mantiqi o‘zgarmadi. Mustaqil inson qabuli ochiq.

## CORE-5 — yig‘ma tekshiruv va topshirish

2026-11-25. Reja `chore/core-handover` branchda bajarildi. [PR #16](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/16) egasi tasdig‘i bilan main’ga qo‘shildi, merge `0c3560c1b490733c07137685c2279dceb5a91919`. Uning head commitiga [CI 45661076240](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45661076240) success.

Shu ilova bazasida Docker/PostgreSQL 18.7 to‘liq **173/173 (34,386 s)**, build, Ruff, migration drift va deploy check PASS. Yangi ajratilgan sun’iy trainingda Edge 390×844 teacher va 1366×900 admin oqimi o‘tdi. Guruh/assignment/enrollment, darsdan oldingi award, bugun/ertaga dars, bugungi davomat readback va ertangi read-only, sovg‘a/reversal 100 → 20 → 100 hamda teacher moliya/CSV 403 tasdiqlandi. QA konteynerlari to‘xtatildi, training DB saqlandi.

[D24 mustaqil mashq va natija shakli](acceptance/CORE_HANDOVER.md) tayyor. **Agentning yig‘ma texnik tekshiruvi o‘tdi, mustaqil inson qabuli ochiq.** Keyingi qadam — admin/teacher shu shaklni to‘ldiradi, egasi qabulni qayd qiladi. To‘liq O02, tashqi staging/monitoring, offsite restore va pilot P8 shartlari ochiq.

## CORE-4 — coin va gamifikatsiya

2026-11-25. Reja alohida `fix/core-coin-acceptance` branchda bajarildi. Darsdan tashqari award, HTTP retry/mismatch, sababli va balansdan ortiq ayirish, hamyon/reyting, sovg‘a va cancellation, parallel balans/stock hamda audit atomikligi tekshirildi. HTTP zanjirida balans 100 → 95 → 15 → 95, stock 1 → 0 → 1, reyting 100. Duplicate so‘rovlar natijani ko‘paytirmadi. [Qabul dalillari](ACCEPTANCE.md#core-4--coin-va-gamifikatsiya-2026-11-25).

Docker/PostgreSQL 18.7 to‘liq 173/173 (31,765 s), build, Ruff, migration drift va `check --deploy --fail-level WARNING` PASS. Ilova mantiqiga tuzatish talab qilinmadi. Mustaqil admin/teacher walkthrough va egasi qabuli ochiq.

[PR #15](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/15) foydalanuvchi tasdig‘i bilan squash merge qilindi. Main `d94df4cfa7f40b9c3c5bb5942f6a1d9b4555f51d`. Uning tekshirilgan head commitiga [CI 45659270000](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45659270000) success.

## CORE-3 — davomat va coin chegaralari

Lokal regressiya o‘tdi. HTTP orqali Toshkent yarim tunida ochiq katakni qayta yuborish, soxta client sanasi va dars oynasidan tashqari coin regressiyasi tekshiriladi. Natija — davomat rad etilganda oldingi belgi, versiya va audit saqlandi, keyingi kundagi faol coin amali o‘tdi. Docker/PostgreSQL 172/172 (33,985 s), Ruff, drift va deploy check PASS. Mustaqil foydalanuvchi qabuli ochiq.

## 2026-11-25 — training merge va dars jadvali

Foydalanuvchi tasdig‘i bilan [PR #10](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/10) squash merge qilindi. Merge commit `c1dd42d`. PRning `e5088d2` commitiga [CI 45657239996](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45657239996) success. Lokal main fast-forward qilindi va origin bilan tengligi tasdiqlandi.

Dars jadvali uchun Docker/PostgreSQL 18.7da `python manage.py test academics.test_lessons --noinput --keepdb` 21/21 (1,699 s) o‘tdi. Yakka/haftalik darslar, collision, bekor qilish va makeup, roster tarixi, sana/obyekt ruxsatlari va parallel slot sinovlari mavjud. Docker build, Ruff, migration drift va deploy check ham o‘tdi. Training konteynerlari healthy.

Keyingi qadam — davomat va coin bo‘yicha mustaqil foydalanuvchi walkthrough qaydi. D24 besh kunlik ko‘lam davom etadi.

## Joriy ustuvorlik — besh kunlik asosiy oqim

**2026-11-25.** Darslar, guruhlar, davomat va coin/gamifikatsiya faol topshirish ko‘lami. To‘lov va moliyaviy rivojlantirish egasi qayta ochguncha pauzada. Ishchi qabul sanasi 29-noyabr, 25-noyabr birinchi kun deb olindi. [Qat’iy ko‘lam](../AGENTS.md#qatiy-joriy-kolam--darslar-guruhlar-davomat-gamifikatsiya) · [Reja](ROADMAP.md#besh-kunlik-asosiy-oqim-rejasi) · [Qabul](ACCEPTANCE.md#besh-kunlik-asosiy-oqim-qabuli)

Yangi ajratilgan trainingda admin guruhdan darsgacha, teacher darsdan oldingi coindan mobil davomatgacha bajardi. Sovg‘a va reversal hamyoni 100 → 20 → 100 qildi. [Brauzer yozuvlari](SESSION_LOG.md#2026-11-25--core-1core-5-brauzer-yozuvlari)

Birinchi kun avtomatik tekshiruvi o‘tdi. Docker/PostgreSQL 18.7da asosiy oqimlar 87/87, to‘liq suite 170/170. Ruff, migratsiya va deploy tekshiruvi o‘tdi. Lokal trainingda Edge 390×844 admin guruh/dars/sovg‘a va teacher jurnal/coin sahifalari ishladi, teacher moliya va CSV manzillarida 403 oldi. Mustaqil walkthrough va egasi qabuli ochiq. Pastdagi P8 to‘liq reja tarixiy reliz ko‘lamini va kelajakdagi tashqi qabul shartlarini saqlaydi.

## 2026-11-25 — P7dan P8ga o‘tish rejasi

Loyiha P7 qabulida. 25-noyabr hisobotining bazasi `327eb80`, audit bazasi `5ccc67b`. O02 natijasi, tashqi staging va offsite restore dalili, haqiqiy import reconciliation hamda pilot kelishuvi ochiq. D19 istisnosi 2027-01-24gacha. Quyidagi vaqtlar ish hajmi bahosi, kalendar majburiyati emas.

| ID | Tavsif | Egasi | Vaqt | Bog‘liqlik | Tugadi mezoni |
| --- | --- | --- | --- | --- | --- |
| 1 | Hisobot, kod va CI auditi, lokal PostgreSQL, holat hujjatlari | Agent | 0,5–1 kun | Toza Git bazasi, Docker, GitHub Actions | Nomuvofiqliklar, qayta test dalili va yashil CI bilan alohida PR |
| 2 · R21/O02 | Besh mashq jadvali, qabul va issue shablonlari, training reset | Agent, admin | Agent 0,5–1 kun, admin 1–2 soat | 1, sun’iy training | Reset faqat trainingda sinalgan, admin barcha mashqlarni mustaqil bajarib natijani qayd etgan |
| 3 · R41 | Compose/TLS, DB rollari, monitoring, backup/restore, CI/CD va rollback | Agent, Jasurbek | Agent 3–5 kun, tashqi tekshiruv 1–2 kun | 2, Jasurbek ajratgan hosting va offsite saqlov | Staging health va alert sinovlari, shifrlangan offsite restore, o‘lchangan va kelishilgan RPO/RTO, rollback dalili |
| 4 · R42 | Mapping, ochilish qoldig‘i siyosati, dry-run, reconciliation, pilot rejasi | Agent, Jasurbek, admin | Agent 2–3 kun, pilot muddati kelishiladi | 3, manba sxemasi, egasi qarori | Sun’iy sinovlar o‘tgan, vakolatli operatorning real dry-run farqi nol, pilot guruhi va mezonlari kelishilgan |
| 5 · D19 | CVE istisnosi, xavfsizlik nazoratlari, runbook va rol qo‘llanmalari | Agent, Jasurbek | 1–2 kun | 4, CI image skani | Istisnosiz skan yoki hujjatli qayta ko‘rish sanasi, nazorat dalillari va qo‘llanmalar |
| P8 | Nazoratli pilot va topshirish | Jasurbek, admin | Pilot muddati kelishiladi | O02, R41, R42, xavfsizlik ko‘rigi | Kelishilgan pilot mezonlari bajarilgan va egasi qabulni yozma tasdiqlagan |

Har bosqich uchun alohida branch va kichik PR. Bosqich yakunida dalil va PR holati ko‘rib chiqiladi.


## Bloklar bo‘yicha ijro

2026-11-25. [Audit PR #9](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/9) yashil CI bilan squash merge qilindi. Lokal va GitHub main `e0c15cb`da teng. Pilot sanasi aniqlanmagan.

| ID | Ish | Egasi | Holat | Bog‘liqlik va tugadi mezoni |
| --- | --- | --- | --- | --- |
| A · R21/O02 | Alohida training, seed/reset, besh mashq dalili va qabul hujjatlari | Agent, admin | Lokal texnik rehearsal o‘tdi, admin kutilmoqda | Audit; sun’iy rehearsal va yashil CI, mustaqil admin natijasi alohida |
| B · R41 | Staging/production konfiguratsiyasi, DB rollari, backup va deploy | Agent, Jasurbek | Rejada | A; prod-like lokal sinov, tashqi infra dalili egasidan |
| C · R42 | Mapping, import hisoboti, reversal rehearsal, pilot | Agent, Jasurbek | Rejada | B; sun’iy rehearsal, real reconciliation va qo‘lda qabul |
| D · D19 | Advisory, rol matritsasi va xavfsizlik auditi | Agent | Rejada | C; testlar va har topilma uchun dalil yoki issue |
| E · R31 | Performance va parallel oqim regressiyalari | Agent | Rejada | D; p95 va parallel test natijalari |
| F · P8 | Runbook, rol qo‘llanmalari va topshirish | Agent, Jasurbek, admin | Rejada | E; hujjatlar va egasi qabuli |
| G | GitHub → Obsidian/Notion dalil sinxroni | Agent | G1 bajarildi, avtomatik skript rejada | Har merge; dalilga tayangan va takroriy yozuvsiz sinxron |

G1. Obsidian sessiya xulosasi 25-noyabr auditiga mos. Notion hubning yuqoridagi holat matni 18-noyabr tarixini, oxirgi sessiya esa 25-noyabr auditini ko‘rsatadi. Eski holatni saqlab, agent boshqaradigan yangilanadigan xulosa qo‘shish rejalangan.


## R vazifalari va P8 qabul holati

2026-11-27. **P7 ochiq.** Quyidagi jadval joriy holat uchun asosiy manba. [Progress](PROGRESS.md) dalillar tarixini, [Roadmap](ROADMAP.md) talab va bog‘liqliklarni saqlaydi.

| ID | Egasi | Holat | Dalil | Keyingi qadam |
| --- | --- | --- | --- | --- |
| R00 | Agent | Bajarilgan | [Toza lokal start](PROGRESS.md#stage-0) | Keyingi relizda shu tartibni qo‘llash |
| R01 | Agent | Bajarilgan | [Jurnal va brauzer sinovi](PROGRESS.md#stage-0) | O02 davomida admin oqimini kuzatish |
| R10 | Agent | Bajarilgan | [Refund chronology](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/19da345) | P8 reconciliationda tasdiqlangan tartibni qo‘llash |
| R11 | Agent | Bajarilgan | [Deduction reversal](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/d200e5e), [lokal restore](FINAL_REPORT.md) | R41 restore’da ledger tekshiruvini qo‘llash |
| R12 | Agent | Bajarilgan | [Superadmin MFA](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/f175b9a) | Stagingda MFA va recovery smoke |
| R13 | Agent | Lokal mezon bajarilgan | [Proxy va DB rollari](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/d1d82cf) | Tashqi muhitda R41 orqali tekshirish |
| R14 | Agent | Bajarilgan | [Coin retry va regressiyalar](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/41eacec) | Reliz smoke’da retry va snapshot chegaralarini saqlash |
| R20 | Agent | Sun’iy ma’lumotda bajarilgan | [Import implementatsiyasi](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/01303b0), [regressiyalar](../academics/test_student_import.py) | R42’da manba sxemasi va qoldiq siyosati |
| R21 / O02 | Agent (tayyorgarlik), admin (qabul) | Ochiq, mustaqil natija kutiladi | [Mashq](ADMIN_PRACTICE.md), [24-noyabr training dalili](#2026-11-24--o02-mustaqil-mashq-muhiti-tayyor) | 2-bosqich shablon va reset, so‘ng admin 1–5 mashqni mustaqil bajaradi |
| R30 | Agent | Bajarilgan | [View/service ajratilishi](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/f9f5633) | O02 topilmalarini R21 bo‘yicha kuzatish |
| R31 | Agent | Lokal mezon bajarilgan | [24-noyabr benchmark](PROGRESS.md#stage-3), [integrity o‘zgarishi](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/da3426e) | Tashqi staging quvvatini R41 doirasida o‘lchash |
| R40 | Agent | CI mezoni bajarilgan, D19 yopilgan | [Runtime skani](RUNTIME_PACKAGING.md) | Har relizda image skani |
| R41 | Agent (repo), Jasurbek (infratuzilma va qabul) | Repo asosi main’da, tashqi qabul ochiq | [Runbook](ops/RUNBOOK.md), [restore dalili](ops/DR_DRILL_2026-11-26.md), [PR #25](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/25) | Staging, alert yetkazilishi, offsite restore, retention va RPO/RTO |
| R42 | Jasurbek, vakolatli operator, admin | D24 bo‘yicha real import pauzada | [D17](DECISIONS.md#d17--exceldaftar-import-chegarasi-2026-11-23), [sun’iy import testi](../academics/test_student_import.py) | Egasi ko‘lamni ochgach mapping, qoldiq qarori, real dry-run va pilot |
| D19 / CVE-2025-47273 | Agent | Istisno yopilgan | [PR #21](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/21), [lokal dalil](RUNTIME_PACKAGING.md) | Har relizda skan |

P8ga o‘tish uchun mustaqil O02 natijasi, ishlaydigan tashqi staging va sinalgan alertlar, shifrlangan offsite nusxadan restore va yozilgan RPO/RTO, real import dry-run bo‘yicha nol reconciliation farqi hamda kelishilgan pilot guruhi va mezonlari kerak. Pilot yakunida egasi topshirishni yozma tasdiqlaydi.

## 2026-11-25 — 1-bosqich audit natijasi

[25-noyabr hisobotining](PROJECT_REPORT_2026-11-25.md) bazasi `327eb80`. Audit uchun lokal va GitHub `main` `5ccc67b`da tengligi tekshirildi. Oradagi diff faqat hujjatlar. [Hisobot bazasi CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45344056259) va [audit bazasi CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45560570070) success. Ikkala CI tekshiruvida 170 test, browser role smoke va image/advisory skani o‘tdi. Hujjat o‘zgarishlari [PR #9](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/9)da.

Lokal Docker build o‘tdi. Port ochilmagan yangi Docker tarmog‘ida PostgreSQL 18.7 bilan **170/170 test (35,292 s)**, Ruff, migration drift, `check --deploy --fail-level WARNING` va image’da D19 asserti o‘tdi. DB konteyneri to‘xtatildi, test bazasi saqlandi. Buyruqlar va tekshirilgan kod yo‘llari [sessiya jurnalida](SESSION_LOG.md#2026-11-25--1-bosqich-p8-tayyorgarlik-auditi).

### Nomuvofiqliklar va dalil chegaralari

- So‘rovdagi `STATUS_REPORT.md` repo ichida shu nomda topilmadi. 25-noyabr hisoboti `docs/PROJECT_REPORT_2026-11-25.md` nomi bilan saqlangan. Undagi `327eb80` tarixiy baza, joriy main `5ccc67b`.
- 23-noyabr bo‘limlari R31/R40ni ochiq ko‘rsatadi. 24-noyabr dalillari R31 lokal mezonini va R40 ning D19 istisnosi bilan CI mezonini yopadi. R31ning 1 422,31 ms hisobot p95 va 638,33 ms coin p95 qiymatlari tarixiy o‘lchov. Auditda yuklama qayta o‘lchanmadi. [Progress](PROGRESS.md#stage-3) · [Skan dalili](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45334594884)
- Hisobot CSRF va coin retry brauzer dalillarini jamlaydi. GitHub browser smoke uch rolning loginini hamda to‘rtta GET manzilini tekshiradi. CSRF va coin retry uchun alohida P7 lokal dalillari bor. [CI smoke](../scripts/verify_ci_browser.py) · [P7 tekshiruvi](P7_VERIFICATION.md) · [R14 dalili](PROGRESS.md#stage-1)
- Eski roadmap R30 uchun R21ni dependency ko‘rsatgan. R30 refaktori va uning regressiya tekshiruvlari R21 ochiq paytda bajarilgan. R21 mustaqil qabul sharti P8 gate’da saqlanadi. [Roadmap](ROADMAP.md) · [R30 commit](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/f9f5633)
- R41da live/readiness va lokal TLS, DB rollari, restore hamda rollback dalili bor. Repoda production compose yoki deploy workflow, tashqi alert va offsite restore dalili topilmadi. 7,6 s lokal restore va tekshiruv vaqti. [Health kod](../accounts/views.py) · [Lokal Compose](../compose.yaml) · [Lokal dalil](FINAL_REPORT.md)
- R42 import preview va `--apply` mavjud o‘quvchi qarz/avansini ledger bilan solishtiradi. Yangi yozuv uchun noldan farqli qoldiq rad etiladi. Haqiqiy ustun mappingi va qoldiq kiritish siyosati ochiq. [Import kodi](../academics/management/commands/import_students.py) · [D17](DECISIONS.md#d17--exceldaftar-import-chegarasi-2026-11-23)
- O02 uchun 24-noyabr training tekshiruvi va besh mashq yo‘riqnomasi mavjud. Mustaqil admin natijasi qayd qilinmagan. Auditda training DB qayta ishlatilmadi. [Admin mashqi](ADMIN_PRACTICE.md)

### Qarorlar

- R21 — mustaqil mashqni bajaradigan admin va mashq vaqti.
- R41 — hosting, domen, offsite provayder va retention, alert oluvchisi, GitHub production tasdiqlovchisi hamda qabul qilinadigan RPO/RTO.
- R42 — shaxsiy ma’lumotsiz ustun sxemasi va kesish sanasi, qarz/avans ochilish siyosati, pilot guruhi, muddat va qabul mezonlari.
- D19 — agar yangilash bilan istisnoni olib tashlab bo‘lmasa, qayta ko‘rish sanasi va reliz qarori.

### Qo‘lda bajariladigan ishlar

- Admin sun’iy trainingda besh mashqni mustaqil bajaradi va natijasini qayd qiladi.
- Jasurbek server, DNS/domen, offsite bucket, xizmat ruxsatlari va alert oluvchilarini tayyorlaydi. Vakolatli operator staging va offsite restore qabul dalilini beradi.
- Jasurbek tayinlagan operator real dry-run va reconciliationni nazorat ostida bajaradi. Jasurbek pilot guruhini hamda yakuniy topshirishni tasdiqlaydi.

## 2026-11-25 — Umumiy holat hisoboti

[Bajarilgan ishlar va joriy bosqich hisoboti](PROJECT_REPORT_2026-11-25.md) tayyorlandi. Hisobot bazasi `327eb80`, lokal va GitHub main teng, shu commitning CI 45344056259 natijasi success. 14 audit vazifasidan 11 tasi bajarilgan; R21/O02, R41 va R42 ochiq. Ushbu sessiyada ilova kodi o‘zgarmadi, oldingi test dalillari sanasi bilan keltirildi. Keyingi qadam — mustaqil admin mashqi.

## 2026-11-24 — O02 mustaqil mashq muhiti tayyor

Mavjud localhost:8001 training alohida bazasi tekshirildi, training-admin faol va parol almashtirish talabi yo‘q. Joriy Docker image bilan accounts.0002 migratsiyasi qo‘llandi va training qayta ishga tushdi. Ready/login 200, Django check va ledger integrity (41 jadval) PASS. ADMIN_PRACTICE amaldagi coin tugmasi va davomatni almashtirishga moslandi. O02 hali foydalanuvchi natijasini kutmoqda.

2026-11-24 yakuniy dalil — [GitHub CI 45334594884](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45334594884) completed/success. R31 va R40 yopildi. 170 lokal test, hosted test/browser va dependency/image scan o‘tdi.

## 2026-11-24 — R31 yuklama mezoni bajarildi, image skani tuzatildi

Container pip 26.3ga yangilandi. CI oldingi beshta High topilmadan to‘rttasi yo‘qolganini tasdiqladi. Qolgan setuptools CVE uchun D19 bo‘yicha muddatli istisno va zaif modul yo‘qligi asserti qo‘shildi. Kod commitlari `75f2f0a` va `da3426e`.

Integrity hisoblari guruhlanib, query soni yozuvlarga mutanosib o‘sishi cheklandi. Lokal build, Ruff, migratsiya/deploy va 170/170 test o‘tdi. 20 parallel HTTPS profilida report p95 1,422 s, coin yozuvi 0,638 s; integrity 59 query va 0,519 s. Yangilangan GitHub CI natijasi PROGRESSda qayd etiladi. O02, tashqi stage va production pilot ochiq.

## 2026-11-23 — Avtonom sessiya yakuni

14 ta roadmap bandining 9 tasi bajarildi. R21, R31, R40, R41 va R42 to‘siqlari ochiq. Tekshirilgan kod `main`ga yuborildi. Yakuniy lokal build, Ruff, migratsiya mosligi, deploy check va PostgreSQL 169/169 o‘tdi. Edge rol chegaralari va ayni coin kaliti bilan retry tasdiqlandi. Lokal restore 41 mos fingerprint, MFA login va ikki image’da readiness/login HTTP 200 qaytardi.

Production uchun O02 mustaqil admin mashqi, yuklama mezoni, image skani, tashqi staging va offsite restore kerak. [Yakuniy hisobot](FINAL_REPORT.md) · [Progress](PROGRESS.md)

## 2026-11-22 — R01 tugadi: jurnal tugmasi va test moslandi

Joriy jurnal dizaynidagi `Coin` tugmasining accessible nomi `Coin berish`. Django testi shu tugmani dars bo‘lmagan oyda ham tekshiradi. Edge sinovi 0 qiymat rad etilishi, tugma holati, belgilar saqlanishi, coin berish/ayirish, davomatni bekor qilish, touch va begona guruh 404 natijasini tekshirdi. 320, 390, 768 va 1440 px tekshiruvlari o‘tdi.

Alohida sun’iy PostgreSQL 18.7 muhitida Docker build, migratsiya va 154/154 test o‘tdi. Ruff, migration drift, deploy check va JS sintaksisi o‘tdi. Sinov bazasi `ca19f7f` va ishchi nusxadagi to‘rtta R01 fayli. Yangi commit/PR yo‘q. [Stage 0 yopildi](PROGRESS.md#stage-0). Keyingi vazifa R10, refundning orqaga sanalishi bo‘yicha siyosat Stage 1da aniqlanadi.

## 2026-11-22 — R00 tugadi: Docker orqali lokal ishga tushirish

[README](../README.md#lokal-ishga-tushirish-powershell-va-docker) va [operatsiyalar](OPERATIONS.md#lokal-ishga-tushirish) yo‘riqnomalari yangilandi. Toza `ca19f7f` Git nusxasi, alohida Compose loyihasi va yangi PostgreSQL 18.7 volume bilan build, static yig‘ish, migrate, interaktiv superadmin yaratish va Gunicorn smoke o‘tdi. Live, ready, login va CSS 200, 154/154 test, lint, migration drift va deploy check o‘tdi. Paket o‘rnatish qatlami Docker keshidan olindi.

R00 [bajarildi](PROGRESS.md#stage-0). Uchta avvalgi lokal jurnal fayli va ulardagi test nomi farqi R01 doirasida ochiq. Yangi commit/PR yo‘q. Keyingi vazifa R01.

## 2026-11-22 — Topshirib olish auditi va tasdiq uchun reja

GitHub `main` bilan teng `ca19f7f` holati hamda uchta avvaldan tahrirlangan ishchi fayl alohida tekshirildi. Windowsda dependency o‘rnatildi, Application Control psycopg DLLni blokladi. Docker build, Gunicorn HTTP smoke, migratsiya, Ruff va deploy check o‘tdi. Toza `HEAD` 154/154, ishchi nusxa 153/154. Jurnal tugmasi matni bo‘yicha bitta test yiqildi. Sun’iy bazada refund sanasi bilan allocation tartibi nomuvofiqligi va deduction reversal uchun yolg‘on integrity xatosi tasdiqlandi.

[Audit](AUDIT.md) bahosi 62/100. [Roadmap](ROADMAP.md) va [checklist](PROGRESS.md) yozildi. Yangi commit yoki PR ochilmadi. O02, production konfiguratsiyasi va haqiqiy import ochiq. Keyingi qadam — reja tasdig‘idan so‘ng R00.

## 2026-11-20 — O‘qituvchi coin ayirishi

D14 bo‘yicha o‘qituvchi faol guruhidagi faol o‘quvchining hamyonidan sabab bilan coin ayira oladi. Balansdan ortiq ayirish rad etiladi. Amal audit va coin tarixida saqlanadi, administrator xato ayirishni qaytara oladi. 154 PostgreSQL testi va Edge’da jurnaldan qo‘shish, ayirish va tarix sinovi o‘tdi. Migratsiya ikkala lokal bazaga qo‘llandi. Kod `591a648`.

## 2026-11-20 — Jurnalda coin kiritish ko‘rinishi

Coin miqdori 18 px, bugungi va jami hisoblar 16 px. Miqdor maydoni va tugma 44 px balandlikda, ustunlar sarlavhalar bilan tekis. Keng ekranda darsni markazlash o‘ngdagi qotirilgan coin ustunini hisobga oladi. Edge’da 5 coin haqiqiy saqlandi va maket 320, 390, 768, 1440 px da tekshirildi. 152 PostgreSQL testi, Ruff va JS sintaksisi o‘tdi. Kod `2505799`.

## 2026-11-20 — Guruh va davomat jurnali yangilanishlari GitHub main’da

[D13](DECISIONS.md#d13--guruh-ochishda-dars-kunlari-2026-11-20) bo‘yicha yangi guruhga kamida bitta dars kuni kiritiladi. Oylik jurnal faqat dars sanalarini ko‘rsatadi va joriy oyda bugungi yoki eng yaqin navbatdagi darsni ochadi. Asosiy kod `ebddc7e`, jurnal kodi `813e064`. 152 PostgreSQL testi, Edge’dagi guruh yaratish va jadvalga o‘tish, Ruff va migratsiya tekshiruvi lokalda o‘tdi. Migratsiya asosiy lokal va training bazalariga qo‘llangan. O02 mustaqil admin mashqi ochiq.

## 2026-11-20 — Guruh yaratishda dars kunlari majburiy

Yangi guruhni saqlash uchun kamida bitta dars kuni tanlanadi. Guruhdan haftalik jadval ochilganda tanlangan kunlar oldindan belgilanadi. Avvalgi guruhlar va darslar migratsiyada saqlandi. 152 PostgreSQL testi, Edge’dagi admin va teacher oqimi, Ruff hamda migratsiya tekshiruvi o‘tdi. Migratsiya ikkala lokal muhitga qo‘llandi. Kod `ebddc7e`, lokal.

## 2026-11-20 — Oylik jurnalda faqat dars sanalari

Tanlangan oyda o‘tilgan va rejalashtirilgan dars sanalari ko‘rinadi. Bir kundagi darslar bitta ustunda turadi. Joriy oy bugungi darsga ochiladi. Bugun dars bo‘lmasa shu oy ichidagi navbatdagi yoki oxirgi dars ko‘rinadi. 151 PostgreSQL testi, Edge brauzer sinovi, Ruff, JS sintaksisi va migratsiya tekshiruvi o‘tdi. Lokal kod `813e064`.

## 2026-11-20 — Jurnal bugungi sanadan ochiladi

Joriy oy ochilganda va yangilanganda bugungi sana ism ustunidan keyingi ko‘rinadigan maydonning o‘rtasiga keladi. Oy boshi va oxirida holat jadval chetiga moslashadi. Edge’da 320, 390, 768 va 1440 px da ochish, yangilash va bugungi sanaga qaytish tekshirildi. Oy chetlari alohida brauzer sinovidan o‘tdi. Kod `8056c34`, lokal.

## 2026-11-20 — To‘liq oylik jurnal va davomatni bekor qilish

O‘qituvchi jurnalida oyning barcha haqiqiy sanalari va hafta kunlari chiqadi. Jadvaldagi darslar o‘z sanasi ustunida vaqt bilan ko‘rsatiladi. O‘tgan davomat o‘qish uchun ko‘rinadi, xonani kengaytirish o‘rniga jurnal ichidan yon tomonga suriladi. Pastdagi Yaqin darslar bloki olib tashlandi.

Belgilangan katak yashil Keldi yoki qizil Kelmadi ko‘rsatadi. Shu dars kuni o‘qituvchi belgini bekor qilib, qayta belgilaydi. Kursor/klaviatura fokusi va sensor ekrani tekshirildi. O‘tgan darsni admin sabab bilan tuzatadi.

150 PostgreSQL testi, Ruff, JS, migratsiya drift va Edge 320/390/768/1440 px sinovlari o‘tdi. Asosiy va training lokal muhitlari yangilandi. Kod `200a3a7022aceb1548e8e4a86f817b88bcd570d5`, lokal.

## 2026-11-20 — Kelgusi darslar jurnali lokal namoyishi

Trainingda sun’iy guruhga avval uchta dars tuzildi, keyin ikkinchi o‘quvchi biriktirildi. Yangi o‘quvchining 20-noyabr katagi bo‘sh qoldi, 21 va 22-noyabr kataklari ro‘yxatga kirdi. Brauzerda avvaldan biriktirilgan o‘quvchining bugungi davomati Kelmadi → Keldi qilib o‘zgartirildi va sahifa yangilanganda Keldi turdi. Training jurnali ochiq qoldirildi. Ilova kodi `df8852f`; demo faqat sun’iy bazada bajarildi.

## 2026-11-20 — Arxitektura ko‘rigi va kelgusi dars ro‘yxati

[Amaldagi arxitektura](ARCHITECTURE_CURRENT.md) kod bilan qayta solishtirildi. Oldindan tuzilgan dars jurnali yangi a’zolikni olmasligi tuzatildi. Qo‘shish va davrni qisqartirish kelgusi rejalashtirilgan darslarda a’zolik bilan bir tranzaksiyada ishlaydi. Bugungi va tarixiy ro‘yxatlar hamda kiritilgan natijalar saqlanadi.

148 PostgreSQL testi, Ruff, migratsiya drift va 53 ta havola tekshiruvi o‘tdi. Asosiy lokal bazada kelgusi dars ro‘yxatlarida nomuvofiqlik topilmadi. Training bazasidagi uchta yetishmagan satr audit bilan tiklandi. Ikkala lokal muhit readiness qaytardi. Kod `17bc131cf9badf5deb5635aa5ace7a094dce3341` GitHub `main`ga yuborildi. Lokal asosiy va training konteynerlaridagi dars ro‘yxati servisi repodagi nusxaga tengligi tekshirildi.

Bugungi darsga kech biriktirish, teacher almashishi va production vakolatlari bo‘yicha qarorlar arxitektura hujjatida ochiq qolgan. O02 mustaqil mashqi ochiq.

## 2026-11-20 — Amaldagi arxitektura xaritasi

[ARCHITECTURE_CURRENT.md](ARCHITECTURE_CURRENT.md) `fc4a5c7` holatidagi amaldagi kod asosida yozildi va README orqali ochiladi. Unda modullar, ruxsatlar, 37 ta model, asosiy ma’lumot oqimlari, joriy muhitlar va takomillashtirish uchun ochiq qarorlar bor.

50 ta Markdown havola, 37 ta model nomi, 9 bo‘lim, 2 diagramma bloki va README havolasi tekshirildi. Hujjat commit `0d394c57cf3ad37348a2f5a53eeb9205d3a52a73`da lokal saqlandi. O02, production va haqiqiy import ochiq.

## 2026-11-20 — Jurnal va davomat soddalashtirildi

Foydalanuvchi nazoratga mos jurnal so‘radi. Dars mavzusi havolalari va bo‘limi olib tashlandi. Bugungi katakda ikkita amal bor: Keldi va Kelmadi. Belgilanmagan katak yozuv kiritilishini kutadi. Teacher shu kunning o‘zida ikkala holat orasida o‘zgartira oladi.

Oldingi Kechikdi yozuvi Keldi, Sababli yozuvi Kelmadi sifatida ko‘rsatiladi va joriy hisobotda shu tarzda sanaladi. Asl davomat, mavzu ma’lumotlari, audit va saqlangan hisobot nusxalari saqlandi. Migratsiya talab qilinmadi.

146 PostgreSQL testi, Ruff, JS sintaksisi, migratsiya drift va Edge teacher/admin/superadmin oqimlari o‘tdi. Edge’da 320/390/768/1440 px ko‘rildi. Lokal asosiy va training muhitlari tayyor. Kod `90cae7dac3fdf9a5d964a88ac4a3e09152ed6ee4`. O02 mustaqil admin mashqi ochiq.

## 2026-11-20 — Darslarni sana va xona bo‘yicha topish

Modme’da ochiq hisobdagi xona jadvali ko‘rildi. [O‘zgarishlar ro‘yxatiga](MODME_IMPROVEMENTS.md) 11-band qo‘shildi. Sarhad’ning **Darslar va davomat** sahifasida sana va xona birga tanlanadi. O‘qituvchi uchun variantlar va natijalar o‘ziga ko‘rinadigan darslardan olinadi.

144 PostgreSQL testi, Ruff, migratsiya drift va Edge’da admin/teacher 320/390/768/1440 px tekshiruvlari o‘tdi. Training yangilandi. Kod `1fceb6583b838840601bf89cd204fe58a08e6e03`. Migratsiya kerak emas.

Modme’ning boshqaruv menyulari ochilgan hisobda ko‘rinmadi. O02 mustaqil admin mashqi hali ochiq.

## 2026-11-20 — O02 mashqiga tayyorgarlik

[Admin qo‘llanmasi](ADMIN_PRACTICE.md) treningdagi takroriy urinishlar uchun yangilandi. Urinish nomlari ajratiladi, majburiy maydonlar ko‘rsatildi va hisobotda boshlang‘ich qiymatlarga nisbatan farq tekshiriladi.

`2241e8b` kodi bilan 143 PostgreSQL testi o‘tdi. Edge’da yangi guruhni sozlash, o‘qituvchi jurnali, admin va superadmin guruh ekrani 320/390/768/1440 px kengliklarda o‘tdi. Training bazasida to‘lov, qaytarish, sovg‘a, maosh, hisobot va CSV bo‘yicha xizmatlar zanjiri sinovdan o‘tdi. Qarz 50 000, coin 100, sovg‘a qoldig‘i 1, to‘lanmagan maosh ulushi 20 000 va sof pul harakati farqi +290 000 chiqdi. Ushbu hisob-kitob sinovi bitta rollback tranzaksiyasida bajarildi.

Training `127.0.0.1:8001` tayyor. O02 uchun haqiqiy adminning yordamsiz mashqi qolgan. Modme kirish sahifasida, boshqaruv kabineti kuzatilmadi.

## 2026-11-19 — Modme asosidagi o‘zgarishlar main tarmog‘ida

[1–10-bandlar](MODME_IMPROVEMENTS.md) [PR #8](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/8) orqali GitHub `main`ga qo‘shildi. Merge commiti `b2e2057e41336522ea81bccf553950e26012aa55`. Lokal `main` yangilandi. Merge daraxti CI’dan o‘tgan PR daraxti bilan teng.

[GitHub CI 44537612999](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/44537612999) o‘tdi. Asosiy lokal bazadan zaxira olindi, yangi bazaga tiklandi va migratsiya sinovidan o‘tdi. So‘ng asosiy lokal bazaga 0006 migratsiyasi qo‘llandi. Migratsiya tekshiruvi va ledger yaxlitligi o‘tdi. Lokal `127.0.0.1:8000` da demo teacher kirishi, jurnal va to‘rtta o‘quv bo‘limi 390/1440 px da ochildi. Teacher uchun moliya va hisobot so‘rovlari 403 qaytardi.

O02, real import va production ochiq. Modme boshqaruv kabineti kuzatilmagan.

## 2026-11-19 — Dars mavzulari, baholar, materiallar va imtihonlar

[Modme kuzatuvi ro‘yxatidagi](MODME_IMPROVEMENTS.md) 7–10-bandlar bajarildi. O‘qituvchi o‘z faol guruhidagi darslarga mavzu qo‘yadi, dars ro‘yxati bo‘yicha baho va imtihon natijalarini alohida yuritadi, onlayn dars yoki material havolasini qo‘shadi, tahrirlaydi va arxivlaydi. Baholash 0–100 ball, bir darsga bitta imtihon.

143 PostgreSQL testi, Ruff, migratsiya drift va Edge mobil/desktop tekshiruvlari o‘tdi. Training bazasida 0006 migratsiyasi qo‘llandi. Kod `158c0616c2056d2307704fdbc0f155ce21301114`, lokal. Yangi PR yo‘q.

Modme o‘qituvchi kabineti asosidagi 1–10-bandlar yopildi. Modme boshqaruv bo‘limlari kuzatilmagan. Sarhad O02, real import va production ochiq.

## 2026-11-19 — O‘qituvchi guruhlari asosiy menyuda

Modme’dagi to‘rtta biriktirilgan guruh jurnali solishtirildi. [Yagona ro‘yxatdagi](MODME_IMPROVEMENTS.md) 6-band bajarildi. Sarhad’da faol biriktirilgan guruhlar desktop va mobil menyudan ochiladi. Joriy guruh ajratiladi, jurnalda tanlangan oy saqlanadi.

140 PostgreSQL testi, Ruff, git diff va Edge desktop/mobil tekshiruvlari o‘tdi. Begona guruh menyuda chiqmaydi va uning jurnaliga so‘rov 404 qaytaradi. Lokal training yangilandi. Kod `b6c6862b5d09b4c17e54308757d433a397e22d7f` lokal, yangi PR yo‘q.

Dars mavzulari, baholar, materiallar va imtihonlar uchun Sarhad talablari ochiq. Modme boshqaruv oqimlari tegishli ruxsatli kabinetda ko‘rilishi kerak.

## 2026-11-19 — Front G 3 kuzatuvi va bevosita davomat tanlovi

Modme chap menyusidan Front G 3 ochildi. Jurnal, ro‘yxat va uch qo‘shimcha yorliq faqat ko‘rib chiqildi. [Yagona o‘zgarishlar ro‘yxati](MODME_IMPROVEMENTS.md) bo‘yicha 4–5-bandlar bajarildi. Sarhad’da bugungi katakda Keldi, Kelmadi va belgini olib tashlash amallari bor. Guruh almashtirilganda tanlangan oy saqlanadi.

140 PostgreSQL testi, Ruff, JS sintaksisi va Edge 320/390/768/1440 px tekshiruvlari PASS. Lokal training yangilandi. Commit `a894e760fbe13b92ec673d8c646bbc6dce6e5671`, branch `codex/teacher-workspace-ux`. Yangi PR yo‘q.

Baholar, onlayn materiallar va imtihonlar bo‘yicha Sarhad talablari ochiq. Modme boshqaruv oqimlari uchun tegishli ruxsatli kabinet kerak. Sarhad O02, real import va production ishlari davomida qoladi.

## 2026-11-19 — Modme kuzatuvi va jurnal navigatsiyasi

[Yagona o‘zgarishlar ro‘yxati](MODME_IMPROVEMENTS.md) yaratildi. Uch band ketma-ket bajarildi. O‘qituvchi bosh sahifadan jurnalni ochadi, bugungi dars ustuniga sakraydi va jurnaldan o‘z guruhining oylik coin reytingiga o‘tadi.

140 PostgreSQL testi, Ruff, JS sintaksisi va Edge 320/390/768/1100/1440 px tekshiruvlari PASS. Lokal training yangilandi. Kod commiti `0d341dd04a0ccfe251eb33378914b9e23fb9bad9`, branch `codex/teacher-workspace-ux`. Yangi PR yo‘q.

Ochiq qism — Modme admin, o‘quvchilarni boshqarish, to‘lov va hisobot ish oqimlari. Ular kuzatilgach, o‘sha ro‘yxatga keyingi bandlar qo‘shiladi. Sarhad LC’ning O02, real import va production ishlari ochiq.

## 2026-11-19 — Suriladigan oylik teacher jurnali

Teacher jurnali ixchamlashtirildi. Oy darslari ustunlari ikki tomonga suriladi, keng ekranda ism va coin qismi joyida qoladi. Eski roster tarixi saqlanadi.

Foydalanuvchi oylik sanalar real jadvalga mos chiqishini va Modme misolidagi surish qulayligini Sarhad UI uchun so‘radi.

139 PostgreSQL testi PASS. Edge 320/390/768/1440 va 1100 px oqimlari, ikki tomonga surish, sana ustunlari faqat seshanba/payshanba/shanba, kelasi oy read-only, sababsiz coin PASS. Training ledger 39 jadval PASS. Demo darslari oylar bo‘yicha 5, 14 va 8, amaldagi jadval servisi orqali.

Real import va production hali ochiq. Eski demo qisqa jadval bilan saqlandi. Yangi haftalik namuna faqat trainingga qo‘shildi.

preview-teacher hisobida Jurnal sinovi guruhini ochib keyingi oy ustunlarini ko‘rib chiqish. Shu bo‘limdagi fikrlar yopilgach keyingi modulga o‘tish.

061d8ae86fbe08362caca522940b909974fac1b4 lokal. Yangi PR yo‘q.


## 2026-11-19 — baza va sanalar auditi

Uch lokal bazada sana/schema/ledger read-only auditi PASS; jurnal sanalari DB bilan aynan mos; source backup39 jadval bilan yangi bazaga tiklandi. Production blockers aniqlandi va sinov muhiti banneri qo‘shildi.

Sabab: user real foydalanish uchun baza va sanalarni to‘liq tekshirishni so‘radi. Batafsil docs/DATABASE_AUDIT.md.

Commit: e87eca9be969b9732e5cf11535baa782bfb3cef2, lokal codex/teacher-workspace-ux; PR/push yo‘q.

Tekshiruv: 138 PostgreSQL testi30.934s; accounts/workspace25; register4 viewport; DB/UI4 sana teng; uch bazada integrity/migration/constraint PASS; source restore39 model, login/migration PASS25.945s; deploy/lint/drift PASS.

To‘siq: Productionga tayyor emas: runtime superuser, training/source DEBUG, offsite avtomatik backup yo‘q, bo‘sh kontaktlar, real import va O02/P7/P8 pending. Stage eski image bilan bench; yangilanmadi.

Keyingi: Production uchun cheklangan runtime rol/config, hosting/backup qarorlari, real jadval/o‘quvchilar va kontaktlarni tayyorlash; O02 acceptance. Training bazasini production deb ishlatmaslik.


## 2026-11-19 — O02 qo‘llanmasi va coin ekrani

Coin ekrani hozirgi formaga moslandi. [O02 qo‘llanmasi](ADMIN_PRACTICE.md) darsdan oldin coin berish va oylik jurnalda bugungi davomatni belgilash qadamlarini ko‘rsatadi.

Lokal commit `975912e`, branch `codex/teacher-workspace-ux`. Training kirish sahifasi HTTP 200. Birinchi test yurishi umumiy `test_sarhad` bazasiga parallel kirish bilan to‘qnashdi. Unikal test bazasida takroriy yurish 138/138 PASS. O02 mustaqil mashqi va tashqi staging ochiq.

## 2026-11-18 — sababsiz coin berish

Coin berishda sabab maydoni va majburiyligi olib tashlandi; teacher faqat miqdor bilan award qiladi.

Sabab: user aniq tuzatishi. Award formda sabab yo‘q; service bo‘sh sababni qabul qiladi, muallif/vaqt/miqdor/audit/idempotency saqlanadi. Reversal va moliyaviy tuzatish sabablari o‘z talablarida qoladi.

Commit: e1b4144d12354b0bc2fdf25218b43e4a6f0ab992 (lokal), codex/teacher-workspace-ux; yangi PR/push yo‘q.

Tekshiruv: 138 PostgreSQL testi 20.667s PASS; yakuniy 27 coin/workspace testi 3.158s PASS; register va teacher6 Edge E2E PASS, sababsiz award va idempotent replay tekshirildi; lint/diff PASS.

To‘siq: O02/P7 pending, production yo‘q. Keyingi: teacher sahifasini refresh qilib miqdor bilan coin beradi.


## 2026-11-18 — teacher oylik davomat jurnali

Teacher guruhi oy sanalari ustunli jurnalga o‘tkazildi: ism ostida doimiy ota-ona kontakti, yashil/qizil davomat tugmalari va bitta satrda bugungi/jami coin hamda miqdor-sabab bilan inline award.

Sabab: user reference rasmini aniqlashtirib, sana ustunlari, ochiq raqam va coins bir satrda bo‘lishini so‘radi. Dizayn Sarhad brendi bilan mustaqil. Teacher faqat Toshkent bugungi dars rosteri katagini saqlaydi; server ChoiceField + mavjud authorization/transaction/version/audit servisi ishlaydi. Boshqa sanalar o‘qish uchun. Coin idempotency, scope va sabab saqlandi.

Commit: 9737729abf74552cd1026e7d0e79fd1fe7263530; codex/teacher-workspace-ux, lokal commit; yangi PR yo‘q.

Tekshiruv: 138 PostgreSQL testi 20.474s PASS; ruff/diff check PASS. Edge register E2E: cell autosave/readback, bugungi/jami coin +3, kontakt ochiq, eski oy read-only va coin mavjud, foreign404, 320/390/768/1440 ichki scroll va sahifada overflow yo‘q. Teacher6 sahifa va admin/superadmin regression PASS. Desktop/mobile screenshot ko‘rib chiqildi. Faqat sun’iy training.

To‘siq: O02/P7 pending; production/real import yo‘q. Faqat training yangilandi; stage o‘zgarmadi. Remote push/PR/CI bajarilmadi.

Keyingi: User teacher guruh ekranini refresh qilib oylik jurnal/davomat/coin oqimiga feedback beradi; O02 mustaqil admin mashqi hali qolgan.


## 2026-11-18 — teacher kundalik qulayligi

O‘qituvchi guruhlari kartasida bugungi dars, xona va o‘quvchilar soni; kundalik ekranda katta davomat tugmalari, Barchasi keldi, qidiruv, belgilanganlar soni va coin 1/5/10 tez tanlovi qo‘shildi.

Sabab: foydalanuvchi reference qulayligi asosida mustaqil Sarhad dizaynini so‘radi. No-JS select/POST, sabab, idempotency va server authorization saqlandi; moliya projectionga qo‘shilmadi.

Commit: ce2687de26f63cbad17293feb1c4f22e56f25826; codex/teacher-workspace-ux, lokal commit, yangi PR yo‘q.

Tekshiruv: 136 PostgreSQL testi 21.403s PASS; ruff va diff check PASS. Teacher workspace va teacher6 sahifa Edge E2E PASS: 320/390/768/1440, coin saqlashda yo‘qlama tanlovi saqlanadi, bugun save, kecha/ertaga read-only, finance403/begona404. Mobil screenshot ko‘rib chiqildi. Faqat sun’iy training.

To‘siq: O02/P7 hali pending; production/real import yo‘q. Windows psycopg DLL policy sabab backend testlari Dockerda bajarildi. Remote push/PR/CI bu sessiyada bajarilmadi.

Keyingi: Training http://127.0.0.1:8001/ da teacher guruhlaridan yangilangan oqimni ko‘rish va feedback; O02 mustaqil admin mashqi.


## 2026-11-18 — main integratsiyasi

Foydalanuvchining aniq so‘rovi bilan barcha accumulated P1–P7 kodlari PR#7 orqali main ga merge qilindi. Merge9c17641be9daabfb12b986e119bbd074b0c99a8f, sourcec99d5db4dac0f74d53bfc041eddd9b82c9c5d9c4. Oddiy merge commit ishlatildi:41 source commit/author tarixi saqlandi. PR#1 GitHub tomonidan merged deb yopildi; PR#2–6 superseded sifatida yopildi, har birining head ancestry main ichida tekshirildi. Lokal branch endi main. Branchlar o‘chirilmagan.

Source head CI44290273462 completed/success; avvalgi136 test va management/teacher/group responsive E2E PASS. Merge natijasi API merged=true va origin/main SHA bilan tekshirildi. Main merge CI44295221281 push completed/success; checkpointcc4ccb50ed8192a4ab4a3b7c66cfa955d16a896c CI44295382307 push completed/success. Merge production deploy yoki O02/P7 completion emas. Keyingi: main branchdan UI/UX feedback va O02 yordamsiz mashqdan davom.

## 2026-11-18 — admin/superadmin kundalik guruh ekrani

Admin va superadmin guruhida Davomat va coin asosiy bo‘limi: bugungi dars tanlash, yo‘qlama, har o‘quvchi hamyoni va inline coin. Uchta tab saqlandi; student edit/coin correction ochiladigan Tahrirlashda, tarif va enrollment yakunlash O‘quvchilarni boshqarishda. Guruh sozlamalari/jadval/tarix avvalgi vakolatlari bilan saqlandi. Bo‘sh coin kategoriyasi yashirildi. Shared kundalik template teacher bilan bir xil oqimni beradi, ammo management endpoint teacherga GET/POST403. Admin davomat sababi majburiy; oldingi darsni sababli tahrirlash mavjud audited endpoint orqali. Coin transaction/audit/idempotency saqlandi, AJAX saqlanmagan yo‘qlamani yo‘qotmaydi.

136 PostgreSQL testi22.140s, lint/drift/deploy PASS. Admin/superadmin attendance sababli save, missing reason400, coin idempotent replay, wrong-group/future/inactive/teacher deny va past correction regression PASS. Management browser inline attendance/coin/unsaved choices/edit-tariff-history, superadmin page va 320/390/768/1440 expanded controls PASS; group setup E2E4 states x4 viewports va teacher workspace regression PASS. Synthetic training only. Training/stage yangilandi, migration yo‘q. [Yo‘riqnoma](MANAGEMENT_WORKSPACE.md). Mavjud draft PR#7/baseP6, kod ec4f633f36f5d59fa4f0c5208ec3ba348bcc3aab push; CI44290002180 completed/success. O02/P7 pending. Keyingi: user admin yoki superadmin guruh ekranini refresh qilib tekshiradi.

## 2026-11-18 — teacher davomat va coin bir joyda

Teacher guruh ekranida o‘z guruhlari orasida almashish, bugungi dars tanlash, har o‘quvchi yonida davomat/coin qoldig‘i/bugun teacher bergan coin va inline award bor. Parent kontakt ochiladigan oddiy matn, tel tugmasi yo‘q. Coin AJAX faqat coin qismini yangilaydi, saqlanmagan davomat tanlovi yo‘qolmaydi; no-JS oddiy POST fallback bor. Har ikki yozish mavjud transaction/audit/idempotency/authorization servislaridan foydalanadi. Coin dars sanasiga bog‘lanmagan. Tarix alohida ko‘rish uchun mavjud; finance/payroll chiqmaydi.

133 PostgreSQL testi20.241s PASS; lint/drift/deploy PASS. Teacher workspace inline attendance/coin3/history/unsaved attendance preservation, parent contact va 320/390/768/1440 layout PASS; teacher6 sahifa regression va parent contacts regression PASS. Faqat synthetic training yozuvlari. Migration yo‘q. Training/stage yangilandi. [Batafsil](TEACHER_WORKSPACE.md). Mavjud draft PR#7/baseP6; kod5820dbb1027ee4258eca65f905adfafb09659c44 push, CI44287710472 completed/success. O02/P7 pending. Keyingi: teacher guruh ekranini refresh qilib feedback.

## 2026-11-18 — haftada bir nechta dars kuni

2026-11-18 — Haftalik jadvalda bir nechta kun: checkboxlar, Dush/Chor/Jum va Sesh/Pay/Shan tanlovlari, inclusive oxirgi sana izohi va darslar soni preview. Bir kun band bo‘lsa barcha tanlangan kunlar atomik rollback; eski jadval almashtirish bir hafta kuni uchun qoladi. Guruh oxirgi sanada yopilmaydi. Training/stage yangilandi, mavjud user ma’lumotlari saqlandi. 130 PostgreSQL testi21.450s, lint/drift/deploy va synthetic group E2E/6 dars/320-390-768-1440/JS/overflow PASS. Migration kerak emas. O02 guided mashq davomida, yordamsiz acceptance pending; P7 yopilmadi. Keyingi: user formani refresh qilib uch kunni belgilaydi, sana oralig‘i va vaqtni tekshirib saqlaydi. Kod 1f3212650002fff35f5acefd09a6c0f9a10d5d1a push; GitHub CI44284810693 completed/success; PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/7 draft/baseP6.

## 2026-11-18 — D11 ota-ona kontakti

User talabi: ota yoki ona telefoni va kontakt egasining ism-familiyasi majburiy; shu ma’lumot o‘z guruhidagi teacherga ham oddiy matn ko‘rinadi. Qo‘ng‘iroq tugmasi yo‘q. Student o‘z telefoni/izohi/finance va begona contactlar teacherga ochilmaydi.

Migration0005 main/training/benchga qo‘llandi. Eski kontaktlar/yozuvlar saqlandi, fake backfill qilinmadi; legacy yetishmayotgan kontakt yangi enrollmentdan oldin to‘ldiriladi. Admin uchun completion/edit→guruhga qaytish yo‘li bor. Teacherga legacy freeform noto‘g‘ri raqam qiymati uzatilmaydi. [D11 dalil](PARENT_CONTACTS.md).

Kod2b2f4d5984e016619657d5eb5f00520ae8dd9f15 va03164d76ed6d86a5f1b39a9201fdd688ba5f0517 push; mavjud draft PR#7 baseP6.127 lokal test16.856s, lint/drift/deploy PASS. Parent-contact browser va group E2E responsive regression PASS; integrity39 model PASS. CI2b2f4d5 success (126 test), Remote CI44265526341 completed/success, kod03164d76ed6d86a5f1b39a9201fdd688ba5f0517:127 test, lint/migration/static/deploy PASS. Migratsiyadan oldin training dump olindi; bu arxiv restore qilinmagan. O02 user guided mashq davomida, P7 yordamsiz qabul mezoni pending.

## 2026-11-18 — guruh UI/UX soddalashtirildi

Foydalanuvchining guruh kartasi chalkashligi haqidagi screenshot feedbacki asosida: o‘qituvchi→o‘quvchilar→jadval tayyorlash qadamlar, current va history ajratilgan3 bo‘lim, settings ichida arxiv/tahrir, yangi student create→guruhga qaytish va native date yonida dd.mm.yyyy preview qurildi. Summalar guruhlangan, mobil tab va sidebar yaxshilandi. Ma’lumot/formulalar va backend authorization saqlangan.

Kod d4b29c062ee2413639685bcd26a5c2cf33a8dbec push, mavjud draft PR#7 baseP6, merge yo‘q.124 umumiy test PASS, draft/arxiv qo‘shimcha assertlari bilan academics42 PASS; lint/drift/deploy PASS. Group end-to-end va empty/students/schedule/history ×320/390/768/1440 PASS, mavjud UX targeted/admin9/teacher6 regressionlar PASS. [Batafsil dalil](GROUP_WORKSPACE.md). Remote CI44262011563 completed/success, kod d4b29c062ee2413639685bcd26a5c2cf33a8dbec:124 test, lint/migration/static/deploy PASS. Training integrity39 model PASS.

Foydalanuvchining haqiqiy training guruhi/yozuvlari saqlangan. Training8001 yangi ko‘rinishda ochiq; qaytishda shu guruhni refresh qilib “O‘qituvchi tanlash”dan davom etadi. O02 insonning yordamsiz admin mashqi pending, P7 hali yopilmadi. Quyida oldingi sessiya dalillari.

2026-11-18 D10: foydalanuvchi so‘rovi bilan parol minimumi8 belgi qilindi; staff/reset forma yordam matni mos. Accounts17 test va lint PASS; yaratish/reset/change8 qabul,7 rad. Kod 847771b99dfa86741a559f61ad5da7d1eaa018d1 push, mavjud draft PR#7. To‘liq yangi CI natijasi hali tekshirilmagan.

## 2026-11-18 — davom ettirildi, texnik auditning ochiq tekshiruvlari yopildi

Pauza foydalanuvchining davom etish ko‘rsatmasi bilan bekor qilindi. UX selector tuzatildi, brauzer retry PASS. Read-only report account rowini write-lock qilayotgani topilib tuzatildi; yangi parallel regression PASS. Moliya yozuvlari/snapshot saqlashdagi transaction va authorization o‘zgarmagan.

- UX prefill, error/CSRF recovery, parametrlarni saqlovchi pagination,320px stress PASS; admin9 va teacher6 sahifa1440/390 PASS. Teacher attendance/coin va finance/staff403/foreign404 PASS.
- Keng crawl: superadmin110/admin110/teacher16 sahifa HTTP/label/viewport muammosisiz; cap110/depth3, exhaustive audit emas.
- Training ledger integrity39 model PASS. Oldingi admin yozuvlari va credentiallar saqlangan; teacher demo sanalari18-noyabrga mos.
- Lokal HTTPS performance oxirgi4×5 o‘lchov PASS:1000/50/20,20 parallel,120sample/route; p95 students392.39ms, billing724.57ms, reports1674.31ms, coin POST+redirect692.94ms. Oldingi FAIL urinishlar ham qayd etilgan; tashqi production da’vosi yo‘q.
- Yakuniy umumiy120 PostgreSQL testi PASS (25.425s), lint/drift/deploy PASS. Kod9c5b3fa682bf88c40e3cd5523068b5fee8539345 push qilindi. Dastlabki selector kodi d7886ee uchun CI44244633011 success/119 test; Remote CI44245651490 completed/success, report kod9c5b3fa682bf88c40e3cd5523068b5fee8539345;120 test va lint/migration/static/deploy tekshiruvlari PASS.

Branch codex/p7-verification, mavjud draft PR#7. [Tanqidiy ko‘rik](CRITICAL_REVIEW.md). **P7/O02 haqiqiy adminning yordamsiz mashqi hali PENDING**. P8/production/real import boshlanmagan. Keyingi qadam: http://127.0.0.1:8001/ da admin mashqi va foydalanuvchi feedbacki; keyin P7 gate ko‘rigi. Quyidagi PAUSED qaydlari tarixiy.

## 2026-11-17 — PAUSED, foydalanuvchi vaqtincha to‘xtatdi

Kritik tekshiruv davomida ish to‘xtatildi. Yangi test yoki tuzatish davom ettirilmaydi. Training/stage va loyiha PostgreSQL konteynerlari to‘xtatildi; volume, bazalar va lokal credentiallar saqlangan.

Qilingan, lekin audit to‘liq yopilmagan: guruhsiz o‘quvchi avansini qidirish; teacher dars scopeida guruh sanalari; querystringni saqlovchi pagination; kurs→guruh narxi va guruh→jadval prefill; aniq form/CSRF xabarlari; mobil uzun matn va kontrast; billing ro‘yxati jadvallari.119 test PASS; keyingi CSRF matni asserti1 test PASS. Brauzer read-only crawl: superadmin110/admin110/teacher15 sahifa, HTTP/label/overflow muammosi topilmadi (depth3/cap110, exhaustive audit emas).

**Qolgan ish:** `scripts/verify_ux_fixes.py` yakuniy qayta tekshiruvi PASS emas: ASCII konsol xabarini tuzatishda selectorlar ham `Keyingi ->`ga aylangan, UI esa `Keyingi →`; resume avval selectorlarni to‘g‘rilaydi. Oldingi urinish assertionsdan o‘tib konsol Unicode printida yiqilgan. Yangi yuklama sinovi hali boshlanmagan. Oxirgi kod uchun remote CI tekshirilmagan. O02 haqiqiy admin mashqi PENDING, P7 yopilmadi.

Davom: shu branch `codex/p7-verification`, mavjud draft PR#7 https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/7. Resume Docker db/training/stage start, yuqoridagi test selector, yakuniy UX/teacher regression, performance va CI; so‘ng audit xulosasi. Pause uchun yangi DB dump olinmadi; Docker volume backup o‘rnini bosmaydi. Oldingi restore dalili tarixiy P7 hujjatida.

## 2026-11-17 — teacher kabineti ham tayyorlandi

Foydalanuvchi teacher tarafini ham ko‘rib bilish uchun tayyorlashni so‘radi. Mening profilim, bugungi darsli dashboard, guruh/yaqin dars/o‘quvchi kartasi, Bugun/Barcha darslar filtri va ixcham coin formasi qo‘shildi. Teacher projectionida moliya/kontakt/ichki izoh yo‘q. Backenddagi same-day va object-scope saqlangan.

116 PostgreSQL testi va lint PASS. Teacher6 sahifa1440/390 viewportda PASS; bugungi attendance save/readback, kecha/ertaga read-only, coin5+history, finance/staff403 va begona group/student/lesson404 PASS. Sinov faqat training bazada; oldingi admin yozuvlari saqlangan. [Teacher ko‘rish ssenariysi](TEACHER_PREVIEW.md). Login/parol ignored lokal faylda; hujjatlarga secret yozilmaydi. P7/O02 inson mashqi hanuz PENDING.

## 2026-11-17 — P7 faol: UI, restore va lokal yuklama tekshirildi

Pauza foydalanuvchining davom etish ko‘rsatmasi bilan bekor qilingan. Kod `2a1cb9c5f838a74490eb479814275e70d0aaf26e` GitHubga push qilindi, remote SHA teng. Branch `codex/p7-verification`, [draft PR#7](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/7) baseP6; merge qilinmagan.

- UI: yagona desktop yon menyu/mobil menyu, login/dashboard, kurs/xona holati selecti va izohlari, ixcham formalar, ro‘yxat/bo‘sh holat va report pagination. Asl brend saqlandi. Kurs yo‘nalish ekani, teacher/jadval/o‘quvchi guruhga biriktirilishi tushuntirildi.
- Yakuniy lokal115 PostgreSQL testi PASS; lint/drift/deploy checks PASS.9 sahifa1440/390px PASS, viewport overflow yo‘q.1000 o‘quvchi reporti20 sahifaga bo‘linishi va CSVda barcha1000×3 satr qolishi PASS.
- Restore: source saqlanib, yangi restore bazaga to‘liq tiklandi;39 model fingerprinti teng, money/coin/payroll integrity, migrations va sun’iy login PASS. Restore64.779s; production/offsite RTO/RPO dalili emas.
- Lokal HTTPS stage:1000 o‘quvchi/50 guruh/20 teacher/20 parallel, har route120 sample. P95 students202.98ms, billing512.63ms, reports1527.17ms; coin POST+redirect645.13ms — chegaralar PASS. Secure/HttpOnly session, HSTS/nosniff/no-store, CSRF403 va teacher finance/export403 PASS. Oldingi urinishlar FAIL; oxirgi optimizatsiya va DB connection reuse bilan yuqoridagi natija olindi. Muqobil tashqi hosting sinalmagan.
- Host psycopg DLL policy bilan bloklangan; policy o‘zgartirilmadi, Linux Docker runner ishlatildi. Training va benchmark source bazadan izolyatsiyalangan. Mavjud training yozuvlari saqlangan.

GitHub CI44076352628 completed/success, commit eaed4c7612ffdcc322ab6d4468889585af768bf8: `Ran 115 tests in 16.975s`; lint/migrations/production static/deploy checks PASS.

**Ochiq:** O02 yordamsiz haqiqiy admin mashqini foydalanuvchi o‘zi bajaradi; hali PASS emas. P7 yopilmadi. P8/production/real import boshlanmagan; hosting/domain/offsite backup/pilot qarorlari ochiq. Keyingi qadam: http://127.0.0.1:8001/ da [admin mashqi](ADMIN_PRACTICE.md), feedbackni tuzatish va P7 gate ko‘rigi. Login ignored lokal faylda; hujjatlarga credential kiritilmaydi. Batafsil [P7 dalil](P7_VERIFICATION.md).

Quyidagi qaydlar tarixiy.

## 2026-11-16 — PAUSED, foydalanuvchining oxirgi ko‘rsatmasi

Barcha ishlarni saqlash, GitHubga push qilish va hozircha yakunlash so‘raldi. P1–P6 tekshirilgan; funksional kod `a10610c3327a72ec684aee353dce00b377b6d962`, checkpoint `29276b046e6d7d1f259986ab2491a790cfa39e01`. Checkpoint CI43751671611 ham success; oldingi kod CI43751463209 logida111 test PASS. PR#6 ochiq/baseP5; oldingi PRlar ham merge qilinmagan.

Lokal server to‘xtatildi (8000 listener0), faqat loyiha DB konteyneri to‘xtatildi (Exited0). Docker volume, .env va demo credential fayli saqlangan. Ignored `.local/backups/sarhad-pause-20261116.dump` olindi:175678 byte, pg_restore --list358 qator; SHA256 manifest yonida. Bu faqat lokal sun’iy DB nusxasi; credential/dump GitHub/Notionga yuborilmaydi. Restore amalda hali sinovdan o‘tmagan; P7 gate qoladi.

Qaytishda: `git status`, docs/STATUS.md va SESSION_LOG, branch/PR holatini tekshirish; `docker compose up -d --wait`, `scripts/dev.ps1 runserver 127.0.0.1:8000`. Keyingi P7: UX/regression, backup/restore, staging performance va admin mustaqil walkthrough. Yangi modul bu pauzada boshlanmaydi. P7/P8 va production/real import bajarilmagan.

Quyidagi faol bosqich holatlari tarixiy.

## 2026-11-16 — P6 tekshirildi

Branch `codex/p6-reporting`, P5 ustida. Monthly report/CSV/versioned snapshot, individual dated SalaryAgreement, idempotent source payroll/position/immutable lines, manual correction, actual expense/payout/reversal yaratildi. D08 va D09 qoidalari foydalanuvchi tomonidan tasdiqlangan. Barcha report/payroll/CSV teacher uchun403; no-store saqlangan.

Lokal umumiy110 test PASS; yakuniy reporting19 test PASS (coin↔payroll FK-deadlock regressiyasi bilan jami111 test mavjud). Lint/drift/deploy checks PASS. Edge individual rates→2-teacher accrual→payout/expense→snapshot/CSV parity→mobile390×844→teacher403 PASS. DB200000→30000+50000, payout50000→payable0 va barcha position/source/reversal/line yig‘indilari mos. Mobil screenshot ko‘rildi. Kod `a10610c3327a72ec684aee353dce00b377b6d962` remote SHA bilan teng. GitHub CI43751463209 completed/success: yakuniy111 test, lint/migration/deploy checks PASS. PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/6 ochiq, base P5; merge qilinmagan.

Chegaralar: report read snapshot, eski sanali keyin kiritilgan yozuvlar live natijani o‘zgartiradi; saved snapshot immutable. Unknown allocation sanasi/foiz/dars asosi bo‘lmasa payroll bloklanadi. Tashqi buxgalteriya yoki production da’vosi yo‘q. P7–P8, real import, staging/performance va restore hali bajarilmagan. Keyingi: P6 remote CI va session saqlash, keyin P7 UX/regression/restore/admin mashqi.


## 2026-11-15 — P5 tekshirildi

Branch `codex/p5-coins`, P4 ustida. CoinWallet+append-only CoinEntry, kategoriyalar, admin reward CRUD/version, award/reversal/adjustment, atomik redeem/cancel, guruh/oy reytingi va safe teacher projectionlar qurildi. Award attendance sanasiga bog‘lanmagan. Student/group/teacher vakolati transaction ichida tekshiriladi; teacher actor lock tartibi P2 group→teacher tartibiga mos.

Lokal91 umumiy test PASS; qo‘shimcha assignment-midnight lock regressiyasi PASS (jami92 test mavjud). Lint/migration drift PASS. Edge admin katalog→teacher no-lesson/mobile award→admin redeem/cancel→teacher readback/privacy/403 PASS;390×844 screenshot ko‘rildi. Kod `9a6ae259c0db83651719dd2586aa78c5b6e1e5e9`, remote SHA teng. GitHub CI43749354768 completed/success; yakuniy92 test PASS. PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/5 ochiq, base P4; merge qilinmagan.

Chegaralar: kategoriyalar/miqdorlar admin tomonidan kiritiladi; default production siyosati yo‘q. Texnik60 award/minut va1 milliard/request, kunlik amount cap yo‘q. Manfiy correction debt teacherga berilmaydi. Keyingi P6 report/CSV/xarajat va payroll; payroll period/refund/credit/teacher ownership qoidalari foydalanuvchi tomonidan tasdiqlandi (D08). Production/real import yo‘q.


## 2026-11-15 — P4 tekshirildi

Branch `codex/p4-billing`, P3 ustida. Tarif/chegirma davrlari, invoice preview/confirm/fingerprint, dars proratsiyasi, inclusive muzlatish, invoice adjustment, payment/allocation/avans/refund va DB append-only himoyasi yaratildi. Teacher barcha billing ekran/POSTlardan403 oladi. No-store middleware saqlangan.

Lokal umumiy71 test PASS; oxirgi2 regressiya bilan billing22 test PASS. Yakuniy to‘liq73 test remote CIda PASS. Lint/migration drift PASS. Edge terms → invoice preview/confirm →200k+250k →50k refund → freeze/reprice → mobile390×844 → teacher403 PASS. Mobil/desktop screenshot ko‘rildi. Yakuniy reprice snapshot qo‘shilgach E2E qayta PASS; deploy settings ham PASS. Kod `1f7c1173c7ff647b7535ce8f0365635a84542610` remote SHA bilan teng. GitHub CI43689115052 completed/success; toza Linux/PostgreSQLda yakuniy73 test o‘tdi. PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/4 ochiq, base P3; merge qilinmagan.

Tasdiqlangan D07: makeup asl oyda bir marta, freeze sanalari bepul, yakuniy half-up. Payroll chekka qarorlari P6da ochiq. P5–P8, real import va production yo‘q.


## 2026-11-15 — P3 tekshirildi

Foydalanuvchi “davom et” deb pauzani bekor qildi. Branch `codex/p3-attendance`, P2 ustida. Haftalik jadval, atomik materializatsiya, dars/teacher/xona snapshoti, session roster, collision serialization, kelajak jadval replacement, cancel/makeup va attendance audit/version yaratildi. Teacher uchun alohida minimal values projection; server Asia/Tashkent sanasi transactionda tekshiriladi.

Tekshiruv: 51 PostgreSQL testi PASS (13 yangi P3 testi, parallel bo‘sh slot, midnight, scope, rollback va jadval tarixi bilan); migration drift/lint PASS. Edge admin dars → teacher mobile save → admin readback → privacy/403 → haftalik jadval PASS. 390×844 va desktop screenshotlar ko‘rildi. Remote CI43687779271 completed/success; kod `dee1e210133215c10fa20d93d3bb8949a6926acf`. PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/3 ochiq, base P2; merge qilinmagan. Lokal/remote SHA tengligi tekshirildi.

Chegara: bir haftalik qoida bitta weekday; ko‘p kun uchun alohida qoidalar. Materializatsiya cheklangan aniq sana oralig‘ida, background generator yo‘q. P4–P8, real import va production bajarilmagan. Keyingi gate: P4 proratsiya rounding/pause va oylararo makeup billing qarorlari.

Quyidagi pauza va oldingi holatlar tarixiy.

## 2026-11-14 — PAUSED (oxirgi ko‘rsatma)

Foydalanuvchi barcha ishlarni saqlab vaqtincha to‘xtatishni so‘radi. P1/P2 saqlangan va tekshirilgan; P3 boshlanmagan. Branch `codex/p2-academics`, ochiq PR #2 (base P1). Kod `0e4d376`, P2 checkpoint `d6c4e1f`; checkpoint CI run43603055038 ham success. Qaytganda git status/PRni tekshirib P3 jadval/session/davomatdan davom etish. Lokal server va loyiha DB konteyneri to‘xtatiladi; Docker volume, .env va ignored demo fayllari saqlanadi.

## 2026-11-14 — davom ettirildi, P2

Foydalanuvchi “go maqsad sari” deb pauzani bekor qildi. P1 checkpoint CI run43569337718 ham success ekanligi qayta tekshirildi. `codex/p2-academics` P1 branchidan davom etadi; P1 PR #1 hali merge qilinmagan.

- P2: Course/Room/Group/Student CRUD/arxiv; teacher profil tahriri; vaqtli TeachingAssignment/Enrollment va davrni yakunlash; qidiruv/filter/pagination; operativ audit.
- Teacher uchun alohida `.values` projectionlar: faqat faol sana doirasidagi guruh/roster/student; kontakt/ichki izoh/tarif yo‘q. Begona obyekt404, management amallari403.
- DB: btree_gist exclusionlar davr overlapini bloklaydi; capacity group-row lock bilan saqlanadi. Arxiv va davr yakuni tarixni o‘chirmaydi. Tahrirda optimistic version409 va atomik audit bor.
- Lokal umumiy suite36 test PASS; qo‘shimcha ikki regressiya testi alohida PASS (jami38 test mavjud). Lint/migration drift PASS. Yakuniy umumiy suite remote CIda tekshiriladi.
- Edge P2 admin onboarding → teacher mobile/privacy → direct URL403 → archive/404 PASS. Arxivlangan guruh bazada: enrollments1, assignments1, tarix saqlangan. Mobil390×844 va desktop1440 ekranlar ko‘rib chiqildi.
- P2 remote CI run43602905689 completed/success, kod0e4d376de16986b6479b3bc1932dc796782be6e5. GitHub logida `Ran 38 tests in 7.191s`, migration drift/lint/deploy settings PASS. P2 qabul mezonlari shu scope uchun bajarildi. P3–P8 NOT STARTED; real import va production yo‘q.

Keyingi qadam: P3 jadval/session/davomat. P2 PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/2 ochiq, base codex/p1-foundation; main ga merge qilinmagan. Tasdiqlandi: davomat shu kuni istalgan soatda; cancelled dars boshqa kuni o‘tib beriladi. Makeupning oylararo billing aloqasi P4da ochiq.

Quyida oldingi sessiyalarning tarixiy holati saqlangan.

2026-11-14: **PAUSED — foydalanuvchi tushlikdan keyin davom ettiradi. P1 lokal va remote CI tekshirildi.** PostgreSQL 18.7, Python 3.13.18, Django 5.2.19. Login/logout, custom user, uch rol, xodim yaratish/bloklash/reset, majburiy parol almashtirish, login throttle va session revoke bor. P2–P8 NOT STARTED. Production va real import yo‘q.

- `scripts/dev.ps1 test --noinput`: 16 test PASS, haqiqiy PostgreSQL; parallel last-owner testi ham bor.
- `makemigrations --check --dry-run`: PASS; `ruff check .`: PASS.
- `check --deploy --fail-level WARNING` DEBUG=0: PASS; bu production o‘rnatilgani degani emas.
- Edge/Playwright: login → teacher yaratish → majburiy parol o‘zgarishi → mobil sahifa → staff 403 → bloklash/session rad → admin faqat TEACHER yaratishi PASS.
- Mobil 390×844 sahifa ko‘rib chiqildi; gorizontal overflow yo‘q; mavjud Sarhad asset oq fonda ishlatilgan.
- GitHub Actions `43569223773`: completed/success, kod commiti `2b548178ad5fb6c5525f8824eb162cec1128e52e`; toza checkout, PostgreSQL test, migration drift/lint va deploy settings PASS.
- P1 scope helper tekshirildi; real guruh/enrollment object authorization P2/P3da sinovdan o‘tadi. Finance endpointlari hali yo‘q; to‘liq finance isolation dalili P4/P6da olinadi.
- P0da qolgan savollar modul gate bo‘yicha davom etadi. Teacher individual foizi/maoshi faqat boshqaruvga. Proration CRMda, admin tasdig‘i bilan; qat’iy due-date yo‘q; sababsiz absent pullik; sababli chegirma va erta to‘lov coinini admin qo‘lda beradi.

Davom etish nuqtasi: `codex/p1-foundation`, ochiq PR #1. P1 kod tekshiruvlari tugagan; P2 boshlanmagan. Qaytganda git status va PR holatini o‘qib, P2 kurs/xona/guruh/enrollmentni boshlash. Payroll period/refund/teacher almashishi, jadval cancellation va import mappingi tegishli gate oldidan aniqlanadi. Commit/PR dalili SESSION_LOGda.

Quyidagi qaydlar tarixiy boshlang‘ich holatni aks ettiradi.

## Haqiqiy tekshiruv — 2026-11-14

- 13 Markdown fayldagi lokal havolalar: PASS, broken=0.
- 41 qabul ssenariysi yozildi; ilova hali yo‘qligi sabab ularning bajarilishi NOT RUN.
- Logo: tiklangan 1254×1254 rasmdan 3840×3840 oq fonli PNG eksport; asl 640×640 saqlandi. Native vektor/4K master emas.
- Private GitHub repo va main push: PASS; birinchi commit `0b26348b96f301c8a499ad4ec227569caccf69aa` remote API hamda ls-remote orqali tengligi tekshirildi.
- Notion hub yaratilib qayta o‘qildi; Obsidian registryga sarhad-lc qo‘shildi. Sessiya yetkazish statusi vault outboxda yuritiladi. Notion sahifasining vizual ko‘rinishi tekshirilmagan.

## Rejalashtirish sessiyasi — 2026-11-14

- 4 mahsulotning ochiq rasmiy sahifalari asosida taqqoslash kengaytirildi; kabinet/benchmark tekshirilmagan.
- P0.1–P0.6, ekran oqimlari, talab–test bog‘lanishi, modul gate va import rejasi yozildi.
- Foydalanuvchi tasdiqladi: bitta filial, <400 o‘quvchi, <10 teacher, daftar+Excel; kurs to‘lovi ham, teacher maoshi ham kerak. Maosh formulasi ochiq.
- P0 to‘liq yopilmadi: jarayon savollari va walkthrough qolgan. P1–P8 NOT STARTED; biznes testlari NOT RUN.
- Yangi commit/PR yaratilmagan; o‘zgarishlar lokal ishchi daraxtda. Tekshiruv natijasi SESSION_LOGda.

## Pauza va qaytish — 2026-11-14

Foydalanuvchi barcha ishlarni GitHub, Obsidian va Notionga saqlab, tushlikdan keyin davom ettirish uchun pauza so‘radi. Yangi modul boshlanmaydi. Lokal dev server yopiladi; PostgreSQL Docker volume saqlanadi. Qaytishda `docker compose up -d --wait`, keyin `scripts/dev.ps1 runserver 127.0.0.1:8000`. Demo loginlar `.local/demo-credentials.json`da; real credentiallar remote hujjatlarga yuborilmaydi. `.env` va lokal DB Git backupi emas; hozir bazada faqat sun’iy sinov hisoblari bor. Production/real import amalga oshirilmagan.

Teacher kod99d83a4e891c2dc8e37627e07fb8e37ba131c75a: GitHub CI44078939307 completed/success;116 test, lint/migration/static/deploy checks PASS.

## R41 prod-like ish paketi

| ID | Ish | Egasi | Holat | Bog‘liqlik va tugadi mezoni |
| --- | --- | --- | --- | --- |
| B1/B2 | Compose/TLS, muhit sozlamalari va DB rollari | Agent | Lokal sinov o‘tdi, review kerak | Docker va PostgreSQL; lokal TLS, readiness, runtime DDL rad etilishi, yashil CI |
| B3/B4 | Shifrlangan offsite backup, restore, log va alert | Agent, Jasurbek | Rejada | Lokal S3 sinovi, monitoring dalili; tashqi resurs egasidan |
| B5/B6/B7 | CI/CD, lokal prod-like va DR | Agent, Jasurbek | Rejada | R41 konfiguratsiya ko‘rigi, lokal restore va rollback dalili, tashqi muhit qabuli |
