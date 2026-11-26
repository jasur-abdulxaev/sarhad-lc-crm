# Qabul sinovlari

## CORE-4 — coin va gamifikatsiya, 2026-11-25

Sun’iy PostgreSQL sinovi va mustaqil inson qabuli alohida yuritiladi. Quyidagi avtomatik tekshiruvlar `gamification/tests.py`da. Joriy bajarish natijasi va Git dalili [STATUS](STATUS.md) va [sessiya qaydi](SESSION_LOG.md)da.

| Mezon | Kutilgan natija | Test dalili |
| --- | --- | --- |
| Darsdan tashqari award | Yakshanba kechasi ham faol scope ichida coin beriladi | `test_no_lesson_sunday_night_award_and_edit_history` |
| HTTP retry va mismatch | Bir kalit ikki marta yuborilganda bitta yozuv, boshqa miqdorda 409 | `test_http_coin_cycle_retries_preserve_wallet_ranking_and_stock` |
| Sababli ayirish | Bo‘sh sabab va balansdan katta miqdor 400, balans o‘zgarmaydi | `test_teacher_deduction_scope_balance_audit_and_admin_reversal` |
| Hamyon va reyting | Award 100, ayirish 5, sovg‘a 80, qaytarishdan so‘ng balans 95. Reyting 100 | `test_http_coin_cycle_retries_preserve_wallet_ranking_and_stock` |
| Sovg‘a va cancellation retry | Stock 1 → 0 → 1, to‘rtta coin yozuvi, to‘rtta idempotency qaydi va to‘rtta audit | `test_http_coin_cycle_retries_preserve_wallet_ranking_and_stock` |
| Parallel sarflash | Bitta balansni ikki marta sarflash yoki ayirish rad etiladi | `test_same_wallet_two_redemptions_only_one`, `test_parallel_deductions_cannot_overdraw_wallet` |
| Parallel stock va qaytarish | Oxirgi sovg‘a bir kishiga, cancellation faqat bir marta stock qaytaradi | `test_last_stock_two_students`, `test_parallel_cancel_returns_stock_once` |
| Tarix va ruxsatlar | Audit xatosida transaction rollback, ledger o‘zgarmaydi, teacher management amallari yopiq | `test_atomic_audit_and_db_append_only`, `test_teacher_projection_history_scope_and_csrf` |
| Oy chegarasi | Toshkentning yangi oyida oldingi oy awardi yangi reytingga kirmaydi | `test_tashkent_month_boundary` |

Admin/teacherning mustaqil telefon mashqi va egasi qabuli ochiq. Avtomatik natija bu bandlarni yopmaydi.

Bu umumiy qabul rejasi. P1ning bajarilgan dalili quyidagi qaydda; qolgan modullar NOT RUN. Har bajarilganda commit, muhit, buyruq/amal va actual natija qayd etilsin. Faqat UI skrinshot authorization dalili emas.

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
| C04 | Coin=0, manfiy, kasr yoki sababsiz ayirish | Rad; wallet o‘zgarmaydi. Oddiy award sabab kiritmasdan ham mumkin |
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

## Besh kunlik asosiy oqim qabuli

2026-11-25 qarori bo‘yicha ushbu qabul sun’iy trainingda qilinadi. Admin va teacher natijalari alohida qayd etiladi.

| ID | Kim va amal | O‘tish mezoni |
| --- | --- | --- |
| CORE-1 | Admin kurs, xona, guruh, teacher va o‘quvchini yaratadi, guruhga biriktiradi | Yozuvlar yangilashdan keyin saqlanadi. Teacher faqat faol tayinlangan guruhini ko‘radi |
| CORE-2 | Admin yakka yoki haftalik dars yaratadi, vaqt to‘qnashuvini, bekor qilish va makeupni ko‘radi | To‘qnashuv rad etiladi. Eski dars va roster tarixi saqlanadi |
| CORE-3 | Teacher telefonda bugungi darsga belgi qo‘yadi, bekor qiladi va qayta belgilaydi | O‘z guruhining bugungi davomatigina yoziladi. Server Asia/Tashkent sanasini qo‘llaydi va begona, kechagi yoki ertangi darsni rad etadi |
| CORE-4 | Teacher darsdan tashqari coin beradi, sabab bilan ayiradi. Admin sovg‘a topshiradi va qaytaradi | Retry ikkinchi yozuv yaratmaydi. Ayirish balansdan oshmaydi. Hamyon, reyting, sovg‘a zaxirasi va ledger mos |
| CORE-5 | Teacher billing, chegirma, moliya, maosh va CSV manzillarini tekshiradi | Server rad etadi. Javobda moliyaviy ma’lumot chiqmaydi |

