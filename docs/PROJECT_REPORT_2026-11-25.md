# Sarhad LC CRM — bajarilgan ishlar va joriy bosqich

Hisobot sanasi: **2026-11-25, Asia/Tashkent**.

Sarhad LC CRMning asosiy funksiyalari yaratilgan, auditda aniqlangan asosiy hisob-kitob va xavfsizlik kamchiliklari tuzatilgan. Hozir loyiha **administratorning mustaqil qabul sinovi va tashqi muhitga chiqarishga tayyorgarlik** bosqichida. Haqiqiy ma’lumotlar bilan production pilot va yakuniy topshirish hali bajarilmagan.

## 1. Hisobotning dalil bazasi

- Git tarixi, [joriy holat](STATUS.md), [progress](PROGRESS.md), [roadmap](ROADMAP.md), [qarorlar](DECISIONS.md) va [oldingi yakuniy hisobot](FINAL_REPORT.md) solishtirildi.
- Hisobot boshlanishida ishchi nusxa toza, lokal `main` va GitHub `main` bir xil edi: [`327eb80`](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/327eb806eeb43b1a99dbabbe0c17ea0f171976e4).
- Shu commitning [GitHub CI tekshiruvi](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45344056259) `completed / success` holatida.
- Quyidagi lokal test va yuklama natijalari 23–24-noyabrdagi qayd etilgan dalillardir. Hisobot yozish uchun ilova testlari qayta ishga tushirilmadi.

## 2. Nimalar bajarilgan?

| Yo‘nalish | Bajarilgan imkoniyatlar |
| --- | --- |
| Foydalanuvchilar va rollar | SUPERADMIN, ADMIN, TEACHER; adminni faqat superadmin tayinlaydi; rol va obyekt bo‘yicha server tekshiruvi. |
| O‘quv jarayoni | Kurs, xona, guruh va o‘quvchi boshqaruvi; arxivlash; o‘quvchini guruhga va o‘qituvchini guruhga biriktirish. |
| Dars jadvali | Guruh ochishda dars kunlarini tanlash, jadval va to‘qnashuv tekshiruvi, darsni bekor qilish va o‘rnini qoplash. |
| Davomat jurnali | Oylik dars sanalari, joriy yoki yaqin darsga avtomatik surilish, davomat belgilash va bekor qilish, telefon ekranlariga moslashish. |
| To‘lovlar | Hisob chiqarish, chegirma, muzlatish, qisman to‘lov, avans, qarzdorlik va pulni qaytarish. |
| Coin va rag‘bat | Coin berish/ayirish, sabab va tarix, hamyon, reyting, sovg‘a va zaxira hisobi, sovg‘a olish va bekor qilish. |
| Hisobot va maosh | Oylik moliyaviy hisobotlar, CSV, o‘qituvchi maoshini hisoblash va to‘lash, kassa harakatlari va hisobot snapshotlari. |
| Import | O‘quvchilar CSV faylini oldindan tekshirish, xatolar va takrorlarni aniqlash, atomik import va qayta import nazorati. |
| Ishga tushirish | Django monolit, PostgreSQL, Docker, Gunicorn va WhiteNoise; lokal start, migratsiya va operatsion yo‘riqnomalar. |
| Brend | Foydalanuvchi bergan Sarhad logotipi va mavjud brend assetlari saqlangan. |

### Muhim biznes qoidalari

- O‘qituvchi faqat o‘ziga biriktirilgan faol guruh va o‘quvchilar doirasida ishlaydi.
- Davomatni faqat server hisoblagan Asia/Tashkent bo‘yicha darsning o‘z sanasida belgilaydi yoki tahrirlaydi. O‘tgan va kelajak sana so‘rovlari backendda rad etiladi.
- Coin berish dars sanasi yoki davomat oynasiga bog‘lanmagan. Faol biriktirish va faol o‘quvchi talab qilinadi.
- Coin ayirish balansdan oshmaydi va sabab bilan saqlanadi; xato amalni administrator qaytara oladi.
- Teacherga to‘lov, chegirma, moliyaviy va maosh ma’lumotlari sahifa hamda CSV orqali ham berilmaydi.
- Pul va coin yozuvlari transaction, audit va idempotency bilan bajariladi. Tuzatishlar tarixni o‘chirish orqali emas, qaytaruvchi yozuv orqali amalga oshiriladi.

