# Qarorlar va ochiq savollar

## D99 — Sovg‘a rasmlari Uzum sahifasidan, 2027-01-02

Egasi qarori, D58 dagi «Uzum sahifalaridagi rasmlar olinmadi» bekor. Har bir sovg‘ada o‘sha mahsulotning Uzum’dagi rasmi turadi, avvalgi o‘xshash buyumlar rasmi olib tashlandi. Shu bilan D95 dagi muallif ko‘rsatish masalasi ham yopildi.

- **Bazaga yetishi:** rasmlar bazada turadi, shuning uchun `0016` migratsiyasi almashtiradi. Faqat avvalgi tayyor rasmlar almashadi, rahbariyat o‘zi yuklaganiga tegilmaydi.
- **Huquqi:** rasmlar sotuvchilarniki, ulardan ruxsat so‘ralmagan. Sotuvchi e’tiroz bildirsa, o‘sha rasm o‘z suratimizga almashtiriladi.
- «Tayyor rasm» ro‘yxati (daftar, kitob, koptok va boshqalar) o‘zgarmadi.

## D98 — Nusxa olinmasa rahbariyat Telegramda biladi, 2027-01-01

Egasi so‘radi. D1 ga tungi nusxa (01:00) xato bersa, bot profilida Telegram ulagan administrator va egasiga yozadi. Alohida `SARHAD_ALERT_CHAT` siri bekor: D94 dagi ulangan chat yetadi.

- **Ertalabki tekshiruv:** nusxa umuman ishga tushmasa yoki yarmida uzilsa, xato ham chiqmaydi. Shuning uchun har kuni 09:00 da bugungi nusxa bor-yo‘qligi ko‘riladi, yo‘q bo‘lsa qayta olinadi va natijasi yoziladi.
- **Sinov:** profildagi «Sinov xabarini yuborish» tugmasi xabar haqiqatan yetib borishini ko‘rsatadi.
- **Chegarasi:** sayt butunlay ochilmasa, chatlar ro‘yxati ham o‘qilmaydi va xabar bormaydi. Bunday holat saytning o‘zidan darrov ko‘rinadi.

## D97 — Egasi faqat login va parol bilan kiradi, 2027-01-01

Egasi qarori: `egasi` hisobidan ikki bosqichli kod olib tashlandi, administratordagi kabi login va parol yetadi.

- **Xavfi egasiga aytildi:** parolni bilgan odam pul, maosh va hamma o‘quvchi ma’lumotiga kira oladi. Parol uzun va boshqa joyda ishlatilmagan bo‘lsin.
- **Qoladigan himoya:** bitta manzildan 5 ta, bitta hisobga 20 ta noto‘g‘ri urinishdan keyin kirish 15 daqiqaga yopiladi.
- **Qaytarish:** `wrangler.jsonc` da `SARHAD_OWNER_MFA` ni `"1"` qilib joylash kifoya, kod kaliti o‘chirilmagan.

## D96 — Savol va o‘yin matnlari tekshirildi, tuzatish bazaga ham boradi, 2026-12-30

Egasi so‘radi: hamma savol va gap o‘qilsin, xatosi tuzatilsin va yaxshilansin. 533 ta savol, 75 ta xatoli gap, 60 ta gap va maqol, 152 ta kun so‘zi, 180 ta juft so‘z, 70 ta voqea va 117 ta guruhni agent o‘qib chiqdi. Javobi noto‘g‘ri belgilangan savol topilmadi.

- **Savollar (22 ta):** ikkinchi variant ham to‘g‘ri bo‘lib qolishi mumkin bo‘lganlari aniqlashtirildi, to‘g‘ri javob uzunligidan bilinib qoladiganlari tenglashtirildi, ismlar bir xil yozildi (Shohruh, Abulg‘ozi, Forobiy).
- **O‘yinlar:** 5 ta so‘zning tarjimasi aniqlandi, 5 ta gapda boshqa to‘g‘ri tartib qo‘shildi, Kun so‘zi misolida endi sariq harf ham bor.
- **Bazaga yetishi:** D92 tugmasi faqat yangi savol qo‘shadi, borini yangilamaydi. Shuning uchun tuzatishlar `portal/bank_fixes.py` da «eski → yangi» juftliklari bilan turadi, `0015` migratsiyasi ularni to‘lgan bazaga qo‘llaydi. O‘qituvchi o‘zgartirgan joyga tegilmaydi.
- **Qoladi:** bu agent tekshiruvi. Til o‘yinlarini o‘qituvchi ko‘rib chiqsa yaxshi bo‘ladi.

## D95 — Eslatma kuniga ikki mahal, 2026-12-29

Egasi qarori, D62 dagi «kuniga bitta» bekor. Birinchisi odamning o‘z soatida (noma’lum bo‘lsa 19:00), ikkinchisi kunning boshqa yarmida: soati 15:00 dan keyin bo‘lsa 10:00 da, oldin bo‘lsa 19:00 da. Bugun o‘ynaganga ham boradi, lekin boshqa matn bilan: maqtov va o‘yinga taklif (5 ta matn). Bir kunda va ketma-ket kunda bir xil matn chiqmaydi. O‘chirib qo‘yganga bormaydi.

Shu kuni: rasm mualliflari ilovadan butunlay olib tashlandi (egasi qarori). Ro‘yxat `gamification/gifts.py` dagi `CREDITS` da qoladi. CC BY rasmlar muallifni ko‘rsatishni talab qiladi, shuning uchun ularni shartsiz (CC0) rasmlarga yoki o‘z suratlarimizga almashtirish kerak.

## D94 — Buyurtma haqida rahbariyatga Telegram xabari, 2026-12-29

Egasi so‘radi. Administrator yoki egasi profilida «Telegramga ulash» ni bosadi, bot ochiladi, «Start» bosilsa chat ulanadi. Havola 10 daqiqa va bir marta ishlaydi. Yangi buyurtmada bot o‘quvchi ismi, sovg‘a va narxini yozadi, tugmasi saytdagi «Buyurtmalar» ni ochadi. Hisob yopilsa xabar bormaydi. O‘qituvchiga yuborilmaydi.

## D93 — Sovg‘a soni yozilmaydi, buyurtma administratorga boradi, 2026-12-29

Egasi qarori. Sovg‘alarda qoldiq yo‘q: bola hamma sovg‘ani doim bor deb ko‘radi, coini yetsa buyurtma beradi. Coin darrov yechiladi, buyurtma egasi va administratorning bosh sahifasida chiqadi, administrator menyusida «Buyurtmalar» yonida soni turadi. Sovg‘a tayyor bo‘lgach «Topshirildi» bosiladi, topilmasa bekor qilinadi va coin qaytadi. Vaqtincha olib bo‘lmaydigan sovg‘a arxivga qo‘yiladi. `Reward.stock` ustuni bazada qoldi, lekin ishlatilmaydi. D92 dagi «qoldiq 0» bandi bekor.

## D92 — Bo‘sh ilova bir bosishda to‘ladi, 2026-12-29

Yangi bazada fan, savol va sovg‘a yo‘q, ularsiz birorta o‘yin ochilmaydi, Cloudflare’da esa buyruq oynasi yo‘q. Rahbariyat bosh sahifasida «Ilovani to‘ldirish» tugmasi chiqadi: 5 ta fan (narxi 0, keyin kiritiladi), bankdagi tayyor savollar va 30 ta sovg‘a rasmlari bilan qo‘shiladi. Borlariga tegmaydi, to‘lgach tugma yo‘qoladi.

- **D51 dan istisno:** faqat shu tayyor bank tugmani bosgan rahbar nomidan tasdiqlanadi. O‘qituvchi keyin istalgan savolni tahrirlaydi yoki arxivlaydi. Yangi savollarni avvalgidek o‘qituvchi tasdiqlaydi.
- **Sovg‘a qoldig‘i 0:** haqiqiy sonini egasi aytadi. «Tugagan» yozuvi faqat o‘quvchiga ko‘rinadi, mehmon baribir buyurtma bera olmaydi.

## D91 — Parol scrypt bilan saqlanadi, 2026-12-29

Cloudflare’da bitta parolni tekshirish 0,7–1,9 s CPU olardi va shu payt butun sayt kutardi. Haqiqiy Cloudflare’da o‘lchandi: Django’ning scrypt usuli 0,3–0,6 s. Kuchi Django’ning standart sozlamasida (N=2¹⁴, r=8, p=5), pasaytirilmagan. Eski parollar ishlayveradi va keyingi kirishda yangi usulga o‘tadi.

## D90 — Birinchi marta Cloudflare’da, 2026-12-29

Egasi Workers Paid’ni yoqdi, sinov sayti haqiqiy Cloudflare’da ishga tushdi (baza bo‘sh).

- **Joylashuv:** asosiy baza va D1 Sharqiy Yevropada (`eeur`), Toshkentga eng yaqini. Asosiy bazaning joyi birinchi ochilishda tanlanadi va keyin o‘zgarmaydi.
- **Xatolar:** Workers Logs’ga faqat xato turi va kod qatorlari yoziladi, matni yozilmaydi (D38).
- **Bot:** token qo‘yilgach, sayt har ishga tushganda webhook va «Ilova» tugmasini o‘zi ulaydi. Domen almashsa ham qo‘lda ish yo‘q.
- **Sirlar:** `cloudflare/worker/setup.py` superadmin va administrator uchun tasodifiy vaqtinchalik parol yaratadi (egasi so‘radi), ular faqat mahalliy `.local/kirish.html` da, birinchi kirishda almashadi. Bot tokenini egasi o‘zi kiritadi. Hech biri chatga tushmaydi.

## D89 — Sayt: administratorda «Fikrlar», 2026-12-29

Egasi so‘radi: o‘quvchi fikri administratorga darrov ko‘rinsin. Menyuda alohida «Fikrlar» bo‘limi, yonida yangi fikrlar soni bor; bosh sahifada oxirgi yangi fikr chiqadi (egasida ham). «Ko‘rildi» bosilgach, u yangi hisoblanmaydi, lekin ro‘yxatda qoladi. «Sozlamalar» dagi eski kartochka olib tashlandi. O‘qituvchi fikrlarni ko‘rmaydi. Bot ulangach, xabar Telegramga ham yuborilishi mumkin.

## D88 — Maktablar jangi: XP va coin birga, hafta va umumiy, 2026-12-29

Egasi qarori. Maktab bali – shu maktabdagi hamma o‘yinchining XP va darsda olingan coinlari yig‘indisi, 1 coin 1 XP ga teng (agent tanladi: tushunarli bo‘lsin). Qaytarib olingan coin ayriladi, sovg‘aga sarflangani ayrilmaydi. Ikki ko‘rinish bor: «Hafta» dushanbada noldan boshlanadi, «Umumiy» o‘yinchi maktabini tanlagan haftadan beri yig‘iladi. Maktablar reytingi faqat Maktablar jangi ichida ko‘rinadi: «Reyting» sahifasidan havolasi olib tashlandi, kirish Bosh sahifadan. Qolgan qoidalar D54 dagidek.

## D87 — Mini App: faqat XP va coin ko‘rinadi, 2026-12-29

Egasi qarori. XP – ilovadagi faollik, coin – sovg‘a. Uchinchi hisob, «mehnat bali», endi ko‘rsatilmaydi: toifa sahifasida keyingi toifagacha necha foiz qolgani turadi. Toifa qoidalari (D77) o‘zgarmadi, ball faqat ichkarida hisoblanadi. Foiz hamma shartning o‘rtachasi, toifa olinmaguncha 100% ko‘rinmaydi. Maktablar jangidagi «ball» so‘zi ham XP bo‘ldi.

## D86 — Mini App: do‘stlar nishoni va +2 coin, 2026-12-29

Egasi so‘radi. «Do‘stlar» nishoni 4 bosqichli: 5 (Bronza), 10 (Oltin), 20 (Olmos), 50 (Afsona) ta do‘st. Havoladan kirgan va kamida bitta o‘yin yoki mashqni tugatgan do‘st sanaladi, bo‘sh hisob sanalmaydi. Oldingi «Do‘st» nishoni o‘rnini oldi; umumiy toifa ballida avvalgidek faqat Sarhad o‘quvchisi bo‘lgan do‘st hisoblanadi. Do‘st o‘qishni boshlaganda beriladigan coin 1 dan 2 ga oshdi (D65 o‘zgardi); oldin va’da qilinganlari o‘zgarmaydi, rahbariyat miqdorni saytdan o‘zgartira oladi.

## D85 — Mini App: do‘stga Telegram ro‘yxatidan yuborish, 2026-12-29

Egasi so‘radi: havola shunchaki nusxalanib qolmasin. Tugma bosilganda Telegramning «kimga yuborish» ro‘yxati ochiladi (`t.me/share/url`), tanlangan do‘stga tayyor matn va havola ketadi. Do‘st taklifi va Maktablar jangida bir xil. Bot ulangach, havola ilovaning o‘zini Telegram ichida ochadigan qilinadi (`startapp`).

## D84 — Mini App: profilda nishonlarning o‘zi, 2026-12-29

Egasi so‘radi. Profildagi «Bronza toifa» yozuvi o‘rnida olingan nishonlarning rasmi turadi: eng yuqori bosqichdagilari, ko‘pi bilan 4 ta, qolganlari «+N». Bosilsa, hamma nishonlar ochiladi, shuning uchun menyudagi «Nishonlar» qatori olib tashlandi. O‘quvchi va mehmonda bir xil.

## D83 — Mini App: o‘yinlar tushunarli bo‘ldi, 2026-12-29

Egasi matematikadagi «To‘rt guruh» va «Nishon son» tushunarsizligini aytdi.

