# Sarhad LC — mahsulot talablari

Versiya: 1.0 draft. Sana: 2026-11-14, Asia/Tashkent. Egasi va superadmin: Jasurbek. Holat: ishlab chiqish uchun tayyor boshlang‘ich spetsifikatsiya; quyida taklif deb belgilangan biznes qoidalari markaz bilan pilotdan oldin tasdiqlanadi.

## 2026-11-25 — tasdiqlangan topshirish ko‘lami

Birinchi topshirish dars jadvali, guruh va biriktirishlar, davomat va coin/gamifikatsiyani qamrab oladi. To‘lov, tarif/chegirma, moliya va maosh ishlari egasi qayta ochguncha pauzada. Quyidagi to‘liq MVP tavsifi kelajakdagi talablar uchun saqlanadi. Besh kunlik qabul [alohida mezonlar](docs/ACCEPTANCE.md#besh-kunlik-asosiy-oqim-qabuli) bo‘yicha o‘lchanadi.

2026-11-28 aniqligi. Joriy ustuvorlik — dars jadvali, yo‘qlama va coin. «Keldi-ketdi» — darsdagi mavjud Keldi/Kelmadi belgisi. [D31 qarori](docs/DECISIONS.md#d31--jadval-yoqlama-va-coin-ustuvorligi-2026-11-28).

## 1. Maqsad va natija

Kichik o‘quv markaz uchun sodda CRM/SRM: admin kundalik operatsiyalarni dasturchisiz olib boradi; teacher bugungi yo‘qlama va rag‘batni boshqaradi; rahbar moliyani va muhim o‘zgarishlarni ko‘radi. Tuzilish Modme kabi ta’lim markazining ish oqimiga asoslanadi, lekin uning dizayni/kodi yoki barcha funksiyalarini nusxalash talab qilinmaydi.

Muvaffaqiyat: admin kurs → xona → teacher → guruh → jadval → o‘quvchi → to‘lov oqimini mustaqil bajaradi; teacher telefonidan o‘z darsiga yo‘qlama qiladi va boshqa kun/obyektga kira olmaydi; coin hamda pul tarixi izchil tiklanadi; oy hisobotini teacher ko‘rmaydi.

## 2. Talablarning maqomi

**Foydalanuvchi aniq aytgan:** Sarhad LC nomi; kichik loyiha; superadmin, admin, teacher; admin teacher yaratadi, xona biriktiradi, oylik summa va chegirma belgilaydi; teacher darsning o‘z kuni yo‘qlama qiladi, boshqa kun o‘sha darsni belgilay olmaydi; coin istalgan vaqtda; moliyaviy oylik hisobotlar faqat boshqaruvga; admin o‘rgatilgach davom ettiradi; yangi lokal papka, alohida GitHub, Obsidian va Notion; bosqichli to‘liq reja.

**Ishchi talqin:** 2026-11-14 shu sessiyada foydalanuvchi “oylik summa” kurs to‘lovi ham, teacher maoshi ham ekanini tasdiqladi. Ikkisi alohida modelda; maoshning fixed/foiz/darsbay formulasi ochiq, avtomatik foiz/KPI hisobini tasdiqsiz qurmaslik. “Dars kuni” kalendar sana; 2026-11-14 foydalanuvchi shu kuni istalgan soatda davomatni tasdiqladi, dars boshlanishini kutish sharti yo‘q.

**2026-11-14 tasdiqlangan ko‘lam:** bitta filial, 400 tadan kam o‘quvchi, 10 tadan kam teacher; hozir daftar + Excel, CRMga ko‘chirish kerak. Aniq sonlar va import fayllari hali olinmagan.

**Taklif:** o‘zbekcha responsive web, 3 xodim roli, o‘quvchi/ota-ona loginisiz MVP, UZS hisob, naqd/karta/bank o‘tkazmasini admin qo‘lda qayd etadi. Native mobil app, LMS/video, turniket, Click/Payme, SMS, Telegram, AI, ko‘p filial va lead savdo voronkasi keyingi alohida scope.

## 3. Rollar va vakolatlar

| Amal | Superadmin | Admin | Teacher |
| --- | --- | --- | --- |
| Admin yaratish, rol/xavfsizlik sozlash | Ha | Yo‘q | Yo‘q |
| Teacher yaratish, bloklash, reset jarayoni | Ha | Ha, faqat teacher | Yo‘q |
| Xona, kurs, guruh, jadval, narx | Ha | Ha | O‘ziga tegishlisini ko‘rish |
| O‘quvchini yaratish, guruhga biriktirish | Ha | Ha | Minimal profilni ko‘rish |
| Tarif, chegirma, to‘lov, refund, xarajat | Ha | Ha | Yo‘q |
| Bugungi dars davomati | Ha | Ha | O‘z guruhida ha |
| Eski davomatni tuzatish | Ha, sabab bilan | Ha, sabab bilan | Yo‘q |
| Kelajak darsiga davomat | Yo‘q | Yo‘q | Yo‘q |
| Coin berish | Ha | Ha | O‘z faol guruhida, istalgan vaqtda |
| Coin ayirish | Ha | Ha | O‘z faol guruhidagi faol o‘quvchidan, sabab bilan |
| Coin reversal, sovg‘a topshirish | Ha | Ha | Yo‘q |
| Oylik moliya va maosh hisobotlari/export | Ha | Ha | Yo‘q |
| Davomat/coin operativ ko‘rinishi | Barcha | Barcha | O‘z guruhlari |
| Audit jurnali | Barcha | Operativ, maxfiy xavfsizliksiz | O‘z coin tarixi |
| To‘liq backup/restore, egani boshqarish | Ha | Yo‘q | Yo‘q |

Default deny. Admin o‘zini superadmin qila olmaydi, superadminni o‘chira olmaydi; oxirgi faol superadminni bloklash/rolini tushirish taqiqlanadi. Bloklangan hisobning mavjud sessiyalari ham bekor bo‘ladi. MVPda teacherning shaxsiy maoshi ham ko‘rinmaydi. 2026-11-18 D11: teacher o‘zining faol guruhidagi o‘quvchining ota-ona telefoni va kontakt egasining ism-familiyasini ko‘radi. O‘quvchining o‘z telefoni, ichki izohi va moliyasi yopiq qoladi; begona o‘quvchi kontakti berilmaydi.

## 4. Asosiy ma’lumotlar va oqimlar

### 4.1 Xodim

Admin teacher F.I.Sh., login, kontakt (ixtiyoriy), holat va izohni kiritadi. Invitation yoki bir martalik vaqtinchalik parol alohida kanal bilan beriladi; birinchi kirishda parol almashtiriladi. Shared parol yo‘q. Teacherning guruhlari vaqt oralig‘i bilan biriktiriladi; almashtirish eski davomat/coin muallifini o‘zgartirmaydi. Adminni faqat superadmin yaratadi.

### 4.2 Kurs, xona, guruh

Yangi guruh yaratish uchun kamida bitta dars kuni tanlanadi. Guruhdan haftalik jadval tuzilganda tanlangan kunlar oldindan belgilanadi. Dars sanalari o‘qituvchi, xona, vaqt va jadval davri tasdiqlangach yaratiladi.

Kurs: nom, tavsif, standart oylik narx, holat. Xona: nom, sig‘im, holat. Guruh: kurs, nom, teacher, boshlanish/tugash sanasi, sig‘im, oylik tarif, holat (draft/active/completed/archived). Xona teacherga doimiy egalik sifatida emas, guruhning dars jadvaliga biriktiriladi; teacher dashboardida shu xona ko‘rinadi.

Jadval: hafta kunlari, boshlanish/tugash soati, xona; amaldagi sanalar. Teacher yoki xonaning kesishuvchi darslarini, teskari vaqt va xona sig‘imidan ortiq guruhni rad etish. Qo‘shni 09:00–10:00 va 10:00–11:00 darslar kesishmaydi. Jadval o‘zgarsa faqat kelajak materializatsiya qilingan, hali o‘tilmagan sessionlar yangilanadi; tarix o‘zgarmaydi. Istisno dars/cancel/reschedule alohida audit bilan. 2026-11-14 tasdiq: bekor bo‘lgan dars boshqa kuni o‘tib beriladi; eski session va makeup aloqasi saqlanadi. Jadvalni admin/superadmin boshqaradi. MVPda yarim tundan o‘tuvchi dars rad etiladi.

### 4.3 O‘quvchi va enrollment

Minimal F.I.Sh., markaz ichki ID, o‘quvchi telefoni ixtiyoriy; ota yoki ona telefoni va kontakt egasining ism-familiyasi majburiy (D11, 2026-11-18), status (active/paused/left/archived), izoh. Bir o‘quvchida bir nechta kurs/guruh bo‘lishi mumkin. Enrollmentda join_date, leave_date, tarif va chegirma sanalari bor. Bir xil guruhga takror faol enrollment taqiqlanadi. Guruh almashtirish oldingi tarixni o‘chirmaydi. Arxivlash login/coin/davomat tarixini buzmaydi.

### 4.4 Dars va davomat — qat’iy qoida

LessonSession aniq sana, vaqt, xona va teacher snapshotiga ega; recurring jadvaldan yaratiladi. Status: scheduled/completed/cancelled. Davomatda Keldi va Kelmadi tanlanadi. Belgilanmagan katak yozuv kiritilishi kutilayotganini bildiradi. Bekor dars foiz denominatoriga kirmaydi. O‘quvchi guruhga qo‘shilganda yoki biriktirish davri qisqartirilganda kelgusi rejalashtirilgan darslar ro‘yxati moslanadi. Bugungi, o‘tgan, bekor qilingan darslar hamda davomat, baho yoki imtihon natijasi yozilgan satrlar saqlanadi. 2026-12-04 D36: bugun qo‘shilgan o‘quvchi bugungi, hali tugamagan rejalashtirilgan darslarga ham qo‘shiladi.

Teacher yozish sharti: active account + active teaching assignment + tegishli session + roster a’zosi + session cancelled emas + `server_now(Asia/Tashkent).date == session.local_date`. Shart har bir request ichida, saqlash transactioni vaqtida tekshiriladi; mijoz yuborgan sana/rol/teacher_id ishonchli emas. Session o‘tmishda yoki kelajakda bo‘lsa 403 `ATTENDANCE_DATE_LOCKED`. Begona obyekt uchun ma’lumot oshkor qilmaydigan 404. Teacher yo‘qlamani shu kun 23:59:59 gacha tahrirlay oladi; ertasi 00:00 dan read-only. Bir martalik bulk yo‘qlama atomik: bittasi invalid bo‘lsa barchasi bekor.

Admin bugun yoki o‘tmishdagi xatoni reason bilan tuzatadi, old/new/actor/server timestamp saqlanadi. Kelajak sanaga admin ham davomat qo‘ymaydi. Parallel tahrirda version conflict (409), jim ustidan yozish yo‘q. Jadvalni orqaga surib teacher vaqt cheklovini aylanib o‘tishiga ruxsat berilmaydi.

Davomat foizi — Keldi / (Keldi + Kelmadi) × 100. Belgilanmagan kataklar to‘liqlik ko‘rsatkichida hisobga olinadi. Avvalgi Kechikdi yozuvlari Keldi, avvalgi Sababli yozuvlari Kelmadi guruhida ko‘rsatiladi. Asl tarix saqlanadi. Jurnalda tanlangan oyda o‘tilgan yoki rejalashtirilgan dars sanalari vaqt bilan ko‘rsatiladi. Teacher o‘sha dars kuni qo‘yilgan belgini bekor qilishi va qayta belgilashi mumkin. Bekor qilish auditga yoziladi. O‘tgan darsni admin sabab bilan tuzatadi.

### 4.5 Coin gamifikatsiya

Coin — o‘quv motivatsiyasi birligi; pul, qarzni yopish yoki chegirma emas. Teacher o‘z faol guruhiga kiruvchi o‘quvchiga dam olish kuni/kechasi ham coin beradi. Oldingi darsni o‘zgartirish kerak emas; lesson_id optional, berilgan vaqt har doim server vaqti. Faol assignment tugagach teacher eski o‘quvchiga coin bera olmaydi. Student-level bitta hamyon; har awardda group_id va teacher tarixi saqlanadi.

Taklif kategoriyalar va miqdorlar: uy vazifa +5, faol qatnashish +3, bilim yutug‘i +10, yordam/hamkorlik +5, boshqa — izoh majburiy. Bu summalar namuna; admin sozlaydi. Manual awardda musbat butun son va sabab majburiy; automatic attendance coin MVPda o‘chiq. Teacher uchun vaqt yoki kunlik miqdor limiti default yo‘q; 2026-12-04 D36: bir martalik berish 1–100 coin; haddan tashqari berish admin uchun signal bo‘ladi, yashirin blok emas. Miqdor oshib ketishi va bot so‘rovlarga qarshi texnik validatsiya/rate limit bor. Siyosat keyinchalik o‘zgarsa ochiq qaror talab qilinadi.

Ledger turlari: earn, deduction, redeem, reversal, admin_adjustment. Ledger append-only; balans ledger yig‘indisiga teng. Bir request ikki marta yuborilsa bir marta yoziladi; bir xil key boshqa payload bilan kelsa 409. Teacher faol guruhidagi faol o‘quvchidan sabab bilan coin ayira oladi. Ayirish hamyon balansi doirasida bajariladi va alohida tarix yozuvini yaratadi. Xato berish yoki ayirishni admin sabab bilan reversal qiladi. Oldin sarflangan award reversalida balans manfiy bo‘lishi mumkin; bu faqat admin ko‘radigan correction debt, teacherga keyingi award ruxsati saqlanadi, yangi redemption esa balans yetmaguncha bloklanadi. Oddiy redeem balansni manfiy qilmaydi.

Minimal mukofot do‘koni: admin sovg‘a nomi, coin narxi, qoldiq, faol holatni boshqaradi; admin o‘quvchiga real topshirganda redemption yaratadi. Balans va stock bir transactionda lock qilinadi. Narx o‘zgarishi oldingi redemptionni o‘zgartirmaydi. Bekor qilishda stock va coin bir marta qaytadi. Teacher katalog va o‘z o‘quvchilari balansini ko‘rishi mumkin; stock yoki redemptionni boshqarmaydi.

Reyting taklifi: guruh ichida joriy oy earn minus tegishli reversal; redeem reytingni tushirmaydi, admin adjustment reytingga kirmaydi. Teng coin — bir xil o‘rin. Guruhga tegishli award bilan hisoblanadi. Hammaga ochiq to‘liq ismli leaderboard yo‘q; o‘quvchi kabineti MVPda yo‘q. Majburiy raqobat/jarima o‘rniga individual o‘sish ko‘rinishi tavsiya etiladi.

### 4.6 Oylik to‘lov va chegirma

Pul butun UZS sifatida saqlanadi, float yo‘q. Guruh standart narxi, enrollment individual narxi va oy invoice snapshoti ajratiladi. Invoice unique(enrollment, billing_month). Tarif/chegirma effective_from/to bilan; chiqarilgan invoice avtomatik qayta yozilmaydi. Correction kredit/debet yozuvi bilan.

2026-11-14 tasdiq: admin chegirmani foiz yoki qat’iy summadan tanlay oladi. Bitta oyga bitta tur; ikkisini qo‘shmaslik — boshlang‘ich taklif. Foiz 0–100, summa tarifdan oshmaydi; sabab va admin muallifi majburiy. `net = max(0, gross - discount)`. Foiz chegirmasi nearest whole UZS (half-up) yaxlitlanadi; invoice gross, discount, net snapshotni saqlaydi. Masalan 500 000 − 10% = 450 000; 200 000 va 250 000 to‘lovdan so‘ng debt=0. Tariff 500 000, discount 50 000 ham 450 000 beradi. Bu qiymatlar real narx emas.

2026-11-14 foydalanuvchi tasdiqladi: oy o‘rtasida kirish/chiqish yoki tanaffusda CRM darslar soniga qarab summani hisoblaydi, admin tekshirib tasdiqlaydi. Oldingi to‘liq oy + qo‘lda hisob taklifi almashtirildi. Aniq denominator, hisobga olinadigan darslar, bekor/ko‘chirilgan dars va yaxlitlash hali kelishiladi. Tasdiqlangan invoice jim qayta hisoblanmaydi. 2026-11-14 tasdiq: sababsiz dars qoldirishda to‘liq haq olinadi. Kasallik kabi haqiqiy sababda admin sababli individual chegirma beradi; excused status avtomatik discount emas. Pause/leave keyingi oy invoice generatsiyasini to‘xtatadi; oldingi qarz saqlanadi. 2026-11-14 tasdiq: to‘lov har oy uchun, qat’iy due-date yo‘q; invoice due nullable. Muddat bo‘lmasa overdue hisoblanmaydi. 10-kungacha to‘lov kabi aksiyada coin berishni admin qo‘lda bajaradi; avtomatik payment→coin yo‘q. “10 coin” suhbatdagi misol, majburiy miqdor emas. Unpaid / partial / paid / overdue statuslari muddat va allocationdan hosil qilinadi.

Admin payment receipt: o‘quvchi, summa>0, usul, qabul sanasi, izoh/reference. Pul invoicega allocation qilinadi; ortiqcha to‘lov unallocated credit bo‘ladi, daromadga ikki marta qo‘shilmaydi. Invoice/credit allocation transactionda; parallel submit duplicate receipt chiqarmaydi. Refund asl receiptga reference, sabab va limit bilan; oldingi refund yig‘indisidan keyin qolgan summadan oshmaydi. Allocation refund bilan mos qaytariladi, invoice debt qayta ochiladi. O‘chirish/receiptni yashirin tahrirlash yo‘q.

Muddati o‘tgan qarz teacherga ko‘rsatilmaydi va coin/davomatga to‘siq bo‘lmaydi. Click/Payme avtoto‘lov hamda fiskal chek integratsiyasi bu MVPda yo‘q; ichki receiptni davlat fiskal cheki deb atamaslik.

### 4.7 Teacher maoshi va xarajatlar

2026-11-14 foydalanuvchi tasdiqladi: maosh har bir teacher bilan kelishilgan **individual foiz** asosida, **amalda kelib tushgan to‘lovdan** hisoblanadi. Oldingi “barcha teacherga bir xil foiz” javobi keyingi aniq tuzatish bilan bekor qilingan. Foiz va maoshni faqat admin/superadmin ko‘radi; teacher o‘zining ham, boshqalarning ham foizi yoki maoshini API/HTML/export orqali ko‘rmaydi.

SalaryAgreement: teacher, foiz, effective_from/to, admin muallifi va audit. Foiz o‘zgarsa tarixiy hisob qayta yozilmaydi. Payroll allocationning qaysi guruh/teacher/oyga tegishliligini saqlaydi; ikki marta hisoblashga unique source bog‘lanishi zarur. Aniq foizlar haqiqiy kelishuvda admin tomonidan kiritiladi, demo qiymatlar siyosat emas.

Ochiq hisob qoidalari: avvalgi oy qarzining keyingi oyda to‘lanishi qaysi maosh oyiga kirishi; unallocated credit qachon ulushga aylanishi; teacher almashganda ulush; refund oldin hisoblangan/payout qilingan ulushni qanday tuzatishi; foiz yaxlitlash. Takliflar DECISIONSda kelishiladi. P6 payroll qabulida bular yopiladi. Foiz teacherga hech qanday moliyaviy kirish huquqi bermaydi.

Payroll va payout alohida. Hisoblangan ulush cash xarajat emas; cash hisobotga faqat haqiqiy payout kiradi. Xato hisob o‘chirilmaydi, sababli correction/reversal bilan tuzatiladi. Oddiy xarajat: kategoriya, summa, sana, izoh va actor; reversal bilan tuzatish.

### 4.8 Oylik boshqaruv hisoboti

Faqat admin/superadmin. Oy chegarasi Asia/Tashkent bo‘yicha `[oy boshi, keyingi oy boshi)`, DBda UTC instantlar bilan so‘raladi. Hisobotlar: invoice gross/discount/net; davrda tushgan payment; refund; net cash receipts; xarajat/payout; sof cash harakati; oy oxiridagi qarz; o‘quvchi/guruh kesimi; davomat completeness; berilgan/sarflangan coin va anomal awardlar.

Formulalar: billed net=sum(invoice net + signed invoice adjustments); collected=sum(receipts received in period); net receipts=collected−refunds paid in period; net cash movement=net receipts−cash expenses−payroll payouts. Bu buxgalteriya sof foydasi deb nomlanmaydi. As-of debt har invoice uchun net obligation−as-of valid allocations, minimum 0; unallocated credit alohida. Invoice oyiga tegishli billed va payment sanasiga tegishli cash ko‘rsatkichlari aralashtirilmaydi. Teacher maoshi, refund va chegirma eksportida ham yopiq.

CSV eksport filter, sana, formula versiyasi va yaratilgan vaqt bilan. Foydalanuvchi matnidagi formula injectiondan himoya. Oylik snapshot/freeze va sababli reopen taklif etiladi; eski snapshot o‘chirilmaydi, versiya bilan saqlanadi. Snapshotdan keyingi tuzatish live hisobda ko‘rinadi, snapshotga jim qo‘shilmaydi.

## 5. Ekranlar va foydalanish

Admin: dashboard, o‘quvchilar, teachers, kurs/guruh, xona/jadval, davomat, to‘lov/qarz/chegirma, coin/sovg‘a, hisobot, audit, profil. Superadminda qo‘shimcha adminlar va xavfsizlik sozlamalari. Teacher: bugungi darslar, mening guruhlarim, guruh ro‘yxati, bugungi davomat, coin berish/tarix, profil. Teacherdagi dashboardda moliyaviy KPI yo‘q.

Desktop: sidebar + asosiy content, qidiruv, filter, pagination. Telefon: bugungi dars → guruh → davomatni bulk belgilash → saqlash; coin berish alohida tez amal. O‘zbekcha aniq matn, keyboard focus, label, xato matni, bo‘sh/yuklanish/403/409/server-error holati. Faqat rang bilan status ko‘rsatmaslik. Destructive/reversal amali tasdiq+reason; qayta bosilganda duplicate yo‘q. Moliyaviy ma’lumot browser localStorage yoki offline cachega yozilmaydi.

## 6. Ishlash, maxfiylik va xizmat sifati

Boshlang‘ich sinov profili (real markaz soni emas): 1 000 o‘quvchi, 50 guruh, 20 teacher, 20 parallel foydalanuvchi; list sahifa p95<2s va yozish p95<1s warm stagingda, muhit o‘lchovi bilan. Pagination, DB index va asosli query optimizatsiyasi yetarli; microservice shart emas.

HTTPS, secure/HttpOnly/SameSite cookie, CSRF, password hash va login rate limit; har endpointda RBAC+object scope. Password/loglar sanitizatsiyasi; teacher payloadida pul maydonlari bo‘lmasin. Server xatolari mijozga stack trace bermaydi. Xodim bloklanganda session bekor; superadmin uchun MFA productiondan oldin tanlanib sinovdan o‘tadi. Authenticated va financial response no-store; maxfiy fayllar public URLda emas.

O‘quvchi kontakti va ma’lumotlari minimal yig‘iladi; saqlash muddati va ota-ona/markaz ma’lumot siyosati productiondan oldingi ochiq qaror. Yuridik compliance tasdiqlangan deb da’vo qilinmaydi. Real ma’lumotni GitHub/Notion/Obsidian sessionlarga nusxalamaslik; faqat texnik xulosa. Arxivlangan obyekt bilan aloqalar va audit saqlanadi.

## 7. MVP chegarasi va qabul

MVP: login/rol, teacher/xona/kurs/guruh/o‘quvchi, session jadvali, qat’iy davomat, qo‘lda to‘lov/chegirma/qarz, coin ledger va oddiy sovg‘a redemption, boshqaruv hisobotlari, audit, backup/restore hamda admin qo‘llanma. Maosh ham qamrovda; uning hisoblash siyosati hali kelishiladi. Qabul sinovlari docs/ACCEPTANCE.md da; bosqichlar docs/ROADMAP.md da.

Productionga o‘tish sharti: RBAC va sana chegarasi testlari, pul/coin concurrency sinovlari, restore sinovi va admin mustaqil walkthrough o‘tgan; yuqori ustuvor bug ochiq emas; ochiq billing/maosh/mukofot qoidalari kelishilgan. Hujjat yaratilgani MVP ishlaydi degani emas.

## 2026-11-15 — P4 tasdiqlangan aniqliklar

D07 asosida: makeup asli hisoblangan oyda bir marta; muddatli muzlatish sanalaridagi darslar bepul (boshlanish/tugash inclusive); yakuniy proratsiya summasi butun UZS half-up. Admin previewni tekshirib tasdiqlaydi. Chiqarilgan invoice o‘zgarmaydi; freeze/tarif tuzatishi signed adjustment bilan, ortiqcha ajratma avansga qaytariladi. Excused/absent narxni o‘zgartirmaydi. Muzlatish bir enrollment doirasida; guruhdagi o‘rin va tarix saqlanadi. Payrollning ochiq savollari alohida qoladi.

## 2026-11-16 — P6 tasdiqlangan aniqliklar

D08/D09: kechikkan payment ulushi pul tushgan oyga; ajratilmagan avans invoicega ajratilganda ulushga kiradi. Teacher almashishida invoice eligible darslari va har asl dars sanasidagi individual foiz ishlatiladi. Makeupni boshqa teacher o‘tsa ham ulush asl teacherda qoladi. Refund/chegirma farqi tuzatish oyiga yangi manfiy/musbat journal satri, oldingi accrual/payout overwrite emas. Haqiqiy payout cash xarajat; accrualning o‘zi xarajat emas. Oylik snapshotlar versiyalanadi va CSV UI bilan bir xil bodydan olinadi.