## 3. Auditdan keyin nimalar tuzatildi?

22-noyabr auditidan keyingi 14 vazifaning **11 tasi bajarilgan, 3 tasi ochiq**. Bu son loyihaning umumiy tayyorlik foizi emas.

| Vazifa | Natija |
| --- | --- |
| R00–R01 | Docker orqali toza ishga tushirish va jurnal tugmasi/test mosligi tasdiqlandi. |
| R10 | Pulni qaytarish sanasi ajratma va keyingi moliyaviy harakatlar tartibini buzishi cheklab qo‘yildi. |
| R11 | Qonuniy coin deduction reversal integrity tekshiruvida to‘g‘ri taniladigan bo‘ldi; restore sinovi o‘tdi. |
| R12–R13 | Production superadmin uchun TOTP, recovery va sessiya nazorati; ishonchli proxy chegarasi, alohida DB rollari va lokal HTTPS tekshirildi. |
| R14 | Parallel material tahririda ziddiyat nazorati, snapshot xatolari va javob yo‘qolganda coin so‘rovini bir xil kalit bilan takrorlash tekshirildi. |
| R20 | CSV preview/dry-run, atomik import, duplicate va rollback, ledger bilan balans solishtirish bajarildi. |
| R30 | Forma xatolari va darsga kirish doirasi view kodidan ajratildi; regressiya testlari o‘tdi. |
| R31 | Integrity so‘rovlari guruhlanib tezlashtirildi; belgilangan lokal yuklama mezonlari bajarildi. |
| R40 | GitHub CI’da test, brauzer, dependency va container image skani tekshirildi. |

## 4. Tekshiruvlar nimani ko‘rsatdi?

### Funksional va xavfsizlik sinovlari

24-noyabrda qayd etilgan yakuniy lokal tekshiruvda **170/170 PostgreSQL testi**, Docker build, Ruff, migratsiya mosligi va deploy check o‘tgan. Brauzer sinovlarida owner/admin/teacher oqimlari, teacherning moliyaviy ma’lumotga kira olmasligi, CSRF va coin retry tekshirilgan. Jurnal 320, 390, 768 va 1440 px ekranlarda tekshirilgan.

### Yuklama sinovi

Sun’iy 1 000 o‘quvchi, 50 guruh, 20 o‘qituvchi va 20 parallel so‘rov profili; har yo‘nalish uchun 120 namuna. Linux HTTPS, Gunicorn 4 worker × 5 thread, PostgreSQL 18.7 muhiti:

| Amal | p95 natija | Mezon |
| --- | --- | --- |
| O‘quvchilar ro‘yxati | 178,95 ms | 2 000 ms dan kam — o‘tdi |
| To‘lovlar sahifasi | 720,07 ms | 2 000 ms dan kam — o‘tdi |
| Hisobot | 1 422,31 ms | 2 000 ms dan kam — o‘tdi |
| Coin yozish va redirect | 638,33 ms | 1 000 ms dan kam — o‘tdi |

Integrity tekshiruvi oldingi 6,359 soniyadan **0,519 soniya va 59 so‘rov**ga tushgan. Bu lokal profil dalili; kelajakdagi tashqi production quvvati alohida tekshiriladi.

### Zaxiradan tiklash va image skani

- Lokal restore’da 41 jadval fingerprinti mos tushgan; MFA login, migratsiya va joriy/oldingi image bilan readiness/login tekshiruvlari o‘tgan. Restore va tekshiruv 7,6 soniya davom etgan. Bu tashqi avariya tiklanish muddati emas.
- Container pip 26.3ga yangilanib, avvalgi to‘rtta High topilma bartaraf etilgan.
- `CVE-2025-47273` uchun **2027-01-24gacha muddatli istisno** bor. Image’da zaif `setuptools.package_index` moduli yo‘qligi CI’da tekshiriladi. Shuning uchun skan natijasini “istisnosiz barcha zaifliklar yopilgan” deb talqin qilish mumkin emas.