- **Qanday o‘ynaladi** sahifasi 11 ta o‘yinning hammasida: 3 ta qisqa qadam va bitta yechilgan misol. O‘yinchi shu o‘yinda hali birorta to‘g‘ri javob topmagan bo‘lsa, o‘yindan oldin o‘zi chiqadi, keyin levellar sahifasidagi havoladan ochiladi. Vaqt va jon faqat «Tushundim, boshlash» bosilganda ketadi. Matnlar `portal/howto.py` da.
- **To‘rt guruh:** qaysi guruh kerakligi yoziladi («Toping: 12 ga teng»). Matematikada har doim, boshqa fanlarda 1–3-levelda va musobaqaning birinchi doskasida. Qiyinida guruhni o‘yinchi o‘zi topadi.
- **Matematika guruhlari** hayotiy bo‘ldi: 10 000 so‘mga teng, 1 soatga teng, 1 kilogrammga teng. «= 12» o‘rniga «12 ga teng».
- **Nishon son → Misol tuzish.** Tuzilayotgan misol tepada ko‘rinadi, navbatdagi qadam yoziladi («Endi amalni bosing»), bajarilgan amallar qolib turadi. Faqat shu levelga kerakli amallar chiqadi (1-levelda + va −).

## D82 — Mini App: o‘yinlar levellarga bo‘lindi, 2026-12-29

Egasi so‘radi: o‘yinlar levellarga bo‘linsin.

- **Besh level** har bir o‘yin va fan uchun: Oson, O‘rta, O‘rta+, Qiyin, Juda qiyin (savollardagi darajalar bilan bir xil). Bitta level bitta qiyinlikda bo‘ladi va qisqaroq.
- **Yulduz:** hammasi vaqtida tugatilsa, xatosiz 3, bitta xato 2, ikkita xato 1 yulduz. Uchinchi xato yoki vaqt tugashi levelni yopadi, yulduz yo‘q. Eng yaxshi natija saqlanadi, bitta o‘yinda jami 15 yulduz.
- **Keyingi level** oldingisi o‘tilganda ochiladi. Daraja testini topshirgan odamga natijasigacha bo‘lgan levellar darhol ochiq.
- **Musobaqa** eski shaklidagi o‘yin: hamma osondan juda qiyingacha bir xil yo‘lni bosadi. Haftalik reytingga faqat u tushadi, aks holda oson levelni takrorlagan odam oldinga chiqib ketardi.
- **Kun so‘zi** levelsiz: hammaga kuniga bitta so‘z.
- Jon, kunlik 50 XP chegarasi va vazifalar o‘zgarmadi: level ham bitta o‘yin hisoblanadi.
- Bazada bitta yangi ustun: `Round.stars`; level `Round.grade` da turadi.

## D81 — Mini App: uchta til o‘yini va ixcham o‘yinlar ro‘yxati, 2026-12-29

D80 dagi taklifning ikkinchi yarmi, egasi tasdiqladi.

- **Kun so‘zi** (ingliz, turk): 5 harfli so‘z, 6 ta urinish, hammaga kuniga bitta. Soat ham, jon ham yo‘q. Uchinchi xatodan keyin o‘zbekcha ma’nosi yordam bo‘lib chiqadi. Qancha tez topilsa, shuncha ball (6 dan 1 gacha). So‘z tartibi maxfiy kalitdan olinadi, chunki ro‘yxat GitHub’da ochiq.
- **Xatoni top** (ona tili, ingliz, turk): gapdagi bitta xato so‘z bosiladi, to‘g‘risi ko‘rsatiladi. 10 ta gap, 90 soniya, 3 ta xato tugatadi, 1 XP dan.
- **Gap tuzish** (ona tili, ingliz, turk): aralash so‘zlardan gap yig‘iladi, tarjimasi yordam beradi. Ona tilida maqollar. 10 ta gap, 120 soniya, 3 ta xato tugatadi, 2 XP dan.
- **Boshqa tartib (2026-12-29):** Gap tuzishda bir gapning boshqa to‘g‘ri so‘z tartibi ham qabul qilinadi. Ular `SENTENCES` da ` / ` bilan yoziladi, o‘qituvchilar aytganlari ham shu yerga qo‘shiladi. Maqollarda tartib bitta.
- **O‘yinlar sahifasi:** o‘yin 11 ta bo‘lgani uchun avval fan tanlanadi, keyin shu fandagi o‘yinlar bitta ro‘yxatda chiqadi.
- **Matnlar** `portal/sentences.py` da: 75 ta xatoli gap, 60 ta gap va maqol, kun so‘zlari. Agent tuzgan, o‘qituvchilar ko‘rib chiqadi.

## D80 — Mini App: hamma yoshga mos uchta yangi o‘yin, 2026-12-29

Egasi o‘yinlar ko‘paysin, fanlarga tegishli va istalgan yoshga mos bo‘lsin, faqat kichkinalarniki bo‘lib qolmasin dedi. New York Times o‘yinlari, Duolingo, Elevate va Blooket ko‘rib chiqildi, oltita o‘yin taklif qilindi, birinchi uchtasi tasdiqlandi.

- **To‘rt guruh** (hamma fan): 16 ta so‘zdan 4 tadan 4 guruh. Avval oson, keyin qiyin doska. 180 soniya, 4 ta xato tugatadi, 3 tasi mos kelsa «Yaqin» deyiladi.
- **Nishon son** (matematika): hamma sonni bir martadan ishlatib nishonni hosil qilish, 10 ta masala, 120 soniya. Masalani server tuzadi, har qanday to‘g‘ri yo‘l qabul qilinadi. Manfiy va kasr oraliq natija yo‘q.
- **Vaqt chizig‘i** (tarix): 4 voqeani eskisidan yangisiga tartiblash, 10 ta qator, 120 soniya, 3 ta xato tugatadi.
- **Yosh:** hammaga bir xil yo‘l, osondan juda qiyingacha. Shunda reyting adolatli bo‘ladi va kattalar ham oxirida qiynaladi.
- **Ball:** bitta topilgani 2 XP, chunki o‘ylash kerak. Kunlik 50 XP chegarasi va yarim jon o‘zgarmadi.
- **Savollar** `portal/puzzles.py` da: 70 ta voqea, 113 ta guruh. Agent tuzgan, bolalarga ochishdan oldin o‘qituvchilar ko‘rib chiqadi.
- **Keyingi uchtasi:** Xatoni top, Gap tuzish, Kun so‘zi.

## D79 — Jon: bo‘lakchali bitta yurak, 2026-12-28

Egasi jon kamaysa yurakcha ichidagi bo‘lakchalar ham kamayib borsin, yurakni bossa batafsil holat chiqsin dedi. Oldingi beshta yurakcha o‘rniga bitta katta yurak turadi.

- **Bo‘lakcha:** yurak ichida 10 ta, har biri yarim jon. Pastdan to‘ladi, tepadan kamayadi. Navbatdagi bo‘lakcha miltillaydi, ketgani bir marta tushib yo‘qoladi (harakat kamaytirilgan telefonda animatsiyasiz).
- **Bosilganda** (tepadagi yurak ham, sahifadagisi ham): nechta jon bor, keyingi bo‘lakcha va to‘la yurak soati, nima nechta bo‘lakcha oladi, tezroq to‘ldirish yo‘llari, Sarhad o‘quvchisiga cheksiz jon.
- Raqamlar D78 dagidek, hammasi `portal/play.py` dan chiqadi. Faqat mehmonga ko‘rinadi.

## D78 — Mehmon jonlari: o‘rtacha muvozanat, 2026-12-28

Egasi jon juda tez tugab ham, ko‘p qolib ham ketmasin dedi. D56 dagi mashq va qaytish qoidasi o‘rniga shu ishlaydi. Raqamlar agentniki, `portal/play.py` boshida turadi.

- **Mashq:** ko‘pi bilan yarim jon oladi, nechta xato bo‘lsa ham. Xatosiz mashq bepul, lekin kuniga 3 marta, keyin u ham yarim jon oladi.
- **O‘yin:** avvalgidek yarim jon. Daraja testi bepul.
- **Qaytish:** yarim jon 45 daqiqada (oldin 1 soat). Hammasi 7,5 soatda, ya’ni ertalab to‘la bo‘ladi.
- **O‘zgarmadi:** 5 ta yurakcha, kunlik vazifalar va do‘st taklifi to‘ldiradi, Sarhad o‘quvchisiga cheklov yo‘q.
- **Simulyatsiya** (kuniga 3 marta kirsa, jami o‘yin vaqti): qiynaladigan bola 14 → 37 daqiqa, a’lochi 43 → 32 daqiqa. Birinchi kirishda hammaga 23–28 daqiqa yetadi.

## D77 — Umumiy toifa: vaqt va har tomonlama mehnat, 2026-12-28

Egasi eng yuqori daraja oson olinmasin, o‘yin, faollik, coin va mehnat birga hisoblansin dedi. Raqamlar agentniki, bitta joyda turadi: `portal/awards.py`.

- **Bitta manba:** `portal/effort.py` hamma mehnatni yozuvlardan sanaydi, nishon ham, toifa ham shundan chiqadi. Bazada saqlanmaydi: baho yoki coin tuzatilsa, toifa ham tuzaladi.
- **Mehnat bali:** faol kun 10, to‘g‘ri javob 1, o‘yin 3, kunlik vazifalar 15, kelgan dars 20, imtihondan 90+ 50, darsda olingan coin 2, o‘quvchi bo‘lgan do‘st 50. Bu ball sarflanmaydi, XP va coindan alohida.
- **Kunlik chegara:** kuniga 30 ta javob, 5 ta o‘yin, 3 ta xatosiz mashq sanaladi. Bir kechada yig‘ib bo‘lmaydi.
- **Toifa shartlari (hammasi kerak):** Bronza 150 ball va 5 faol kun, Kumush 700/20, Oltin 2500/50, Yoqut 6000/100, Olmos 12000/180 hamda 60 dars va 500 coin, Afsona 20000/300 hamda 120 dars va 1000 coin.
- **Olmos va Afsona faqat Sarhad o‘quvchisiga:** ular dars va coin talab qiladi. Mehmon Yoqutgacha chiqadi.
- **Hisob-kitob:** Afsonaga har kuni to‘liq ishlagan bola 43 haftada, haftada 6 kun ishlagani 50, 4 kun ishlagani 94 haftada yetadi.
- **Nishon chegaralari (D76 o‘rniga):** Bilimdon 50/250/1000/3000/6000/10000, Bexato 1/10/50/150/400/900, O‘yinchi 5/30/150/500/1000/1800, Vazifachi 1/10/50/100/200/300, Faol o‘quvchi 100/300/600/1000/1800/3000. Qolganlari o‘zgarmadi.

## D76 — Nishonlarda olti bosqich, 2026-12-28

Egasi bosqichlar ko‘payib, har biri kuchliroq rang va harakat bilan chiqishini so‘radi. Chegaralar agentniki.

- Bosqichlar: Bronza, Kumush, Oltin, Yoqut, Olmos, Afsona. Birinchi uchtasining chegarasi o‘zgarmadi, olingan nishon yo‘qolmaydi.
- Yangi uch bosqich chegarasi: Olov 60/120/365, Bilimdon 2500/5000/10000, Bexato 100/250/500, O‘yinchi 250/500/1000, Vazifachi 100/200/365, Intizomli 60/100/150, A’lochi 15/20/25, Faol o‘quvchi 3000/5000/8000, Do‘st 15/20/30.
- Yoqut dafna shoxli, Olmos muz kristalli, Afsona tojli va qanotli. Karta hoshiyasi va tabrik ham bosqichga qarab kuchayadi. Nishonlar sahifasida olti bosqich qatorda ko‘rinadi.
- Ramkalar `static/miniapp/awards/frame-4…6.svg` va `ribbon-4…6.svg`, o‘zimiz chizganmiz. Telefonda harakat o‘chirilgan bo‘lsa, tinch turadi.

## D75 — Nishonlar uch darajali va hammaga, 2026-12-28

Egasi nishonlarni qayta ko‘rib, takomillashtirishni so‘radi. Yechim agentniki.

- Har nishonda uch daraja: bronza, kumush, oltin. Sahifada keyingi daraja uchun nima qilish kerakligi yoziladi.
- Hammaga: Olov (3/7/30 kun), Bilimdon (50/250/1000 to‘g‘ri javob), Bexato (1/10/50 marta), O‘yinchi (5/30/100 o‘yin), Vazifachi (1/10/50 kun).
- Faqat Sarhad o‘quvchisiga: Intizomli (5/10/30 dars), A’lochi (1/3/10 marta 90+), Faol o‘quvchi (100/500/2000 coin), Do‘st (1/3/10 o‘quvchi bo‘lgan do‘st). Mehmon ularni yopiq ko‘radi.
- Bosh sahifada eng yaqin nishon turadi. Yangi daraja bir marta aytiladi, telefonning o‘zi eslab qoladi.
- Egasi so‘rovi: har nishonning o‘z rangli rasmi bor (`static/miniapp/awards/`), o‘zimiz chizganmiz. Daraja ramka rangi, toshlari va lentadagi yulduzlar sonidan bilinadi, olinmagani xira turadi. Olingan nishon o‘z rangida yog‘du sochadi va yaltiraydi; olingan nishonning rasmi harakatlanadi (olov yonadi, qo‘ng‘iroq chalinadi). Yangi daraja katta tabrik va konfetti bilan chiqadi, 3 soniyada o‘zi yopiladi. Telefonda harakat o‘chirilgan bo‘lsa, hammasi tinch turadi.
- Nishon uchun coin yoki XP berilmaydi. Avvalgidek yozuvlardan hisoblanadi, bazada saqlanmaydi. «Birinchi qadam» olib tashlandi.

