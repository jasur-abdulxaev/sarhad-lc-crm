# Qabul sinovlari

Hozir faqat sinov rejasi; barchasi NOT RUN. Har bajarilganda commit, muhit, buyruq/amal va actual natija qayd etilsin. Faqat UI skrinshot authorization dalili emas.

| ID | Ssenariy | Kutilgan natija |
| --- | --- | --- |
| A01 | Admin teacher yaratadi; role=SUPERADMIN yuboradi | Teacher yaratiladi yoki invalid rol rad; escalation bo‘lmaydi |
| A02 | Teacher admin CRUD, finance, export va direct URLga kiradi | Server rad; javobda moliyaviy maydon yo‘q |
| A03 | Teacher boshqa guruh/session/student ID sini yuboradi |404, ma’lumot va mutation yo‘q |
| A04 | Teacher sessiya saqlangan holda bloklanadi | Keyingi request rad, sessiya bekor |
| A05 | Oxirgi superadminni bloklash yoki tushirish | Rad, owner access saqlanadi |
| S01 | Bir xona yoki teacherga kesishuvchi session, parallel ikkita request | Faqat bittasi saqlanadi; aniq conflict |
| S02 | 09–10 va 10–11 jadval | Ikkisi ham ruxsat |
| S03 | Jadval kelajak uchun o‘zgartiriladi | Eski attendance/roster o‘zgarmaydi |
| S04 | Student guruhni almashtiradi | Eski session roster va coin muallifi saqlanadi |
| D01 | Tegishli teacher bugungi darsni belgilaydi va tahrirlaydi | Save; version+audit yoziladi |
| D02 | Kechagi yoki ertangi dars, payload local_date=bugun | Rad; asl server session sanasi qo‘llanadi |
| D03 | Asia/Tashkent 23:59:59 dan 00:00:00 ga o‘tadi | Eski sana read-only; UTC/client timezone ta’sir qilmaydi |
| D04 | Cancelled dars yoki rosterda yo‘q student | Rad; qisman yozish yo‘q |
| D05 | Admin eski davomatga reasonsiz/with reason | Reasonsiz rad, sababli update+before/after audit |
| D06 | Ikki tab eski version bilan bulk save qiladi | Bir save, ikkinchisi409; silent overwrite yo‘q |
| D07 | Unmarked va cancelled darslar hisobotda | Unmarked completenessda, cancelled denominator tashqarisida |
| C01 | Yakshanba yoki kechasi faol teacher o‘z studentiga coin beradi | Ruxsat; attendance/date gate ishlamaydi |
| C02 | Assignment tugagan teacher eski studentiga coin beradi | Rad; tarix ko‘rish siyosati saqlanadi |
| C03 | Bir key bilan duplicate coin request; key reused other amount | Bir ledger; boshqa payload409 |
| C04 | Coin=0, negative, decimal yoki sababsiz | Rad; wallet o‘zgarmaydi |
| C05 | Balance100, reward80, ikki parallel redemption | Faqat bittasi; balance20; stock mos |
| C06 | Stock1, ikki student parallel redeem | Faqat bitta redemption |
| C07 | Earn10, spend10, admin awardni reverse qiladi | Balance−10 correction debt; redeem blok; keyingi earn mumkin |
| C08 | Redemption cancel ikki marta | Bir martalik coin va stock qaytadi |
| C09 | Redeem/adjustment va oy almashishi reytingda | Redeem reytingni tushirmaydi; oy/group formulasiga mos |
| F01 | Gross500000, discount10%, pay200000+250000 | Net450000; debt0; receipts450000 |
| F02 | Discount100%, >100%, fixed>gross, ikki overlap discount |100% ruxsat; invalid va overlap rad |
| F03 | Pay500000 net450000 invoicega | Allocation450000, credit50000; cash500000 |
| F04 | Paid450000dan refund50000 | Net receipts400000; debt50000; refund history saqlanadi |
| F05 | Duplicate payment va parallel allocations | Bitta receipt; allocation limitdan oshmaydi |
| F06 | Old invoice bor, yangi oy tariff o‘zgardi | Eski snapshot o‘zgarmaydi; keyingi invoice yangi tarif |
| F07 | Invoice generatorni qayta/parallel ishga tushirish | Enrollment/oy uchun bitta invoice |
| F08 | Oy o‘rtasida join/pause/leave | Kelishilgan policyga mos; old debt saqlanadi |
| F09 | Refund asl paymentdan yoki qolgan refundable summadan katta | Rad, qisman ledger yo‘q |
| R01 | UTCdan farqli mahalliy oy chegarasida payment | Tashkent oyiga to‘g‘ri tushadi; keyingi oy double count yo‘q |
| R02 | Payroll accrual va real payout mavjud | Cashda faqat payout; double expense yo‘q |
| R03 | Report snapshotdan keyin adjustment | Old snapshot saqlanadi; live/version farqi ko‘rinadi |
| R04 | CSVdagi ism `=...` bilan boshlanadi | Spreadsheet formula sifatida bajarilmaydi |
| O01 | Yangi muhitda backupdan restore | DB, ledger reconciliation va login smoke o‘tadi |
| O02 | Admin kodsiz yangi teacher/guruh/student/payment yaratadi | Qo‘llanma bilan mustaqil yakunlaydi |
| O03 | Mobil ekran, xato save va qayta urinish | Readable UI, aniq error, duplicate yo‘q |

## Sun’iy demo to‘plami

1 superadmin, 1 admin, 2 teacher; 2 xona; 2 kurs; 3 guruh (bittasi archived); guruhlar kesishishi tekshiruvi; 12 sun’iy student; kecha/bugun/ertaga/cancelled session; partial/paid/overdue va credit invoice holatlari; stock0/stock1 sovg‘a. Login sirlarini hujjatga qo‘ymaslik.

## Natija qaydi

Hozir: dastur mavjud emas, biznes sinovlari bajarilmagan. P1dan boshlab har release evidence docs/STATUS.md da actual PASS/FAIL/NOT RUN bilan yoziladi.
