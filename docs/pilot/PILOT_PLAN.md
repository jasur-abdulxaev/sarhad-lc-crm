# D24 nazoratli pilot rejasi

Taklif — bitta guruh, bitta admin, bitta teacher, 7 kalendar kun va kamida 2 rejalashtirilgan dars. Egasi guruhni, mas’ullarni, boshlanish sanasini va mezonlarni yozma tasdiqlaydi. Hozir operator sinovi uchun faqat sun’iy ma’lumot tayyorlanadi. To‘lov, tarif va maosh D24 pauzasida. Haqiqiy ma’lumot, real import va production boshlanishi uchun egasi tegishli P8 shartlarini alohida tasdiqlaydi. [P8 mezonlari](../ROADMAP.md#p8-rejasi-va-qabul)

## Boshlashdan oldingi dalillar

| Band | Mas’ul | Qayd qilinadigan dalil |
| --- | --- | --- |
| D24 inson qabuli | Admin va teacher | [CORE-1–CORE-5 natijasi](../acceptance/CORE_HANDOVER.md#natija-shakli), urinish va yordam haqidagi qayd |
| Staging va kuzatuv | Operator | Reliz SHA va image digest, TLS/readiness, login va guruh sahifasi. Sun’iy 5xx, readiness, disk va backup alerti tegishli oluvchiga yetgan vaqt |
| Recovery | Operator va egasi | Shifrlangan offsite nusxadan alohida hostda restore, fingerprint va login. Nusxa yoshi, o‘lchangan tiklash vaqti va tasdiqlangan RPO/RTO. Taklif — 24 soat, 4 soat, retention 35 kun |
| Pilot ruxsati | Egasi | Guruh, mas’ullar, vaqt, staging manzili va amaldagi yagona davomat manbai. Tashqi yoki real pilot bo‘lsa yozma ruxsat va [qolgan P8 shartlari](../handover/HANDOVER_CHECKLIST.md) |

## Har kunlik qayd

| Kim | Amal | Dalil |
| --- | --- | --- |
| Admin | Jadvalni tekshirish, kesishish yoki o‘zgarishni qayd etish | Rejalashtirilgan, yakunlangan va bekor qilingan darslar soni |
| Teacher | O‘z guruhidagi bugungi davomat va coin amallari | Davomat qamrovi, coin berish/ayirish natijasi. Bekor qilingan dars qamrov hisobiga kirmaydi |
| Operator | Balans va ledger yig‘indisini solishtirish, monitoringni ko‘rish | Farq soni, alert va backup marker holati, nuqson havolasi |
| Admin | Qayta ish talab qilgan hodisalarni yig‘ish | Sana, rol, kutilgan va amaldagi natija, ta’sir, issue. Maxfiy yoki shaxsiy ma’lumot kiritilmaydi |

Kun yakunida yozing — sana (Asia/Tashkent), reliz SHA, bajarilgan darslar soni, shu kunning o‘zida yakunlangan davomat soni, tekshirilgan hamyonlar soni, ledger farqlari, ochiq blocker/major va keyingi mas’ul.

## Sun’iy muhitda operator hisoboti

Ajratilgan training yoki benchmark PostgreSQL servisida ishlating:

```bash
python manage.py d24_pilot_report --group <group-uuid> --date <YYYY-MM-DD>
```

Guruh UUID sini admin kartasining manzilidan oling. Kun Asia/Tashkent bo‘yicha. Hisobot bekor qilingan darsni va bugun hali tugamagan darsni hisoblamaydi. `complete_now` joriy roster, `complete_by_day_end` esa o‘sha kungi audit o‘zgarishlaridan olingan dalildir. Bugungi sana uchun audit shu paytgacha hisoblanadi. Bo‘sh roster to‘liq deb sanalmaydi. O‘tgan kundagi kech tuzatish joriy holatni o‘zgartirishi mumkin, o‘z kuni bajarilganlik dalilini o‘zgartirmaydi.

Coin qismi tanlangan kunda guruh a’zosi bo‘lgan o‘quvchilarning mavjud hamyonlarini tekshiradi. Hamyon hisobiga boshqa guruhdagi coin yozuvlari ham kiradi va solishtirish bajarish paytidagi to‘liq ledger bo‘yicha. JSON faqat sana va sanoqlarni chiqaradi. Buyruq muvaffaqiyatli ishlashi pilot GO degani bo‘lmaydi. Operator `wallet_mismatches` va davomat qamrovini quyidagi mezonlarga solishtiradi. Buyruq ajratilmagan bazada ishlamaydi.

## GO / NO-GO mezonlari

- Kamida 2 yakunlangan dars. Har bir yakunlangan darsda barcha roster holatlari shu kunning o‘zida qayd etilgan.
- Pilot hamyonlarining ledger bilan farqi 0. Coin qayta so‘rovi qo‘shimcha yozuv yaratmagan. Qaytarilgan amal auditda sabab va muallif bilan ko‘rinadi.
- Teacher o‘z scope’idan tashqaridagi guruhga va moliya, maosh va CSV’ga kira olmagan.
- Ochiq blocker va asosiy oqimni to‘suvchi major soni 0. Monitoring va offsite restore dalillari egasi tomonidan ko‘rib chiqilgan.

Egasi GO bersa keyingi guruhni alohida reja bilan tanlaydi. NO-GO bo‘lsa guruhlar ko‘paytirilmaydi. Operator ta’sir va oxirgi sog‘lom relizni qayd etadi. Egasi vaqtinchalik davomat manbaini va qayta kiritish tartibini belgilaydi. Kodni qaytarish kerak bo‘lsa sxema mosligini tekshirib [runbook](../ops/RUNBOOK.md)dan foydalaning. Coin tarixidagi xato sababli reversal orqali tuzatiladi.

Yakuniy qaror uchun sana, egasi, GO/NO-GO, o‘lchangan mezonlar, istisno, mas’ul va qayta ko‘rish sanasini yozing.