Yopish uchun avtomatik regressiya, mobil brauzer smoke, mustaqil admin/teacher walkthrough va egasi qabuli qaydi kerak. Ushbu qabulga invoice, payment, refund, payroll va moliyaviy import mashqlari kirmaydi.

## Sun’iy demo to‘plami

1 superadmin, 1 admin, 2 teacher; 2 xona; 2 kurs; 3 guruh (bittasi archived); guruhlar kesishishi tekshiruvi; 12 sun’iy student; kecha/bugun/ertaga/cancelled session; partial/paid va credit invoice holatlari; qat’iy due-date bo‘lmagani uchun overdue avtomatik yaratilmaydi; stock0/stock1 sovg‘a. Login sirlarini hujjatga qo‘ymaslik.

## Natija qaydi

2026-11-14 P1: A01 va A04 PASS; A05ning bloklash/parallel bloklash qismi PASS (rol tushirish endpointi yo‘q). A02ning staff boshqaruv qismi PASS, moliya/export hali NOT RUN. A03 uchun faqat scope helper tekshirildi, real academics obyektlari NOT RUN. Qolgan modullar NOT RUN. Dalil: accounts/tests.py, scripts/verify_browser.py, docs/STATUS.md.

## Yangi kelishuvlar uchun qo‘shimcha ssenariylar — NOT RUN

| ID | Ssenariy | Kutilgan natija |
| --- | --- | --- |
| P01 | Ikki teacherning foizi turlicha; har biriga tegishli amaldagi payment | Har teacher o‘z kelishuv foizida hisoblanadi; invoice grossdan emas, kelishilgan receipt/allocation bazasidan |
| P02 | Teacher o‘z/boshqa teacher salary/foiz sahifasi, payload va CSVga kiradi | Server rad; miqdor/foiz/metadatada moliya sizishi yo‘q |
| P03 | Gross500000, net450000, cash200000, kelishuv30% (sun’iy) | Kelishilgan ulush bazasi200000; ulush60000, 150000 yoki135000 emas |
| P04 | Kechikkan payment, credit allocation, refund va teacher almashishi | Tasdiqlangan period/ownership siyosati bo‘yicha; double accrual/payout yo‘q |
| F10 | 600000/12×5 enrollment davri; admin hali tasdiqlamagan | Taklif250000; admin tasdig‘idan oldin final invoicega jim yozilmaydi |
| F11 | Sababsiz absent; keyin excused; so‘ng admin sababli chegirma | Birinchi ikki status narxni avtomatik kamaytirmaydi; faqat admin tasdiqlagan chegirma ta’sir qiladi |
| F12 | Qat’iy due-date yo‘q; 10-kungacha payment | Overdue yo‘q; avtomatik coin yo‘q; admin qo‘lda award qilsa bitta auditli ledger |

## 2026-11-14 — P2 dalili

A03ning haqiqiy group/student scope qismi PASS: o‘ziga tegishli obyekt ko‘rinadi, begona404, expired/future assignment va enrollment rad. A02 management CRUD va private tariff/contact projection qismi PASS; finance/report/export hali NOT RUN. Arxivdan keyin tarix saqlanishi PASS. S04ning enrollment tarixi qismi PASS; session/coin tarixi P3/P5da tekshiriladi.

Qo‘shimcha P2 testlari: DB exclusion overlap, duplicate enrollment, parallel oxirgi o‘rin, capacity shrink, eski version409, audit rollback, teacher profile version, qidiruv/pagination va CSRF. Lokal suite36 va qo‘shimcha2 regression PASS; remote yakuniy suite natijasi STATUSda. Browser E2E kodi scripts/verify_academics_browser.py.

## 2026-11-15 — P3 lokal dalili