## D74 — Tekshiruvning ikkinchi qismi: nishon, coin jami, maosh, himoya, 2026-12-28

Egasi 6–11-kamchiliklarni tuzatishni so‘radi. Yechim agentniki.

- **Foizsiz o‘qituvchi:** foizi yo‘q dars uchun ulush 0 yoziladi, boshqalarning maoshi to‘xtamaydi. Foiz kiritilgach, yetishmagan ulush shu oyga qo‘shiladi. Hisobotda «Foizi kiritilmagan» belgisi turadi.
- **Maosh hisobi** faqat yangi to‘lovlarni o‘qiydi, butun tarixni emas.
- **Coin:** oylik hisobotda har kim jami qancha coin bergani va qanchasi qaytarilgani ko‘rinadi, CSV’da ham.
- **«Intizomli» nishoni** belgilangan davomatdan sanaladi. Bekor bo‘lgan dars hisobga kirmaydi.
- **GitHub:** `main` himoyalangan. `test`, `cloudflare-schema` va `advisory-scan` yashil bo‘lmasa, hech kim, egasi ham, qo‘sha olmaydi. Repo yopilganda bepul tarifda himoya ishlamay qolishi mumkin, o‘shanda qayta tekshiriladi.
- **Eski server kodi** (`deploy/`, `scripts/`) Cloudflare haqiqiy sinovdan o‘tguncha zaxira bo‘lib qoladi, keyin o‘chiriladi.

## D73 — 6 raqamli parol va Cloudflare’da birinchi ishga tushirish, 2026-12-28

Tekshiruvdan keyingi tuzatish, yechim agentniki.

- Birinchi parol `sarhad` va 6 raqam (D70, D71 dagi 4 raqam o‘rniga). Eski 4 raqamlisi ham ishlaydi. Kunlik urinish chegarasi ataylab yo‘q: bir bola boshqasining hisobini kun bo‘yi yopib qo‘ya olardi.
- Profil rasmi uchun Telegramning har bir javobi ko‘pi bilan 3 soniya kutiladi, chunki bulutda so‘rovlar navbat bilan bajariladi.
- Bo‘sh bulut bazasida birinchi ega yoki tungi nusxa sirlar orqali tayyorlanadi. Odami bor bazaga tegilmaydi. Tiklash yangi nomli obyektga bo‘ladi, eskisi saqlanadi.
- Tungi nusxa olinmasa, bot egasiga yozadi. Bitta so‘rovga 5 daqiqagacha protsessor vaqti.
- Haqiqiy Cloudflare’da hali sinalmagan.

## D72 — Ketgan o‘quvchi va yopilgan guruh, 2026-12-28

Egasi tekshiruv natijasidan keyin tuzatishni so‘radi. Yechim agentniki.

- «Markazdan ketdi» bitta amal: bugun oxirgi kun, barcha guruhlardan chiqadi, coin 1 oyga muzlaydi. Holatni tahrirlash yoki arxivlash ham shunday ishlaydi.
- Guruh yopilsa, ertadan keyingi darslar bekor bo‘ladi, xona bo‘shaydi, o‘quvchilar guruhdan chiqadi.
- Chiqqan hisob o‘qilgan darslarga qarab kamayadi, keyingi oylarniki 0 bo‘ladi. Ortiqcha to‘langan pul o‘quvchining bo‘sh puliga qaytadi. Hisob hech qachon ko‘paymaydi.
- Qo‘lda tuzatilgan yoki narxi o‘zgargan hisobga tegilmaydi, administratorga xabar chiqadi.
- O‘tgan sana bilan chiqarib bo‘lmaydi, avvalgi qoida saqlanadi.

## D71 — Birinchi parol takrorlanmaydi, 2026-12-28

Egasi so‘rovi. Markaz bergan parol (`sarhad` va 4 raqam) bir vaqtda faqat bitta o‘quvchida bo‘ladi, yangisi yaratilganda ham. Parolning o‘zi saqlanmaydi: bazada server kaliti bilan olingan belgisi turadi (`given_mark`), solishtirish shu orqali. O‘quvchi o‘zi parol tanlaganda bu ko‘rinishdagi parol qabul qilinmaydi. O‘quvchilarning o‘zi tanlagan parollari solishtirilmaydi: «bu parol band» deyish boshqaning parolini oshkor qilardi, login esa baribir har kimda boshqa.

## D70 — O‘quvchining sodda login va paroli, 2026-12-26

Egasi so‘rovi: login `student1111`, parol `sarhad1111`, oxiridagi raqam har kimda boshqa, keyin o‘quvchi parolni o‘zi almashtiradi.

- **Login:** `student` va o‘quvchi ID’sining raqami: SLC-00012 → `student0012`. Eski ID bilan ham kirsa bo‘ladi, bosh harf va bo‘sh joy xalaqit bermaydi.
- **Birinchi parol:** `sarhad` va 4 ta tasodifiy raqam. U login raqami bilan bir xil bo‘lmaydi (egasining misolidan farqi): bir xil bo‘lsa, har bola do‘stining hisobiga kirib, coinini ishlatib yuborardi.
- **Himoya:** bir telefondan 5 ta, bitta hisobga jami 10 ta xato urinishdan keyin 15 daqiqa kutiladi. 4 raqamli parol avvalgi 8 belgilidan kuchsizroq, shuning uchun o‘quvchiga almashtirish tavsiya qilinadi.
- **Guruhga birdaniga:** Guruh → Guruh sozlamalari → «Ilova parollari». Paroli yo‘qlarga yaratadi, qirqib tarqatiladigan varaqa chiqadi. Bor parollar o‘zgarmaydi. Parol bazada ochiq saqlanmaydi, shuning uchun faqat bir marta ko‘rinadi.
- **Almashtirish:** ilovada Profil → «Parolni o‘zgartirish», kamida 6 belgi. Boshqa telefonlardagi kirish yopiladi. Unutsa, administrator o‘quvchi sahifasida yangisini yaratadi.

## D69 — Oylik hisob hammaga birdaniga, 2026-12-26

Egasi tasdiqladi: har oy boshida hisob bittalab emas, hammaga birdaniga chiqariladi. Quyidagi tafsilotlar texnik tanlov.

- **Joyi:** To‘lovlar → Oylik hisoblar → «Hammaga hisob chiqarish». O‘tgan, shu va keyingi oy tanlanadi. Avval ko‘rsatiladi, tugma aynan ko‘rsatilganini saqlaydi yoki hech narsani saqlamaydi.
- **Hisoblash** bittalab chiqarilgandagi bilan bir xil (D68 dagi oy o‘rtasida kiritilgan jadval qoidasi ham). Hisobi bor o‘quvchiga ikkinchi marta chiqmaydi, shuning uchun keyin qo‘shilganlar uchun yana bosish mumkin.
- **To‘lash kuni:** oyning 1-kuni, kechroq chiqarilsa o‘sha kun. Undan oldin qarz emas. Muhlat (masalan, 5-sanagacha) berilmagan, egasi xohlasa qo‘shiladi.
- **Avans:** o‘quvchi oldindan to‘lagan va hisobga bog‘lanmagan pul uning yangi hisobiga avtomatik o‘tadi, eng eskisidan boshlab. O‘qituvchi ulushi uchun avvalgi qoida o‘zgarmagan: pul bog‘langan oyga kiradi.
- **Kutib turadiganlar:** jadvali yo‘q yoki oy o‘rtasida tugaydigan guruh, narxi yozilmagan guruh, sanasi kiritilmagan tanaffusdagi yoki ketgan o‘quvchi. Sababi yoziladi, qolganlarga to‘sqinlik qilmaydi.

## D68 — O‘quvchilar ro‘yxatini birdaniga kiritish, 2026-12-26

Egasi so‘rovi: haqiqiy o‘quvchilar bir marta kiritiladi, hamma oy boshidan to‘lashga o‘tadi. Quyidagi tafsilotlar texnik tanlov.

- **Joyi:** O‘quvchilar → «Ro‘yxatdan kiritish». Excel’dan nusxalab qo‘yiladi, bir martada ko‘pi bilan 50 o‘quvchi. Fayl yuklanmaydi va saqlanmaydi.
- **Ustunlar:** ism familiya, guruh, ota-ona ismi, ota-ona raqami, oylik narx, qachongacha to‘lagan. Guruh saytda jadvali bilan oldin ochilgan bo‘ladi.
- **Tekshirish** ro‘yxatni haqiqatan kiritib, qaytarib oladi. Bitta xato bo‘lsa ham hech kim saqlanmaydi. Ko‘rsatilgandan keyin biror narsa o‘zgargan bo‘lsa, qayta ko‘rish so‘raladi. O‘sha ro‘yxat ikkinchi marta kiritilsa, o‘quvchi takrorlanmaydi.
- **Birinchi hisob:** to‘langan oxirgi kungacha muzlatish yoziladi, hisob ertasi kundan oy oxirigacha bo‘lgan darslar uchun, keyin har oy to‘liq. Saytdan oldin olingan pul to‘lov sifatida yozilmaydi.
- **Jadval oy o‘rtasida kiritilgan guruh:** oyning o‘tib ketgan darslari ham hisobga olinadi, buning uchun o‘sha oyga alohida tarif yoziladi. Aks holda qolgan 2 dars uchun to‘liq oy narxi chiqardi.
- **To‘lov muddati** — birinchi to‘lanmagan kun. O‘sha kun kelmaguncha hisob «Qarzdorlar»da ham, guruhdagi rangli belgida ham qarz emas.
- **Muddati o‘tganlar:** hisob bugundan boshlanadi (D38), oldingi kunlar qarzi kiritilmaydi, bu haqda qatorda yoziladi.

## D67 — Profil rasmi Telegramdan va qisqa xabarlar, 2026-12-25

Egasi qarori.

- **Rasm o‘zi keladi:** o‘qituvchi yoki o‘quvchi ilovani Telegramda ochganda, bot uning hozirgi profil rasmini oladi. Rasm bazamizda saqlanadi (256×256 JPEG), Telegramda almashsa, keyingi ochilishda yangilanadi.
- **Bot API, `photo_url` emas:** `initData` dagi manzil bo‘lmasligi yoki SVG bo‘lishi mumkin, bot esa oddiy rasm faylini beradi. Kimligi Telegram imzolagan ma’lumotdan olinadi.
- **O‘qituvchi:** saytdagi rasmi ham shu. Saytda qo‘lda yuklangan rasm almashtirilmaydi, o‘chirilgan Telegram rasmi o‘zi qaytmaydi, yangisi keladi.
- **O‘quvchi:** rasmni faqat o‘zi, profilida ko‘radi. Reyting va xodimlar sahifalarida chiqmaydi. Mehmonlardan rasm olinmaydi.
- **Rasm yo‘q bo‘lsa** (qo‘yilmagan yoki maxfiylik sozlamasida yopilgan), ismning bosh harfi qoladi.
- **Xabarlar qisqa:** «Saqlandi» yoki «+5 coin berildi» 2,4 soniya ko‘rinib yo‘qoladi, sahifa yangilansa qaytmaydi. Xato xabari esa turadi.

## D66 — Telegram ilovada o‘qituvchi bo‘limi va kirish sahifasi, 2026-12-25

Egasi qarori.

- **Birinchi sahifa:** ikkita katta tugma — «Yangi foydalanuvchi» va «Sarhad o‘quvchisi», pastida kichik «O‘qituvchiman». Do‘st havolasi avvalgidek to‘g‘ri ro‘yxatdan o‘tishga olib boradi.
- **O‘qituvchi** saytdagi login va paroli bilan kiradi, sessiya 30 kun. Pastki menyu: Guruhlarim, Profil. Administrator va egasi ilovadan foydalanmaydi.
- **Qoidalar saytdagidek:** faqat o‘z guruhlari, davomat faqat dars kunida, bir martada ko‘pi bilan 100 coin, bor coindan ortiq ayirib bo‘lmaydi, tarix saqlanadi. Har belgi bosilishi bilan saqlanadi; saqlanmasa, belgi qaytadi va sababi aytiladi. Hamma belgilangach «Tayyor» chiqadi: saqlaydi va guruhlar sahifasiga qaytaradi. O‘sha kunning oxirigacha tahrirlash mumkin.
- **Guruhlar katta tugma bo‘lib turadi** (egasi qarori), bugun darsi borlari birinchi, davomat kutayotgani ajralib turadi. Ichida bitta ro‘yxat: dars kuni davomat, har doim coin. Darsi yo‘q kuni davomat o‘rnida qo‘ng‘iroq tugmasi, dars kuni qo‘ng‘iroq o‘quvchi sahifasida: raqam +998 90 123 45 67 ko‘rinishida turadi, tugma telefonga o‘tkazadi.
- **Coin:** umumiy coin ko‘rinib turadi, tagida darhol bo‘sh joy va «Coin» tugmasi: 5 qo‘shadi, -3 ayiradi, saytdagi jurnaldagidek (egasi qarori: tayyor miqdorlar, + va − belgilari, berish va ayirish tugmalari kerak emas). So‘ng guruh ro‘yxati qaytadi. «Oyligim» summasi faqat bosganda ochiladi. Baho, imtihon va materiallar saytda qoladi.
- **Mehmon profilida «Hisobdan chiqish»:** adashib kirgan o‘quvchi yoki o‘qituvchi uchun. Natijalar o‘chmaydi: birinchi sahifada «… bo‘lib davom etish» turadi, ismi va raqami mos o‘quvchi ID bilan kirsa, ular uning hisobiga o‘tadi.

## D65 — Do‘st uchun 1 coin, mehmonga to‘la jon, 2026-12-25

Egasi qarori. D57 dagi 100 coin va «mehmon havola bera olmaydi» bekor.

