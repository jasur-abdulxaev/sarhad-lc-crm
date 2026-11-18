# Tanqidiy ko‘rik va tuzatishlar

2026-11-18. Admin, superadmin va teacher kundalik oqimlari bo‘yicha P7 texnik tekshiruvi. Bu to‘liq xavfsizlik auditi yoki haqiqiy odamning yordamsiz qabul mashqi emas.

## Topilgan va tuzatilgan muammolar

| Muammo | Ta’sir | Tuzatish va dalil |
| --- | --- | --- |
| Guruhsiz o‘quvchining avansi qidiruvda yo‘qolardi | Admin qabul qilingan pulni topolmasdi | Payment qidiruvi student nomi/IDga bevosita qaraydi; guruhsiz avans uchun regressiya testi |
| Teacher lesson scope guruhning faol sanalarini tekshirmasdi | Boshlanmagan yoki tugagan guruh darsiga kirish mumkin edi | Same current-group scope; GET404 va backend attendance yozuvi rad, roster o‘zgarmasligi testda |
| Pagination boshqa filtr/sahifani yo‘qotardi | Billing/report ichida foydalanuvchi joyini yo‘qotardi | Django querystring bilan parametrlar saqlanadi; mustaqil billing/report sahifalari brauzerda tekshirildi |
| Kursdan guruh ochish yo‘li va standart narx noaniq edi | Tarifni qayta qo‘lda topish kerak edi | Kurs kartasida Guruh yaratish, course+price prefill; malformed course404, POST validation o‘z kuchida |
| Guruhdan jadval/to‘lovga o‘tish tarqoq edi | Kerakli yozuvni qayta qidirish kerak edi | Guruhda dars/jadval tugmalari, enrollmentda tarif/to‘lov havolasi; jadval group prefill |
| Forma xatosi va eskirgan CSRF holati tushunarsiz edi | Amal saqlangani noma’lum qolardi | Xato summary va maydonga havola, o‘zbekcha CSRF recovery403, 500da pul/coin tarixini tekshirish eslatmasi |
| Uzun ism/summa kichik ekranga sig‘masdi, ayrim yordamchi matnlar xira edi | Telefon ko‘rinishi va o‘qish qiyinlashardi | Wrapping/ellipsis, kontrast ranglari, ixcham textarea;320px uzun-ism/katta-summa stress |
| Parallel reportlar admin account rowini ortiqcha lock qilardi | Bitta adminning parallel reportlari bir-birini kutardi | Read-only DB authorization snapshot ichida saqlanadi, write lock olinmaydi; account write lock ostida report tugashi parallel regressionda tekshirildi |
| UX testdagi arrow selector xato edi | Mahsulot ishlasa ham test yakunlanmasdi | UI arrow Unicode escape bilan aniq tanlandi; konsol PASS xabari ASCII, retry PASS |

## Sinov dalillari

- Lokal PostgreSQL umumiy120 test PASS (25.425s); lint, migration drift va DEBUG=0 deploy settings PASS.
- `verify_ux_fixes.py`: kurs/price→guruh, guruh→jadval, noto‘g‘ri forma400, CSRF403 recovery, saqlangan pagination parametrlari,320px stress, billing1440/390 PASS. Muvaffaqiyatli pul/akademik POST bajarmaydi.
- `verify_teacher_preview.py`:6 teacher sahifa1440/390, bugungi attendance save/readback, kecha/ertaga read-only, coin5+history, finance/staff403, foreign group/student/lesson404 PASS. Faqat sun’iy trainingda yozadi.
- Training integrity:39 model fingerprinti bilan money/coin/payroll izchilligi PASS. Bu restore drill takrori emas; to‘liq restore dalili17-noyabr P7 hujjatida.
- Keng navigatsiya crawl GET sahifalarini tekshiradi: HTTP xatolari, label va viewport overflow. 2026-11-18 natija: superadmin110/admin110/teacher16 sahifa, muammo topilmadi. Har rol uchun cap110, depth3, query variantlari alohida targeted testda; barcha mumkin bo‘lgan holatlar tekshirildi degan da’vo yo‘q.
- Oddiy responsive smoke:9 sahifa1440/390 PASS. Yuklama natijasi sessiya yakunida STATUSda qayd etiladi. P7 yuklama metodikasi [P7_VERIFICATION.md](P7_VERIFICATION.md)da.

## Qolgan qabul mezonlari

O02 haqiqiy adminning yordamsiz mashqi foydalanuvchida PENDING. Avtomatik tekshiruv uni almashtirmaydi. P7 shu mezonsiz yopilmaydi. Tashqi hostingdagi staging, production/P8 va real import boshlanmagan. Training mavjud ma’lumot va credentiallari saqlangan; bugungi teacher preview sanalari18-noyabrga mos yangilandi.

## 2026-11-18 — yakuniy yuklama

O‘sha1000/50/20 profil,20 parallel, har route120 sample,4 worker×5 thread bilan oxirgi o‘lchov PASS. P95 students392.39ms, billing724.57ms, reports1674.31ms, coin POST+redirect692.94ms. HTTPS/security checks PASS. Bu p95 mezoni; barcha requestlar2s dan qisqa degani emas (report max2047.63ms). O‘lchov faqat lokal stagingga tegishli.

Oldingi18-noyabr4×5 urinishda report2488.94ms/coin1039.8ms FAIL bo‘ldi;6×4 sozlamasi ham FAIL. Yakuniy konfiguratsiya4×5ga qaytarildi va report read dagi account row write lock tuzatildi. Oldingi natijalar ignored `.local/` artefaktlarda saqlangan. Threshold o‘zgartirilmadi.

## Remote CI

Remote CI44245651490 completed/success, report kod9c5b3fa682bf88c40e3cd5523068b5fee8539345;120 test va lint/migration/static/deploy tekshiruvlari PASS.
