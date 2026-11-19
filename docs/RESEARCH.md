# O‘xshash loyihalar: manbali qisqa tadqiqot

2026-11-19 kungi Modme kabineti kuzatuvi va Sarhad LC uchun ketma-ket o‘zgarishlar [Modme yaxshilanishlari](MODME_IMPROVEMENTS.md) hujjatida yuritiladi.

Tekshirilgan sana: 2026-11-14. Ochiq rasmiy mahsulot/yordam sahifalari o‘qildi; pullik kabinetlar ishlatilmadi, benchmark yoki ichki kod auditi qilinmadi. Marketing da’volari mustaqil natija sifatida qabul qilinmagan.

| Manba | Ko‘rilgan yondashuv | Sarhad uchun moslashtirish |
| --- | --- | --- |
| [Modme gamification](https://modme.uz/uz/gamification) | Coin va ichki mukofot katalogi | Sababli qo‘lda award, ledger va sodda sovg‘a topshirish |
| [Modme qo‘llanmasi](https://modme-crm.gitbook.io/modme-crm/umumiy/kirish) | Kurs/xona/teacher/student/guruh asosida onboarding | Adminning dastlabki ish oqimini shu dependency tartibida qurish |
| [TutorCruncher permissions](https://help.tutorcruncher.com/en/articles/14182814-administrator-permissions) | Egaga va adminlarga turli boshqaruv vakolatlari | Superadmin/adminni ajratish, teacher uchun moliyani serverda yopish |
| [TutorCruncher lessons](https://help.tutorcruncher.com/en/articles/14183054-lessons) | Rejadagi har dars alohida yozuv | Recurring schedule va actual sessionni ajratish |
| [EduCoin](https://educoin.uz/) | Davomat, to‘lov va coin bir mahsulotda | Kichik markazga muhim uch oqim; mobil/ota-ona kabinetini MVPdan keyinga qoldirish |

Ushbu tahlil mahsulotlarni sotib olish tavsiyasi emas. Narxlar tekshirilmagan va yozilmagan. Sarhaddagi qat’iy sana cheklovi, teacherning moliyaga kira olmasligi va istalgan vaqtdagi coin — foydalanuvchi talabi; boshqa mahsulotlarda aynan shunday ishlaydi degan xulosa yo‘q.

## Loyiha hajmi haqida qaror

Eng avval kundalik operatsiyalarni tekshiriladigan MVPga olib kelish. Muqobillar: barcha ilova/integratsiyalarni birinchi relizga qo‘shish; yoki davomat+coin bilan cheklanib moliyani kechiktirish. Birinchisi xizmat ko‘rsatish hajmini oshiradi, ikkinchisi foydalanuvchi so‘ragan markaz boshqaruvini to‘liq bermaydi. Tanlangan taklif — kichik, lekin to‘liq operativ oqim; qo‘shimcha kanallar keyin.

Vaultdagi kitob tahlillaridan moslashtirish: “Hokimiyatning 48 qonuni” qisqartmasi 29-qonun PDF6 — yakunni oldindan rejalash; 47-qonun PDF8 — qabul chegarasida to‘xtash. “Pul psixologiyasi” 13-bob PDF86–93 — xatoga joy va tiklash; 11-bob PDF71–76 — davom ettiriladigan sodda yo‘l. Bular muallif fikrlaridan loyiha uchun moslashtirilgan savollar, dasturiy arxitektura dalili yoki foydalanuvchi budjeti haqidagi fakt emas. Qarshi dalil: jamoa JSda kuchli bo‘lsa SPA tezroq bo‘lishi mumkin; birinchi bosqichdan oldin real tajriba sabab stack qayta ko‘rilishi mumkin. Hosting xarajati va data-export/restore yo‘li pilotdan oldin tekshiriladi.

## 2026-11-14 — rejalashtirish uchun kengaytirilgan taqqoslash

Quyidagi to‘rtta mahsulotning ochiq rasmiy sahifalari qayta o‘qildi. Bu mahsulot tanlash reytingi emas. Login qilingan kabinet, texnik implementatsiya, xavfsizlik, narx yoki ishlash tezligi tekshirilmagan. Sarhad uchun xulosalar — bizning moslashtirish taklifimiz.

| Mahsulot va aniq manba | Manbada ko‘rilgan imkoniyat | Sarhadga olinadigan yondashuv | Hozircha olinmaydigan qism |
| --- | --- | --- | --- |
| [Modme onboarding](https://modme-crm.gitbook.io/modme-crm/umumiy/kirish), [gamification](https://modme.uz/uz/gamification) | Kurs/xona/teacher/student/guruh bilan boshlash; qo‘lda coin va sovg‘a shop | Adminni bosqichma-bosqich sozlash; sababli coin va topshirish tarixi | Referral va avtomatik attendance coin tasdiqlanmagan |
| [TutorCruncher permissions](https://help.tutorcruncher.com/en/articles/14182814-administrator-permissions), [lessons](https://help.tutorcruncher.com/en/articles/14182917-tutor-guide-creating-managing-lessons) | Operatsiya va accountingning view/edit/export ruxsatlari ajratilgan; darslar sanali va takrorlanuvchi | Moliya eksportini ham serverda himoyalash; recurring rule va haqiqiy sessionni ajratish | Teacherga dars yaratish/ko‘chirish Sarhad MVPda berilmaydi |
| [Teachworks automation](https://www.teachworks.com/features/automation) | Invoice yaratish, payment/credit allocation va conflict validator qo‘shimchalari | Receiptni invoice bilan ajratish; jadval konfliktini saqlashdan oldin tekshirish | Stripe, self-service booking va notification avtomatlari MVPga kirmaydi |
| [EduCoin](https://educoin.uz/) | Davomat, to‘lov nazorati, coin/sovg‘alar va ota-ona kabineti bir mahsulotda taklif etiladi | Davomat, moliya va motivatsiya umumiy student tarixiga ulanadi; teacher mobil oqimi sodda | Ota-ona login, liga va mobil ilovalar keyingi scope |

Manbalardan hech biri Sarhadning Tashkent sanasi bo‘yicha yozish cheklovi yoki coin/finance transactionlari aynan talabdagidek amalga oshirilganini isbotlamaydi. Shu xususiyatlar o‘z testlarimiz bilan tekshiriladi. EduCoinning o‘sish foizlari va Modmening motivatsiya haqidagi gaplari marketing bayonoti; kafolatli biznes natijasi sifatida olinmaydi. Teachworks scheduling URLi ochilmadi; faqat muvaffaqiyatli o‘qilgan automation sahifasi dalil sifatida ishlatildi.

### Tadqiqotdan reja o‘zgarishi

1. Onboardingning tugash nuqtasi — adminning birinchi tayyor guruh yaratishi; shunchaki dashboard emas.
2. Jadvaldagi qoida, sanali dars va tarixiy roster alohida saqlanadi.
3. Invoice, receipt, allocation va refund bir-birining o‘rniga ishlatilmaydi.
4. Teacher moliyasini yashirish UI bilan cheklanmaydi; HTML/JSON/export tekshiriladi.
5. Coin davomatdan mustaqil tez amal bo‘ladi; Sarhadning qoidasini analogga moslashtirib o‘zgartirmaymiz.
6. Daftar/Excel migratsiyasi pilotdan oldin dry-run va balans solishtirish bilan bajariladi.

Keyingi tekshiruv: o‘zimizning yozma ekran oqimlarini markaz egasi/admin bilan ko‘rib chiqish. Tashqi mahsulot kabinetini amalda sinash bu sessiyada bajarilmagan.