- **O‘quvchi:** do‘sti kursga yozilib, o‘qishni boshlasa, 1 coin. Tasdiqlash tartibi D57 dagidek, miqdor «Takliflar» sahifasida o‘zgaradi.
- **Mehmon:** do‘sti uning havolasidan ro‘yxatdan o‘tishi bilan jonlari 100% to‘ladi. Taklif saqlanmaydi. O‘zining raqami bilan qayta kirgan odam hisobga o‘tmaydi.
- **Coin va sovg‘alar** faqat Sarhad o‘quvchilariga. Mehmon do‘konni ko‘radi, buyurtma bera olmaydi.

## D64 — Rahbariyatning dars jadvali: kun, toq va juft kunlar, hafta, ro‘yxat, 2026-12-25

Egasi so‘rovi va namunasi: soatlik to‘r, ustunlarda xonalar, kartochkada guruh nomi, fan, o‘qituvchi va o‘quvchi soni; toq, juft kunlar va yakshanba hisobga olinsin.

- «Darslar» rahbariyatga **Kun** bilan ochiladi. **Toq kunlar** — Du, Cho, Ju, **Juft kunlar** — Se, Pay, Sha: guruhning bir xil darsi uch kunda bitta kartochka, faqat ayrim kunlarda bo‘lsa, kunlari yoziladi. **Hafta**da ustunlar — yetti kun, yakshanba doim ko‘rinadi. Avvalgi ro‘yxat ham qoldi, o‘qituvchi sahifasi o‘zgarmadi.
- Kartochka bo‘yi dars davomiyligiga mos. Jadval faqat ish vaqtini ko‘rsatadi: 08:00–20:00 (egasi qarori). Dars, haftalik jadval va guruh formalari bu oraliqdan tashqari vaqtni qabul qilmaydi. Ilgari kiritilgan tashqaridagi dars jadval ustida nomi bilan aytiladi, shunda uni tuzatish mumkin. Butun markazning haftasida bir vaqtda ko‘p dars bo‘ladi, shuning uchun u yerda kartochkalar soat bo‘yicha ustma-ust turadi.
- Har fanga bitta rang (8 ta), fan yaratilgan tartibda beriladi. Oq yozuv o‘qiladigan bo‘lishi uchun ranglar namunadagidan biroz to‘q.
- Bo‘sh joy yangi dars formasini xona, sana va vaqt bilan ochadi; toq va juft kunlarda — uch kuni belgilangan yangi guruh formasini. To‘qnashuvni avvalgidek saqlash paytida xizmat qatlami tekshiradi.

## D63 — O‘qituvchi foizini administrator bir marta kiritadi, egasi o‘zgartiradi, 2026-12-25

Egasi qarori.

- **Kiritish:** o‘qituvchi hisobi ochilayotganda foiz majburiy so‘raladi va shu oyning birinchi kunidan kuchga kiradi. Foizi yo‘q eski o‘qituvchiga administrator «O‘qituvchilar» sahifasidan bir marta kiritadi, u birinchi darsidan boshlab hisoblanadi.
- **O‘zgartirish:** faqat SUPERADMIN, `payroll.set_rate`. Yangi foiz ertadan yoki undan keyingi kundan boshlanadi, avvalgi darslar eski foizda qoladi: bazadagi himoya eski foizni qayta yozishga yo‘l qo‘ymaydi.
- Kelishuvni qo‘lda ochish va yakunlash ham faqat egasida. Administrator kelishuvlar tarixini ko‘radi.

## D62 — Eslatma har kimning o‘z soatida, hisobni o‘chirish raqam tasdig‘i bilan, 2026-12-25

Egasi qarori. D52 dagi «har kuni 19:00» bekor.

- **Eslatma** kuniga bitta, faqat Telegram orqali. Bugun o‘ynagan yoki eslatmani o‘chirganga bormaydi. Ketma-ket ikki kun bir xil matn chiqmaydi (`portal/reminders.py`: 7 ta olovli, 13 ta oddiy matn).
- **Ko‘rinishi** (egasi namunasi bo‘yicha): qalin salomlashuv (tong, kun yoki kech), kunning matni, olov (streak) qatori va «🎯 Mashqni boshlash» tugmasi. Olovi yo‘q odamga ham olov eslatiladi. Tugma manzili `DJANGO_CSRF_TRUSTED_ORIGINS` dagi birinchi HTTPS manzil.
- **Soat:** odam oxirgi 30 kunda eng ko‘p o‘ynagan soat, 9:00–21:00 oralig‘ida. Kamida ikki kunda takrorlanmasa, 19:00. Telefondagi boshqa faollikni ilova ko‘ra olmaydi.
- `send_reminders` har soat boshida bir marta ishlaydi. Bugungi o‘yin soatni o‘zgartirmaydi, shuning uchun bir odamga kuniga ikki marta bormaydi.
- **Raqamni tasdiqlash** alohida va bir marta: Profil’dagi havola orqali ilovadagi tugma yoki botga `/tasdiqlash`. Bot faqat yuboruvchining o‘z kontaktini qabul qiladi. Tasdiqlangach raqam tagida yashil «Tasdiqlangan» turadi, administrator ham uni «Mehmonlar» ro‘yxatida ko‘radi.
- 15 yoshgacha ota-onaning raqami yozilgan, uni ota-ona tasdiqlaydi. Kattalar raqamni xato yozgan bo‘lsa, Telegram bergan to‘g‘ri raqam yoziladi.
- **Hisobni o‘chirish** Profil’ning eng pastida, qizil, faqat mehmonga va faqat raqam tasdiqlangan bo‘lsa. Ikki marta so‘raydi, ikkinchi «ha» dan keyin o‘chiradi.
- Do‘sti uchun coin berilgan mehmonning ismi va raqami o‘chadi, taklif yozuvi qoladi.
- O‘quvchi hisobini o‘zi o‘chira olmaydi: u markaz yozuvi.

## D61 — Bir yil kirmagan mehmon o‘chiriladi, 2026-12-25

Egasi qarori: har bir foydalanuvchi qimmatli ma’lumot. Tizim o‘zi faqat 12 oy umuman kirmagan mehmonni o‘chiradi.

- **Kirish:** ilova ochilgan kun `Player.seen_on` ga kuniga bir marta yoziladi. O‘ynash shart emas. Brauzerdagi bir yillik cookie ham shu payt yangilanadi.
- **O‘chirish:** `forget_guests` har kecha zaxira nusxadan keyin ishlaydi. Mehmonning ismi, telefoni, Telegram raqami, mashqlari, arizasi va to‘lanmagan taklifi o‘chadi. Zaxira nusxalarda yana 30 kun turadi.
- **Tegilmaydi:** o‘quvchi (faol, ketgan yoki arxivdagi) va do‘sti uchun coin berilgan taklif.

## D60 — O‘qituvchi o‘z o‘quvchilari to‘lovini va o‘z ulushini ko‘radi, 2026-12-25

Egasi qarori. D04 dagi «teacher hech kimning maoshini, shu jumladan o‘zinikini, ko‘rmaydi» qoidasining o‘ziga tegishli qismi bekor. Boshqa o‘qituvchining foizi, maoshi va o‘quvchilari yopiqligicha qoladi: sahifa manzili o‘qituvchi ID sini qabul qilmaydi.

- **Qayerda:** o‘qituvchi bosh sahifasida (profil) shaxsiy kartaning tagida qisqa karta va menyuda «Oyligim», to‘liq sahifa `/reports/mine/` (oylar bo‘yicha).
- **Nimalar:** sizga hisoblandi, qolganlar to‘lasa yana qancha, qo‘lga berilgan va qoldiq, to‘lagan / chala / to‘lamagan / hisob yozilmagan soni. Har o‘quvchida oylik narx, chegirma, to‘lashi kerak, to‘ladi, qoldi va o‘qituvchi ulushi.
- **Hisob** maoshniki bilan bir xil (D08, D09): ulush amalda tushgan va hisobga ajratilgan puldan, chegirmadan keyin, dars sanasidagi foiz bilan. Rahbariyat hali maoshga kiritmagan to‘lovlar ham shu qoida bilan qo‘shiladi, shuning uchun raqam kiritishdan oldin va keyin bir xil.
- Hisob yozilmagan o‘quvchida taxminiy summa «≈» bilan chiqadi. Foiz kiritilmagan bo‘lsa, sahifa buni aytadi.
- To‘lov usuli, izohi va markazning umumiy tushumi ko‘rsatilmaydi.

## D59 — Mehmon o‘quvchi bo‘lsa, natijasi o‘zida qoladi, 2026-12-25

Egasi: ilova va sayt to‘liq bog‘langan bo‘lsin. Ilgari o‘quvchi bo‘lgan mehmon noldan boshlardi.

- **Qiziqqanlar** da «O‘quvchi qilish» yoki «O‘quvchi bo‘ldi» holati yangi o‘quvchi formasini ism, telefon va guruh bilan to‘ldirib ochadi. Forma saqlanganda mehmonning `Player` yozuvi o‘quvchiga bog‘lanadi: XP, seriya, daraja, maktab, ariza va taklif birga o‘tadi. Migratsiya kerak bo‘lmadi.
- Shu raqamli va ismi mos o‘quvchi allaqachon bo‘lsa, «Bog‘lash» tugmasi chiqadi. Raqamning o‘zi yetmaydi, chunki aka-ukalar bitta raqamda bo‘ladi. O‘quvchi mehmon o‘ynagan telefonida o‘z ID si bilan kirsa, shu shart bilan o‘zi bog‘lanadi.
- Bog‘langan mehmonning telefoni endi ID va parol so‘raydi, chunki coin faqat parol bilan ko‘rinadi (D42).
- Seriya hamma uchun bir xil: shu kuni kunlik savol, mashq yoki o‘yin tugatilgan bo‘lsa, kun hisoblanadi.
- Bog‘lashni sayt orqali bekor qilib bo‘lmaydi.

## D58 — Sovg‘alar ro‘yxati, 2026-12-24

Egasi bergan ro‘yxat: 70 dan 600 coingacha 10 bosqich, har birida 3 ta sovg‘a. Ro‘yxat, Uzumdagi narx va havolalar `gamification/gifts.py` da.

- Do‘konga `manage.py load_gifts --username <admin> --hide-others` qo‘yadi. Buyruq qayta ishlatilsa, bor sovg‘aga tegmaydi. Keyingi o‘zgarishlar saytdagi «Coin va sovg‘alar» sahifasida.
- Rasmlar erkin litsenziyali, manbalari `static/gifts/CREDITS.md` da. Uzum sahifalaridagi rasmlar olinmadi. Rasm sovg‘aning o‘zi emas, shunga o‘xshash buyum.
- Hisob: ro‘yxatda 1 coin taxminan 130–260 so‘mga to‘g‘ri keladi. Egasining rejasi: har darsda 5 coin, oyiga 60 coingacha. Coinni o‘qituvchi beradi, avtomatik emas.

## D57 — Do‘stni taklif qilish mukofoti, 2026-12-24

- Har bir faol o‘quvchining profilida o‘z havolasi bor. Havoladan kirgan yangi mehmon o‘sha o‘quvchiga yoziladi. Mehmonlar havola bera olmaydi, chunki coin faqat Sarhad o‘quvchisiga.
- **Coin faqat do‘st o‘quvchi bo‘lib, guruhda o‘qishni boshlaganda** beriladi. Avtomatik emas: tizim telefon raqami mos yangi o‘quvchini topadi, administrator **Qiziqqanlar → Takliflar** da tasdiqlaydi. Raqam boshqa bo‘lsa, o‘quvchi ID si yoziladi.
- Bitta do‘st uchun bir marta. Taklifdan oldin ham o‘quvchi bo‘lgan odam hisobga o‘tmaydi.
- **Miqdor** shu sahifada o‘zgaradi (1–1000). Boshlang‘ich qiymat 100: D58 ro‘yxatida bitta 100 coinlik sovg‘a (taxminan 19 000 so‘m) yoki 20 dars coini. Do‘st kelgan paytdagi va’da saqlanadi.
- Yozuv coin tarixida «Taklif: …» bo‘lib chiqadi va dars reytingiga kirmaydi.
- Cheklov: havola brauzerda ochiladi. Bot ulanganda Telegram havolasi (`startapp`) ham shu o‘quvchini tanishi kerak.

## D56 — Mini App: yangi o‘yinlar, o‘yinlar reytingi va yarimtalik jon, 2026-12-24

Egasi so‘radi: bolalar qiziqib qolsin, natija reytingda ko‘rinsin, oddiy foydalanuvchiga hech bir o‘yin cheksiz bo‘lmasin va qiziqqan odam sinov darsiga yo‘naltirilsin. D55 dagi «jon ketmaydi» va kunlik 30 XP o‘rniga shu qoidalar ishlaydi.

- **Yangi o‘yinlar:** Tez hisob (misollarni server tuzadi), Rost yoki yolg‘on, So‘z yig‘ish (ingliz va turk tili).
- **Jon:** 5 ta yurakcha, yarimtadan ketadi, ya’ni 10 ta imkoniyat. Mashqdagi xato yoki bitta o‘yin yarim jon oladi. Yarim jon 1 soatda qaytadi. Daraja testi jon olmaydi. Sarhad o‘quvchisiga cheklov yo‘q.
- **Yo‘naltirish:** jon kam qolganda natija sahifasida taklif chiqadi, tugaganda sinov darsiga yozilish sahifasi ochiladi. Qancha kutish kerakligi ham yoziladi.
- **O‘yinlar reytingi:** har o‘yin va fan bo‘yicha shu haftadagi eng yaxshi natija. Teng bo‘lsa, tezroq tugatgan oldinda. O‘yin oxirida o‘rin va oldindagi odam ko‘rinadi.
- **Bugungi vazifalar:** 20 ta to‘g‘ri javob, 2 xil o‘yin, 25 XP. O‘quvchining tugatilgan kunlik 5 savoli ham javob va XP hisobiga kiradi (egasi qarori, 2026-12-25). Uchalasi uchun kuniga bir marta 10 XP va to‘la jon beriladi. Mukofot `Round` jadvalida `quest` turi bilan turadi.
- **XP:** o‘yinlardan kuniga ko‘pi bilan 50, umumiy kunlik 100 chegarasi ichida (vazifa mukofoti bundan tashqari). Coin berilmaydi.
- `Player.lives` endi yarimtalarni sanaydi. Migratsiya kerak emas: `lives_at` bo‘sh bo‘lsa, jon to‘la.