## 5. Qaysi bosqichga yetib kelindi?

P0–P6 doirasidagi rejalash, asos, o‘quv jarayoni, davomat, to‘lov, coin va hisobot funksiyalari amalga oshirilgan. **P7 qabul bosqichida O02 mustaqil admin mashqi ochiq. P8 production pilot va topshirish hali yakunlanmagan.** Auditdan keyingi texnik mustahkamlash ishlari ham bajarilgan, ammo quyidagi tashqi qabul shartlari qolgan:

| Ochiq vazifa | Hozirgi holat | Yopish uchun kerak |
| --- | --- | --- |
| R21 / O02 | Training muhiti va [mashq yo‘riqnomasi](ADMIN_PRACTICE.md) tayyor. Oxirgi tekshiruv 24-noyabrda o‘tgan. | Haqiqiy administrator 1–5 mashqni mustaqil bajarishi, natijalar va topilgan muammolar qayd etilishi. |
| R41 | Lokal HTTPS, DB rollari, restore va rollback tekshirilgan. | Tashqi staging, monitoring va alertlar, shifrlangan offsite backup, saqlash muddati va tashqi restore; kelishilgan RPO/RTO. |
| R42 | Import vositasi sun’iy ma’lumot bilan tekshirilgan. | Haqiqiy manba ustunlarini moslash, boshlang‘ich qoldiq siyosati, import reconciliation va nazoratli production pilot; egasining qabul natijasi. |

## 6. Qolgan xavflar va chegaralar

1. **Inson tomonidan qabul hali yo‘q.** Avtomatlashtirilgan testlar administratorning tizimni mustaqil ishlata olishini tasdiqlamaydi.
2. **Tashqi ekspluatatsiya dalili hali yo‘q.** Lokal restore tashqi server, monitoring va offsite backupni almashtirmaydi.
3. **Haqiqiy import alohida nazorat talab qiladi.** Yangi o‘quvchi importida boshlang‘ich balans nol bo‘lishi kerak; mavjud qoldiqlar ledger bilan mos kelishi tekshiriladi. Haqiqiy qarz/avanslar manbasi va kiritish tartibi pilotdan oldin aniqlanishi kerak.
4. **Skan istisnosi muddatli.** D19 qarori va istisno muddati kuzatilib, dependency o‘zgarsa qayta ko‘rilishi kerak.
5. **Tarixiy hujjatlar sanasi muhim.** 22-noyabrdagi 62/100 audit bahosi tarixiy; undan keyingi tuzatishlardan so‘ng yangi umumiy ball hisoblanmagan. 23-noyabrdagi R31/R40 to‘siqlari 24-noyabrda yopilgan.

## 7. Keyingi ishlar tartibi

1. Administrator [O02 mashqining](ADMIN_PRACTICE.md) besh bo‘limini mustaqil bajaradi; xato chiqsa tuzatiladi va tegishli mashq takrorlanadi.
2. Tashqi staging va production muhiti, domen/TLS, DB rollari, monitoring va zaxiralash sozlanib tekshiriladi.
3. Tashqi shifrlangan nusxadan restore va rollback bajarilib, RPO/RTO dalili yoziladi.
4. Haqiqiy import manbasi va qoldiqlar moslashtiriladi; dry-run va reconciliationdan keyin nazoratli import qilinadi.
5. Cheklangan guruhda login, jadval, davomat, coin, to‘lov va hisobot bo‘yicha pilot o‘tkazilib, qabul natijasi asosida topshiriladi.

Hisobotdagi holat mavjud kod, GitHub va sanasi ko‘rsatilgan tekshiruv dalillariga asoslangan. Ilova amalda ishlab chiqilgan va texnik jihatdan mustahkamlangan; keyingi asosiy natija — mustaqil admin qabulini va tashqi production tayyorgarligini dalil bilan yopish.
