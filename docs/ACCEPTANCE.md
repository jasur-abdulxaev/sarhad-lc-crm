# Qabul sinovlari

## 2026-11-21 — Sun’iy pilot auditi

Joriy dalillar alohida PostgreSQL 18.7 bazasi va lokal Edge’dan olingan. Pastdagi oldingi sessiya qaydlari tarixiy dalil. Jadvalda test nomlarining ajratib turuvchi qismi keltirilgan.

| ID | Holat | Joriy dalil |
| --- | --- | --- |
| A01 | PASS | `accounts/tests.py` owner admin yaratishi, admin teacher yaratishi va rolni oshirish so‘rovi rad etilishini tekshirdi. `verify_browser.py` tayinlash zanjirini Edge’da bajardi. |
| A02 | PASS | Academics, billing, coin va reporting testlari teacherga boshqaruv GET/POST, maosh va CSVni rad etdi. Teacher sahifasida xususiy telefon, izoh va narx qiymatlari chiqmasligi tekshirildi. |
| A03 | PASS | `test_teacher_foreign_ids_are_404`, `test_scope_and_bulk_atomicity`, `test_single_cell_save_replay_dates_and_scope`. Edge’da begona guruh 404. |
| A04 | PASS | `test_disable_and_reenable_invalidates_existing_sessions` va Edge’da ochiq teacher sessiyasi blokdan keyin login sahifasiga qaytdi. |
| A05 | PASS | `test_last_owner_protected`, `test_parallel_disabling_owners_keeps_one_active`. Rolni tushirish amali mavjud emas. |
| S01 | PASS | `test_teacher_and_room_collisions_independent_of_group`, `test_parallel_empty_slot_allows_only_one`. |
| S02 | PASS | `test_collisions_adjacent_and_validation` tutash vaqtlarni qabul qildi. |
| S03 | PASS | `test_schedule_revision_preserves_today_and_roster`, `test_schedule_collision_rolls_back_all_dates`. |
| S04 | PASS | `test_closing_enrollment_preserves_past_today_and_future_results` yangi guruhga biriktirishdan keyin eski roster, belgi va coin muallifi saqlanishini tekshirdi. |
| D01 | PASS | `test_today_edit_conflict_audit` va Edge’da Kelmadi → bekor qilish → Keldi → sahifa yangilanganda Keldi. |
| D02 | PASS | `test_single_cell_save_replay_dates_and_scope` va `test_yesterday_tomorrow_and_midnight`. Edge’da boshqa sana kataklari tahrirsiz. |
| D03 | PASS | UTC 18:59:59–19:00:00 o‘tishi bilan Toshkent sanasi o‘zgardi va eski darsga yozish rad etildi. |
| D04 | PASS | `test_cancel_makeup_roster_history`, `test_scope_and_bulk_atomicity`. Bekor dars va rosterda yo‘q o‘quvchi rad etildi. |
| D05 | PASS | `test_admin_reason_past_and_future`, `test_past_correction_stays_on_existing_audited_lesson_form`. |
| D06 | PASS | `test_today_edit_conflict_audit`, `test_inline_attendance_and_stale_version`. Eski versiyaga 409. |
| D07 | PASS | `test_summary_unmarked_and_cancelled`, `test_legacy_attendance_is_folded_into_current_report_buckets`. |
| C01 | PASS | `test_no_lesson_sunday_night_award_and_edit_history`. Edge’da darsga bog‘liq bo‘lmagan guruhda 100 coin. |
| C02 | PASS | `test_expired_future_foreign_inactive_teacher_student`, `test_assignment_expiring_while_waiting_for_wallet_lock`. |
| C03 | PASS | `test_idempotency_mismatch`, `test_parallel_duplicate_award`. Edge’da bir xil kalit bilan qayta yuborilganda balans bir marta oshdi. |
| C04 | PASS | `test_invalid_amount_reason_and_category` yaroqsiz miqdorlarni rad etdi. D12 bo‘yicha sababsiz berish ruxsat etildi. D14 bo‘yicha ayirishda sabab va yetarli balans talab qilindi. |
| C05 | PASS | `test_same_wallet_two_redemptions_only_one`. 100 − 80 = 20, parallel ikkinchi topshirish rad etildi. |
| C06 | PASS | `test_last_stock_two_students`. |
| C07 | PASS | `test_spent_award_reversal_debt_is_private_next_award_allowed`. |
| C08 | PASS | `test_redeem_stock_price_snapshot_and_cancel_once`, `test_parallel_cancel_returns_stock_once`, Edge’da bekor qilishdan keyin 100 coin. |
| C09 | PASS | `test_monthly_group_ranking_reversal_redeem_adjustment_ties`, `test_tashkent_month_boundary`. |
| F01 | PASS | `test_partial_payment_refund_reconciliation` va Edge. 500 000 − 10% = 450 000. 200 000 + 250 000 dan keyin qarz 0. |
| F02 | PASS | `test_full_discount_zero_invoice_and_overdue`, `test_terms_validation_replacement_snapshot`. |
| F03 | PASS | `test_credit_and_cross_student_block`. 500 000 tushum, 450 000 ajratma, 50 000 avans. |
| F04 | PASS | `test_partial_payment_refund_reconciliation` va Edge’da 50 000 refunddan keyin qarz 50 000, sof tushum 400 000. |
| F05 | PASS | `test_duplicate_payment_parallel`, `test_overallocate_overrefund_parallel`. |
| F06 | PASS | `test_terms_validation_replacement_snapshot` eski 450 000 invoice va yangi tarifdagi 540 000 invoice’ni tekshirdi. |
| F07 | PASS | `test_invoice_idempotency_and_stale_preview`, `test_invoice_unique_parallel`. |
| F08 | PASS | `test_proration_rounding_and_freeze`, `test_paid_freeze_reprice_releases_credit_then_refund`. Oy o‘rtasida qo‘shilish, muzlatish va chiqish proratsiyasi hamda avvalgi 250 000 qarz saqlanishi tekshirildi. |
| F09 | PASS | `test_refund_limits_idempotency`, `test_overallocate_overrefund_parallel`. |
| R01 | PASS | `test_tashkent_month_cash_boundary_and_backdated_live_report`. |
| R02 | PASS | `test_report_cash_is_not_accrual_and_csv_matches` va Edge’da haqiqiy payout/xarajat. |
| R03 | PASS | `test_csv_injection_and_snapshot_versions` va Edge’da saqlangan nusxa hamda CSV summalari. |
| R04 | PASS | `test_csv_injection_and_snapshot_versions` formulaga o‘xshash ismni CSVda oddiy matn sifatida himoyaladi. |
| O01 | PASS | Yangi baza va alohida app konteynerida SHA-256, 41 model jadvali, ledger, migratsiya va owner login mos. Edge’da admin invoice/refund/maosh, teacher davomat va 403/404, yangi coin yozuvi va reload. Manba coin balansi saqlandi. Restore 10.011 s, to‘liq drill 15.547 s. |
| O02 | BLOCKED | Haqiqiy adminning yordamsiz natijasi olinmagan. Admin [qo‘llanma](ADMIN_PRACTICE.md) bo‘yicha 1–5-qadamlarni bajarib, yakuniy summalar va to‘xtagan joyni qayd etadi. |
| O03 | PASS | Edge’da 320/390/768/1440 px jurnal, 390 px da saqlangan POST javobi uzilganda xabar, o‘sha kalit bilan 5 coin bir marta va reload orqali qoldiq tekshirildi. |
| P01 | PASS | `test_teacher_change_individual_percentages_by_lesson` va Edge. 200 000 tushum ikki teacherdagi 30%/50% bo‘yicha 30 000 + 50 000 ulush berdi. |
| P02 | PASS | `test_teacher_all_reports_payroll_cash_and_exports_denied` va Edge’da report, export va foiz kelishuvlari 403. |
| P03 | PASS | `test_actual_receipts_percentage_and_idempotent_sync`. 500 000 gross, 450 000 net, 200 000 tushum, 30% = 60 000 ulush. |
| P04 | PASS | Reporting testlari receipt oyi, kech ajratilgan avans, refund correction, teacher almashishi va makeup egaligini tekshirdi. |
| F10 | PASS | `test_proration_rounding_and_freeze`: 600 000 × 5/12 = 250 000 preview va tasdiqdan oldin invoice yozilmagan. |
| F11 | PASS | `test_absent_excused_do_not_reduce_fee`. |
| F12 | PASS | `test_future_naive_payment_and_no_due`. To‘lov uchun overdue va avtomatik coin yo‘q. Adminning takroriy bir xil kalitli award’i bitta auditli ledger yozuviga olib keldi. |