## D55 — Mini App: kichik o‘yinlar, 2026-12-23

- **60 soniya:** bitta fandan ketma-ket savollar, osondan qiyinga. 3 ta xato o‘yinni tugatadi, shuning uchun taxminan bosish foyda bermaydi.
- **So‘z juftlash:** 10 ta so‘z, 90 soniya. Ingliz va turk tilida. Faqat birinchi urinishda topilgan juft XP beradi. So‘zlar `portal/words.py` da: ingliz tilida 120 ta, turk tilida 60 ta. Boshqa fanda so‘z ro‘yxati yo‘q, shuning uchun o‘yin ko‘rinmaydi.
- **XP:** to‘g‘ri javob 1 XP, o‘yinlardan kuniga ko‘pi bilan 30, umumiy kunlik 100 chegarasi ichida. Coin berilmaydi. XP umumiy reyting, maktablar jangi va ketma-ket kunlarga qo‘shiladi.
- **Jon** ketmaydi: joni tugagan mehmon ham ilovada qoladi.
- Vaqt va javoblarni server hisoblaydi, sahifaga to‘g‘ri javob yuborilmaydi.
- **O‘yinlar** pastki menyuda «Bosh»dan keyingi bo‘lim (egasi, 2026-12-24). Uni ro‘yxatdan o‘tmagan odam ham ko‘radi, o‘ynash uchun bir martalik ro‘yxat so‘raladi va o‘yinlarga qaytaradi.
- O‘yin `Round` jadvalida alohida `kind` bilan turadi, yangi jadval kerak bo‘lmadi.

## D54 — Mini App: Maktablar jangi, 2026-12-23

Egasi tasdiqlagan keyingi qism: har hafta qaysi maktab ko‘p ball yig‘adi. Maqsad o‘yinchi maktabdoshlarini olib kelishi.

- **Hisob:** maktabdagi hamma o‘yinchining (mehmon va Sarhad o‘quvchisi) shu haftadagi XP yig‘indisi. O‘rtacha emas, yig‘indi olinadi: yutish yo‘li yangi odam chaqirish. Dushanba kuni noldan boshlanadi, o‘tgan hafta g‘olibi ko‘rsatiladi.
- **Jangga kirish:** shu hafta kamida 3 kishi o‘ynagan maktab. Ro‘yxatda ko‘pi bilan 100 maktab chiqadi.
- **Maktab tanlash:** o‘quvchi faqat raqam yozadi (1–999), shuning uchun nomaqbul nom kirmaydi. Litsey va xususiy maktabni administrator qo‘shadi, kerak bo‘lsa maktabni jangdan oladi.
- **Almashtirish** 30 kunda bir marta, eski ball yangi maktabga o‘tmaydi. Birinchi tanlovda shu haftadagi ball hisobga kiradi.
- **Taklif havolasi** yangi odamni ro‘yxatdan o‘tgach shu maktabga qo‘shadi. Taklif uchun mukofot yo‘q: u keyin, do‘st kursga yozilganda beriladi.
- Coin berilmaydi. Ismlar qisqa ko‘rinishda chiqadi.
- Cheklov: raqam bir shahar ichida yagona deb olingan. Boshqa tumanlar qo‘shilsa, maktabga tuman kerak bo‘ladi.

## D53 — Mini App hammaga ochiq: mehmonlar, jonlar, daraja testi, 2026-12-23

Egasi qarori: ilovadan hamma foydalanadi, maqsad yangi o‘quvchi jalb qilish. «Premium» sotilmaydi: u Sarhad o‘quvchisi bo‘lishdir.

- **Mehmon** `Player` jadvalida turadi, `Student` yoki `User` emas. CRM, coin, guruh va kontest unga yopiq. O‘quvchining ham `Player` yozuvi bor, u faqat mashq uchun.
- **Birinchi kirish** bir marta so‘raydi: ism, yosh, jins, telefon va rozilik. 15 yoshgacha ota-onaning raqami so‘raladi. Telegram orqali qaytgan mehmon imzolangan `initData` bilan o‘zi kiradi; brauzerda imzolangan cookie bir yil saqlanadi. Bir IP’dan yangi hisoblar soni cheklangan.
- **Savol darajasi** beshta: oson, o‘rta, o‘rta+, qiyin, juda qiyin (`Question.grade`). Eski `level` (1–3) kontestlar uchun qoladi va `set_grade()` ikkalasini birga yozadi.
- **Jon:** mehmonda 5 ta, xato javob bittasini oladi, har 2 soatda bittasi qaytadi. Faol o‘quvchida cheklov yo‘q. Boshlangan mashqni jonsiz ham tugatish mumkin.
- **XP:** to‘g‘ri javob +2, mashqni tugatish +5, daraja testi +10, mashq va testdan kuniga ko‘pi bilan 100. Mashq uchun coin berilmaydi.
- **Daraja testi:** 10 ta moslashuvchan savol, fan bo‘yicha kuniga bir marta, jon olmaydi, test paytida «xato» deyilmaydi. Natija dalda beradi, lekin haqiqiy darajani aytadi.
- **Guruh tavsiyasi** faqat haqiqiy guruhdan: faol, bo‘sh joyi bor va o‘qituvchi yoki administrator darajasini belgilagan (`GroupGuide`). Mos guruh bo‘lmasa, administrator topib berishi aytiladi.
- **Umumiy reyting** haftalik XP bo‘yicha, mehmon va o‘quvchilar birga, TOP-100; ro‘yxatdan tashqaridagi o‘z o‘rnini pastda ko‘radi. Boshqalarga o‘quvchining ismi va familiyasining bosh harfi ko‘rinadi. Guruh va markaz reytingi faqat o‘quvchilarga.
- **Qiziqqanlar** sahifasida administrator sinov darsiga yozilganlarga qo‘ng‘iroq qilib, holatini belgilaydi va nomaqbul ismni reytingdan yashiradi.
- Ochiq savol: mehmon telefon raqamini saqlash va ota-ona roziligi ishga tushirishdan oldin huquqiy tekshiriladi.

## D52 — Mini App: Profil va reyting tuzilishi, 2026-12-23

- Owner: pastki menyuda «Coinlarim» o‘rniga «Profil»; coin tarixi yuqoridagi coin belgisidan ochiladi. Reyting faqat «Guruhim» va «Markaz» (o‘quvchi fanidagi hamma). Bir nechta guruh yoki fan bo‘lsa, tagida ikkinchi tanlov chiqadi. Guruhlar ligasi Profil ichida.
- Tugmalar qizil emas, fon (osmon) rangida; qizil logotipda qoladi.
- Eslatma: `send_reminders` har kuni 19:00 da bugungi savolni yechmagan, Telegram orqali kirgan va eslatmani o‘chirmagan o‘quvchiga yozadi. Fikr: kuniga 3 tagacha xabar, administrator ko‘radi.
- Do‘stni taklif qilish 3-bosqichda, sayt internetga chiqqach. Pullik tarif va o‘quvchi tuzadigan test qo‘shilmaydi.

## D51 — Savollarni o‘qituvchi yozadi, 2026-12-22

Owner qarori: savolni administrator emas, shu fan o‘qituvchisi qo‘shadi, tahrirlaydi va tasdiqlaydi, chunki administrator fanni bilmaydi. Administrator va egasi savollarni va fan o‘qituvchilarini faqat ko‘radi. O‘qituvchi saqlagan savol darrov tasdiqlangan hisoblanadi; tasdiqlash qadami tayyor qoralamalar uchun. Kontestni ochish va coin berish boshqaruvda qoladi. Bu D49 dagi «administrator tasdiqlaydi» va «matn o‘zgarsa, qoralamaga qaytadi» qoidalarini almashtiradi.

## D50 — Mini App: kontest va guruhlar ligasi, 2026-12-22

- Kontestni administrator ochadi: bitta fan, 1–14 kun, 10 ta savol, 10 daqiqa, bitta urinish. Ball teng bo‘lsa, tezroq topshirgan yuqori turadi. Savollar ochilganda belgilanadi va kontest tugaguncha kunlik savollarda chiqmaydi. To‘g‘ri javoblar faqat kontest tugagach ko‘rinadi.
- Coin faqat boshqaruv natijani tasdiqlaganda beriladi: standart 50/30/20, bitta mukofot 100 dan oshmaydi, bir oyda tugaydigan barcha kontestlar uchun jami 1000 coin (`contests.MONTHLY_PRIZES`). Kamida 5 ta to‘g‘ri javob kerak. Bu coin oylik dars reytingiga qo‘shilmaydi.
- Liga: bir fandagi guruhlar, dushanbadan yakshanbagacha. Ball bitta o‘quvchiga to‘g‘ri keladigan to‘g‘ri kunlik javob, shuning uchun katta guruh ustun bo‘lmaydi. 3 tadan kam o‘quvchili guruh qatnashmaydi. Ligaga coin berilmaydi.

## D49 — Mini App: kunlik savollar, XP va fanlar, 2026-12-22

- Har bir kurs alohida fan. Savol kursga bog‘lanadi, o‘quvchi faqat o‘z faol guruhlari fanidan savol oladi; bir nechta fan bo‘lsa, ular kunma-kun almashadi. Streak va XP umumiy. Yangi fan uchun kod o‘zgarmaydi: kurs ochiladi va kamida 5 ta savol tasdiqlanadi.
- Kuniga 5 ta savol. To‘g‘ri javob +2 XP, tugatish +5 XP, 7/30/100 kun ketma-ketlik +50/+150/+500 XP. XP sarflanmaydi va coinga aylanmaydi, chunki coin haqiqiy sovg‘aga ketadi.
- O‘quvchiga faqat o‘qituvchi yoki administrator tasdiqlagan savol chiqadi. Matn o‘zgarsa, savol qoralamaga qaytadi. O‘qituvchi faqat o‘zi dars beradigan fanlarni ko‘radi.
- Kunlik natija doim saqlanadi, javob tafsilotlari 60 kundan keyin o‘chadi: jadval va kechalik D1 nusxasi cheksiz o‘smaydi.
- Nishonlar davomat, imtihon, coin va savol yozuvlaridan hisoblanadi, alohida saqlanmaydi.
- Keyinga qoldirildi (owner, 2026-12-22), hozir ilovada yo‘q: 1 vs 1 bellashuv avval bot bilan bo‘ladi. Raqib bot ekani ochiq yoziladi, XP kunlik chegarali, coin berilmaydi. Odam bilan duel o‘quvchilar ko‘payganda qo‘shiladi. Daraja tanlanmaydi, har bir fanda o‘zi moslashadi: osondan boshlanadi, ketma-ket 2 g‘alaba bir daraja ko‘taradi, 1 mag‘lubiyat bir daraja tushiradi.

## D48 — Worker + Durable Object + D1, 2026-12-22

Egasi qarori: sayt to‘liq Cloudflare’da, alohida PostgreSQL serverisiz ishlaydi. D43’dagi PlanetScale kerak emas.

- **Asosiy baza — bitta Durable Object ichidagi SQLite**, Django ham o‘sha yerda ishlaydi. D1 asosiy baza emas: unda ichida shart tekshiriladigan tranzaksiya yo‘q, coin va to‘lov uchun xavfli.
- **Tranzaksiya:** har `atomic()` bloki bitta `storage.transaction()`; ichma-ich rollback ishlaydi (workerd’da sinalgan). So‘rovlar navbat bilan bajariladi, bu PostgreSQL qulflari o‘rnini bosadi.
- **Himoyalar:** tarixni o‘zgartirmaslik, sanalar kesishmasligi va hafta kunlari SQLite triggerlarida (`cloudflare/guards.py`), har `migrate`dan keyin qayta quriladi.
- **D1:** har kecha 01:00 da to‘liq nusxa, 30 kun saqlanadi. Durable Object’ning o‘zida ham 30 kunlik ortga qaytish bor.
- **Rasmlar:** Cloudflare Images ochadi va kesadi. Python Workers’dagi Pillow eski, u bundle’ga kirmaydi (D44).
- **PostgreSQL rejimi saqlanadi** (`SARHAD_DB` berilmasa). Model o‘zgarsa ikkala migratsiya ham yaratiladi: oddiy va `SARHAD_DB=sqlite` bilan; CI ikkalasini tekshiradi.
- **Ma’lum cheklovlar:** uzoq bo‘sh turgandan keyingi birinchi ochilish sekin (lokalda ~12 s), shuning uchun 06:00–23:00 da har daqiqa uyg‘otiladi; qidiruv kirill harflarining katta-kichigini farqlaydi. Workers Paid shart: bepul tarifdagi 10 ms CPU parol tekshirishga yetmaydi.

## D47 — Kurs = fan, 2026-12-22

Egasi qarori: kurslar faqat fan nomi bilan, 4–5 ta. Daraja, narx, o‘qituvchi va jadval guruhda. Sabab: Mini App markaz reytingi kurs bo‘yicha, daraja alohida kurs bo‘lsa, fan reytingi bo‘linib ketadi.