51 test PASS; academics/test_lessons.py da S01–S04, D01–D06 va D07 hisob helperi uchun regressiyalar bor. S01 parallel ikki admin va bo‘sh slotda tekshirildi. D03 UTC 18:59:59 →19:00:00 (Tashkent midnight) orqali tekshirildi. S03 weekly schedule revision eski bugungi attendance/rosterni saqlashi va collision butun generatorni rollback qilishi bilan PASS. D07 helper unmarkedni absentga aylantirmaydi va cancelledni chiqaradi; umumiy oylik report P6da. Mobil oqim scripts/verify_lessons_browser.py bilan PASS. Finance/coin/payroll/import/production shu dalilga kirmaydi.

## 2026-11-15 — P4 lokal dalili

Billing22 test PASS: F01–F07ning invoice/payment/allocation/refund/discount/snapshot/idempotency/parallel qismlari, F08/F10 muzlatish/join proratsiyasi, F09 limit, F11 absent/excused mustaqilligi, F12 nullable due va coin triggeri yo‘qligi. A02 barcha billing sahifalari va POSTlari403, maxfiy qiymatlar responsega chiqmasligi PASS. Signed preview token tampering va CSRF rad; audit xatosida pul+key rollback; DB UPDATE/DELETE himoyasi PASS. Makeup boshqa oyda ikki marta hisoblanmasligi va superseded jadval darslari denominatorga kirmasligi PASS. To‘langan invoice freeze bilan kamayganda avans qaytishi, so‘ng refundda qarz jim o‘zgarmasligi PASS.

Brauzer: scripts/verify_billing_browser.py terms→450k invoice→200k+250k→50k refund→freeze/reprice→mobile→teacher403. Oylik report/as-of payroll reconciliation P6da; bu dalil ularni bajarilgan deb belgilamaydi.

## 2026-11-15 — P5 lokal dalili

C01–C09: dars bo‘lmagan yakshanba kechasi award, expired/future/foreign/blocked scope, duplicate/mismatch key, invalid amount/reason, parallel wallet va stock1, sarflangan award reversalining correction debt ko‘rinishi, cancel stock/coinni bir marta qaytarishi, monthly/group reyting va Tashkent oy chegarasi testlari PASS. Qo‘shimcha: archive category, snapshot price/name, catalog version409, audit rollback, DB ledger UPDATE/DELETE rad, teacher private projection/history/CSRF va management403. Lokal umumiy91 test; assignment midnight test ham PASS. Browser scripts/verify_coins_browser.py bilan teacher mobile award va admin shop zanjiri PASS.

## 2026-11-16 — P6 lokal dalili

P01–P04: individual30%/50%, receipt200kdan60k, ikki teacherga dars bo‘yicha30k+50k; avans allocationdan oldin ulush bermasligi, kechikkan receipt received oyiga, partial refund rounding drift yo‘qligi, payoutdan keyingi manfiy correction debt va keyingi tushum bilan yopilishi PASS. Makeup asl teacherda qolishi PASS. Freeze/reprice o‘zgargan lesson vaznlarini yangi correctionlarda tiklashi va eski PayrollLine saqlanishi PASS.

R01: Tashkent oy chegarasida cash va as-of credit; R02: accrual cash emas/payout haqiqiy xarajat; R03: snapshotv1 saqlanib correctiondan keyin v2; R04: CSV formula injection va UI summary parity PASS. A02/P02 report/payroll/cash/agreements/snapshot/export GET/POST403, xizmat qatlamida teacher deny; CSRF/no-store PASS. Missing rate atomic rollback, DB history UPDATE/DELETE deny, parallel sync/payout duplicate yo‘qligi va coin-award bilan FK-deadlock regressiyasi PASS. Lokal full110 + yakuniy reporting19 PASS (jami111); remote final hali kutilmoqda.

Edge scripts/verify_reporting_browser.py va .local DB reconciliationda200000→30000+50000, actual payout50000→payable0, original/revised report body/CSV mosligi tekshirildi. O01 staging restore va O02 real admin mashqi hali NOT RUN — P7.

P6 remote yakun: CI43751463209 completed/success, yakuniy111 test PASS. Kod a10610c, PR#6. Lokal full110/reporting19 natijalaridan tashqari toza Linux/PostgreSQL suite dalili olindi.
