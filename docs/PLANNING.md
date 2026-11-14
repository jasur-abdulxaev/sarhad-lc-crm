# Sarhad LC — rejalashtirish va tadqiqot paketi

Sana: 2026-11-14, Asia/Tashkent. Holat: P0 chuqurlashtirildi; biznes qarorlari va ekran walkthrough hali ochiq. Ilova ishlab chiqilishi boshlanmadi. Bu hujjat ROADMAPni aniqlashtiradi, PROJECT_SPECdagi tasdiqlangan talablarni almashtirmaydi.

## 1. Ishlash tartibi

Hozirgi vazifa — reja va o‘xshash tizimlarni o‘rganish. Ketma-ketlik: markaz jarayoni → biznes qarorlari → ekran oqimlari → ma’lumot va ruxsat kontrakti → kichik ish paketlari → kod → dalilli qabul. Har bosqichda natija ko‘rib chiqiladi; keyingi bosqichga tayyorlik mavjud artefakt va tekshiruv bilan aniqlanadi.

Talab maqomlari:

- **Tasdiqlangan:** uch rol; adminni faqat superadmin tayinlashi; teacherning o‘z doirasi; faqat serverdagi Tashkent sanasida davomat; coin istalgan vaqtda; teacherga moliya yopiq; pul/coin transaction, audit, idempotency va reversal.
- **Taklif:** bitta filial; Django/PostgreSQL/templates; ota-ona va o‘quvchi loginisiz MVP; to‘liq oy tarifi; oylik reyting; sodda sovg‘a do‘koni. PROJECT_SPECdagi batafsil qiymatlar avtomatik tasdiq emas.
- **Ochiq:** oylik summaning talqini, real ko‘lam, chegirma va pause, maosh, coin siyosati, hosting va pilot mas’uli. Javoblar DECISIONSga sana va manba bilan yoziladi.

## 2. P0 ish paketlari va chiqish shartlari

| ID | Natija | Tekshiruv | Hozirgi holat |
| --- | --- | --- | --- |
| P0.1 | Mavjud spec va manbalar auditi | Tasdiq/taklif alohida; kod holati rost ko‘rsatilgan | Hujjatlar ko‘rib chiqildi |
| P0.2 | 4 mahsulot bo‘yicha manbali taqqoslash | Har xulosa URL, sana va dalil chekloviga ega | RESEARCHda yozildi; kabinet sinovi yo‘q |
| P0.3 | Markazning haqiqiy jarayoni | Quyidagi discovery savollariga egadan javob | Kutilmoqda |
| P0.4 | Asosiy ekranlarning yozma walkthroughsi | Admin va teacher quyidagi 6 oqimni ko‘rib chiqadi | Ssenariy tayyor; walkthrough bajarilmagan |
| P0.5 | Talab → modul → qabul mezoni bog‘lanishi | Muhim talablar quyidagi jadvalga tushgan | Reja tayyor; dasturiy test yo‘q |
| P0.6 | P1ga tayyor backlog | Auth chegaralari va texnik tanlovlar aniq; P1dan tashqari siyosatlar alohida gate | Backlog tayyor; versiya tekshiruvi P1da |

P0ni to‘liq completed deb belgilash uchun P0.3–P0.4 natijalari qayd etiladi. Keyingi modullarga oid savollar texnik poydevorga dependency bo‘lmasa, P1ni to‘xtatmaydi. Hozirgi sessiyada P1ga o‘tilmaydi.

## 3. Markazni tushunish savollari

Birinchi muhokamada: (1) oylik summa kurs to‘lovi/teacher maoshi/ikkalasi; (2) filial, o‘quvchi, teacher, xona soni va hozirgi daftar/Excel/CRM; (3) adminning eng ko‘p vaqt oladigan kundalik uch ishi. Hozirgi raqamlar tasdiqlanmaguncha specdagi sinov hajmi real ko‘lam deb olinmaydi.

Keyin tegishli modul oldidan:

| Jarayon | Aniqlanadigan qoida | Gate |
| --- | --- | --- |
| Guruh | Bitta yoki bir nechta teacher; vaqtincha o‘rinbosar; bayram va ko‘chirilgan dars | P2/P3 |
| Davomat | O‘sha kuni dars boshlanishidan oldin belgilash; late/excused; eski xatoni kim tuzatadi | P3 |
| Billing | Oy o‘rtasida kirish/chiqish; pause; muddat; chegirma; ortiqcha to‘lov/refund | P4 |
| Coin | Kim qancha beradi; sabablar; miqdor limiti; mukofot zaxirasi va topshirish | P5 |
| Maosh | Fixed/foiz/darsbay; bonus; hisoblangan summa va haqiqiy payout | Payroll |
| Import | Mavjud ro‘yxat, boshlang‘ich qarz/credit/coin va sanalar ishonchliligi | Real ma’lumotdan oldin |
| Operatsiya | Mas’ul admin, tiklash maqsadi, hosting budjeti, ma’lumot saqlash siyosati | P7/P8 |

Javob bo‘lmasa qiymat o‘ylab topilmaydi. Masalan, billing siyosati ochiq bo‘lsa P4 qabul qilinmaydi; bu login ishlashiga to‘sqinlik emas.

## 4. Ko‘rib chiqiladigan ekran va ish oqimlari

Bu yozma prototip; tayyor UI yoki foydalanuvchi sinovi emas. Har sahifada loading/empty/error, form xatosi va ruxsat tekshiriladi. Mavjud Sarhad logotipi oq fon va proportsiyasini saqlaydi.

1. **Markazni sozlash:** superadmin kiradi → admin yaratadi → admin teacher, kurs, xona yaratadi → guruh/jadval → o‘quvchi/enrollment. Har bosqichda keyingi qadam va yetishmayotgan bog‘lanish ko‘rinadi. Jadval to‘qnashsa konflikt sababi beriladi.
2. **Teacher bugungi yo‘qlamasi:** kirish → bugungi darslar → guruhning shu dars ro‘yxati → statuslarni belgilash → saqlash tasdig‘i. Belgilanmagan status absentga aylantirilmaydi. Kecha/ertaga read-only; brauzer vaqtini o‘zgartirish ta’sir qilmaydi. Parallel tahrirda 409 va qayta yuklash yo‘li bor.
3. **Dam olish kunidagi coin:** mening guruhlarim → faol o‘quvchi → coin soni va sabab → tasdiqlash → yangi balans/tarix. Bugungi dars talab qilinmaydi; qayta yuborish bitta award beradi. Assignment tugagan bo‘lsa server rad etadi.
4. **Oylik to‘lov:** admin o‘quvchi kartasi → oy invoicei va chegirma snapshoti → qisman/to‘liq to‘lov → allocation → qolgan qarz/credit. Refund asl to‘lovga bog‘lanadi. Teacher ushbu sahifa va uning endpointiga kira olmaydi.
5. **Xatoni tuzatish:** admin coin yoki payment tarixidan asl yozuvni tanlaydi → sabab → reversal/refund → asl va tuzatish birga ko‘rinadi. Coin allaqachon sarflangan holat va moliya reconciliation alohida tekshiriladi.
6. **Oy yakuni va topshirish:** admin davrni tanlaydi → invoice summasi, cash, refund, xarajat, qarzni alohida ko‘radi → CSV bilan solishtiradi. Sinov muhitida backupdan tiklash va adminning dasturchisiz shu oqimlarni takrorlashi qabul dalili bo‘ladi.

Walkthroughda yoziladigan ma’lumot: oqim IDsi, tushunarsiz qadam, yetishmayotgan maydon, egadan qaror, spec o‘zgarishi. Real shaxsiy ma’lumot o‘rniga sun’iy misollar ishlatiladi.

## 5. Muhim talablar izchilligi