## D46 — Mini App liquid glass uslubida, 2026-12-22

Egasi so‘radi: oq kartalar, ayniqsa kunduzi, yomon ko‘rinardi. Endi kartalar, menyu va tugmalar tog‘ surati ustidagi shaffof shisha, matn ikki rejimda ham oq. Kun va tun surat va shisha rangini almashtiradi. Fon harakati faqat ochilishda bir marta, chunki doimiy harakat shishani har kadrda qayta chizdirib, arzon telefonlarni sekinlashtiradi.

## D45 — Mini App reytingi: guruh va o‘z fani, 2026-12-22

Egasi qarori: fanlar aralashmaydi, ingliz tili o‘quvchisi faqat ingliz tili o‘quvchilari bilan solishtiriladi.

- **Guruhim:** o‘quvchining o‘z guruhi. **Markaz:** shu kursdagi barcha guruhlar.
- **Ikki fan:** har fanda alohida o‘rin, faqat shu fan darsida olingan coinlar bilan.
- **Hisob:** CRM reytingi kabi, shu oyda berilgan coinlar, qaytarilganlari ayirilgan. Sovg‘aga sarflash o‘rinni tushirmaydi.
- **Maxfiylik:** kirish shart, begona guruh yoki kurs ochilmaydi. Markaz reytingida boshqalar «Karimov A.» ko‘rinishida.

## D44 — Pillow CVE-2026-137940 uchun vaqtinchalik istisno, 2026-12-22

Egasi tasdiqladi. Pillow 13.0.0 ning ImageMath qismida xato topilgan, tuzatilgan versiyasi hali yo‘q. Ilova ImageMath’ni ishlatmaydi. Istisno faqat shu CVE uchun, boshqa zaifliklar tekshirilaveradi.

- **Himoya:** `accounts.tests` rasm qayta ishlanganda ImageMath yuklanmasligini tekshiradi. Yuklashda faqat JPEG, PNG va WebP qabul qilinadi, xatoga sabab bo‘ladigan TIFF rad etiladi.
- **Tugashi:** PyPI’da yangi Pillow chiqishi bilan CI qizaradi. Shunda `requirements.txt` yangilanadi va istisno olib tashlanadi. Bajarildi (2027-01-02): Pillow 13.1.0, istisno olib tashlandi.

## D43 — Sayt va baza Cloudflare orqali, 2026-12-22

Egasi yo‘nalishi: Contabo o‘rniga sayt ham, baza ham Cloudflare orqali yuritiladi, agent CLI orqali joylaydi. Texnik variant:

- **Sayt:** Cloudflare Containers, mavjud Docker image. Konteyner diski vaqtinchalik, shuning uchun unda ma’lumot saqlanmaydi.
- **Baza:** Cloudflare panelidan yaratiladigan va u orqali to‘lanadigan PlanetScale PostgreSQL 18. `btree_gist` va alohida rollar qo‘llanadi. Server Cloudflare’da emas, PlanetScale’da turadi.
- **Hali tekshirilmagan:** konteynerdan bazaga TLS ulanishi, qayta ishga tushish vaqti va migratsiya tartibi sinov muhitida isbotlanadi. Shungacha Contabo yo‘riqnomasi zaxira variant bo‘lib qoladi.
- **Egasi bajaradi:** Cloudflare hisobi, to‘lov va CLI kirishini brauzerda tasdiqlash. Shaxsiy ma’lumotlarni chet elda saqlash bo‘yicha huquqiy savol ochiq.

## D42 — O‘quvchi Mini App’i, coin almashtirish va muzlatish, 2026-12-22

Egasi qarorlari:

- **Kirish:** do‘kon Telegram botdan loginsiz ochiladi. Coinlarni ko‘rish va sovg‘aga almashtirish uchun login va parol kerak. Login — o‘quvchi ID’si (`SLC-00001`), parolni CRM yaratadi. Shu juftlik botda ham, saytdagi o‘quvchi sahifasida ham bir xil.
- **Coin o‘tkazish yo‘q:** o‘quvchilar coinni bir-biriga bera olmaydi, faqat sovg‘aga almashtiradi.
- **Ketgan o‘quvchi:** coinlari 1 oy muzlaydi. Qaytmasa yopiladi, tarix saqlanadi.

Texnik talqin:

- Uch rol o‘zgarmaydi: o‘quvchi `User` emas. Uning alohida imzolangan cookie’si faqat `/app/` da ishlaydi va CRM’da hech narsa ochmaydi.
- “Ketgan” — holati «Ketgan» yoki «Arxivlangan» bo‘lgan o‘quvchi. «Tanaffusda» coinni yo‘qotmaydi, lekin almashtirib ham bo‘lmaydi.
- Buyurtmada coin va qoldiq darhol kamayadi. Administrator topshirganini belgilaydi yoki bekor qiladi, bekor qilinsa coin qaytadi.
- `expire_frozen_coins` buyrug‘i har kuni bir marta ishga tushirilishi kerak. Coin tarixi o‘chirilmaydi, «Muddati tugagan» yozuvi qo‘shiladi.
- Ko‘rinish: kun/tun tugmasi, orqa fonda haqiqiy tog‘ cho‘qqisi (sarhad — cho‘qqi). Sovg‘aga tayyor surat tanlanadi yoki o‘z rasmi yuklanadi. Manbalar: `static/gifts/CREDITS.md`.
- Parol faqat yaratilganda bir marta ko‘rinadi, bazada xeshi saqlanadi. Voyaga yetmaganlar uchun avval ota-ona roziligi olinadi.

## D41 — Domen Cloudflare orqali, `.com` zonasidan, 2026-12-21

Egasi qarori: domen Cloudflare Registrar orqali olinadi, nom `.com` zonasidan qidiriladi. Aniq nom hali tanlanmagan.

- **Ro‘yxat va DNS:** domen ham, uning DNS’i ham Cloudflare’da turadi.
- **Serverga yo‘naltirish:** Contabo VPS IP kelgach, A yozuvi serverga qaratiladi.
- **Sertifikat:** TLS sertifikatini serverdagi Caddy oladi (D-hosting qarori o‘zgarmaydi).
  - Birinchi ishga tushirishda yozuv **DNS only** (kulrang bulut) holatida bo‘ladi, shunda Caddy sertifikatni to‘g‘ridan-to‘g‘ri oladi.
  - Keyin Cloudflare proxy yoqilsa, SSL rejimi faqat **Full (strict)** bo‘ladi.
  - Django’ga mijoz IP’si Caddy orqali to‘g‘ri yetishi alohida tekshiriladi.
- **Sozlamalar:** `SARHAD_DOMAIN`, `SARHAD_SITE` va `DJANGO_CSRF_TRUSTED_ORIGINS` tanlangan domenga moslanadi ([ENVIRONMENT](ops/ENVIRONMENT.md)).
- **Kim nima qiladi:** domenni sotib olish, to‘lov va Cloudflare hisobini egasi o‘zi bajaradi. Agent faqat sozlash bo‘yicha yo‘l-yo‘riq beradi.

## D40 — Ega nazorat qiladi, administrator kundalik ishni yuritadi, 2026-12-21

Egasi owner va admin vazifalarini ajratishni so‘radi. Agent taklifi, egasi lokal ko‘rikda tasdiqlaydi:

| Soha | Ega (superadmin) | Administrator |
| --- | --- | --- |
| Bosh sahifa: o‘quvchilar, tushum, qarz, davomat to‘liqligi, darslar | Ko‘radi | Ko‘radi |
| Oylik hisobot, maosh, o‘qituvchi foizlari, xarajatlar | Asosiy egasi | Spetsifikatsiya bo‘yicha qoladi |
| Qarzdorlar | Ko‘radi | Ko‘radi va to‘lov qabul qiladi |
| Guruhlar, o‘quvchilar, o‘qituvchilar | Ko‘radi (nazorat) | Yaratadi va yuritadi |
| Darslar, davomat tuzatish, jadval | Menyuda yo‘q | Yuritadi |
| Coin va mukofotlar | Menyuda yo‘q | Yuritadi |
| Kurslar, xonalar | Menyuda yo‘q | Yuritadi |
| To‘lov qabul qilish, oylik hisob yaratish | Menyuda yo‘q | Yuritadi |
| Xodimlar: admin tayinlash, bloklash, parol | Faqat ega | Faqat teacher |
| Amallar tarixi | To‘liq | Operativ |

Egasining menyusi uch bo‘lim: Nazorat (Bosh sahifa, Hisobot va maosh, Qarzdorlar), Markaz (Guruhlar, O‘quvchilar, O‘qituvchilar), Boshqaruv (Xodimlar, Amallar tarixi). Ro‘yxatlardagi “yaratish” tugmalari egaga ko‘rsatilmaydi. Bu ko‘rinish qarori: PROJECT_SPEC §3 dagi superadmin huquqlari serverda saqlanadi, shuning uchun admin yo‘q paytda ega kundalik sahifani to‘g‘ridan-to‘g‘ri havola bilan ochib ishni bajara oladi.

**Admin menyusi soddalashtirildi (egasi so‘rovi, 2026-12-21).** Admin menyusida faqat kundalik ish qoldi:
- **Kundalik ish:** Bosh sahifa, Darslar va davomat, Guruhlar, O‘quvchilar.
- **Pul:** To‘lovlar, Qarzdorlar.
- **Markaz:** O‘qituvchilar, Sozlamalar.

Kam ishlatiladigan bo‘limlar bitta **Sozlamalar** sahifasiga yig‘ildi: Kurslar, Xonalar, Coin va sovg‘alar, Hisobot va maosh, Amallar tarixi. Admin faqat o‘qituvchilarni boshqargani uchun "Xodimlar" sahifasi O‘qituvchilar bilan bir xil ishni qilardi. U admin menyusidan olib tashlandi: o‘qituvchi yaratish, bloklash va parol tiklash O‘qituvchilar sahifasida qoladi. Coin berish guruh jurnalida bajariladi. Server huquqlari o‘zgarmagan.

## D39 — Teacher interfeysi, qarzdorlar ro‘yxati va to‘lov belgisi, 2026-12-19

Egasi Modme’ga o‘xshash tuzilishni so‘radi va uch qaror berdi:

1. Teacher interfeysi maksimal sodda: yon panelda logotip (profilga olib boradi) va faqat o‘z guruhlari. Profil teacherning bosh sahifasi.
2. D24 moliya pauzasidan qarzdorlar ro‘yxati ochildi. Bu yangi pul amali emas, mavjud invoice va ajratmalardan o‘qiladigan ko‘rinish. Qarz qoidasi `invoice_state` bilan bir xil. Ro‘yxatni faqat egasi va administrator ko‘radi.
3. Guruh o‘quvchilari ro‘yxatida ism yonida kichik rangli nuqta turadi: yashil — to‘langan, qizil — qarzi bor, invoice bo‘lmasa nuqta yo‘q. Teacher faqat rangni ko‘radi, summa, oy va to‘lov tafsilotlari teacherga chiqmaydi.

## D38 — Baho muddati, o‘tgan sana bilan qo‘shish va xavfsizlik loglari, 2026-12-14

Egasi uchta siyosat savoliga javob berdi:

1. Teacher bahoni dars kunidan keyin 7 kun ichida kiritadi yoki o‘zgartiradi. 8-kundan boshlab dars baholari faqat ko‘rish uchun, server saqlashni rad etadi. Davomat qoidasi (faqat bugun) va imtihon natijalari o‘zgarmadi.
2. O‘quvchini guruhga o‘tgan sana bilan qo‘shish taqiqlandi: qo‘shilgan sana bugun yoki kelajakda bo‘ladi. O‘tgan darslar rosteri va davomati o‘zgarmaydi.
3. Production’da `django.security` hodisalari (noto‘g‘ri domen, CSRF xatosi va boshqa shubhali so‘rovlar) stderr’ga bitta JSON qator bo‘lib yoziladi: vaqt, hodisa turi, daraja, mijoz IP, route nomi va HTTP status. Xabar matni, yo‘l, query, header va forma ma’lumotlari yozilmaydi, chunki ularda tashqaridan kelgan yoki shaxsiy ma’lumot bo‘lishi mumkin.

## D37 — Login cheklovi chegaralari, 2026-12-14

Eski cheklov 5 ta xato urinishda IP manzilni 15 daqiqaga bloklardi va to‘g‘ri parolni ham rad etardi. Bitta Wi-Fi’dagi bir kishining xatosi butun markaz xodimlarini to‘xtatib qo‘yishi mumkin edi. Har qanday muvaffaqiyatli kirish IP hisoblagichini nolga qaytargani uchun bitta haqiqiy hisob bilan boshqa loginlarni taxmin qilish oson edi.

Endi 15 daqiqalik oynada uch hisoblagich bor: login+IP juftligi 5, login bo‘yicha 20, IP bo‘yicha 30 xato. Muvaffaqiyatli kirish faqat juftlik va login hisoblagichini tozalaydi. Oynadan eski xatolar yig‘ilmaydi. `prune_login_throttles` eskirgan yozuvlarni o‘chiradi. Teacher coin tarixi D36 3-banddagi kabi faqat joriy guruhlar bilan cheklandi. Agent tavsiyasi, egasi PR ko‘rigida tasdiqlaydi.

## D36 — Bugungi roster, coin berish chegarasi va teacher doirasi, 2026-12-04

Egasi 2026-12-03 auditidagi to‘rt savolga javob berdi:

1. Bugun guruhga qo‘shilgan o‘quvchi qo‘shilgan paytdan boshlab ko‘rinadi. U bugungi, hali tugamagan, rejalashtirilgan darslar rosteriga qo‘shiladi va teacher uni shu darsda belgilay oladi. Toshkent vaqti bo‘yicha tugagan bugungi darsga qo‘shilmaydi. O‘tgan va belgilangan yozuvlar o‘zgarmaydi.
2. Bir martalik coin berish 1–100 coin. Takroriy berish va kunlik umumiy miqdor cheklanmaydi. Q06 shu qism bo‘yicha almashtirildi. Ayirish balans bilan, admin tuzatishi va sovg‘a avvalgi texnik chegaralar bilan qoladi.
3. Teacher coinni faqat o‘ziga biriktirilgan faol guruhda ayiradi va faqat o‘z guruhlarini ko‘radi. Bu joriy server tekshiruviga mos.
4. Vorissiz yopilgan biriktirishdan keyingi darslarni admin belgilaydi. Teacher dars vaqti yoki jadvalini o‘zboshimchalik bilan o‘zgartira olmaydi. Joriy xulq saqlanadi.

## D35 — Alertlarni operator webhook’iga yo‘naltirish, 2026-11-29

Prometheus alertlarni shu muhitning Alertmanager servisiga yuboradi. Alertmanager `alertname` va `environment` bo‘yicha guruhlab, egasi tasdiqlagan HTTPS webhook’iga firing va resolved xabarlarini yuboradi. Endpoint secret fayldan olinadi. [Monitoring tartibi](ops/ALERTS.md#sozlash-va-lokal-tekshiruv).

## D34 — Deploy konfiguratsiyasi PRlarini mustaqil merge qilish, 2026-11-29

Egasi `deploy/` konfiguratsiyasi PR’lari uchun takroriy merge tasdig‘ini bekor qildi. Agent diff, tegishli lokal sinovlar, PR va branch CI’ni tekshirib, yashil natijada squash merge qiladi. Production deploy GitHub Environment tasdig‘i bilan qo‘lda ishga tushiriladi. Qolgan himoyalangan PR turlari bo‘yicha amaldagi talablar qo‘llanadi.

## D33 — Backup muvaffaqiyat metrikasini Node Exporter orqali uzatish, 2026-11-29

Backupning systemd xizmati muvaffaqiyatdan keyin muhitga ajratilgan Prometheus textfile yozadi. Node Exporter fayldan vaqtni o‘qiydi. [Heartbeat tartibi](ops/ALERTS.md#sozlash-va-lokal-tekshiruv).

## D32 — Backup jadvalini reliz muhitiga bog‘lash, 2026-11-29

Backup systemd instansi relizdagi `sarhad-staging` yoki `sarhad-production` Compose nomidan foydalanadi. Har instans o‘z checkouti, env fayllari va offsite prefixiga ulanadi. [Backup tartibi](ops/BACKUP_RESTORE.md#backup).

## D31 — Jadval, yo‘qlama va coin ustuvorligi, 2026-11-28

Egasi joriy topshirishda dars jadvali, yo‘qlama va coinni ustuvor deb tasdiqladi. «Keldi-ketdi» o‘quvchining darsda bo‘lgan yoki bo‘lmaganini mavjud Keldi/Kelmadi belgilari orqali qayd qilishni anglatadi. Darsning rejalashtirilgan vaqti jadvalda yuritiladi. Guruh va biriktirish ushbu oqimlar uchun zarur. To‘lov, chegirma, moliya va maosh rivojlantirilishi egasi qayta ochguncha pauzada. [Qabul mezonlari](ACCEPTANCE.md#besh-kunlik-asosiy-oqim-qabuli).

## D30 — R41 production tasdig‘ini ishga bog‘lash, 2026-11-27

Production relizi uchun GitHub Environment va main-only qoidasini registrydan oldin tekshirish tanlandi. Runner joriy birinchi run urinishida Environment tasdig‘i API qaydini tekshiradi. Muvaffaqiyatsiz urinishdan keyin yangi dispatch kerak. [Reliz tartibi](ops/RELEASE.md#production-tasdiq-tekshiruvi)

## D29 — Bookworm PAM paketlarini buildda yangilash, 2026-11-27

Pin qilingan Python baza digestida Debian Bookworm PAM paketi eski. Docker runtime build vaqtida Debian repositorydan ta’sirlangan paketlar yangilanadi. D25dagi build-only Python paketlash tartibi saqlanadi. [Dalil](RUNTIME_PACKAGING.md).

## D28 — R41 release digest va tiklash, 2026-11-27

Staging joriy main commitining CI bilan tekshirilgan image digestini oladi. Production tasdiqlangan tagga mos staging digestini va OCI revisionini tekshiradi. Deploy smoke xatosidan so‘ng `current` tasdiqlangan digestga recover qilinadi. Avvalgi muvaffaqiyatli relizga rollback uchun `previous` ishlatiladi. Ikkala rejimda operator avval sxema mosligini tasdiqlaydi. [Reliz tartibi](ops/RELEASE.md)

## D27 — R41 monitoring ma’lumot chegarasi, 2026-11-26

Operatsion log timestamp, event turi, request ID, method, route nomi, status va davomiylikni chiqaradi. Sentry DSN orqali ixtiyoriy yoqiladi va exception turi hamda qisqartirilgan stack frame allowlistini yuboradi. Blackbox probe readiness uchun HTTPS, 200 va ready holatini tekshiradi. Tashqi collector va alert marshruti egasi tomonidan sozlanadi. [R41 monitoring](ops/ALERTS.md)

## D21 — R41 backup siyosati, 2026-11-25

Boshlang‘ich tanlov kunlik custom pg_dump, age, rclone va 35 kunlik S3 lifecycle taklifidir. WAL yoki pgBackRest qisqaroq RPO yoki nuqtaviy restore kelishilganda ko‘riladi. RPO ≤24 soat va RTO ≤4 soat egasi tasdig‘ini kutadi. Backup image’da PostgreSQL 18 mijoz vositalari ishlatiladi. Python o‘rnatish vositalari faqat build bosqichida turadi. [Backup tartibi](ops/BACKUP_RESTORE.md)

## D26 — env fayllar build contextdan chiqariladi, 2026-11-26

R41 lokal tekshiruvida maxfiy bo‘lmagan deploy/.env marker image’ga tushishi aniqlandi. Faqat root ignore bilan cheklanish o‘rniga env fayllari va private kataloglar barcha darajada Dockerignore orqali chiqariladi. CI /app ichidagi env nomli fayllarni rad etadi. Operator env fayli build contextdan tashqarida yoki ignored .local katalogida saqlanadi. Env namunalari repoda qoladi, runtime image’ga ko‘chirilmaydi. Haqiqiy secret bilan probe bajarilmadi. Egasi PR #11ni merge qilishga aniq tasdiq berdi, himoya main’da 91fc7ae orqali faol.


## D25 — build packaging faqat builderda, 2026-11-26

Egasi tasdiqlagan texnik yechim, PR #21 main’ga c5b5368 orqali qo‘shildi. D19 istisnosi olib tashlandi. D19 istisnosini olib tashlash uchun pinned dependency installation alohida builder bosqichiga ajratildi. Runtime venv pip’siz yaratiladi; bazaviy runtime’dan pip va ensurepip chiqariladi. CI runtime’da pip/setuptools/ensurepip va package_index.py yo‘qligini tekshiradi. Trivy ignore ro‘yxati bo‘sh. Dependencies requirements-server.txt pinlari orqali faqat image buildda o‘rnatiladi, runtime’da pip install qo‘llab-quvvatlanmaydi. Yangi dependency uchun image qayta build qilinadi.

Advisory setuptools PackageIndex uchun, fixed version >=78.1.1. Runtime packaging vositalariga ilova ehtiyoji yo‘q, shuning uchun dependency versiyalarini o‘zgartirish o‘rniga runtime packaging olib tashlandi. [Rasmiy advisory](https://github.com/pypa/setuptools/security/advisories/GHSA-5rjg-fvgr-3xxf). D19ning tarixiy qarori pastda saqlanadi; joriy yopilish dalili yangi image, test va istisnosiz skandir.


## D24 — besh kunlik asosiy oqim va moliya pauzasi

2026-11-25, Asia/Tashkent. Egasi to‘lov qismini pauzaga qo‘ydi va besh kunda dars, guruh, davomat hamda gamifikatsiya topshirilishini belgiladi. Billing, tarif/chegirma, moliyaviy hisobot, maosh va R42 moliyaviy importi egasi qayta ochguncha faol rejaning tashqarisida. Amaldagi moliyaviy vakolatlar va tarix himoyasi qabul sinovida nazorat qilinadi. To‘lov moduli uchun runtime o‘chirish talabi kelishilmagan. [Besh kunlik reja](ROADMAP.md#besh-kunlik-asosiy-oqim-rejasi)

## D19 — Vendored pkg_resources skani, 2026-11-24

CI 45334267144 pip 26.3 yangilangach faqat CVE-2025-47273ni qaytardi. Advisory setuptools.package_index.PackageIndex uchun. Image tekshiruvida setuptools import qilinmaydi, stdlib daraxtida package_index.py soni nol; faqat pip._vendor.pkg_resources bor. Shu bitta CVE 2027-01-24gacha .trivyignore.yaml orqali istisno qilindi. CI har buildda setuptools va package_index.py yo‘qligini tekshiradi; shart buzilsa skandan oldin job yiqiladi. [Setuptools advisory](https://github.com/pypa/setuptools/security/advisories/GHSA-5rjg-fvgr-3xxf)

## D18 — Container paket o‘rnatuvchisi, 2026-11-24

GitHub CI run 45117502686 containerdagi pip 26.2.2 tarkibidagi msgpack, urllib3 va setuptools uchun beshta High topilma qaytardi. Docker buildda pip 26.3 aniq pin bilan yangilanadi. Shu versiya vendored msgpack va urllib3 yangilanishlarini o‘z ichiga oladi. Image skani va to‘liq test qayta bajariladi. [Rasmiy pip changelog](https://pip.pypa.io/en/stable/news/#v26-3)

## D17 — Excel/daftar import chegarasi, 2026-11-23

Avtonom qaror: UTF-8 CSV importida mavjud balans ledger bilan solishtiriladi. Yangi student uchun nol boshlang‘ich balans talab etiladi. Ochilish balanslari moliyaviy manba va siyosat tasdiqlangach alohida auditli operatsiya bo‘ladi. Haqiqiy fayl, ustun mappingi va production import ushbu sessiyada tekshirilmaydi.

## D16 — Superadmin ikkinchi faktori, 2026-11-22

Avtonom tanlov: production superadmin uchun parol va TOTP. Seed har hisob UUIDsi uchun deploy muhitida alohida saqlanadi. Takroriy kod vaqt qadami DB lock ostida rad etiladi. Lost-factor recovery uchun vakolatli operator seedni xavfsiz almashtiradi va shu hisob sessiyalarini bekor qiladi. PyOTP kutubxonasi TOTPni standart algoritm bilan hisoblash uchun pin qilindi. [PyOTP](https://pypi.org/project/PyOTP/2.12.1/)

## D15 — Refund sanasi va tarixiy ledger, 2026-11-22

Avtonom sessiyadagi ehtiyotkor qaror. Bitta to‘lovning yangi refund vaqti receipt, mavjud ajratma, adjustment reversali va oldingi refundlarning eng kech sanasidan oldin bo‘lolmaydi. Teng vaqtga ruxsat bor. Refund avansni birinchi iste’mol qiladi, so‘ng mavjud ajratmalarni oxirgidan boshlab qaytaradi. Server vaqt tartibini student row lock ichida tekshiradi. Oldingi nomuvofiq yozuvlar `verify_integrity` orqali faqat o‘qiladi. Ma’lumotni qayta yozish yoki yopilgan oy hisobini avtomatik o‘zgartirish qabul qilinmadi.

Sana: 2026-11-14. User-stated talablar PROJECT_SPEC.md §2 da. Bu jadvaldagi takliflar egasi bilan kelishilmaguncha tasdiqlangan siyosat emas. P1–P3 ishini to‘xtatmaydigan savollar javobsiz bo‘lsa davom etiladi; production oldida relevant gate yopiladi.

| ID | Savol | Boshlang‘ich taklif | Qachon zarur |
| --- | --- | --- | --- |
| Q01 | YOPILDI: kurs to‘lovi ham, teacher maoshi ham | Foydalanuvchi 2026-11-14 shu chatda tasdiqladi; formula Q08da ochiq | P4/P6 |
| Q02 | CRM darslar soniga qarab hisoblaydi, admin tasdiqlaydi — TASDIQLANDI | Aniq denominator, absent/cancel va rounding ochiq | P4 |
| Q03 | Chegirma foiz yoki summa; qat’iy to‘lov sanasi yo‘q — TASDIQLANDI | Erta to‘lov coinini admin qo‘lda beradi; avtomatik award yo‘q | P4/P5 |
| Q04 | O‘z vaqtida kelish uchun avtomatik coin kerakmi? | Yo‘q; teacher manual award | P5 |
| Q05 | Coin miqdorlari va sovg‘a ta’minoti? | Admin sozlaydi, namunalar production policy emas | P5/pilot |
| Q06 | Teacherga vaqt limiti bo‘lmagan coin, miqdor limiti ham yo‘qmi? | Vaqt limiti yo‘q; bir martada 1–100 coin, kunlik jami cheklanmaydi (D36, 2026-12-04) | P5 |
| Q07 | YOPILDI: teacher shu kuni istalgan soatda belgilaydi | 2026-11-14 foydalanuvchi tasdiqladi; server Asia/Tashkent sanasi | P3 |
| Q08 | Individual kelishilgan foiz, amalda tushgan puldan — TASDIQLANDI | Faqat admin/superadmin ko‘radi; period/credit/refund/teacher almashishi ochiq | P6 payroll |
| Q09 | Ko‘lam tasdiqlandi; hosting budjeti ochiq | 1 filial, <400 o‘quvchi, <10 teacher; daftar+Excel → CRM (2026-11-14, foydalanuvchi) | Import/staging |
| Q10 | Ma’lumot saqlash muddati va mas’ul admin kim? | Egasi tayinlaydi; ism/kontakt o‘ylab topilmaydi | Production |
| Q11 | Domain, hosting, backup joyi va MFA usuli? | Domen: Cloudflare, `.com` (D41), nom tanlanmagan. Hosting: Contabo VPS, IP kutilmoqda. Backup joyi va MFA ochiq | Production |
| Q12 | Reyting va excuse foizi markazga mosmi? | Guruh/oy earn reytingi; excused denominator ichida | Pilot |

## D01 — sodda monolit

Taklif, hali kod yozilmagan. Django/PostgreSQL + templates. Sabab va variantlar ARCHITECTURE.md va RESEARCH.md da. Qayta ko‘rish signali: jamoaning tasdiqlangan boshqa stack tajribasi, mobil offline zarurati yoki real ko‘lam o‘lchovi.

## D02 — loyiha mustaqil

Foydalanuvchi 2026-11-14 kuni Sarhad LC ni asosiy loyiha deb belgiladi. Yangi papka/repo va bitta mapped Notion hub. Boshqa loyihalar tarixi va kodiga tegilmaydi. GitHub repo private default, real o‘quvchi ma’lumoti kiritilmaydi.

## D03 — avval rejalashtirish va migratsiya tayyorgarligi

2026-11-14 foydalanuvchi avval rejani chuqurlashtirish va analoglarni o‘rganishni so‘radi. P1 bu sessiyada boshlanmaydi. Maosh qamrovga kirdi; formula alohida aniqlanadi. Importda kontaktlar minimal, dublikatlar, guruhlar, boshlang‘ich qarz/credit/coin va kesish sanasi tekshiriladi. Haqiqiy Excel fayllari repoga yoki sessiya qaydlariga qo‘shilmaydi.

## D04 — 2026-11-14 hisoblash bo‘yicha suhbat natijasi

Tasdiq: maosh har teacherga turlicha kelishilgan foiz; baza — amaldagi tushum. Barcha teacherga bir xil foiz haqidagi oldingi javob bekor. Teacher hech kimning maoshi/foizini, shu jumladan o‘zinikini, ko‘rmaydi. CRM darslar bo‘yicha proratsiyani hisoblaydi, admin tasdiqlaydi. Admin chegirma turini foiz yoki summadan tanlaydi. Maqsad — markaz ishini avtomatlashtirish; alohida bugungi muammo o‘ylab topilmaydi.

Qo‘shimcha ochiq gate: Q13 — kechikkan payment maosh davri; Q14 — unallocated credit, refund, teacher almashganda ulush va rounding; Q15 — darslar formula denominator/absence/cancellation. Bular P4/P6 oldidan kelishiladi; P1ga dependency emas. Foydalanuvchi butun jarayonni davom ettirishni va GitHub repo ochish mumkinligini aytdi; mavjud private sarhad-lc-crm saqlanadi. Avvalgi “bu sessiyada kod yozilmaydi” qaydi tarixiy; joriy davom ettirish ko‘rsatmasi bo‘yicha P1 boshlandi.

## D05 — to‘lov sanasi, dars qoldirish va rag‘bat

2026-11-14 foydalanuvchi: qat’iy to‘lov muddati yo‘q, to‘lov oylik. Erta to‘lov uchun coin aksiyasini admin qo‘lda boshqaradi, tizim avtomatik coin qo‘ymaydi. Misoldagi 10-kun va 10 coin sozlama uchun tasdiqlangan default emas.

Q15ning asosiy formulasi tasdiqlandi: oylik narx / oydagi rejalashtirilgan darslar × enrollment davriga hisobga olinadigan darslar; CRM hisoblaydi, admin tasdiqlaydi. Sababsiz absent to‘liq pullik; kasallik/sababli holatda admin individual chegirma beradi. Cancel/reschedule, pause sanasi va roundingning chekka holatlari P3/P4da aniqlashtiriladi. Excused status o‘zi summani o‘zgartirmaydi.

## D06 — P3 uchun davomat va ko‘chirilgan dars

2026-11-14, qaytish sessiyasida foydalanuvchi: davomat shu kuni istalgan soatda; dars boshlanishini kutish shart emas. Bekor bo‘lgan dars boshqa kuni teacher tomonidan o‘tib beriladi. Jadval mutation vakolati admin/superadminda qoladi; bu javob teacherga reschedule qilish huquqini bermaydi. Eski session cancelled bo‘lib saqlanadi, yangi session bilan makeup bog‘lanishi va audit bo‘ladi. Makeupning oylararo invoice ulanishi P4da aniqlashtiriladi; avtomatik discount taxmin qilinmaydi.

## D07 — P4 hisob siyosati, 2026-11-15

Foydalanuvchi tasdiqladi: boshqa oyga makeup qilingan dars asl oyda bir marta hisoblanadi; makeupga ikkinchi haq yozilmaydi. O‘qishni muddatli muzlatish qo‘llanadi: admin aniq boshlanish/tugash sanasi va sabab kiritadi, ikkala chegara kunidagi darslar ham bepul. Muddat tugagach hisob davom etadi. Bu absent/excused emas; ular narxni avtomatik kamaytirmaydi.

Yaxlitlash: yakuniy proratsiya summasi eng yaqin butun so‘mga half-up (0,5 dan past pastga, 0,5 va yuqori tepaga). Foiz chegirmasi ham butun UZS half-up. Formula: oylik tarif × enrollment/muzlatishdan keyingi darslar / oydagi asl rejalashtirilgan darslar. Admin to‘liq jadval va previewni tekshirib invoice chiqaradi; preview eskirsa409. Jadval replacementida superseded dars denominatorga kirmaydi; odatiy cancelled dars makeup kutilayotgan asl majburiyat sifatida qoladi.

Amaliy tanlovlar: bitta davrga bitta faol tarif/chegirma; ikki tur qo‘shilmaydi. Qat’iy chegirma proratsiya grossidan katta bo‘lsa, admin siyosatni to‘g‘rilamaguncha invoice rad etiladi. Tariflar oy chegaralarida; replacement eski siyosatni o‘chirmaydi. Muzlatish enrollmentga tegishli, boshqa guruhlarga avtomatik ta’sir qilmaydi. Mavjud invoicega freeze/tarif o‘zgarishi jim yozilmaydi: admin qayta hisob previewidan signed adjustmentni tasdiqlaydi. Ortiqcha ajratma ledger reversal bilan avansga aylanadi; real pul chiqishi faqat alohida refundda. Refund avval avansdan, keyin oxirgi ajratmalardan yechiladi.

P6 payroll period/refund/teacher ownership savollari hali ochiq. Yuqoridagi D07 billing siyosati payroll javobi emas.

## D08 — P6 payroll davrlari, 2026-11-15

Foydalanuvchi tasdiqladi: eski oy qarzi keyin to‘lansa ulush pul tushgan oy maoshiga kiradi. Invoicega ajratilmagan avans ulush bermaydi; invoicega ajratilganda ulushga kiradi. Teacher almashgan oyda invoicega ajratilgan tushum eligible darslar soniga bo‘linadi, har darsning teacher snapshoti va shu sanaga tegishli individual foiz ishlatiladi. Refund/chegirma oldin hisoblangan ulushni kamaytirsa farq tuzatish yuz bergan oyga manfiy correction sifatida kiradi. Oldingi accrual yoki payout jim o‘zgartirilmaydi.

Pulning receipt sanasi va allocationning qayd sanasi alohida: dastlab receipt bilan birga ajratilgan pul receipt oyiga; oldindan kelgan avans keyin ajratilsa keyingi allocation oyiga. Reversal asl ulushni bir martalik manfiy satrlar bilan tuzatadi. Payout alohida real cash hodisasi; accrual cash xarajat emas.

## D09 — makeup teacherining maosh ulushi, 2026-11-16

Foydalanuvchi: makeupni boshqa teacher o‘tsa ham ulush asl teacherda qoladi; ularning o‘zaro kelishuvi CRMda avtomatik qayta taqsimlanmaydi. Shuning uchun payroll invoice eligible_ids dagi asl dars teacher snapshoti va asl sana foiziga tayanadi. Makeup yangi ikkinchi billing/payroll manbasi emas.

P6 amaliy hisob: per-allocation qolgan tushum har eligible darsga teng og‘irlikda bo‘linadi; har darsga tegishli teacher foizi qo‘llanadi. Kasrlar aniq Fraction bilan; umumiy ulush half-up, teacherlar orasidagi butun so‘mlik qoldiq largest-remainder va UUID tartibida deterministik tarqatiladi. Bu yig‘indi tushumdan oshib ketishini va partial refundlarda rounding driftni oldini oladi.

Invoice reprice eligible darslarni o‘zgartirsa, payroll eski satrlarni saqlab yangi taqsimotgacha farqlarni tuzatish oyiga yozadi. Kelishuv foizi immutable; davri faqat bugungi/kelajak sanaga qisqartiriladi, keyingi foiz yangi kelishuvda. Foiz yetishmasa payroll butun transactionni rad etadi. Maosh to‘lovi berilmagan hisobdan oshmaydi; keyingi refund manfiy qoldiq bersa kelajak ulush bilan yopiladi.

## D10 — parol uzunligi, 2026-11-18

Foydalanuvchi o‘qituvchi yaratish mashqida12 belgini qiyin deb, kamida8 belgi bo‘lishini aniq so‘radi. Umumiy backend minimum8: yaratish, reset va PasswordChangeForm bir xil validatorlardan foydalanadi. Staff/reset formalarida min_length8 va yordam matni qo‘shildi. Common/numeric/similarity validatorlar saqlanadi; mavjud parollar reset qilinmaydi.

## D11 — ota-ona kontakti, 2026-11-18

Foydalanuvchi o‘quvchi biriktirishda ota yoki onadan bittasining telefon raqami va kontakt egasining ism-familiyasini majburiy belgiladi. Keyingi aniq ko‘rsatma: o‘z guruhidagi teacher ham to‘g‘ridan-to‘g‘ri bog‘lanish uchun shu ma’lumotlarni ko‘radi. Qo‘ng‘iroq tugmasi kerak emas — faqat raqam va ism matn. Bu avvalgi default parent-contact privacy talqinini shu ikki maydon uchun almashtiradi; o‘quvchining o‘z telefoni, notes va finance teacherga ochilmaydi. Tarixiy bo‘sh kontaktga taxminiy ism/raqam yozilmaydi; yangi enrollmentdan avval to‘ldiriladi.


## D12 — bir nechta hafta kuni, 2026-11-18

User haftada uch kunlik darsni birga kiritish zarurligini bildirdi. Bitta yaratish formasida bir nechta kun, umumiy xona/vaqt va inclusive sana oralig‘i qo‘llanadi. Barcha kunlar bitta transactionda saqlanadi. Har hafta kuni alohida LessonSchedule bo‘lib qoladi; revision faqat tanlangan bitta jadvalga tegishli. Oxirgi sana dars yaratish chegarasi, guruhni yopish amali emas. Turli kunlarda turli vaqt kerak bo‘lsa alohida jadval yaratiladi.

## D12 — Coin award sababsiz, 2026-11-18

User tasdiqladi: coin berishda sabab so‘ralmaydi. Miqdor yetarli; muallif, sana, guruh/o‘quvchi va audit saqlanadi. Oldingi sababli award talabi shu qismda almashtirildi.

## D13 — Guruh ochishda dars kunlari, 2026-11-20

Yangi guruhni saqlash uchun kamida bitta hafta kuni tanlanadi. Saqlangan kunlar guruhdan haftalik jadval ochilganda oldindan belgilanadi. Dars sanalari o‘qituvchi biriktirilgach, xona, vaqt va davr kiritib jadval saqlanganda yaratiladi. Avvaldan saqlangan dars va davomat tarixi saqlanadi. Oylik jurnalda tanlangan oydagi o‘tilgan va rejalashtirilgan dars sanalari ko‘rsatiladi.

## D14 — O‘qituvchi coin ayirishi, 2026-11-20

O‘qituvchi o‘zining faol guruhidagi faol o‘quvchi hamyonidan sabab bilan coin ayira oladi. Miqdor hamyondagi balans bilan cheklanadi. Coin tarixida miqdor, sabab, guruh, o‘quvchi, muallif va vaqt saqlanadi. Administrator xato ayirishni qaytarish yozuvi bilan tuzatadi. Jurnaldagi «Bugun sizdan» va oylik reyting berilgan coinlarni hisoblashda davom etadi.

## D20 — R41 ingress va PostgreSQL rollari, 2026-11-25

Nginx + alohida ACME jarayoni va Caddy solishtirildi. Caddy tanlandi. U TLS sertifikatini olish va yangilashni bir xizmatda yuritadi. WhiteNoise statik fayllarni ilova image’idan uzatadi. Django forwarded sarlavhalarini faqat ajratilgan tarmoqdagi Caddy peer IP’dan qabul qiladi. PostgreSQL porti hostda ochilmaydi. Runtime DML, migrator schema egasi, backup SELECT roli. Migratsiyadan so‘ng runtime’dan migration tarixini va audit yozuvlarini o‘zgartirish vakolati olib tashlanadi. Lokal CA bilan sinov tashqi DNS/ACME qabulidan alohida. [Caddy sozlamalari](https://caddyserver.com/docs/automatic-https) · [R41 muhit](ops/ENVIRONMENT.md)