## Ssenariylar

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
| C04 | Coin 0, manfiy yoki kasr. D12 bo‘yicha sababsiz berish. D14 bo‘yicha sababsiz ayirish | Yaroqsiz miqdor va sababsiz ayirish rad. Musbat coin berishda sabab ixtiyoriy |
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

1 superadmin, 1 admin, 2 teacher; 2 xona; 2 kurs; 3 guruh (bittasi archived); guruhlar kesishishi tekshiruvi; 12 sun’iy student; kecha/bugun/ertaga/cancelled session; partial/paid va credit invoice holatlari; qat’iy due-date bo‘lmagani uchun overdue avtomatik yaratilmaydi; stock0/stock1 sovg‘a. Login sirlarini hujjatga qo‘ymaslik.

## Natija qaydi

2026-11-14 P1: A01 va A04 PASS; A05ning bloklash/parallel bloklash qismi PASS (rol tushirish endpointi yo‘q). A02ning staff boshqaruv qismi PASS, moliya/export hali NOT RUN. A03 uchun faqat scope helper tekshirildi, real academics obyektlari NOT RUN. Qolgan modullar NOT RUN. Dalil: accounts/tests.py, scripts/verify_browser.py, docs/STATUS.md.

## Qo‘shimcha ssenariylar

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