| Talab | Spec | Bosqich / mas’ul modul | Qabul dalili |
| --- | --- | --- | --- |
| Uch rol, adminni owner yaratadi | §3, §4.1 | P1 accounts | A01, A04, A05; rol o‘zgartirish va sessiya testi |
| Begona obyektga teacher kira olmaydi | §3, §4.4 | P2/P3 academics/selectors | A03; GET va mutationda ID almashtirish |
| Davomat faqat server sanasida | §4.4 | P3 attendance | D01–D03; midnight va soxta payload |
| Coin davomatdan mustaqil | §4.5 | P5 gamification | Dars yo‘q kun/kechasi award; inactive assignment rad |
| Teacherga moliya chiqmaydi | §3, §4.8 | P1 poydevor; P4/P6 to‘liq | A02; HTML/JSON/CSV va xato javoblarini tekshirish |
| Pul izchil va qayta submit xavfsiz | §4.6 | P4 billing | Partial, credit, refund; PostgreSQL parallel va retry |
| Coin tarixi/stock izchil | §4.5 | P5 gamification | Ledger=balans; parallel redeem/reversal |
| Jadval va tarix saqlanadi | §4.2–4.4 | P3 academics | S01–S04; xona/teacher collision va eski roster |
| Admin mustaqil ishlaydi | §1, §7 | P7/P8 operations | Yordamsiz walkthrough, restore va pilot qaydi |

Mavjud test IDlari ACCEPTANCEda saqlanadi. Yangi chegaralar o‘sha hujjatda alohida qo‘shiladi; bu jadval test bajarilgani degani emas.

## 6. Keyingi bosqichlarning aniq ish paketlari

ROADMAPdagi P1–P8 dependencylari saqlanadi. Amaliy bajarish tartibi P1 → P2 → P3 → P4 → P5 → P6 → P7 → P8; P4/P5ning mantiqiy dependencyi P2 bo‘lsa ham bir paytda ko‘p modul ochilmaydi.

| Bosqich | Kichik paketlar | Demo va chiqish sharti |
| --- | --- | --- |
| P1 | Rasmiy support/versiyalar; config/DB; custom user; auth/role; revoke; CI | Toza checkout → migration → uch rol kirishi; CSRF, bloklash va role deny dalili |
| P2 | Course/room; teacher; group/assignment; student/enrollment; arxiv | Admin sun’iy guruhni to‘liq yaratadi; teacher faqat o‘z ro‘yxatini ko‘radi |
| P3 | Schedule collision; session generator; roster snapshot; davomat; tuzatish | Bugun ishlaydi; kecha/ertaga rad; tarix va concurrent edit saqlanadi |
| P4 | Policy freeze; invoice; discount; receipt/allocation; credit/refund; reconciliation | 500k−10%=450k; 200k+250k; refund va qayta ochilgan qarz; duplicate/parallel test |
| P5 | Policy; append-only ledger; award; reversal; reward/stock; redemption; reyting taklifi | Darsdan mustaqil award; double submit; oxirgi sovg‘aga parallel talab |
| P6 | Cash/billed ajratish; expense; monthly CSV; snapshot taklifi; optional payroll | UI/CSV/ledger teng; oy chegarasi va teacherga barcha finance javoblari yopiq |
| P7 | Mobile/keyboard; regressiya; import rehearsal; staging; backup/restore; admin mashqi | Muhim testlar o‘tgan; tiklangan bazada oqim takrorlangan; admin mustaqil |
| P8 | Kelishilgan hosting; release/migration; smoke; nazorat guruhi; topshirish | Pilot hisoblari mos; rollback va mas’ul ma’lum; ochiq muhim bug yo‘q |

### P1ning chegarasi

P1da real guruh/o‘quvchi hali yo‘q: object scope uchun yordamchi kontrakt va test fixture ishlatiladi, haqiqiy academics himoyasi P2/P3da tekshiriladi. Finance deny placeholder P4/P6 endpointlari himoyasining o‘rnini bosmaydi. Role enum `is_staff` bilan aralashtirilmaydi; Django admin kirishi alohida cheklanadi. Bloklash va rol o‘zgarishi mavjud sessiyaga qanday ta’sir qilishi test qilinadi. Hech qanday universal default parol yoki public signup yo‘q.

## 7. Xavflar va oldindan tekshiruv

| Xavf | Erta chorasi | Gate |
| --- | --- | --- |
| Ko‘p funksiya sabab MVP cho‘zilishi | Yangi taklif alohida backlogga; tasdiqlangan yadro birinchi | Har bosqich |
| Billing siyosati kech o‘zgarishi | P4dan oldin sun’iy oy bo‘yicha qo‘lda hisobni kelishish | P4 |
| Jadvalni o‘zgartirib sana cheklovini aylanib o‘tish | O‘tgan session immutable; reschedule audit va server gate | P3 |
| Parallel so‘rovda ikki marta pul/coin | Unique key, transaction, lock va real PostgreSQL sinovi | P4/P5 |
| Moliyaning teacher javobiga sizishi | Alohida projection, direct URL va eksport negative testi | P2–P7 |
| Importdagi eski qarz/coin noto‘g‘ri kelishi | Sun’iy dry-run; opening balance manbasi va reconciliation; source sign-off | Real import |
| Backup bor, ammo tiklanmaydi | Alohida muhitda restore va oqim sinovi | P7/P8 |

Ko‘lam va muhit aniqlanmaguncha qat’iy narx yoki kalendar deadline qo‘yilmaydi. Har paketning amaliy hajmi birinchi ishlaydigan auth/DB bosqichidan so‘ng qayta baholanadi.

## 8. Ushbu reja uchun qabul

- Manbalar va moslashtirish sababi RESEARCHda; marketing natijalari fakt sifatida olinmagan.
- Mavjud qat’iy talablar saqlangan; takliflar tasdiq deb yozilmagan.
- P0 ochiq ishlari, modul gate va qabul dalili aniq.
- README, ROADMAP, STATUS va sessiya jurnali ushbu ish tartibiga mos.
- Mahsulot testlari NOT RUN; ekran prototipi va real markaz jarayoni keyingi muhokama predmeti.

## 9. Sessiya davomida olingan javoblar va import rejasi

2026-11-14, foydalanuvchi: kurs to‘lovi ham, teacher maoshi ham kerak; bitta yangi filial, <400 o‘quvchi, <10 teacher; hozir daftar + Excel. Bu javoblar yuqoridagi discoverydagi shu savollarni yopadi. Aniq son, maosh formulasi va qolgan jarayonlar ochiq. Maoshni butunlay optional deb chiqarib tashlash endi mos emas; hisoblash qoidasi kelishilgach P6ga kiritiladi.

Import ketma-ketligi:

1. Manba ustunlari va ma’lumot egasini aniqlash; real faylni repoga saqlamaslik.
2. Sun’iy namuna bilan mapping: student ichki ID, ism, minimal kontakt, kurs/guruh, enrollment sanasi, tarif, qarz/credit; teacher alohida.
3. Dublikatlar va yetishmayotgan qiymatlarni admin ko‘rib chiqadi; tizim avtomatik ismga qarab birlashtirmaydi.
4. Kesish sanasini kelishish. Oldingi receiptlar ishonchli bo‘lmasa opening balance auditli alohida yozuv bo‘ladi; soxta to‘lov tarixi yaratilmaydi. Coin uchun ham tasdiqlangan boshlang‘ich balans kerak.
5. Stagingda dry-run; satr soni, guruh/enrollment soni va umumiy qarz/credit/coin manba bilan solishtiriladi. Xatolar aniq satr bo‘yicha qaytariladi; qayta import duplicate yaratmaydi.
6. Admin tasdiqlagan migration report va backupdan so‘ng real import; takrorlash/rollback yo‘li tekshiriladi. Excel/daftarga parallel yozish muddati va yakun sanasi pilotda kelishiladi.

Import vositasi P2 ma’lumot modeli va P4/P5 opening ledgerlari tayyor bo‘lgach quriladi; real migratsiya P7/P8 gate. Hozir hech qanday ma’lumot import qilinmadi.

## 10. 2026-11-14 — keyingi kelishuvlar va P1

Oldingi “P1 bu sessiyada boshlanmaydi” cheklovi dastlabki rejalashtirish sessiyasiga tegishli. Foydalanuvchining butun jarayonni davom ettirish ko‘rsatmasidan keyin P1 qurildi; joriy dalil STATUSda. Maosh individual kelishilgan foiz, amalda tushgan puldan va faqat admin/superadminga ochiq. Qat’iy due-date yo‘q. Proratsiya formulasining asosiy ko‘rinishi tasdiqlandi; sababli kelmaslikda admin chegirma beradi, sababsiz absent to‘liq pullik. Erta to‘lov coinini admin qo‘lda beradi. Eski optional/fixed salary va 10-kun default takliflari joriy talab emas.
