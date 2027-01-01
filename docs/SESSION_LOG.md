# Sessiyalar

## 2027-01-01 — Haqiqiy ma’lumotdan oldingi sinov

- **Natija:** sana hamma joyda kun.oy.yil tartibida yoziladi, tahrirlashda saqlangan sana ko‘rinadi. Dars vaqti ham hamma brauzerda 24 soatlik (14:00) yoziladi. To‘lov, qaytarish va maosh vaqti ham shunday; tegilmagan vaqtning soniyasi saqlanadi. Mehmonlar va kontest jadvalidagi tugmalar orasi ochildi. Egasi login va parol bilan kiradi (D97). Menyu sahifalari bosishdan bir oz oldin yuklanadi. Mini App: faqat kerakli fon rasmi yuklanadi, fon faqat birinchi sahifada harakatlanadi, kuchsiz Android telefonda «shisha» xiralashtirishsiz chiziladi, bosish darrov ko‘rinadi, noutbukda do‘kon 4 ustun.
- **Sabab:** egasi haqiqiy ma’lumotni kiritishni boshladi; inglizcha brauzer sanani oydan boshlab so‘ragani uchun guruh ochishda adashtirdi.
- **Tekshiruv:** namuna bazada markaz noldan ochildi, 7 xil kirish bilan 660 sahifa ochildi, xato chiqmadi. Jonli saytdagi 533 savol bank bilan bir xil.
- **Sinalmagan:** haqiqiy telefondagi Telegram, ko‘p o‘quvchining bir vaqtda kirishi, menyu tezlashuvining aniq raqami.
- **Ogohlantirish (D98):** tungi nusxa olinmasa bot yozadi, 09:00 da qayta tekshiriladi.
- **To‘siq:** yo‘q. Egasi Telegramni uladi, sinov xabari keldi. Jonli sayt `main` bilan bir xil (PR 183–189).
- **Keyingi qadam:** yuklama sinovi, to‘lov sahifalaridagi inglizcha so‘zlar, bitta o‘qituvchi va bitta guruh bilan bir hafta sinov.

## 2026-12-30 — Savol va o‘yin matnlari tekshiruvi

- **Natija:** hamma savol va o‘yin matni o‘qildi, 22 ta savol va 11 ta o‘yin matni yaxshilandi (D96). `0015` migratsiyasi tuzatishni to‘lgan bazaga ham olib boradi.
- **Sabab:** egasi savollarni tekshirish, tuzatish va yaxshilashni so‘radi.
- **Tekshiruv:** hisoblar, takrorlar, harf soni va imlo belgilari skript bilan, Ruff lokal. Testlar CI’da: noutbukda bo‘sh xotira yetmadi.
- **Sinalmagan:** telefonda va haqiqiy saytda ko‘rilmagan. Matnlarni o‘qituvchi hali ko‘rmagan.
- **Keyingi qadam:** Cloudflare’ga chiqarish, shunda savollar internetda ham yangilanadi.

## 2026-12-28 (kechqurun) — Nishonlar va ilova tekshiruvi

- **Natija:** nishonlar qayta tuzildi, rangli va jonli rasmlar (PR #148, #149, #151), kartalar orasi va coin xatosi (PR #152), olti bosqich (PR #153), umumiy toifa va sekin o‘sadigan chegaralar (D77, PR #155), mehmon jonlari muvozanati (D78, PR #156), bo‘lakchali yurak va batafsil holat oynasi (D79, PR #157). 2026-12-29: uchta yangi o‘yin (D80, PR #158), uchta til o‘yini va ixcham ro‘yxat (D81, PR #159), o‘yinlarda levellar va yulduzlar (D82, PR #160), o‘yin tushuntirishlari (D83, PR #163), profilda nishonlar (D84), do‘stga Telegram ro‘yxatidan yuborish (D85), PR #164, do‘stlar nishoni va +2 coin (D86, PR #165), faqat XP va coin ko‘rinadi (D87, PR #166), maktablar jangi XP + coin (D88, PR #167), administratorda «Fikrlar» (D89).
- **Sabab:** D75–D77. Egasi nishonlar ajralib turishini, jonli bo‘lishini va bosqichma-bosqich kuchayishini so‘radi.
- **Tekshiruv:** 82 ta sahifa o‘quvchi, mehmon va o‘qituvchi sifatida xatosiz ochildi. Kunlik savollar, o‘yin, davomat va coin brauzerda telefon o‘lchamida sinaldi. Har PR’da CI yashil.
- **Sinalmagan:** haqiqiy telefon va Telegram.
- **To‘siq:** Workers Paid, bot tokeni, domen, haqiqiy ma’lumotlar, huquqiy tekshiruv.
- **Keyingi qadam:** egasi guruhlar, narxlar, jadval, o‘qituvchi foizlari va o‘quvchilar ro‘yxatini tayyorlaydi.

## 2026-12-28 — To‘liq tekshiruv va tuzatishlar

- **Natija:** takrorlanmaydigan parol (PR #143), ketgan o‘quvchi va yopilgan guruh hisobi (PR #144), 6 raqamli parol va Cloudflare tayyorgarligi (PR #145), nishon, coin jami va maosh (PR #146). GitHub’da `main` himoyasi yoqildi.
- **Sabab:** D71–D74. Egasi loyihani 0 dan 100 gacha tanqidiy tekshirishni, keyin topilgan 11 ta kamchilikni tuzatishni so‘radi.
- **Tekshiruv:** CI’da 429 ta test PostgreSQL va SQLite’da o‘tdi. Lokal brauzerda namuna o‘quvchi chiqarildi: 550 000 so‘mlik hisob 13 darsdan 12 tasi uchun 507 692 bo‘ldi, yanvarniki 0. Hisobotdagi maosh va coin jadvali ko‘rildi.
- **Sinalmagan:** haqiqiy Cloudflare va Telegram, guruhni yopish tugmasi brauzerda, tungi rejim va telefon o‘lchami.
- **To‘siq:** Workers Paid (egasi: hali yo‘q), bot tokeni, domen, haqiqiy ma’lumotlar, huquqiy tekshiruv.
- **Keyingi qadam:** egasi guruhlar, narxlar, jadval, o‘qituvchi foizlari va o‘quvchilar ro‘yxatini tayyorlaydi.

## 2026-12-26 — O‘quvchilarni kiritish, oylik hisob, sodda parol

- **Natija:** Excel ro‘yxatidan kiritish (PR #140), oylik hisob hammaga birdaniga (PR #141), sodda login va guruhga parol (PR #142).
- **Sabab:** D68, D69, D70. Egasi markazdagi o‘quvchilarni bir marta kiritib, hammani oy boshidan to‘lashga o‘tkazmoqchi.
- **Tekshiruv:** PostgreSQL va SQLite testlari, Ruff va CI. Sahifalar lokal brauzerda ko‘rildi. Haqiqiy ro‘yxat bilan sinalmagan.
- **To‘siq:** Workers Paid, bot tokeni, domen, bolalar ma’lumoti bo‘yicha huquqiy tekshiruv.
- **Keyingi qadam:** egasi haqiqiy guruhlar, narxlar va o‘qituvchi foizlarini tayyorlaydi.

## 2026-12-25 (kechqurun) — Telegram ilovada o‘qituvchi bo‘limi

- **Natija:** eslatma va kunlik savollar (PR #129, #130), do‘st taklifi (PR #131), coin yetmaganda tushunarli xabar (PR #132), kirish sahifasi va o‘qituvchi bo‘limi (PR #133), guruhlar katta tugma (PR #134), coin maydoni, ota-ona raqami va orqaga tugmasi (PR #135), «Tayyor» tugmasi (PR #136).
- **Sabab:** D65, D66 va egasining ekrandagi izohlari.
- **Tekshiruv:** har PR’da PostgreSQL va SQLite testlari, Ruff va CI. Sahifalar brauzerda telefon o‘lchamida ko‘rildi. Guruh nomi, davomat va coin sayt bilan ilova o‘rtasida lokal bazada tekshirildi, o‘zgarishlar qaytarildi.
- **Keyin qilindi:** qisqa «Saqlandi» xabari va Telegram profil rasmi (D67).
- **To‘siq:** Workers Paid, bot tokeni, domen, bolalar ma’lumoti bo‘yicha huquqiy tekshiruv.
- **Keyingi qadam:** bot ulangach haqiqiy telefonda sinov.

## 2026-12-23 – 2026-12-25 — Mehmonlar, o‘yinlar, o‘qituvchi ulushi, jadval

- **Natija:** Cloudflare uchun SQLite rejimi va savollar (PR #109–#115), maktablar jangi va o‘yinlar (PR #116–#119), taklif mukofoti va sovg‘alar ro‘yxati (PR #120), mehmon o‘quvchi bo‘lganda yutuqlari (PR #121), o‘qituvchi ulushi (PR #122, #124), mehmon hisobi va eslatmalar (PR #123), dars jadvali (PR #125–#127).
- **Sabab:** D48–D64, hammasi egasi so‘rovlari bo‘yicha.
- **Tekshiruv:** har PR’da PostgreSQL va SQLite testlari, Ruff va CI. Sahifalar lokal brauzerda kompyuter va telefon o‘lchamida ko‘rildi. Egasining foiz o‘zgartirish sahifasi faqat testlar bilan tekshirildi.
- **Lokal baza:** 2026-12-25 da ish vaqtidan tashqaridagi sinov darslari (Climb-001, Alfa Pro) o‘chirildi, bu guruhlarga yangi jadval kerak. Nusxa: `.local/backups/before-lesson-cleanup-20261225.dump`.
- **To‘siq:** `STATUS.md` dagi «Egasidan kutilmoqda» ro‘yxati.
- **Keyingi qadam:** egasi jadval va o‘qituvchi foizini saytda ko‘rib chiqadi; Workers Paid olingach sinov muhiti.

## 2026-12-22 — O‘quvchi Mini App’i

- **Natija:** `portal` ilovasi, coin muzlatish va bot kodi (PR #105), guruh va fan reytingi (PR #106), liquid glass dizayni (PR #107).
- **Sabab:** D42, D45, D46. Pillow istisnosi D44, kurs tartibi D47.
- **Tekshiruv:** 244/244 test, Ruff, CI, lokal brauzerda telefon o‘lchami. Haqiqiy telefon va Telegram ichida sinalmagan.
- **To‘siq:** Cloudflare Workers Paid va PlanetScale bazasi olinmagan, bot tokeni va domen yo‘q. Wrangler kirishi ishlaydi.
- **Keyingi qadam:** tarif olingach D43 sinov muhiti, keyin bot sinovi va kunlik `expire_frozen_coins`.

## 2026-12-21 — Admin menyusi, o‘quvchi ID’si, bog‘langan formalar

- **Menyu:**
  - `accounts/context_processors.py` da admin bo‘limlari 8 ta.
  - `settings-hub` (`/settings/`) — management uchun plitkali sahifa (`accounts/settings_hub.html`).
  - Sozlamalar bo‘limi kurs, xona, coin, hisobot va tarix sahifalarida ham faol ko‘rinadi.
- **To‘lovlar:** `billing:index` `?tab=payments|invoices|enrollments` bilan tablarga bo‘lingan.
- **O‘quvchi ID’si:**
  - `services.next_student_code()` raqamni beradi.
  - `pg_advisory_xact_lock(51001)` ostida eng katta `SLC-` raqamga +1 qo‘shiladi.
  - `StudentForm` da `internal_code` maydoni yo‘q.
  - Tahrirlashda kod saqlanadi, `import_students` fayldagi kodni ishlatadi.
- **Formalar:**
  - `GroupForm.teacher` va `StudentForm.group` faqat yaratishda ko‘rinadi.
  - `record_edit` `save_record` ni va `add_assignment` yoki `add_enrollment` ni bitta `transaction.atomic()` ichida chaqiradi.
- **Testlar:** ketma-ket kodlar (SLC-00041 → 00042, 00043); guruh o‘qituvchi va kurs narxi bilan yaratilishi; o‘quvchining bir qadamda qo‘shilishi; to‘lgan guruhda hech narsa yaratilmasligi.

## 2026-12-21 — Liquid glass va owner sahifalari

- **Uslub:**
  - Liquid glass `<html data-style="glass">` orqali faqat management uchun yoqiladi (`workspace.rail_compact`).
  - CSS — `static/app.css`, 19-bo‘lim.
  - Localdagi uslub almashtirgich va "yumshoq soya" varianti olib tashlandi.
- **Guruh sahifasi:**
  - `record_detail` owner uchun GET so‘rovida kundalik jurnal kontekstini qurmaydi; POST esa server huquqi sifatida ishlayveradi.
  - O‘quvchilar ro‘yxati `academics/group_members.html` ga ajratildi.
- **Amallar tarixi:** `AUDIT_ACTIONS` va `AUDIT_ENTITIES` (`academics/views.py`) kodlarni o‘zbekcha nomlarga aylantiradi; nomi yo‘q kod o‘zicha chiqadi.
- **Testlar:** owner guruh sahifasi, tarix yozuvlari, glass faqat management uchun; management workspace testi D40 ga moslandi.

## 2026-12-21 — Owner va admin paneli

- **Navigatsiya:**
  - `workspace.rail` management uchun ham quriladi (`rail-compact`, bo‘lim oralig‘ida `rail-divider`).
  - SUPERADMIN uchun alohida bo‘limlar: Nazorat, Markaz, Boshqaruv.
  - Faol bo‘lim eng uzun mos prefiks bilan tanlanadi.
- **Bosh sahifa:** `management_numbers` bir necha yig‘ma so‘rov bilan hisoblaydi: `Payment` oy boshidan (Toshkent), `debtors()`, bugungi yoki keyingi dars kuni rosteri.
- **Templatetag’lar** (`builtins` ga ulangan):
  - `som` — raqamlarni xonalab ajratadi (narrow no-break space);
  - `page_url` va `page_window` — Django’ning elided page range’i asosida.
- **Testlar:**
  - dashboard ko‘rsatkichlari;
  - owner va admin menyulari;
  - owner kundalik sahifani to‘g‘ridan-to‘g‘ri ocha olishi;
  - faqat eng aniq bo‘lim faol bo‘lishi;
  - qarzdorlar va hisobot summalari formatlangan holda.
- **Tekshiruv:** brauzerda 1300 px (kunduzgi va tungi rejim) va 375 px; gorizontal siljish yo‘q.
- **Qolgan ish:** liquid glass varianti egasi taklifi bilan ko‘rib chiqiladi. Agent tavsiyasi: to‘liq glass emas, yengil soya va ko‘tarilgan kartalar.

## 2026-12-20 — O‘qituvchi kabineti va jurnal dizayni

- **PR #76, #77:** tungi rejim jurnal palitrasi; "← Orqaga" havolasi tugmaga aylandi.
- **PR #78:** `User.phone`, `User.photo_version` va `ProfilePhoto` (BinaryField) — migratsiya `accounts/0003`. Expand-only qoidasi bo‘yicha maydonlar `null=True`. Pillow `ImageOps.fit` rasmni 256 px JPEG ga keltiradi. `static/avatar.js` brauzerda kesadi. Rasm `profile/photo/<uuid>/` dan login bilan, immutable kesh bilan beriladi.
- **PR #79–#82:** `logout-glass`; `--register-control:44px` qator balandligini coin holatidan mustaqil qiladi; ≥1280 px da chap karta `margin-top:63px` bilan Davomatga tekislanadi; rail logotipi 64 px.
- **PR #83:**
  - Yopishqoq shishasimon navbar.
  - `.register-scroll` balandligi sarlavha + 10 qator; `thead th` sticky.
  - Sana va coin ajratuvchilari. Coin katagidagi `overflow:clip` 0,5 px chiqib ketishni yo‘qotadi: avval bu coinlar yoqilganda ortiqcha vertikal skroll chiqarardi.
  - Shrift shkalasi 11/12/13/14/20.
  - Bir qatorli guruh sarlavhasi; navbar sanasi va jurnal izohlari olib tashlandi.
  - `scrollbar-width:thin`.
- **Tekshiruv:**
  - Har bir PR uchun CI yashil.
  - Brauzerda 1300 va 1775 px, kunduzgi va tungi rejim, coin yoqilgan va o‘chirilgan, 8 va 15 o‘quvchi bilan tekshirildi.
  - Kontrast auditi toza.

## 2026-12-19 — Jurnal, fasl animatsiyasi va tungi rejim

- **PR #69:** `.app-rail{display:flex}` mobil `display:none` ni bekor qilardi; tor ekranda yon panel endi yashirinadi.
- **PR #70:** `payment_marks` endi `paid`/`partial`/`debt` qaytaradi. O‘quvchiga eng yomon hisobining rangi beriladi, shuning uchun eski, umuman to‘lanmagan oy qizil qoladi. Davomat sarlavhasidagi oy nomi (`MONTHS`) va ustunlar — guruhning shu oydagi haqiqiy darslari.
- **PR #71, #72:** `workspace.season` Toshkent oyiga qarab tanlanadi. Animatsiya faqat CSS bilan: `pointer-events:none`, `prefers-reduced-motion` da o‘chadi. `?season=` faqat DEBUG da ishlaydi.
- **PR #73:** `static/theme.js` `<head>` da yuklanadi, `html[data-theme=dark]` override’lari bor. Dizayn tekshiruvida kontrast 4,5:1 dan past matnlar tuzatildi (jadval sarlavhalari, menyu havolalari, tugmalar). Bir tomonlama qizil chiziqlar to‘liq ramka bilan almashtirildi.
- **PR #74:** `JournalCoinForm` −100…100 ni qabul qiladi va 0 ni rad etadi. Manfiy son `services.deduct` ga ketadi (sabab: tanlangan kategoriya yoki "Jurnal orqali ayirildi"). Deduct sahifasi to‘g‘ridan-to‘g‘ri havolalar uchun qoldi.
- Lokal sun’iy bazaga Showcase guruhlari uchun namuna hisob va to‘lovlar qo‘shildi (vaqtinchalik).
- Tekshiruv: PostgreSQL 200/200, Ruff, har bir PR uchun CI 4/4 yashil. Brauzerda 1280/1100/375 px, kunduzgi va tungi rejim tekshirildi.

## 2026-12-19 — Qarzdorlar va to‘lov belgisi

- `billing/selectors.py`: `invoices_with_debt` qarzni bitta SQL so‘rovda hisoblaydi (net + tuzatishlar − ajratmalar + qaytarilgan ajratmalar, kamida 0); `payment_marks` faqat `debt`/`paid` qaytaradi; `debtors` o‘quvchi bo‘yicha yig‘adi.
- Test: qisman to‘lov va refunddan keyin ro‘yxatdagi qarz `invoice_state` bilan teng, teacher 403 oladi va jurnalda faqat qizil nuqta ko‘radi, to‘liq to‘lovdan keyin ro‘yxat bo‘sh va nuqta yashil.

## 2026-12-19 — O‘qituvchi yon paneli va profili

- Egasi namunaviy skrinshotlar bo‘yicha: yon panel kichik va o‘zgarmas, logotip profilga, ostida guruhlar; profilda guruhlar ro‘yxati va tanlangan guruh o‘quvchilari.
- `accounts.context_processors.workspace` teacher uchun `rail` beradi (faqat guruhlar), `dashboard` teacher uchun `profile` ni qaytaradi. Guruh ichki sahifalarida (Baholar va h.k.) ham guruh faol ko‘rinadi.
- Brauzerda 1600 px ko‘rildi. PostgreSQL 198/198, Ruff.

## 2026-12-18 — O‘qituvchi guruh sahifasi tuzilishi

- Egasi taklifi: yon panel qolsin, asosiy qismdagi guruhlar qatori kerak emas; chapda guruh ma’lumoti va o‘quvchilar, o‘ngda tablar va jurnal.
- `selectors.teacher_group_info` faqat kurs, sig‘im, sanalar, jadval va keyingi darsni qaytaradi (tarif yo‘q). `group_aside.html` jurnal va Baholar/Materiallar/Imtihonlar sahifalarida umumiy.
- Brauzerda 1600 px va 375 px ko‘rildi, coin berish AJAX bilan ishladi (54 → 56). PostgreSQL 198/198, Ruff.

## 2026-12-18 — Brauzerdagi ko‘rik

- Baseline `a7e3264`, branch `fix/review-usability`. Lokal sun’iy baza (3 guruh, 24 o‘quvchi) bilan `demo-teacher` va `demo-admin` oqimlari, 375 px mobil ko‘rinish ko‘rildi.
- Ishladi: davomat belgilash va bekor qilish (versiya avtomatik yangilanadi), baho saqlash, 7 kunlik baho qulfi, coin berish, barcha admin sahifalari 200.
- Topildi va tuzatildi: darslar ro‘yxati eng eski darsdan boshlanardi; dars holati hech qachon “O‘tilgan” bo‘lmaydi, shuning uchun o‘tgan darslar “Rejalashtirilgan” ko‘rinardi va belgilanmagan davomat ko‘rinmasdi; admin “sozlash” kartasi doim chiqardi; 750 px dan tor jurnalda coin ustuni barcha sanalardan keyin qolardi; 8 sahifada `<title>` yo‘q edi.
- Tekshiruv: PostgreSQL 198/198 (yangi 1 test), Ruff, 8002-portda brauzerda qayta ko‘rildi.
- PR #65 CI advisory-scan bazaviy Debian image’da yangi HIGH CVE-2026-150246 (shadow-utils: `login`, `passwd`) topdi. Runtime image’da `1:4.13.1+dfsg1-0+deb12u1` ga yangilandi; lokal `dpkg-query` versiyani tasdiqladi.

## 2026-12-14 — PR’siz branchlar ko‘rigi

- Baseline `b791c6c`, branch `chore/finance-access-tests`. Uch branch main’dan 51 commit orqada edi.
- Olindi: `accounts/test_finance_access_matrix.py`, `.github/dependabot.yml`, `ci.yml` ga oylik `schedule`, yangilangan `docs/ops/SECURITY_REVIEW.md`. Tekshiruv: matritsa testlari PostgreSQL’da o‘tdi, Ruff va actionlint 1.7.7 toza.
- Olinmadi: `scripts/profile_synthetic_queries.py` va `PERFORMANCE_2026-11-25.md` (bir martalik dalil), `chore/p8-notes-sync` (token talab qiladi, mavjud outbox oqimini takrorlaydi). `feat/r42-import-rehearsal` (batch UUID, dry-run CSV hisobot, auditli qaytarish) R42 ochilguncha saqlanadi.

## 2026-12-14 — D38 siyosat qarorlari

- Baseline `836cfe7`, branch `feat/d38-policy`. Egasi: baho muddati 7 kun, o‘tgan sana bilan qo‘shish taqiqlanadi, production xavfsizlik loglari yoqiladi. Egasi shu kuni CI yashil bo‘lsa agent o‘zi merge qilishiga doimiy ruxsat berdi.
- `academics/learning.py`: `GRADE_EDIT_DAYS = 7`; muddati o‘tgan dars baholari forma’da o‘chirilgan, saqlash tugmasi yo‘q, POST 400. `academics/services.py` `add_enrollment`: `join_date` bugundan oldin bo‘lsa rad etiladi. `config/observability.py` `SecurityFormatter` va `config/settings.py` da `DEBUG` o‘chiq bo‘lganda `django.security` → shu formatter.
- Tekshiruv: Docker runner’da PostgreSQL 195/195, Ruff, `makemigrations --check`. `DJANGO_DEBUG=0` da noto‘g‘ri Host so‘rovi bitta JSON qator berdi, unda host qiymati yo‘q.

## 2026-12-14 — UI kontrast va mobil tuzatishlari

- PR #57 CI 4/4 yashil, egasi buyrug‘i bilan squash merge: main `c58d13a`.
- Egasi dizayn skill’larini (impeccable, frontend-design) faqat dizayn uchun qo‘llashni, GSAP/three.js qo‘shmaslikni tanladi. Branch `feat/ui-polish`, baseline `a08c1d8`, keyin `c58d13a` ga rebase.
- Audit: sun’iy training bazasida (`seed_o02`) teacher jurnali, admin guruh, dars, o‘quvchi va coin sahifalari 390 va 1366 px da tekshirildi. Topildi: `--muted` 4,36:1 (AA 4,5 dan past), 10px yozuvlar, mobil qidiruv placeholder’i qirqilgan, guruh sarlavhasi siqilgan, sarlavha havolasi 13px va sahifalash 20px balandlikda, coin sahifalarida `<title>` yo‘q. Gorizontal toshib ketish yo‘q; impeccable detektori faqat Inter shriftini belgiladi (Operate rejimida maqbul, o‘zgartirilmadi).
- Tuzatish: `--muted` `#5c6577`, qattiq yozilgan kulranglar tokenga, 10px → 11px, mobil qidiruv to‘liq qator, `page-heading` mobil’da ustun, havolalarga bosish maydoni, coin sahifalariga sarlavha. Qayta o‘lchov: past kontrastli matn 0 (eng past 5,01:1), eng kichik shrift 11px, sahifalash 44px.
- Tekshiruv: PostgreSQL 187/187 (rebase’dan oldin) va 192/192 (`c58d13a` ustida), Ruff toza.
- [PR #58](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/58) CI 4/4 yashil, egasi buyrug‘i bilan 2026-12-13 squash merge: main `00a9a8a`.

## 2026-12-14 — To‘liq tekshiruv va login cheklovi

- Baseline `a08c1d8`, branch `fix/login-throttle-hardening`. Egasi loyihani to‘liq tekshirish, GitHub/Obsidian/Notion holatini ko‘rish va agentga bog‘liq ishlarni yakunlashni so‘radi.
- Tekshiruv (main): ajratilgan PostgreSQL 18.7 da 187/187 (38,7 s), Ruff, `makemigrations --check`, `check --deploy` o‘tdi. GitHub main lokal bilan teng, ochiq PR yo‘q, CI yashil. Obsidian outbox’da 105 Sarhad eventi `delivered`, Notion hubda barchasi bor; ikkalasidagi umumiy holat bloklari eskirgan.
- Kod ko‘rigi: teacher doirasi, davomat sanasi, coin 1–100, moliya yopiqligi, append-only tarix, CSRF va sessiya bekor qilish to‘g‘ri. Topilgan o‘rta xato — IP bo‘yicha 5 xato butun IPni, to‘g‘ri parol bilan ham, 15 daqiqa bloklardi; muvaffaqiyatli kirish IP hisoblagichini tozalardi.
- Tuzatish: [D37](DECISIONS.md#d37--login-cheklovi-chegaralari-2026-12-14) — juftlik 5, login 20, IP 30 xato, 15 daqiqalik oyna; `prune_login_throttles` buyrug‘i; teacher coin tarixi joriy guruhlarda (D36-3); `ALLOWED_HOSTS` strip; Django 5.2.20. Yangi 5 test. PostgreSQL 192/192, Ruff, drift, deploy check o‘tdi.
- PR #57 CI advisory-scan bazaviy Debian image’da yangi HIGH CVE’larni topdi: CVE-2026-136270 (glibc, `libc6`/`libc-bin` → `2.36-9+deb12u15`) va CVE-2026-53613 (util-linux oilasi → `2.38.1-5+deb12u4`). Avvalgi PAM/zlib/zstd usulida runtime image’da yangilandi; lokal `dpkg-query` versiyalarni tasdiqladi, PostgreSQL 192/192 va deploy check o‘tdi.
- Lokal: `.env` dagi `PGPORT=55432` Windows zaxira diapazoniga tushgan, sinov `PGPORT=15432` bilan o‘tdi. 13 worktree `git worktree move` bilan `D:\Development\Projects\Sarhad\worktrees` ga ko‘chirildi, hech narsa o‘chirilmadi.
- Egasi qaror qiladi: PR ko‘rigi va merge; o‘tgan darslarda baho muddati; o‘tgan sana bilan guruhga qo‘shish; production’da `django.security` loglari; PR’siz 3 branch (`chore/p8-security-regression`, `chore/p8-notes-sync`, `feat/r42-import-rehearsal`); eski Docker volume’larini tozalash; hosting va staging.

## 2026-12-08 — Loyiha hisoboti, lokal server va PR #56

- Baseline `e4af857`, branch `docs/record-pr55-sync`. Egasi loyiha bo‘yicha to‘liq hisobot va lokal sinov havolasini so‘radi. Ilova kodi o‘zgarmadi.
- Lokal Docker Desktop ishga tushirildi. `compose.yaml` bo‘yicha `db`, `runner` image build, `migrate` (lokal bazaga `accounts.0002_user_last_mfa_step` qo‘llandi) va `sarhad-local-web` 127.0.0.1:8000 da ishga tushdi. `/health/ready/` va `/login/` 200. Uchta sun’iy demo hisob (owner, admin, teacher) HTTP login sinovidan o‘tib bosh sahifaga yo‘naltirildi.
- [PR #56](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/56) (faqat hujjat) PR CI yashil bo‘lgach egasining 2026-12-08 dagi push ruxsati bilan main’ga squash merge qilinadi.
- Ochiq — hosting tanlovi, tashqi staging, offsite restore, alert yetkazilishi, O02 va P8 pilot.

## 2026-12-05 — arm64 release image

- Baseline `db17735`, branch `ci/arm64-release-image`. Egasi production’gacha qolgan ishlarni so‘radi. Holat: P7, tashqi staging uchun server yo‘q (GitHub Environment 0, runner 0). Tekin hosting variantlari ko‘rib chiqildi. Oracle Always Free ARM staging uchun yetarli, lekin image faqat amd64 edi. Vercel serverless bo‘lgani va Compose/runner/backup oqimiga mos kelmagani uchun tavsiya etilmadi.
- `r41-staging.yml`: QEMU bilan `linux/amd64` va `linux/arm64` alohida build, ikkala image Trivy HIGH/CRITICAL skani, `sha-<commit>-<arch>` teglariga push, so‘ng `imagetools create` bilan `sha-<commit>` indexi. Deploy va production tekshiruvi index digestidan foydalanadi, `deploy_release.sh` o‘zgarmadi.
- `ci.yml` advisory-scan: arm64 build, `aarch64` Python/Django/psycopg smoke va arm64 Trivy skani.
- Tekshiruv: Docker 29.9.3 (QEMU) da arm64 build 1 m 57 s, aarch64 smoke `5.2.19`/libpq 18. Lokal `registry:3` da ikki arch push va index birlashtirish o‘tdi; index amd64+arm64 manifestlarini saqladi; `staged-` tegi bir xil digestni berdi; index pull qilinganda amd64 tanlandi va revision label o‘qildi. actionlint 1.7.7 (shellcheck bilan) xatosiz. Ilova kodi o‘zgarmadi, Django testlari qayta ishlatilmadi.
- [PR #55](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/55) CI 6/6 yashil (test, advisory-scan, arm64 build va skan). Workflow fayllari `deploy/` tashqarisida bo‘lgani uchun egasi tasdig‘i bilan 2026-12-06 squash merge: main `1209efa`. Obsidian va Notion hubga event `sarhad-lc-8badd59fedc619d6` yozildi va qayta o‘qib tasdiqlandi.
- Ochiq — hosting tanlovi (egasi), GitHub staging Environment va runner, offsite restore, alert yetkazilishi va O02.

## 2026-12-04 — D36 bugungi roster va coin chegarasi

- Baseline `4a5978d`, branch `feat/d36-roster-and-coin-limit`. Egasi 2026-12-03 auditidagi to‘rt siyosat savoliga javob berdi. [D36](DECISIONS.md#d36--bugungi-roster-coin-berish-chegarasi-va-teacher-doirasi-2026-12-04).
- `add_enrollment` bugun qo‘shilgan o‘quvchini bugungi, rejalashtirilgan va Toshkent vaqti bo‘yicha hali tugamagan darslar rosteriga qo‘shadi va dars versiyasini oshiradi. Tugagan bugungi dars, o‘tgan va belgilangan yozuvlar o‘zgarmaydi.
- `award` bir martada ko‘pi bilan 100 coin qabul qiladi; forma ham 1–100 ni tekshiradi. Takroriy berish va kunlik jami cheklanmaydi. Ayirish, admin tuzatishi va sovg‘a chegaralari o‘zgarmadi.
- Teacher faqat o‘z guruhida coin ayirishi va vorissiz biriktirishdan keyingi darslarni admin belgilashi joriy xulq sifatida tasdiqlandi, kod o‘zgarmadi.
- Tekshiruv: ajratilgan sun’iy PostgreSQL 18.7da `manage.py test --noinput --keepdb` 187/187 (25,195 s). Ruff, `makemigrations --check --dry-run` va `check --deploy --fail-level WARNING` o‘tdi.

## 2026-12-03 — Teacher almashuvida kelgusi darslarni ko‘chirish

- Baseline `3a109b0`, branch `fix/teacher-replacement-sessions`. Guruh, jadval, davomat va coin kodi spetsifikatsiya bilan solishtirildi.
- Topilma: haftalik jadvaldan oldindan yaratilgan darslar teacher snapshotini saqlaydi. Guruhga yangi teacher biriktirilganda bu darslar eski teacherda qolardi. Yangi teacher ularni ko‘rmas va davomat qila olmas edi. Avvalgi teacher esa biriktirish tugagach ularni ko‘rmaydi. Natijada darslar faqat admin tuzatishi orqali belgilanardi.
- Tuzatish: `add_assignment` yangi biriktirish davridagi bugungi va kelgusi, rejalashtirilgan, belgilanmagan darslarni yangi teacherga o‘tkazadi. Har darsga `lesson.teacher_changed` audit yoziladi va versiya oshiriladi. Yangi teacherning boshqa darsi bilan kesishuv bo‘lsa biriktirish rad etiladi. Belgilangan va o‘tgan darslar muallifi o‘zgarmaydi. Kesishuv tekshiruvi dars yaratish bilan bir xil advisory lock ostida.
- Tekshiruv: tuzatishsiz ikki yangi test yiqildi, tuzatish bilan o‘tdi. Ajratilgan sun’iy PostgreSQL 18.7da `manage.py test --noinput --keepdb` 186/186 (114,865 s). Ruff, `makemigrations --check --dry-run` va `check --deploy --fail-level WARNING` o‘tdi.
- PR #52 CI advisory skani base image’dagi `zlib1g` uchun CVE-2026-85091ni topdi. Runtime build paketni Debian xavfsizlik repozitoriysidan yangilaydi (`1:1.2.13.dfsg-1+deb12u1`). Shundan keyin test va advisory-scan yashil bo‘ldi. Egasi tasdig‘i bilan 2026-12-04 squash merge: main `4b8c9e6`. Obsidian va Notion hubga event `sarhad-lc-d429da3300e45739` yozildi va qayta o‘qib tasdiqlandi.
- Egasi qarori kerak bo‘lgan topilmalar: bugun qo‘shilgan o‘quvchi bugungi dars rosteriga tushmaydi (testda ataylab belgilangan); bir so‘rovda 1 000 000 000 gacha coin berish mumkin (Q06); teacher yagona hamyondan boshqa guruhda berilgan coinni ham ayira oladi; vorissiz yopilgan biriktirishdan keyingi darslarni faqat admin belgilaydi.

## 2026-11-29 — R41 Alertmanager orqali xabar yetkazish

- Baseline `84a1236`, [PR #50](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/50). Prometheus namunasi Alertmanager targetiga bog‘landi. Alertmanager webhook URLni secret fayldan o‘qiydi va firing/resolved yuboradi.
- WSL loopback’da rasmiy SHA-256 bilan tekshirilgan Alertmanager 0.28.1 va Prometheus 3.5.0 ishlatildi. `amtool check-config`, `promtool check config` va `promtool test rules` o‘tdi. Test nusxasida vaqt oralig‘i qisqartirildi, repodagi alert chegaralari saqlandi. Sun’iy eskirgan backup metrikasi webhook’da `firing`, yangi metrika `resolved` qaytardi.
- Ajratilgan PostgreSQL `manage.py test --noinput --keepdb` 184/184 (37,960 s). Ruff, migration drift va deploy check o‘tdi. Tashqi stagingda haqiqiy oluvchi va offsite dalili ochiq.

## 2026-11-29 — D34 deploy PR merge vakolati

- Egasi `deploy/` konfiguratsiyasi PR’lari uchun takroriy tasdiqni bekor qildi. [AGENTS](../AGENTS.md) va [D34](DECISIONS.md#d34--deploy-konfiguratsiyasi-prlarini-mustaqil-merge-qilish-2026-11-29) yangilandi.
- Baseline `b2c90ed`, [PR #49](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/49). Shu sessiyada ajratilgan PostgreSQL 184/184, Ruff, migratsiya drift va deploy check o‘tgan. D34 faqat ish tartibi hujjatlari.
- Keyingi qadam — tashqi staging resurslari tayyor bo‘lganda Node Exporter orqali backup vaqtini va alert yetkazilishini tekshirish.

## 2026-11-29 — Backup heartbeat va Prometheus signali

- Baseline `d776e56`, [PR #48](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/48). `sarhad-backup@.service` har muhit uchun mustaqil state directory ishlatadi. `ExecStartPost` muvaffaqiyatli backupdan keyin atomik `.prom` faylga oxirgi vaqtni yozadi.
- WSL `systemd-analyze verify` ikkala instansda o‘tdi. Ajratilgan vaqtinchalik systemd xizmatida birinchi xatoda metrika chiqmagan, muvaffaqiyatda yozilgan, keyingi xatoda avvalgi qiymat saqlangan.
- `promtool check config` va `promtool test rules` o‘tdi. Yangi, yo‘q va eskirgan heartbeat holatlari tekshirildi. Ajratilgan PostgreSQL 184/184 (38,262 s), Ruff, migratsiya drift va deploy check o‘tdi. Tashqi exporter, Alertmanager orqali haqiqiy oluvchiga test va staging ishga tushishi ochiq.

## 2026-11-29 — Compose backup va restore sinovi

- Baseline `078dbdd`, [PR #47](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/47). `deploy/docker-compose.prod.yml` bilan ajratilgan lokal PostgreSQL 18.7 manba, boshqa PostgreSQL 18.7 restore konteyneri va MinIO ishlatildi. Lokal override faqat fixture, image nomi va test subnetini berdi. Avtomatik Docker subnetlari tugagani uchun bitta band bo‘lmagan subnet tanlandi. Hech bir volume yoki baza o‘chirilmadi.
- `docker compose config --quiet`, `up -d --wait db restore-db minio`, `run --rm -T --no-deps migrate` va sun’iy admin yaratish o‘tdi. `backup_archive.py` nusxasining SHA-256 qiymati repo bilan mos.
- `docker compose run --rm -T --no-deps backup` 174 312 baytlik age arxiv va checksum markerini lokal MinIO’ga yukladi. Shu Compose xizmati orqali `backup restore` markeri bor eng yangi arxivni oldi va ajratilgan targetga tikladi. 41 fingerprint, migratsiya, sun’iy admin login va readiness o‘tdi. Tiklash va tekshiruv 3,453 s. Sinov konteynerlari to‘xtatildi.
- Ajratilgan PostgreSQL 184/184 (28,595 s), Ruff, migration drift va deploy check o‘tdi.
- Tashqi storage ruxsatlari, systemd timeri, heartbeat/alert yetkazilishi, tashqi restore va haqiqiy RPO/RTO ochiq. Publish va staging flaglari o‘chiq, Environment 0 va runner 0. Staging CI deployi o‘tkazib yuborilgan. [Actions dalili](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/46194943984).

## 2026-11-29 — R41 systemd backup muhit ajratishi

- Baseline `0dd0c2c`, [PR #45](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/45). Eski service `sarhad` loyihasini ishlatardi, reliz `sarhad-staging` yoki `sarhad-production`ni yaratadi. `sarhad-backup@.service` va `sarhad-backup@.timer` instanslari reliz loyihasi nomiga moslandi.
- WSL Linuxda `systemd-analyze verify` staging va production instanslari uchun o‘tdi. `systemd-analyze calendar` 21:00 UTC = 02:00 Asia/Tashkentni qaytardi. Sintetik Compose konfiguratsiyasida har muhitning backup va DB servislari o‘zining database tarmog‘ini ishlatishi va backup roli `sarhad_backup` ekanligi tasdiqlandi.
- Ajratilgan PostgreSQL 184/184 (33,480 s), Ruff, migration drift va deploy check o‘tdi.
- Docker Compose 5.7.0da jonli smoke eski inline tmpfs ro‘yxati parametrlarni alohida mountga ajratgani sabab konteynerni ishga tushira olmasligini ko‘rsatdi. Bitta quoted mount bilan backup konteyneri ajratilgan PostgreSQLga `sarhad_backup` sifatida ulandi. `/proc/mounts` 1 GiB, `noexec,nosuid,nodev`, `stat` 1777 va yozish ruxsatini tasdiqladi.
- Tashqi hostda systemd timer, S3 marker va heartbeat dalili ochiq. Deploy konfiguratsiyasi bo‘yicha PR egasi tasdig‘ini talab qiladi.

## 2026-11-29 — Birinchi staging relizi va admin bootstrap mashqi

- Baseline `50a5f04` [PR #44](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/44). Joriy ilova Dockerfile’dan yig‘ildi. Ajratilgan Compose loyiha, bo‘sh PostgreSQL 18.7, Caddy ichki CA va localhost TLS. `docker compose config --quiet`, yangi DB va `run migrate` o‘tdi.
- `bootstrap_owner` bo‘sh bazada birinchi ownerni yaratdi. HTTPS login MFA’siz rad etildi, TOTP bilan o‘tdi. Owner HTTPS orqali sun’iy ADMIN yaratdi. Birinchi login `/password/`ga yo‘naltirdi, yangi parol saqlandi. `SARHAD_DEPLOY_ENV=staging python scripts/smoke_deploy.py` health, readiness, login va dars sahifasini tekshirdi.
- Ilk `check --deploy` 48 belgili sun’iy kalitni W009 bilan rad etdi. 64 belgili vaqtinchalik kalit bilan tekshiruv o‘tdi. [Env tartibi](ops/ENVIRONMENT.md) va [birinchi reliz ketma-ketligi](ops/RELEASE.md#bosh-staging-bazasida-birinchi-reliz) yangilandi.
- PostgreSQL 184/184 (46,140 s), Ruff, migratsiya drift va deploy check o‘tdi. Faqat yangi bootstrap konteynerlari to‘xtatildi, volume saqlandi. Avtomatik siyosat avvalgi D24 training konteynerlarini qayta ishga tushirish buyrug‘ini blokladi.
- GitHub API private repo, 0 Environment, 0 runner va 0 yoqilgan reliz flagini tasdiqladi. Hisob rejasi API javobida ko‘rsatilmagan. Production tasdiq qoidasini egasi Environment sozlamasida tekshiradi. Tashqi deploy, offsite restore va mustaqil qabul ochiq.

## 2026-11-29 — R41 runtime libzstd1 yangilanishi

- [Trivy CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/46193027237) runtime image’da CVE-2026-124851 bo‘yicha bitta HIGH topdi. [Debian DLA-4946-1](https://security-tracker.debian.org/tracker/DLA-4946-1)dagi paket Dockerfile orqali yangilandi.
- `docker build` va `dpkg --compare-versions` orqali image ichida `1.5.4+dfsg2-5+deb12u1` tasdiqlandi. Ruff, migration drift, deploy check va shu image’da PostgreSQL 184/184 (58,306 s) o‘tdi. Bootstrapping sinovining DB konteyneri sinovdan keyin to‘xtatildi, volume saqlandi.

## 2026-11-28 — Coin 503dan keyin bir xil kalit bilan qayta yuborish

- Baseline `a2e4099`. Eski teacher jurnalida 503 javobi sahifani yangilashni tavsiya qilardi. JavaScript 5xx coin javobida yuborilgan forma, miqdor va idempotency kalitini saqlab, qayta yuborish xabarini chiqaradi. [Teacher qo‘llanmasi](users/TEACHER_GUIDE.md) moslandi.
- Edge 390×844 lokal sun’iy trainingda +7 POST backendda saqlandi, javob brauzerda 503ga almashtirildi. Ikkinchi so‘rov o‘sha kalit va miqdor bilan yuborildi. Hamyon +7, yangi forma yangi kalit oldi. PostgreSQL’da bitta coin yozuvi, bitta idempotency va bitta audit yozuvi tasdiqlandi.
- `node --check static/forms.js`, Ruff, migration drift, deploy check va PostgreSQL 184/184 (37,917 s) o‘tdi. Egasi [PR #44](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/44) yashil CI’dan keyin main’ga qo‘shilishini tasdiqladi.

## 2026-11-28 — D31 faol ko‘lamni tasdiqlash

- Egasi jadval, yo‘qlama va coinni joriy ustuvorlik deb tasdiqladi. «Keldi-ketdi» mavjud Keldi/Kelmadi belgisi. [Qaror](DECISIONS.md#d31--jadval-yoqlama-va-coin-ustuvorligi-2026-11-28) va [talab](../PROJECT_SPEC.md#2026-11-25--tasdiqlangan-topshirish-kolami) moslandi.
- Baseline `73fbd9d`, [PR #42](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/42). Ajratilgan PostgreSQL `manage.py test --noinput --keepdb` 184/184 (31,406 s). Ruff, `makemigrations --check --dry-run` va `check --deploy --fail-level WARNING` o‘tdi. Ilova kodi va sxemasi o‘zgarmadi.
- Keyingi ish — mustaqil mashq dalilini ko‘rib chiqish va asosiy oqimda aniqlangan kamchilikni tuzatish.

## 2026-11-28 — D24 brauzer mashqi va R41 lokal restore

- Baseline `514df1f`, [PR #41](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/41). `CORE-AGENT-E8BB5FD1` operator urinishi lokal trainingda Edge orqali bajarildi. Admin 1366×900, teacher 390×844. Guruh, teacher biriktiruvi, o‘quvchi va enrollment yaratildi. Bugun va ertaga dars saqlandi, kesishish rad etildi. Bugungi davomat saqlandi, tozalandi va qayta belgilandi. Ertangi katak o‘qish uchun.
- Darsdan oldin +100 coin, sababsiz yoki ortiqcha ayirish rad etildi, sababli −5 o‘tdi. 80 coinlik sovg‘a yaratildi, topshirildi va sabab bilan qaytarildi. PostgreSQL readback 2 dars, 1 kelgan davomat, +100/−5/−80/+80, balans 95 va stock 1. Teacher moliya, CSV, maosh, audit va sovg‘a boshqaruvi sahifalarida 403 oldi.
- Linux konteynerda `bash scripts/test_release_flow.sh` reliz, nosoz smoke, recover va rollbackni buyruq o‘rinbosarlari bilan tekshirdi. Production gate 5/5. `docker compose config --quiet` vaqtinchalik sun’iy qiymatlar bilan o‘tdi. `promtool check config` va `promtool test rules` 4 qoida bo‘yicha muvaffaqiyatli.
- `ENV=test bash scripts/verify_offsite_drill.sh` ikki lokal PostgreSQL 18.7 konteyneri va MinIO bilan bajarildi. 384 sun’iy o‘quvchi, 240 dars. 49 coin yozuvi, idempotency va audit mos. age arxiv 276 744 bayt. Yangi restore bazasida 41 fingerprint, migratsiya, login va readiness o‘tdi. Tiklash va tekshiruv 5,28 s. Drill konteynerlari to‘xtatildi, volume’lar saqlandi.
- Ajratilgan test DB’da PostgreSQL 184/184 (36,929 s). Ruff, migratsiya drift va deploy check o‘tdi.
- Mustaqil admin/teacher mashqlari va egasi qabuli ochiq. Tashqi stagingda deploy, haqiqiy offsite restore va alert oluvchisiga yetkazish dalillari kutilmoqda.

## 2026-11-28 — D24 operator regressiyasi

- Joriy main `f1ca2dc`, [PR #40](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/40). Runtime image’dagi ilova fayllari main bilan mos. Ajratilgan PostgreSQL test bazasida `manage.py test academics.tests academics.test_lessons academics.test_teacher_workspace gamification reporting.tests.ReportingTests.test_teacher_all_reports_payroll_cash_and_exports_denied --noinput --keepdb` 90/90 (12,237 s) o‘tdi. To‘liq suite 184/184 (32,177 s), Ruff, migration drift va deploy check ham o‘tdi.
- CORE-1 guruh, teacher va o‘quvchi biriktirish. CORE-2 jadval va kesishish. CORE-3 biriktirilgan guruhda bugungi davomatni yozish va tozalash, boshqa kun va guruhni rad etish. CORE-4 darsdan oldin coin, sababli ayirish, balans, takroriy so‘rov, sovg‘a va qaytarish. CORE-5 teacher moliya, maosh va CSV ruxsatlari.
- Avtomatik siyosat yangi brauzer stekini tayyorlash buyrug‘ini blokladi. Ushbu yurish PostgreSQL va Django HTTP testlariga tayandi. Operator avvalgi brauzer dalilini saqladi. 8003 training readiness qaytdi. Mustaqil mashqlar va egasi qabuli ochiq.

## 2026-11-28 — CORE-4 sovg‘a tayyorgarligi va operator tekshiruvi

- Baseline `694f7f6`, [PR #39](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/39). `d24_pilot_report` ajratilgan trainingdagi 27-noyabr sun’iy fixture uchun 1 tugagan dars, 1 bo‘sh roster va 0 tekshirilgan hamyon chiqardi. Boshlang‘ich katalogda 0 faol sovg‘a borligi tasdiqlandi.
- [Qabul yo‘riqnomasi](acceptance/CORE_HANDOVER.md#beshta-mashq) sinov sovg‘asini yaratish, topshirish va qaytarish qadamlarini belgilaydi. Admin `/coins/rewards/new/`, `/coins/redeem/`, `/coins/redemptions/` manzillarini ochdi. Teacher uchun uchalasi 403.
- `ruff check .`, `manage.py makemigrations --check --dry-run`, `manage.py check --deploy --fail-level WARNING` va alohida PostgreSQL test bazasida `manage.py test --noinput --keepdb` o‘tdi. Natija 184/184 (28,575 s). Mustaqil CORE-1–CORE-5 va egasi qabuli kutilmoqda.

## 2026-11-28 — D24 trainingni qayta ochish

- Baseline `fbb8699` va [main CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/46012886897). Docker Desktop ishga tushirildi, `docker start` faqat `sarhad-d24-training-cd527b0e` DB va web konteynerlariga qo‘llandi. Avvalgi training bazasi va sun’iy hisoblar ishlatildi.
- Ikkala konteyner healthy. HTTP readiness va oltita login o‘tdi. Admin guruh, dars, coin va audit sahifalariga kirdi. Teacherning biriktirilgan jurnallari ochildi, begona jurnal 404, moliya, CSV, maosh va audit 403.
- Ajratilgan PostgreSQL test bazasida gamifikatsiya 22/22 va to‘liq suite 184/184 (28,778 s) o‘tdi. Ruff, migratsiya drift va deploy check muvaffaqiyatli.
- [D24 qabul yo‘riqnomasi](acceptance/CORE_HANDOVER.md) lokal viewport va coin qadamlari ketma-ketligini aniqlashtiradi. Mustaqil mashq natijasi topilmadi. Admin va teacher natijani qayd qiladi, egasi ko‘rib chiqadi.

## 2026-11-27 — D24 lokal training 8003

- Lokal operator 8003 portida ajratilgan Docker Compose loyihasini yaratdi. Baza PostgreSQL 18.7, runtime image `sarhad-runtime-pam:local` (`db08b7305065`). Baseline main `ee0c1e3` va [CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/46011044521).
- `docker compose config --quiet`, `docker compose up -d --wait`, `createdb`, `manage.py migrate --noinput` va `manage.py seed_o02` o‘tdi. HTTP `/readyz/` va barcha oltita login sinaldi. Teacher ikki biriktirilgan jurnalga kirdi, begona jurnal 404, moliya, CSV, maosh va audit 403 qaytardi.
- Ajratilgan test DB’da 184/184 test 43,235 s da o‘tdi. Ruff, migratsiya drift tekshiruvi va `check --deploy --fail-level WARNING` muvaffaqiyatli.
- Admin va teacher [beshta mashqni](acceptance/CORE_HANDOVER.md#beshta-mashq) mustaqil bajarib yozadi. P8 tashqi dalillari va egasi qabuli ochiq.

## 2026-11-27 — Production guard merge va egasi staging preflight

- [PR #36](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/36) tasdiq bilan main’ga squash merge qilindi. Main `2e417f9`ning fayl daraxti tekshirilgan head `126af0e` bilan teng.
- GitHub environments, actions runners va actions variables endpointlari o‘qildi. Ikkita kerakli Environment mavjud emas, repo runner 0 va release flaglar o‘chiq.
- [Topshirish ro‘yxati](handover/HANDOVER_CHECKLIST.md)ga egasi va operator ishlari hamda qabul dalillari tartibi qo‘shildi. Keyingi qadam egasi tashqi staging hosti va operatorni ajratishi.

## 2026-11-27 — R41 production Environment guard

- Environment konfiguratsiyasi preflight va joriy approval API dalili deploydan oldin tekshiriladi. Tool faqat repo metadata va approval holatini o‘qidi. Joriy reposida himoya tasdiqlanmadi, preflight bloklandi.
- `python -m unittest scripts.test_production_gate` 5/5, actionlint, Ruff va release rehearsal o‘tdi. Docker PostgreSQL 184/184 (31,021 s), migration drift va deploy check o‘tdi. Test bazasi saqlandi. [Qayd](ops/RELEASE.md#production-tasdiq-tekshiruvi).
- GitHub Environment sozlash, haqiqiy operator tasdig‘i sinovi va workflow PR egasi ko‘rigi ochiq.

## 2026-11-27 — R41 haqiqiy lokal konteyner almashtirish

- Toza main `b6c6829` image’i va avvalgi R41 image’i alohida PostgreSQL 18.7 bilan ishlatildi. Docker build, Compose config/migrate, app switch va uchta HTTPS smoke o‘tdi.
- DB konteyneri va 19 academics/gamification fingerprinti mos. Rollback va lokal HTTPS smoke 36,414 s. Test steki to‘xtatildi, volume’lar saqlandi. [Dalil va image IDlari](ops/LOCAL_ROLLBACK_2026-11-27.md).
- Staging runner va GHCR orqali real reliz/rollback keyingi operator dalili.

[PR #35](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/35) runtime PAM yangilanishi main `fb06812`. Lokal Trivy tuzatishi mavjud High/Critical 0, PostgreSQL 184/184, Gunicorn health o‘tdi. [Dalil](RUNTIME_PACKAGING.md).

## 2026-11-27 — R42 sun’iy rollback dalili

- Nomzod commit `37ddfef`, alohida Docker PostgreSQL 18.7. `ENV=test sh scripts/import_rollback_rehearsal.sh` 6/6, offline mapping 2/2, Ruff o‘tdi. Takroriy batch, arxiv, audit reversal va tarixli profilning bloklanishi tekshirildi. [Qayd](migration/R42_SYNTHETIC.md).
- Manba sarlavhalari va hisob kesish sanasi kutilmoqda. Moliyaviy ko‘lam va haqiqiy import bo‘yicha alohida egasi qarori kerak.

## 2026-11-27 — R42 mapping va sun’iy preview

- Offline mapping 37ddfef, preview joriy main b568071. UTF-8 BOM, ustun tartibi va takroriy kod sinovi o‘tdi. PostgreSQL 18.7 preview 2 ta yangi profil ko‘rsatdi, jadval yozuvlari 0. [Buyruq va dalil](migration/R42_SYNTHETIC.md).
- Keyingi R42 qadami egasi real import ko‘lamini qayta ochishi, manba va qoldiq siyosatini kelishishi. D24 trening va P8 tashqi dalillari alohida yuritiladi.

## 2026-11-27 — D24 operator hisoboti

- `d24_pilot_report` ajratilgan PostgreSQL’da bir guruh va bir sanani o‘qiydi. Repeatable read, read only snapshot. Chiqishda sana, davomat va hamyon sanoqlari bor. [Ishlatish tartibi](pilot/PILOT_PLAN.md#suniy-muhitda-operator-hisoboti).
- Lokal sun’iy fixture — 4 tugagan darsdan 3 ta joriy davomat, 1 ta o‘z kunida to‘liq, 1 ta bo‘sh roster. Bekor qilingan dars chiqarildi. Boshqa guruh yozuvi hamyon yig‘indisiga kirdi, 3 hamyondan 1 ta ataylab berilgan farq topildi. Kelgusi sana va ajratilmagan muhit rad etildi. Buyruqdan oldin va keyin yozuv sonlari teng.
- Tekshiruv — Docker PostgreSQL 18.7, `manage.py migrate --noinput`, sintetik fixture orqali `d24_pilot_report`, Ruff, `makemigrations --check --dry-run`, `check --deploy` va `manage.py test --noinput --keepdb` 184/184 (30,872 s). Test bazasi saqlandi.
- Ochiq — PR ko‘rigi va insonning mustaqil D24 qabuli. Tashqi pilot uchun operator dalili va egasi qarori kerak.

## 2026-11-27 — D24 pilot rejasini tayyorlash

- [PR #28](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/28) main `75f7fe0`. Lokal brauzer va PostgreSQL dalili saqlangan.
- [Pilot rejasi](pilot/PILOT_PLAN.md) bir guruh va 7 kalendar kunlik taklifni, boshlash dalillari, kunlik o‘lchov, GO/NO-GO va incidentda qaytish tartibini yig‘adi.
- Ish hujjat darajasida. Keyingi qadam — admin/teacher mustaqil mashqi, operator staging va restore dalili, egasi guruh va mezon qarori.

## 2026-11-27 — D24 yakuniy avtomatik brauzer mashqi

- Sabab — Joriy main’da inson qabulidan oldin guruh, dars, davomat va coin yozuvlarini yaxlit sinash. Ilova image manbasi `e64eac1`. Sinov vaqtida `main` `96a9178`, oradagi diff faqat hujjat. [Main CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45886417055) yashil.
- Buyruqlar — Alohida Compose loyihasida `up -d --wait db`, yangi baza, `manage.py migrate --noinput`, `manage.py seed_o02`, `up -d --wait web` va `node .local/core-write-current.cjs`. Edge admin 1366×900, teacher mobil 390×844. QA faqat loopback 8003 da.
- Natija — Guruh, teacher biriktiruvi, o‘quvchi va enrollment saqlandi. Darsdan oldin +100 coin, sababsiz/ortiqcha ayirish 400, sababli −5 qabul qilindi. Bugun va ertaga dars yaratildi, kesishish 400. Bugungi davomat reload’dan keyin saqlandi, ertangi katak o‘qish uchun. Sovg‘a topshirish va qaytarish o‘tdi. Teacher moliya, maosh va CSV 403.
- PostgreSQL readback — 2 dars, 1 kelgan davomat, coin qiymatlari +100, −5, −80, +80 va yakuniy hamyon 95. QA `docker compose down` bilan to‘xtatildi, volume saqlandi. Mustaqil mashq 8002 bazasi tegilmagan.
- Keyingi qadam — Admin va teacher [CORE-1–CORE-5](acceptance/CORE_HANDOVER.md) natijalarini mustaqil qayd qiladi. Tashqi staging, offsite restore va P8 gate’lari ochiq.

## 2026-11-27 — D24 training qabulga tayyor

- Training `e64eac1` asosida Windows PowerShell’da `$env:ENV = 'training'` va `python scripts/training_reset.py` orqali yangilandi. Yangi sun’iy PostgreSQL bazasida migratsiya va seed o‘tdi. Training loopback port 8002 da sog‘lom, avvalgi bazalar saqlandi.
- Lokal HTTP sinovi `/readyz/`, admin va teacher CSRF bilan login, admin guruh/dars/coin/audit, teacher ikkita biriktirilgan jurnal, begona jurnal 404 va moliya/CSV/audit 403 ni dalilladi. Parollar operatorning lokal ignored faylida.
- Mustaqil foydalanuvchi natijasi ochiq. Navbatdagi qadam [D24 mashqlari va natija shakli](acceptance/CORE_HANDOVER.md).

## 2026-11-27 — Release main’da va operator topshirishi

- [PR #25](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/25) egasi tasdig‘i bilan squash merge qilindi. Main `94ccf2e`, tekshirilgan PR head `f8ffb49` bilan fayl daraxti teng.
- [Runbook](ops/RUNBOOK.md), [topshirish ro‘yxati](handover/HANDOVER_CHECKLIST.md), [admin](users/ADMIN_GUIDE.md) va [teacher](users/TEACHER_GUIDE.md) qo‘llanmalari D24 ko‘lamiga moslandi.
- Keyingi qadam — mustaqil admin/teacher mashqi, tashqi staging va alert yetkazilishi, offsite restore va pilot kelishuvi. R42 real import pauzada.

## 2026-11-27 — Monitoring merge va release tayyorgarligi

- [PR #24](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/24) egasi tasdig‘i bilan main’ga squash merge qilindi. Merge 2d852d7, [main CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45883685080) yashil.
- [Release](ops/RELEASE.md) yangilandi. Staging eskirgan SHAni rad qiladi, production staging digest revisionini tekshiradi. Lock, smoke xatosi va recover/rollback alohida sinaldi.
- PostgreSQL 184/184 (41,526 s), Ruff, drift, deploy, actionlint va Compose config muvaffaqiyatli. Lokal TLS smoke staging va ommaviy production rejimlarida o‘tdi. Tashqi runner, deploy va haqiqiy image almashishi ochiq.

## 2026-11-26 — R41 monitoringdan keyin pauza

- Egasi GitHub, Obsidian va Notionda davom etish nuqtasini saqlab, ishni vaqtincha to‘xtatishni so‘radi.
- [PR #24](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/24) monitoring commiti `06052e7`, main `db5a7f5`. PostgreSQL 184/184, Blackbox va Prometheus tekshiruvlari, Loki lint va GitHub CI natijalari saqlangan.
- Keyingi qadam — egasi davom etishni so‘raganda PR #24 va undan keyin release/rollback tekshiruvi. Mustaqil O02 va tashqi P8 dalillari ochiq.

## 2026-11-26 — R41 monitoring lokal tekshiruvi

- [PR #12](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/12) egasi tasdig‘i bilan main’ga squash merge qilindi, `db5a7f5`. [Main CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45787533087) yashil.
- Monitoring branch joriy main bilan moslandi. [D27](DECISIONS.md) va [alert tartibi](ops/ALERTS.md) yangilandi.
- Dalil: Prometheus config va synthetic alert sinovlari, Blackbox config, Loki lint va Django 500 event allowlist regressiyasi. PostgreSQL 184/184 (65,080 s), Ruff, drift, deploy check va Compose config muvaffaqiyatli. Test bazasi saqlandi.
- Tashqi staging collector, Sentry/alert yetkazilishi va owner qabuli ochiq.

## 2026-11-26 — R41 backup main bilan moslandi

- GitHub main [PR #23](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/23) orqali `ea0b444`ga yangilandi. PR va push CI muvaffaqiyatli.
- [PR #12](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/12) uchun mijoz vositalari bor backup image, amaliy restore ko‘rsatmasi va sun’iy datasetli drill tekshirildi. [Buyruqlar va natijalar](ops/DR_DRILL_2026-11-26.md).
- Tashqi bucket, offsite restore va RPO/RTO egasi qabuli ochiq. Keyingi qadam PR CI va backup o‘zgarishlarini egasi bilan ko‘rish.
- Lokal Docker resurslari uchun tozalash natijasi repodagi ignored .local/docker-cleanup/result-20261126.json faylida. 66 ta volume saqlandi.

## 2026-11-26 — R41 asos PR #11 egasi tasdig‘i bilan merge qilindi

[PR #11](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/11) egasi aniq tasdiqlagach squash merge qilindi: `91fc7ae18cf5f91ce38ec39c9be4b39fac90811d`. Tekshirilgan head `23044dd` uchun [PR CI45775255974](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45775255974) va [push CI45775249701](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45775249701) success. Merge daraxti head bilan teng, lokal main fast-forward qilindi.

Main’da Caddy/TLS konfiguratsiyasi, runtime/migrator/backup rollari, migration readiness va nested env image guard faol. 181/181 va lokal HTTPS/role/recovery dalillari [lokal hisobot](ops/LOCAL_VALIDATION_2026-11-26.md)da. Tashqi staging, DNS/ACME, monitoring/offsite backup va mustaqil inson qabuli hali ochiq. Keyingi agent ishi — PR #12 encrypted backup/restore’ni yangi main bilan moslash.


## 2026-11-26 — R41/PR #11 current-main refresh

- Natija — main75e758b normal merge orqali kiritildi, tarix qayta yozilmadi. Faqat hujjat konfliktlari, ikkala tarix saqlandi. Docker pip’siz runtime bilan181/181 (34,105 s), build/Ruff/drift/deploy PASS.
- Lokal real HTTPS — yangi sun’iy384/16/8 Compose, Caddy internal CA va loopback portlar. Real admin/teacher login, Secure/HttpOnly sessiya, runtime coin retry va attendance409, CSRF403/foreign404/teacherfinance403. Sovg‘a/reversal100→20→100,3coin ledger/request/audit,stock1.
- Rollar/readiness — runtime/migrator/backup flaglari cheklangan, ledger egasi migrator, runtime ALTER rad, backup SELECT384 va INSERT privilege yo‘q. Ishonilmagan forwarded proto e’tiborsiz. DB outage readyz503 umumiy JSON/log, restart200. Dastlabki private helper quoting xatosi alohida script bilan tuzatildi.
- Yangi himoya — nonsecret deploy/.env marker image’ga tushishi topildi. D26 recursive env/private-directory Docker ignore va CI image absence guard. deploy/.env va r41-probe.env markerlari bilan qayta build PASS; haqiqiy secret ishlatilmadi. Markerlar tozalandi.
- Buyruqlar — Docker build, Ruff, drift/deploy, test --noinput --keepdb, Compose config --quiet/up --wait db/run migrate/up app proxy; CA-trusted HTTPS client, DB privilege metadata, transactiondagi runtime DDL denial, DB stop/restart. Down -v’siz bajarildi, volumelar saqlandi. Mavjud training8002 o‘zgarmadi.
- Git — branch chore/r41-prod-like, mavjud PR #11 yangilanadi. Deploy/auth/CIga tegishi sabab egasi review’i kerak. Tashqi server/DNS/ACME va real ma’lumotga tegilmadi. Keyingi qadam — CI/review va shifrlangan backup PR #12ni yangi asosga moslash.


## 2026-11-26 — D19 istisnosi main’da yopildi

Egasi aniq tasdiqlagach [PR #21](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/21) squash merge qilindi: `c5b53687eeec1f8377711916548dbcda37e7d89d`. Tekshirilgan head `f1460e8` uchun [PR CI45771458080](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45771458080) va [push CI45771404456](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45771404456) success. Merge daraxti tekshirilgan headga teng, lokal main origin bilan fast-forward qilindi.

CVE-2025-47273 istisnosi main’dan olib tashlandi. `.trivyignore.yaml` bo‘sh. D25 runtime packaging qarori faol, D19ning 2027-01-24 muddati tarixiy qayd sifatida saqlanadi. Runtime absence check, 178/178, GunicornHTTPS va fixable HIGH/CRITICAL0 dalillari [RUNTIME_PACKAGING](RUNTIME_PACKAGING.md)da. O02, tashqi staging/backup va pilot qabul shartlari ochiq. Keyingi agent ishi — mavjud R41 staging PR’ini joriy main bilan lokal moslik tekshiruvi.


## 2026-11-26 — D19 runtime packaging va PR #20 merge

- Natija — builder/venv ajratildi, runtime pip/setuptools/ensurepip va package_index.py yo‘q. Bo‘sh Trivy ignore. CVE-2025-47273 istisnosini olib tashlash branchda tayyor, main’ga merge uchun review kerak. D25 qarori docs/DECISIONS.md’da, dalillar docs/RUNTIME_PACKAGING.md’da.
- Tekshiruv — Docker build, Ruff, drift/deploy va yangi PostgreSQL18.7da178/178 (38,806 s). Yangi runtime’da real GunicornHTTPS/CSRF smoke:384/16/8,240dars,attendance302/409,49ledger/request/audit va wallet teng,CSRF403/foreign404/teacherfinance403. Pinlar va ilova mantiqi o‘zgarmadi.
- Skan — Trivy0.76.2, DB UpdatedAt2026-11-26T01:07:25Z, ignore bo‘sh, --ignore-unfixed doirasida HIGH/CRITICAL0, CVE-2025-47273 0, jami fixable0. Third-party SBOM/vendor severity warninglar va scan chegaralari hujjatda saqlandi.
- Buyruqlar — docker build, runtime importlib/file check, ruff check, makemigrations --check --dry-run, check --deploy --fail-level WARNING, test --noinput --keepdb, yangi DBda benchmark_core_http.main(), docker image save va Trivy image --input. QA to‘xtatildi, DB saqlandi. Host global paketlari o‘zgartirilmadi.
- Git — PR #20 ko‘rib chiqilib squash merge f36c98c, main CI45770561581 success. Joriy branch fix/runtime-packaging-cve. CI workflowga tegishi sabab katta promptdagi review qoidasi qo‘llanadi. Keyingi qadam — yangi PR/CI va egasi review’i. Mustaqil inson qabuli va tashqi infra shartlari ochiq.


## 2026-11-26 — CORE-7 Gunicorn HTTPS benchmark

- Natija — yangi lokal benchmark DBlarda Gunicorn 27.0.1, DEBUG=0, haqiqiy loopback HTTPS, 384/16/8 profil, 240 dars. 2×10 dastlabki jurnal/coin+jurnal p95 516,62/1833,05 ms, takroriy 443,49/517,53 ms. 4×5 taqqoslash 234,86/483,46 ms. Har oqimda 48 sample. Barcha urinishlar docs/CORE_GUNICORN_PERFORMANCE.md’da saqlandi, production SLA tasdiqlanmadi.
- Yaxlitlik/xavfsizlik — uchala urinishda attendance302/409 va bitta audit, coin retry bitta yozuv, 49 entry/request/award audit va wallet tengligi. Haqiqiy CSRF403, foreign group404, teacher finance/export403. Login va brauzer render vaqti o‘lchanmadi, tayyor test sessiyalari xotirada.
- Sabab — oldingi Django HTTP test-client o‘lchovidan haqiqiy Gunicorn/TLS request profiliga o‘tish. 4×5 faqat tajriba varianti, Docker defaultiga o‘zgarish kiritilmadi.
- Buyruqlar — Docker build, Ruff, makemigrations --check --dry-run, check --deploy --fail-level WARNING, test --noinput --keepdb, yangi benchmark bazalarda migrate va manage.py shell orqali benchmark_core_http.main() hamda main(workers=4, threads=5).
- Tekshiruv — PostgreSQL178/178 (30,388 s), build/Ruff/drift/deploy PASS. Yakuniy skript Ruff va haqiqiy HTTPS urinishlaridan o‘tdi. TLS fayllari vaqtinchalik konteyner katalogida, secret yoki session repoga/logga chiqarilmadi. Child Gunicorn va QA konteynerlari to‘xtatildi, DBlar saqlandi.
- Git — baza 266a4fc, branch chore/core-gunicorn-benchmark. Keyingi qadam — PR/CI ko‘rigi, haqiqiy server quvvatiga mos uzoqroq tashqi staging profili va D24 inson qabuli. To‘lov rivojlantirilishi pauzada.


## 2026-11-26 — PR #18 ko‘rikdan o‘tdi va merge qilindi

Egasi ko‘rib chiqib, yaxshi bo‘lsa merge qilishga ruxsat berdi. Ikki P2 tuzatishi, fresh DB guard, optimized HTTP amallar va regressiyalar qayta ko‘rildi. Muhim ochiq kamchilik topilmadi. [PR #18](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/18) squash merge qilindi: `abfe363006bb59b64b79149983c5ae3e88038f16`.

Tekshirilgan head `9b4a15ab6453d6655fb6f4b64d8bd537088e813a`. [PR CI 45766712762](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45766712762) va [push CI 45766707442](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45766707442) success. Merge daraxti tekshirilgan head bilan `git diff --exit-code` orqali tengligi tasdiqlandi. Lokal PostgreSQL 178/178 va oddiy/optimized benchmark dalillari [CORE_PERFORMANCE](CORE_PERFORMANCE.md)da. Lokal main origin/main’ga fast-forward qilindi. Ushbu qayd faqat hujjat o‘zgarishi.

Keyingi texnik qadam — ayni oqimni Gunicorn orqali o‘lchash. Mustaqil admin/teacher, egasi qabuli va P8 tashqi gate’lari ochiq. To‘lov rivojlantirilishi pauzada.


## 2026-11-26 — pauzadan davom, PR #18 ikki P2 tuzatishi

- Natija — barcha HTTP amallar assertdan tashqarida, result validation `-O`da ham ishlaydi. Fresh DB guard barcha model jadvallarini tekshiradi, faqat migratsiya yaratgan Permission/ContentType kataloglari istisno. Import benchmarkni avtomatik boshlamaydi.
- Regressiya — Room-only, Reward-only, CoinCategory-only DBlar seed oldidan rad etildi va yozuv saqlandi. Fresh migrated DB qabul qilindi. Optimized subprocess 6 POST/7 GET va reload xatosida rad etishni tasdiqladi.
- Qo‘shimcha — eski yarim tun testi real login vaqtiga bog‘liq sessiya eskirishi sabab yiqildi. Login muzlatilgan vaqtda yaratiladi, redirect manzili va attendance auditi tekshiriladi. Coin redirectidagi student anchor ham aniq tekshiriladi. Ilova mantiqi o‘zgarmadi.
- Buyruqlar — Docker build, `ruff check .`, `makemigrations --check --dry-run`, `check --deploy --fail-level WARNING`, `test --noinput --keepdb`, ikkita yangi benchmark DBda migrate va oddiy/`-O` manage.py shell orqali `from scripts.benchmark_core import main; main()`.
- Tekshiruv — yakuniy PostgreSQL 18.7 suite 178/178 (28,177 s), build/Ruff/drift/deploy PASS. 384/16/8 profil va 240 dars. Oddiy jurnal/coin+jurnal p95 1031,19/1021,83 ms. Optimized 931,16/944,59 ms. Har oqimda 48 sample, ikkala rejimda attendance 302/409 va 49 ledger/request/audit mos, walletlar ledgerga teng. Django test-client o‘lchovi, production SLA emas.
- Git — oldingi checkpoint `46071a5`, branch `chore/core-load-check`, mavjud PR #18 yangilanadi. QA konteynerlari to‘xtatildi, DBlar saqlandi. To‘lov rivojlantirilishi pauzada, inson qabuli ochiq. Keyingi qadam — yangi CI, PR ko‘rigi va Gunicorn bahosi.


## 2026-11-25 — egasi so‘rovi bilan vaqtincha pauza

Ish foydalanuvchi so‘rovi bilan shu nuqtada to‘xtatildi. Kodga yangi tuzatish kiritilmadi. Faol branch `chore/core-load-check`, [PR #18](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/18) ochiq va merge qilinmagan. Ko‘rilgan kod `e9cc1de3368be83f97fef8b0cc84042dfe94175b`, uning [CI 45664881431](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45664881431) success. Main `90d36a3fc438aa332e0d1414685a18ca6c763977`.

Davom etish nuqtasi — PR #18dagi ikki P2ni tuzatish. `scripts/benchmark_core.py`dagi HTTP amallarni `assert` ichidan ajratish, bo‘sh baza himoyasini Room/Reward/CoinCategory kabi mustaqil jadvallar uchun kengaytirish. Optimized Python chaqiruvi va shu jadvallardagina ma’lumot bo‘lgan bazalarda guard sinovlari kerak. Keyin joriy head uchun Ruff, PostgreSQL, drift, deploy va CI, so‘ng PR ko‘rigi. Merge hali tasdiqlanmagan.

173/173 va benchmark natijalari tarixiy tekshiruv dalili sifatida saqlanadi. Coin+jurnal p95 1359,98 ms Django test client bazasi, production SLA emas. Keyingi texnik bosqich — haqiqiy Gunicorn o‘lchovi. Mustaqil admin/teacher va egasi qabuli ochiq. To‘lov ishlari pauzada. Tashqi resurs yoki real ma’lumotga tegilmadi. Ushbu pauza checkpointi faqat hujjat o‘zgarishi, yangi CI natijasi alohida kuzatiladi.


## 2026-11-25 — CORE-6 jurnal yuklamasi va parallel yozish

- Natija — 384/16/8 sun’iy profil, 224 dars, 8 parallel teacher, har oqimda 48 sample. Jurnal GET p95 926,17 ms. Coin POST va jurnal GET p95 1359,98 ms. Bitta Python processdagi Django HTTP test client o‘lchovi, production SLA emas.
- Yaxlitlik — bitta katakka parallel yozish 302/409 va bitta attendance audit. Parallel bir xil coin key bitta yozuv yaratdi. 49 entry, 49 request, 49 award auditi, barcha hamyonlar ledgerga teng. Nonempty DB guard PASS.
- Sabab — tarixiy moliyaviy yuklama profilidan alohida, joriy D24 jurnal oqimi va retry chegaralarini o‘lchash. `scripts/benchmark_core.py` va `docs/CORE_PERFORMANCE.md` qayta bajarish uchun saqlandi.
- Buyruqlar — `docker build`, `ruff check .`, `makemigrations --check --dry-run`, `check --deploy --fail-level WARNING`, `test --noinput --keepdb`, yangi benchmark DBda migrate va manage.py shell orqali benchmark. Mos bo‘lmagan dastlabki DB nomi settings himoyasida rad etildi, qat’iy formatga moslangach bajarildi.
- Tekshiruv — PostgreSQL 18.7 to‘liq 173/173 (28,764 s), barcha checks PASS. Yakuniy skript Ruff va real benchmarkdan o‘tdi. QA konteynerlari to‘xtatildi, DB saqlandi. Ilova mantiqiga tuzatish kiritilmadi.
- Git — baza `90d36a3`, branch `chore/core-load-check`. Keyingi qadam — PR ko‘rigi va haqiqiy Gunicorn profilidagi performance bahosi. Mustaqil admin/teacher va egasi qabuli ochiq.


## 2026-11-25 — CORE-5 yig‘ma topshirish rehearsal

- Natija — yangi sun’iy PostgreSQLda Edge admin 1366×900 va teacher 390×844 orqali guruh, assignment, enrollment, darsdan tashqari 100 coin, bugun/ertaga dars, bugungi davomat readback, ertangi read-only, sovg‘a/reversal 100 → 20 → 100 va finance/CSV 403 o‘tdi. Brauzer oltita PASS qaydi chiqardi.
- Sabab — main’dagi asosiy oqimlarni birgalikda tekshirish va D24 inson qabulini amaldagi tor ko‘lam bilan aniq ajratish.
- Buyruqlar — `docker build -t sarhad-core5-check:local .`, ajratilgan PostgreSQLda `ruff check .`, `python manage.py makemigrations --check --dry-run`, `python manage.py check --deploy --fail-level WARNING`, `python manage.py test --noinput --keepdb`, yangi training bazasida migrate/seed_o02 va `node .local/core-write-smoke.cjs`.
- Tekshiruv — Docker/PostgreSQL 18.7, 173/173 (34,386 s), barcha checks PASS. Training parollari faqat vaqtinchalik process xotirasida uzatildi. QA konteynerlari to‘xtatildi, sun’iy DB saqlandi. Uchta yo‘riqnoma faylining nisbiy havolalari tekshirildi.
- Git — baza `0c3560c`, branch `chore/core-handover`. Egasi tasdiqlagan PR #16 main’ga squash merge qilindi, head CI 45661076240 success.
- Topshirish — `docs/acceptance/CORE_HANDOVER.md` besh mashq va bo‘sh inson natija jadvalini beradi. ADMIN_PRACTICE va ACCEPTANCE_LOG joriy shaklga havola qiladi.
- Ochiq — mustaqil admin/teacher natijasi va egasi qabuli. Agent rehearsal’i O02 yoki P8ni yopmadi. Keyingi qadam — inson mashqi, qayd etilgan nuqson bo‘lsa kichik fix.


## 2026-11-25 — CORE-4 coin HTTP qabul regressiyasi

- Natija — award, sababli ayirish, sovg‘a va cancellation HTTP zanjiri qayta yuborilgan so‘rovlarda bir martalik. Balans 100 → 95 → 15 → 95, reyting 100, stock 1 → 0 → 1. Yakunda to‘rtta ledger, request va audit yozuvi. Teacher cancellation 403, sababsiz/ortiqcha ayirish 400, o‘zgartirilgan award retry 409.
- Sabab — servis/parallel sinovlariga qo‘shimcha sifatida normal formalar orasidagi integratsiyani dalillash. Qabul jadvali test nomlariga bog‘landi.
- Buyruqlar — `docker build`, `ruff check .`, `python manage.py makemigrations --check --dry-run`, `python manage.py check --deploy --fail-level WARNING`, `python manage.py test --noinput --keepdb`.
- Natija — Docker/PostgreSQL 18.7, 173/173 (31,765 s), barcha tekshiruvlar PASS. Alohida sun’iy QA bazasi saqlandi, konteyner to‘xtatildi. Ilova mantiqi o‘zgarmadi.
- Git — baza `d94df4c`, branch `fix/core-coin-acceptance`. PR #15 foydalanuvchi tasdig‘i bilan main’ga qo‘shildi, head CI 45659270000 success. CORE-4 uchun alohida PR va CI kuzatiladi.
- Ochiq — mustaqil admin/teacher mashqi va egasi qabuli. Keyingi qadam — yig‘ma asosiy oqim topshirish va inson mashqining natijasini olish.


## 2026-11-25 — CORE-3 HTTP yarim tun regressiyasi

- Natija — ochiq jurnalning eski davomatini yarim tundan keyin soxta client sana bilan yozish/tozalash rad etildi. Belgi, versiya va audit soni saqlandi. Keyingi kunda coin berish o‘tdi.
- Sabab — mavjud service testi yonida normal HTTP entry point regressiyasini qoplash.
- Tekshiruv — Docker build, Ruff, drift, deploy check va PostgreSQL 18.7 `python manage.py test --noinput --keepdb` 172/172 (33,985 s). Alohida sun’iy QA bazasi, konteyner yakunda to‘xtatildi.
- Git — baza `bd026f2`, branch `fix/core-attendance-boundaries`. Ilova mantiqiga tuzatish talab qilinmadi.
- Keyingi qadam — mustaqil teacher walkthrough va coin/gamifikatsiya qabul jadvali.

## 2026-11-25 — training merge va dars jadvali

Foydalanuvchi tasdig‘i bilan [PR #10](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/10) squash merge qilindi. Merge commit `c1dd42d`. PRning `e5088d2` commitiga [CI 45657239996](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45657239996) success. Lokal main fast-forward qilindi va origin bilan tengligi tasdiqlandi.

Dars jadvali uchun Docker/PostgreSQL 18.7da `python manage.py test academics.test_lessons --noinput --keepdb` 21/21 (1,699 s) o‘tdi. Yakka/haftalik darslar, collision, bekor qilish va makeup, roster tarixi, sana/obyekt ruxsatlari va parallel slot sinovlari mavjud. Docker build, Ruff, migration drift va deploy check ham o‘tdi. Training konteynerlari healthy.

Keyingi qadam — davomat va coin bo‘yicha mustaqil foydalanuvchi walkthrough qaydi. D24 besh kunlik ko‘lam davom etadi.

## 2026-11-25 — CORE-1–CORE-5 brauzer yozuvlari

- Ajratilgan Docker/PostgreSQL 18.7 QA tarmog‘i va yangi sun’iy training bazasi ishlatildi. O02 operator trainingi alohida ishlayapti.
- Edge desktop admin orqali guruh, teacher biriktiruvi, o‘quvchi va enrollment yaratildi. Teacher jurnalini darsdan oldin ochib 100 coin berdi.
- Admin bugun va ertaga ikki dars yaratdi. Edge 390×844 teacher jurnalida bugungi belgi yozildi va reload’da saqlandi, ertangi katak tahrirga yopiq.
- Admin sovg‘a yaratdi, topshirdi va qaytardi. Teacher ko‘rinishidagi hamyon 100 → 20 → 100 bo‘ldi. Billing, report, payroll va CSV manzillarida teacher 403 oldi.
- Ilova kodi bo‘yicha ushbu qadamda tuzatish talab qilinmadi. [Training PR #10](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/10) joriy D24 main bilan moslandi. Mustaqil admin/teacher walkthrough ochiq.

## 2026-11-25 — D24 besh kunlik topshirish

- Natija — dars, guruh, davomat va gamifikatsiya qat’iy ko‘lam sifatida AGENTS va spetsifikatsiyaga kiritildi. Moliya ishlari egasi qayta ochguncha pauzada. Ishchi taqvim 25–29-noyabr, Asia/Tashkent.
- Git — baza `e0c15cb`, docs branch `docs/core-five-day-scope`. [Hujjat diffi](https://github.com/jasur-abdulxaev/sarhad-lc-crm/compare/main...docs/core-five-day-scope)
- Tekshiruv — Docker build va PostgreSQL 18.7da `python manage.py test academics.tests academics.test_lessons academics.test_teacher_workspace gamification.tests --noinput --keepdb` 87/87 (20,620 s), to‘liq suite 170/170 (42,396 s). Ruff, drift va deploy check o‘tdi. Training Edge 390×844 admin guruh/dars/sovg‘a va teacher jurnal/coin, billing/report/CSV 403 o‘tdi.
- Ochiq — mustaqil admin/teacher walkthrough va egasi qabuli. Keyingi qadam — [jadval va qabul rejasi](ROADMAP.md#besh-kunlik-asosiy-oqim-rejasi).

## 2026-11-25 — A · R21/O02 texnik rehearsal

- Natija — alohida Compose training, fixture/reset, besh mashq texnik regressiyasi, qabul va issue shablonlari. [UAT matritsasi](acceptance/UAT_MATRIX.md)
- Sabab — O02ni boshqaruvdan ajratilgan lokal sun’iy muhitda takrorlash va admin natijasini yozma olish.
- Git — [audit merge](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/9) `e0c15cb`; A branch `feat/r21-o02-training`.
- Tekshiruv — `ENV=training bash scripts/training_reset.sh` bilan yangi DB va 40 avvalgi o‘quvchi yozuvi saqlandi, DB konteyner ID o‘zgarmadi, readiness HTTP 200. Production env bilan launcher 2 kodi bilan rad etdi. Docker build, Ruff, migration drift, deploy check va alohida PostgreSQL 18.7da `python manage.py test --noinput --keepdb` 171/171 (49,435 s). Dastlabki to‘liq urinish reset DBga parallel bo‘lib, ulanish uzildi. Qayta sinov alohida QA PostgreSQLda bajarildi.
- Ochiq — mustaqil admin mashqi va qabul qaydi. Keyingi qadam — R41 lokal prod-like konfiguratsiyasi.

## 2026-11-25 — 1-bosqich P8 tayyorgarlik auditi

- Natija — P8 rejasi, joriy 14 vazifa va D19 holati, dalil chegaralari va qarorlar [STATUS](STATUS.md)da. [PROGRESS](PROGRESS.md) hamda [ROADMAP](ROADMAP.md) shu jadvalga bog‘landi. Ilova va CI konfiguratsiyasi diffdan tashqarida.
- Sabab — mustaqil O02, tashqi stage/offsite restore va real importdan oldin 25-noyabr hisobotini kod va testlar bilan solishtirish.
- Git — audit bazasi [`5ccc67b`](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/5ccc67b54e0696ed4a5ce9daf90dcd413797ec2d), branch `chore/p8-stage-1-audit`. Hujjat auditi [`f59067d`](https://github.com/jasur-abdulxaev/sarhad-lc-crm/commit/f59067d336648fe04a683b1738f40fa4c387eb2d), [PR #9](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/9).
- Buyruqlar va natija — `git fetch origin main`, `git rev-parse HEAD origin/main`, `git diff --stat 327eb80..5ccc67b` joriy audit bazasini tasdiqladi. `docker desktop start`dan so‘ng `docker build -t sarhad-p8-audit:5ccc67b .` o‘tdi. Docker’da yangi tarmoq va tashqi porti yo‘q PostgreSQL 18.7 konteyneri yaratildi. Image runner orqali `ruff check .` PASS, `python manage.py makemigrations --check --dry-run` o‘zgarish topmadi, `DJANGO_DEBUG=0 python manage.py check --deploy --fail-level WARNING` PASS, `python manage.py test --noinput --keepdb` **170/170 (35,292 s)**. DB konteyneri to‘xtatildi, test bazasi saqlandi. Lokal image’da workflow ishlatadigan `find_spec('setuptools')` va stdlibdagi `package_index.py` yo‘qligi assertlari PASS.
- Kod dalili — [Toshkent sanasi, scope va davomat](../academics/lessons.py), [coin scope va transaction](../gamification/services.py), [to‘lov](../billing/services.py), [teacher finance/CSV uchun server deny](../scripts/verify_ci_browser.py), [import reconciliation testlari](../academics/test_student_import.py), [readiness 503 testi](../accounts/test_health_logs.py).
- GitHub dalili — [45344056259](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45344056259) 170 test (22,525 s), [45560570070](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45560570070) 170 test (19,319 s). Ikkalasida PostgreSQL test, browser role smoke va dependency/image skani success. [Oldingi R40 skani](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45334594884) ham success. D19 istisnosi 2027-01-24gacha saqlangan.
- Ochiq — O02 natijasi, tashqi hosting/restore va real import qoldiqlari/pilot; yuklama raqamlari hamda lokal restore bu sessiyada qayta o‘lchanmadi. Keyingi qadam — bosqich PR ko‘rigidan keyin R21/O02 tayyorgarligi.

## 2026-11-24 — O02 mashqiga tayyorlash

- Natija: joriy kod bilan mavjud isolated training muhiti localhost:8001da ishga tushdi. ADMIN_PRACTICEdagi coin/davomat ko‘rsatmalari moslandi.
- Sabab: keyingi ochiq R21 mezonini admin mustaqil bajarishi uchun muhit va aniq yo‘riqnoma kerak.
- Commit: boshlang‘ich main 8558fb8; ushbu hujjat o‘zgarishi alohida commitda saqlanadi.
- Tekshiruv: isolated training va faol training-admin tasdiqlandi, accounts.0002 qo‘llandi, ready/login 200, Django check va 41 jadval integrity PASS.
- To‘siq: haqiqiy adminning yordamsiz mashq natijasi kutilmoqda.
- Keyingi qadam: ADMIN_PRACTICE 1–5 amallari, so‘ng natijalarni qayd qilish. Loyiha tashqarisiga yozish cheklovi sabab vault/Notion yetkazilishi pending.

2026-11-24 yakuniy dalil — [GitHub CI 45334594884](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45334594884) completed/success. R31 va R40 yopildi. 170 lokal test, hosted test/browser va dependency/image scan o‘tdi.

## 2026-11-24 — R31/R40 qayta tekshiruv

- Natija: container pip 26.3, D19 setuptools istisnosi, mavjud bo‘lmagan PackageIndex uchun CI asserti va integrity agregatlari guruhlanishi.
- Sabab: GitHub `45117502686` image jobida 5 High. Keyingi `45334267144` runida faqat CVE-2025-47273 qoldi. U pipning pkg_resources qismiga SBOM orqali bog‘langan, ta’sirlangan package_index.py image’da topilmadi.
- Commit: `75f2f0a`, `da3426e`, main’ga yuborildi.
- Tekshiruv: build, Ruff, migration drift, deploy check, 170/170 PostgreSQL test. Ikki HTTPS benchmark PASS. Yakuniy students/billing/report/coin p95 178,95/720,07/1422,31/638,33 ms. Integrity 59 query/0,519 s. Oldingi FAIL natijalari R31da saqlanadi; ular joriy PASSga almashtirib talqin qilinmaydi.
- To‘siq: O02 mustaqil admin mashqi, tashqi stage/offsite restore va production pilot ochiq. GitHub yangilangan CI natijasi alohida qayd qilinadi.
- Keyingi qadam: CI yakuni, keyin O02 va tashqi staging. Oxirgi avtonom ko‘rsatmada loyiha tashqarisiga yozish cheklangani sabab Obsidian/Notion uchun sessiya nusxasi ignored .local’da qoldiriladi.

## 2026-11-22–23 — Avtonom roadmap

- Natija: refund chronology, coin restore, owner MFA, proxy/DB rollari, coin retry, CSV import va view refaktori yakunlandi. CI skan konfiguratsiyasi va lokal logging/restore tekshiruvi qo‘shildi.
- Dalil: zaxira tegi `backup/pre-autopilot-20261122-1301` (`d5c30e5`). Oxirgi tekshirilgan kod `82ea751`. Oraliq commitlar [hisobot](FINAL_REPORT.md)da.
- Tekshiruv: Docker build, PostgreSQL 169/169, Ruff, migration drift/deploy, Edge rol smoke va coin retry, 41 jadval fingerprinti bilan restore, MFA login va ikki image rollback smoke.
- Ochiq: R21 admin mustaqil mashqi, R31 p95, R40 Trivy skani, R41 hosting/alert/offsite restore, R42 real import va production pilot.
- Davom nuqtasi: p95 o‘lchovi va hosted CI skan dalili, so‘ng O02 hamda staging qabul mezonlari.

## 2026-11-22 — R01: jurnal tugmasi va test mosligi

- Natija: oldindan tahrirlangan jurnal UI saqlandi. Django testi coin tugmasining matni va accessible nomini tekshiradi. Edge testiga 0 qiymatdagi tugma ko‘rinishi va coin saqlangach belgilar qayta ko‘rinishi tekshiruvi qo‘shildi.
- Sabab: ishchi nusxadagi test joriy `Coin berish` boshqaruvi o‘rniga avvalgi `+ Coin` matnini kutgan.
- Commit/PR: sinov asosi `ca19f7f` va to‘rtta lokal R01 fayli. Yangi commit/PR yo‘q. Taklif `fix: align teacher journal coin controls and tests`.
- Tekshiruv: Docker build va migratsiya, PostgreSQL 154/154 test 32.025 s, Ruff, migration drift, deploy check va JS sintaksisi o‘tdi. Alohida sun’iy muhitda Edge 320/390/768/1440 px, coin berish/ayirish, davomat/touch, oylik navigatsiya va begona guruh 404 o‘tdi.
- To‘siq: Stage 1 uchun orqaga sanalangan refund siyosati kerak. Restore, MFA va production vakolatlari ochiq.
- Keyingi qadam: Stage 0 yakunlandi, Stage 1 boshlash ko‘rsatmasidan keyin R10. Notion yetkazilishi vault outboxda qayd qilinadi.

## 2026-11-22 — R00: Docker orqali lokal ishga tushirish

- Natija: README va OPERATIONS yo‘riqnomalarida Compose DB, runner, migratsiya, bootstrap, Gunicorn, HTTP smoke, test va stop tartibi yozildi. PROGRESS’da R00 bajarildi.
- Sabab: Windows Application Control psycopg DLLini bloklagan hostda bir xil lokal ishga tushirish yo‘li kerak.
- Commit/PR: sinov bazasi toza `ca19f7f` Git nusxasi. Yangi commit/PR yo‘q. Taklif: `docs: document Docker-first local setup`.
- Tekshiruv: yangi sun’iy PostgreSQL 18.7 volume, Docker build va static, migratsiya, interaktiv owner bootstrap, Gunicorn live/ready/login/CSS 200. 154/154 test 33.219 s, Ruff, migration drift va deploy check o‘tdi. Paket qatlami keshdan olindi.
- To‘siq: Windows native driver siyosati saqlanmoqda. Jurnal UI test farqi R01da. Refund va deduction restore reliz to‘siqlari Stage 1da.
- Keyingi qadam: R01 — joriy jurnal tugmasi va testlarni moslash. Notion yetkazilishi vault outboxda qayd qilinadi.

## 2026-11-22 — Topshirib olish auditi

- Natija: [audit](AUDIT.md), [roadmap](ROADMAP.md) va [progress](PROGRESS.md) yozildi. Production tayyorgarligi 62/100.
- Sabab: topshirib olishdan oldin joriy ishlaydigan yo‘llar, regressiyalar va reliz to‘siqlarini tekshirish.
- Commit/PR: tekshirilgan GitHub `main` `ca19f7f`. `e05426a`/`aa3d96a` tarixiy pilot tarmog‘ida. Yangi commit/PR yo‘q.
- Tekshiruv: Docker build, Gunicorn smoke, migratsiya, Ruff va deploy check o‘tdi. Toza `HEAD` 154/154, ishchi nusxa 153/154. Sun’iy rollback tranzaksiyasida refund/ajratma chronology va deduction reversal reconciliation muammolari tasdiqlandi.
- To‘siq: Windows Application Control psycopgni bloklaydi. O02, production MFA/DB/TLS va real import ochiq. OSV batch timeout, to‘liq dependency va image zaiflik qamrovi tekshirilmagan.
- Keyingi qadam: roadmap tasdiqlangach Stage 0, R00. Notion yetkazish dalili vault outboxda yuritiladi.

## 2026-11-14 — loyiha boshlang‘ich hujjatlari

- Natija: Sarhad LC uchun mustaqil CRM papkasi va bosqichli texnik spetsifikatsiya yaratildi.
- Sabab: foydalanuvchi Codexda darhol boshlashga tayyor asosiy loyiha so‘radi.
- Commit/PR: birinchi hujjatlar commiti `0b26348b96f301c8a499ad4ec227569caccf69aa`, main remote bilan tekshirildi; PR yo‘q.
- Tekshiruv: 13 Markdown lokal havolalari PASS; 41 qabul ssenariysi tayyor, biznes testlari NOT RUN. Logotip 3840×3840 eksport qilindi. GitHub private va remote SHA API/ls-remote orqali tasdiqlandi; Notion hub qayta o‘qildi. Sessiya delivery dalili vault outboxda saqlanadi.
- To‘siqlar: billing/maosh, mukofot siyosati va production muhiti ochiq qarorlar.
- Keyingi qadam: P1 login/rol va loyiha skeleti.

## 2026-11-14 — reja, analoglar va migratsiya

- Natija: PLANNING yaratildi; RESEARCHda 4 mahsulot taqqoslandi; README/ROADMAP/DECISIONS/PROJECT_SPEC/STATUS yangilandi. Bitta filial, <400 o‘quvchi, <10 teacher, daftar+Excel migratsiyasi va kurs to‘lovi+maosh foydalanuvchi tomonidan tasdiqlandi.
- Sabab: foydalanuvchi avval rejani mukammallashtirish va o‘xshash loyihalarni o‘rganishni tanladi.
- Commit/PR: yangi commit/PR yaratilmagan; lokal o‘zgarishlar. Oldingi commit ushbu sessiya natijasi emas.
- Tekshiruv: 14 Markdown fayldagi lokal havolalar PASS, broken=0; git diff --check PASS (faqat LF/CRLF ogohlantirishi). Tashqi rasmiy sahifalar o‘qildi; pullik kabinet, UI walkthrough va biznes testlari NOT RUN.
- To‘siqlar: maosh formulasi, billing/coin siyosati, manba fayl mappingi va ekran walkthrough ochiq; P0 to‘liq yopilmagan.
- Keyingi qadam: adminning kundalik oqimini ko‘rib chiqish, tegishli qarorlarni yozish, keyin P1 auth/DB poydevori. Hozir kod yozilmadi.

## 2026-11-14 — P1 lokal auth/DB poydevori

- Natija: custom user, uch rol, auth/session, majburiy parol o‘zgartirish, management staff CRUDning create/state/reset oqimi, DB-backed login throttle, PostgreSQL compose va CI yaratildi. Brandli responsive sahifalar ishlaydi.
- Sabab: foydalanuvchi markazni to‘liq tizimga o‘tkazishni davom ettirishni so‘radi. Individual foiz, amaldagi tushum, admin-only maosh, CRM proratsiyasi, muddatsiz oylik to‘lov va qo‘lda rag‘bat qoidalari specga kiritildi.
- Commit/PR: ushbu bo‘lim yozilganda commit qilinmagan; haqiqiy SHA keyingi dalil qaydida beriladi. Oldingi hujjat o‘zgarishlari saqlandi.
- Tekshiruv: PostgreSQLda 16 test PASS (parallel last-owner bilan); migration drift/lint/deploy settings PASS; Edge browser zanjiri PASS, mobile screenshot ko‘rildi. Remote CI hali kutilmoqda. Barcha 41 biznes ssenariysi bajarilgan deb da’vo qilinmaydi.
- To‘siqlar: lokal P1ga to‘siq yo‘q; P2+ modullar, payroll chekka qoidalari, haqiqiy import, pilot va production hali bajarilmagan.
- Keyingi qadam: branch/PR va CI dalili, keyin P2. Maqsad ACTIVE; to‘liq CRM tugamagan.

### P1 GitHub dalili

- Amalga oshirish commiti: `64018d83e3cb58586cc526b509fdb859f55a872d`; remote branch SHA bilan tengligi tekshirildi.
- Qo‘shimcha sessiya himoyasi: `2b54817`; lokal 16 DB testi qayta PASS. Django createsuperuser o‘rniga xavfsiz bootstrap_owner yo‘li majburiy.
- PR: https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/1 (ochiq, merge qilinmagan).
- `64018d8` uchun GitHub Actions run `43569127380`: completed/success, toza Linux/PostgreSQL muhiti. Keyingi kod HEAD `2b548178ad5fb6c5525f8824eb162cec1128e52e` uchun run `43569223773` ham completed/success.
- 14 Markdown lokal havolalari PASS. Lokal development: http://127.0.0.1:8000/; real o‘quvchi ma’lumoti yo‘q. Demo parollari faqat ignored lokal faylda.

## 2026-11-14 — foydalanuvchi so‘ragan pauza

- Natija: P1 kod va xavfsizlik tekshiruvlari GitHubda saqlandi; qolgan qabul ssenariylari, payroll va to‘lov kelishuvlari hujjatlashtirildi. Yangi bosqich boshlanmagan.
- Sabab: foydalanuvchi tushlikdan so‘ng aynan shu nuqtadan davom ettirish uchun barcha manbalarga saqlashni so‘radi.
- Commit/PR: P1 `64018d83e3cb58586cc526b509fdb859f55a872d`, himoya tuzatishi `2b548178ad5fb6c5525f8824eb162cec1128e52e`; ochiq PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/1, merge qilinmagan. Pauza hujjatlari alohida commit bilan saqlanadi.
- Tekshiruv: 16 PostgreSQL testi PASS; Edge E2E PASS; migration drift/lint/deploy settings PASS; yakuniy kod uchun GitHub CI run43569223773 success. P2–P8 NOT STARTED, real import va production yo‘q.
- To‘siqlar: yangi blocker yo‘q. Payrollning kechikkan tushum/credit/refund/teacher almashishi va jadval cancel/reschedule chekka qoidalari tegishli modul oldidan aniqlanadi.
- Keyingi qadam: foydalanuvchi qaytgach joriy worktree/PRni tekshirish va P2ni boshlash. Goal foydalanuvchi talabi bo‘yicha PAUSED.

## 2026-11-14 — qaytish va P2 akademik boshqaruv

- Natija: pauza foydalanuvchi tomonidan bekor qilindi; P2 course/room/group/student CRUD/arxiv, teacher profil tahriri, assignment/enrollment tarixi, qidiruv/pagination va minimal teacher projection qurildi.
- Sabab: markazni bosqichma-bosqich to‘liq CRMga o‘tkazish maqsadiga qaytish. P1 checkpoint remote CI43569337718 success bilan qayta tekshirildi.
- Commit/PR: P2 hali commit qilinmagan, codex/p2-academics P1 ustida; haqiqiy SHA/PR keyingi dalil qaydida yoziladi. P1 PR #1 ochiq, main bilan aralashtirilmagan.
- Tekshiruv: lokal umumiy36 test PASS, qo‘shimcha2 regressiya PASS; lint/migration drift PASS. Edge admin course/room/student/group/assignment/enrollment → teacher mobile/privacy → 403 → archive/404 PASS. DB arxivdan keyin enrollment1/assignment1 saqlanishi tekshirildi. Remote P2 CI kutilmoqda.
- To‘siqlar: P2 lokal blocker yo‘q. P3+ hali bajarilmagan, billing/payroll chekka qarorlari va real import/production ochiq.
- Keyingi qadam: P2 PR/CI dalili, keyin jadval/session/attendance. Davomat soat cheklovi va cancelled dars billing qoidasi so‘raldi; tasdiqsiz taxmin qo‘shilmaydi.

- Sessiya davomida javob: teacher davomatni shu kuni istalgan soatda qiladi; cancelled dars boshqa kuni o‘tib beriladi. Admin reschedule vakolati saqlanadi, oylararo billing P4 gate.

### P2 yakuniy dalil

- Kod commiti `0e4d376de16986b6479b3bc1932dc796782be6e5`, remote branch SHA bilan tengligi tekshirildi.
- PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/2 ochiq; base codex/p1-foundation (P1 ustidagi aniq P2 diff), merge qilinmagan.
- GitHub CI run43602905689 completed/success; job132471289084 logida `Ran 38 tests in 7.191s`, lint/migration drift/deploy settings PASS.
- 14 Markdown faylda lokal linklar PASS. P2 qabul mezonlari bajarilgan, P3 keyingi. To‘liq CRM, pilot yoki real import yakunlangan deb belgilanmaydi.

## 2026-11-14 — P2dan keyingi pauza

- Natija: barcha P2 kod/hujjatlar saqlangan; foydalanuvchi so‘rovi bo‘yicha vaqtincha to‘xtatildi. P3ga o‘tilmagan.
- Sabab: foydalanuvchi HAMMASINI SAQLA VA ISHNI VAQTINCHA TOXTAT deb ko‘rsatma berdi.
- Commit/PR: kod0e4d376de16986b6479b3bc1932dc796782be6e5, checkpointd6c4e1f17c26edd24ea36f57810370a5b810ac82; PR #2 ochiq/baseP1, merge qilinmagan. Pauza holati alohida docs commitda.
- Tekshiruv:38 test va browser PASS; checkpoint CI43603055038 success. Pauza oldida worktree toza edi; funksional kod o‘zgartirilmadi.
- To‘siqlar: P3–P8, real import/production tugamagan; yangi blocker yo‘q, foydalanuvchi pauzasi.
- Keyingi qadam: qaytishda joriy branch/PRni tekshirib, Docker DB va dev serverni ishga tushirish; P3 jadval/session/attendance.

## 2026-11-15 — P3 jadval va davomat

- Natija: recurring jadval, sanali dars/roster snapshotlari, collision, sababli kelajak replacement/cancel, makeup havolasi, atomik bulk attendance va optimistic version/audit yaratildi.
- Sabab: foydalanuvchi pauzadan so‘ng davom ettirishni so‘radi; dependency P2 tekshirilgan edi.
- Commit/PR: ushbu qayd vaqtida lokal; yakuniy SHA/PR pastda qayd qilinadi.
- Tekshiruv: 51 PostgreSQL testi, migration drift va lint PASS; Edge admin create → teacher mobile save → admin readback → private projection/403 → weekly schedule PASS. Screenshotlar ko‘rildi; lokal 0002/0003 migration bajarildi. Remote CI kutilmoqda.
- To‘siq: P3 lokal blocker yo‘q; P4 rounding/pause/makeup billing va payroll chekka qoidalari ochiq. Production/real import yo‘q.
- Keyingi qadam: remote PR/CI dalili; P4 hisob siyosati va invoice/payment/refund.

### P3 GitHub dalili

- Kod `dee1e210133215c10fa20d93d3bb8949a6926acf` remote SHA bilan teng. PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/3 ochiq, base codex/p2-academics; merge qilinmagan.
- GitHub Actions run43687779271 completed/success; PostgreSQL test, lint, migration va production configuration tekshiruvlari o‘tdi. Lokal51 test va Edge oqimi dalili yuqorida. 12 asosiy Markdown fayldagi lokal havolalar PASS, broken=0.
- P3 qabul mezonlari shu scope uchun tekshirildi. Keyingi P4; barcha CRM yoki production tugadi deb belgilanmaydi.

## 2026-11-15 — P4 hisob va to‘lovlar

- Natija: tarif/chegirma, admin invoice preview/confirm, immutable snapshot, proratsiya, muddatli muzlatish, signed correction, payment/allocation/credit/refund va append-only DB triggerlari qurildi.
- Sabab: foydalanuvchi “qilamiz” bilan P4ni boshlashni so‘radi; makeup asl oyda bir marta, freeze inclusive kunlari bepul va yakuniy half-upni tasdiqladi.
- Commit/PR: hozir lokal; haqiqiy SHA/PR yakuniy dalilda. P3 base saqlangan.
- Tekshiruv: umumiy71 test PASS, oxirgi2 regressiya bilan billing22 test PASS; migration drift/lint PASS. Edge to‘lov/refund/freeze/reprice/mobile/privacy oqimi PASS; yangi calculation snapshotdan keyin qayta E2E ham PASS; deploy settings PASS. Remote CI hali yo‘q.
- To‘siq: P4 lokal blocker yo‘q; P6 payroll period/refund/credit/teacher almashishi ochiq. Production/real import yo‘q.
- Keyingi: P4 remote CI dalili, so‘ng P5 coin ledger va mukofotlar.

### P4 yakuniy dalil

- Kod `1f7c1173c7ff647b7535ce8f0365635a84542610` remote SHA bilan teng. PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/4 ochiq, base codex/p3-attendance; merge qilinmagan.
- GitHub CI43689115052 completed/success: yakuniy73 test, lint/migration/deploy checks PASS. So‘nggi reprice snapshot bilan Edge E2E qayta PASS. 12 asosiy Markdown lokal havolalari PASS.
- Haqiqiy lokal demo DB reconciliation: receipts450000 − refunds50000 = allocated225000 + credit175000; asl invoice450000/12dars va tuzatishdagi225000/6dars snapshoti saqlangan. Real mijoz ma’lumoti yo‘q.
- P4 qabul mezonlari tekshirildi. Keyingi P5 coin/mukofotlar; P6 payroll savollari hali ochiq.

## 2026-11-15 — P5 coin va mukofotlar

- Natija: coin hamyoni/append-only ledger, kategoriyalar, reward katalogi, award/reversal/adjustment, snapshotli redeem/cancel va guruh/oy reytingi yaratildi. Teacher safe projection va admin-only correction debt saqlanadi.
- Sabab: foydalanuvchi “go”, so‘ng “davom et keyingi qadam” bilan P5ni yakunlab keyingi bosqichga o‘tishni so‘radi.
- Commit/PR: hozir lokal; aniq SHA/PR yakunda.
- Tekshiruv:91 umumiy PostgreSQL testi PASS; qo‘shimcha midnight assignment testi PASS. Lint/drift PASS. Edge admin catalog→teacher mobile/no-lesson award→redeem/cancel→readback/privacy/403 PASS. Mobil screenshot ko‘rildi. Remote CI hali yo‘q.
- To‘siqlar: P5 lokal blocker yo‘q. P6 payrollning eski qarz/avans/refund/teacher almashishi qoidalari D08da tasdiqlandi; real import/production yo‘q.
- Keyingi: P5 remoteCI/qaydlar; keyin P6.

### P5 GitHub dalili

- Kod9a6ae259c0db83651719dd2586aa78c5b6e1e5e9 remote SHA bilan teng. PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/5 ochiq/baseP4.
- GitHub CI43749354768 completed/success; yakuniy92 test, lint/migration/deploy checks PASS. Docker vaqtincha to‘xtaganidan keyin volume saqlanib qayta ishga tushirildi; assignment-midnight regression lokal PASS.
- P5 qabul mezonlari tekshirildi. Foydalanuvchi P6 qoidalarini D08 bo‘yicha tasdiqladi; keyingi P6 report/payroll.

## 2026-11-16 — P6 hisobot va maosh

- Natija: oylik report/CSV/snapshot versiyalari, individual foizlar, manbali payroll ledger/position, actual xarajat/payout/reversal va immutable DB himoyasi yaratildi.
- Sabab: foydalanuvchi keyingi bosqichni so‘radi; D08 davr/credit/refund/teacher split va D09 makeup asl teacherda qolishini tasdiqladi.
- Commit/PR: hozir lokal P6; aniq SHA/PR yakunda. P5 kod9a6ae25 va checkpoint2420a55/PR#5 saqlangan.
- Tekshiruv:110 umumiy PostgreSQL testi PASS; yakuniy reporting19 test PASS, yangi parallel coin-award/payroll FK-lock regressiyasi bilan jami111. Lint/drift/deploy checks PASS. Edge rates→accrual→payout/expense→snapshot/CSV→mobile→teacher403 PASS. DB source/position/line/reversal hamda cash reconciliation PASS.
- To‘siq: P6 lokal blocker yo‘q; remote CI kutilmoqda. P7/P8, staging/performance/restore/real import/production bajarilmagan.
- Keyingi: remote CI, GitHub/Obsidian/Notion session, keyin P7.

### P6 GitHub yakuniy dalili

- Kod `a10610c3327a72ec684aee353dce00b377b6d962` remote SHA bilan teng. PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/6 ochiq/baseP5; merge qilinmagan.
- GitHub CI43751463209 completed/success;111 test, lint/migration/deploy checks PASS. Final Tashkent local render/mobile PASS.12 asosiy Markdown lokal havolalari broken0.
- P5 CI43749354768 ham success, kod9a6ae25/checkpoint2420a55/PR#5. P5/P6 qabul mezonlari tekshirildi; P7/P8 va production/restore hali bajarilgan emas.

## 2026-11-16 — foydalanuvchi so‘ragan yakuniy pauza

- Natija: P1–P6 kod/hujjatlari saqlangan; README/STATUSga PAUSED va P7 qaytish nuqtasi yozildi. Server va loyiha DB to‘xtatildi, volume/config/demo fayllari saqlandi.
- Sabab: foydalanuvchi hamma joyga yozish, GitHubga push qilish va hozircha yakunlashni so‘radi.
- Commit/PR: funksional koda10610c3327a72ec684aee353dce00b377b6d962, checkpoint29276b046e6d7d1f259986ab2491a790cfa39e01; PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/6 ochiq/baseP5, merge qilinmagan. Pauza hujjatlari alohida commitga saqlanadi.
- Tekshiruv: kod CI43751463209 success111 test; checkpoint CI43751671611 ham success. Pauzada funksional kod o‘zgarmadi. 8000 listener0, db Exited0. Lokal ignored dump175678 byte, archive list358 qator va SHA256 manifest; restore NOT RUN. Secret/dump remote hujjatlarga kiritilmaydi.
- To‘siq: foydalanuvchi pauzasi; P7/P8, staging/performance/restore/admin pilot, real import va production ochiq.
- Keyingi: foydalanuvchi qaytgach P7. Notion delivery outboxda readback/ack bilan tekshiriladi.

## 2026-11-17 — P7 va foydalanuvchi UI feedbacki

Pauza foydalanuvchining davom etish ko‘rsatmasi bilan bekor qilingan. Kod `2a1cb9c5f838a74490eb479814275e70d0aaf26e` GitHubga push qilindi, remote SHA teng. Branch `codex/p7-verification`, [draft PR#7](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/7) baseP6; merge qilinmagan.

- UI: yagona desktop yon menyu/mobil menyu, login/dashboard, kurs/xona holati selecti va izohlari, ixcham formalar, ro‘yxat/bo‘sh holat va report pagination. Asl brend saqlandi. Kurs yo‘nalish ekani, teacher/jadval/o‘quvchi guruhga biriktirilishi tushuntirildi.
- Yakuniy lokal115 PostgreSQL testi PASS; lint/drift/deploy checks PASS.9 sahifa1440/390px PASS, viewport overflow yo‘q.1000 o‘quvchi reporti20 sahifaga bo‘linishi va CSVda barcha1000×3 satr qolishi PASS.
- Restore: source saqlanib, yangi restore bazaga to‘liq tiklandi;39 model fingerprinti teng, money/coin/payroll integrity, migrations va sun’iy login PASS. Restore64.779s; production/offsite RTO/RPO dalili emas.
- Lokal HTTPS stage:1000 o‘quvchi/50 guruh/20 teacher/20 parallel, har route120 sample. P95 students202.98ms, billing512.63ms, reports1527.17ms; coin POST+redirect645.13ms — chegaralar PASS. Secure/HttpOnly session, HSTS/nosniff/no-store, CSRF403 va teacher finance/export403 PASS. Oldingi urinishlar FAIL; oxirgi optimizatsiya va DB connection reuse bilan yuqoridagi natija olindi. Muqobil tashqi hosting sinalmagan.
- Host psycopg DLL policy bilan bloklangan; policy o‘zgartirilmadi, Linux Docker runner ishlatildi. Training va benchmark source bazadan izolyatsiyalangan. Mavjud training yozuvlari saqlangan.

**Ochiq:** O02 yordamsiz haqiqiy admin mashqini foydalanuvchi o‘zi bajaradi; hali PASS emas. P7 yopilmadi. P8/production/real import boshlanmagan; hosting/domain/offsite backup/pilot qarorlari ochiq. Keyingi qadam: http://127.0.0.1:8001/ da [admin mashqi](ADMIN_PRACTICE.md), feedbackni tuzatish va P7 gate ko‘rigi. Login ignored lokal faylda; hujjatlarga credential kiritilmaydi. Batafsil [P7 dalil](P7_VERIFICATION.md).

Quyidagi qaydlar tarixiy.

- Sabab: foydalanuvchi kurs yaratish/holat va umumiy UI noaniqligini ko‘rsatdi, davom etish va uch joyga saqlashni so‘radi.

### P7 remote tekshiruv

GitHub CI44076352628 completed/success, commit eaed4c7612ffdcc322ab6d4468889585af768bf8: `Ran 115 tests in 16.975s`; lint/migrations/production static/deploy checks PASS.

PR#7 draft, O02 inson mashqi pending.

## 2026-11-17 — o‘qituvchi profil/kabinet ko‘rinishi

- Natija: shaxsiy profil, teacher dashboarddagi bugungi darslar, guruhdagi yaqin dars/o‘quvchilar, Bugun/Barcha darslar filtri va coin formasi yangilandi. Alohida sun’iy teacher preview va ssenariy qo‘shildi.
- Sabab: foydalanuvchi teacher tarafining qanday ishlashini ham ko‘rib bilishni so‘radi.
- Commit/PR: kod99d83a4, codex/p7-verification, draft PR#7 baseP6; push bajarildi, merge yo‘q.
- Tekshiruv:116 PostgreSQL testi, lint va training ledger integrity39 model PASS. Teacher6 sahifa1440/390; bugungi attendance save/readback, kecha/ertaga read-only, coin5+history, finance/staff403, foreign group/student/lesson404 va private field/overflow yo‘qligi PASS. Privacy regressionidagi explicit safe projection ro‘yxati yangi yaqin-dars maydonlari uchun yangilandi.
- To‘siqlar: O02 haqiqiy admin mashqi PENDING; teacher avtomatik demo uni yopmaydi. Production/real import boshlanmagan.
- Keyingi qadam: foydalanuvchi training saytida preview-teacher bilan profil/guruh/dars/coinni ko‘radi; feedback, remote CI va P7 gate ko‘rigi. Credentiallar faqat ignored lokal faylda, mavjud admin yozuvlari reset qilinmadi.

Teacher kod99d83a4e891c2dc8e37627e07fb8e37ba131c75a: GitHub CI44078939307 completed/success;116 test, lint/migration/static/deploy checks PASS.

## 2026-11-17 — PAUSED, foydalanuvchi vaqtincha to‘xtatdi

Kritik tekshiruv davomida ish to‘xtatildi. Yangi test yoki tuzatish davom ettirilmaydi. Training/stage va loyiha PostgreSQL konteynerlari to‘xtatildi; volume, bazalar va lokal credentiallar saqlangan.

Qilingan, lekin audit to‘liq yopilmagan: guruhsiz o‘quvchi avansini qidirish; teacher dars scopeida guruh sanalari; querystringni saqlovchi pagination; kurs→guruh narxi va guruh→jadval prefill; aniq form/CSRF xabarlari; mobil uzun matn va kontrast; billing ro‘yxati jadvallari.119 test PASS; keyingi CSRF matni asserti1 test PASS. Brauzer read-only crawl: superadmin110/admin110/teacher15 sahifa, HTTP/label/overflow muammosi topilmadi (depth3/cap110, exhaustive audit emas).

**Qolgan ish:** `scripts/verify_ux_fixes.py` yakuniy qayta tekshiruvi PASS emas: ASCII konsol xabarini tuzatishda selectorlar ham `Keyingi ->`ga aylangan, UI esa `Keyingi →`; resume avval selectorlarni to‘g‘rilaydi. Oldingi urinish assertionsdan o‘tib konsol Unicode printida yiqilgan. Yangi yuklama sinovi hali boshlanmagan. Oxirgi kod uchun remote CI tekshirilmagan. O02 haqiqiy admin mashqi PENDING, P7 yopilmadi.

Davom: shu branch `codex/p7-verification`, mavjud draft PR#7 https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/7. Resume Docker db/training/stage start, yuqoridagi test selector, yakuniy UX/teacher regression, performance va CI; so‘ng audit xulosasi. Pause uchun yangi DB dump olinmadi; Docker volume backup o‘rnini bosmaydi. Oldingi restore dalili tarixiy P7 hujjatida.

Sabab: foydalanuvchi hamma ishni vaqtincha to‘xtatishni so‘radi.

## 2026-11-18 — kritik tekshiruv davom ettirildi

- Natija: ochiq UX selector tuzatildi; kurs/guruh/jadval, error/CSRF, pagination va320px stress PASS. Reportdagi read-only authorization account rowini write-lock qilishi topilib tuzatildi, parallel regression qo‘shildi.
- Sabab: foydalanuvchi pauzadan so‘ng kelgan joydan davom etishni so‘radi; avvalgi kritik ko‘rikning tekshiruvlari ochiq edi.
- Commit/PR: selector d7886ee05d109e1acba86f379235551c5973987f; report9c5b3fa682bf88c40e3cd5523068b5fee8539345, GitHub push; draft PR#7 baseP6, merge yo‘q.
- Tekshiruv:120 PostgreSQL testi25.425s PASS; lint/drift/deploy PASS. UX targeted, admin9/teacher6 responsive, attendance/coin/403/404 PASS. Read-only crawl superadmin110/admin110/teacher16, HTTP/label/overflow topilmadi (cap110/depth3). Training integrity39 model PASS.
- Yuklama: oxirgi4×5 lokal HTTPS20 parallel,1000/50/20 fixture,120sample/route; p95 students392.39ms,billing724.57ms,reports1674.31ms,coin POST+redirect692.94ms PASS. Oldingi4×5 va6×4 urinishlar FAIL edi; threshold o‘zgarmadi, sabab/correction CRITICAL_REVIEWda.
- To‘siqlar: O02 haqiqiy inson admin mashqi PENDING; texnik sinovlar uni almashtirmaydi. P7 yopilmadi. P8/production/real import boshlanmagan. Remote CI44245651490 completed/success, report kod9c5b3fa682bf88c40e3cd5523068b5fee8539345;120 test va lint/migration/static/deploy tekshiruvlari PASS. Selector CI44244633011 ham success/119 test.
- Keyingi qadam: mavjud training8001 da admin mustaqil mashqi va feedback, keyin P7 gate ko‘rigi. Oldingi ma’lumot/credentiallar saqlangan; teacher demo18-noyabrga mos. Sessiya capture/delivery holati Obsidian outboxda.

## 2026-11-18 — D10 parol minimumi

2026-11-18 D10: foydalanuvchi so‘rovi bilan parol minimumi8 belgi qilindi; staff/reset forma yordam matni mos. Accounts17 test va lint PASS; yaratish/reset/change8 qabul,7 rad. Kod 847771b99dfa86741a559f61ad5da7d1eaa018d1 push, mavjud draft PR#7. To‘liq yangi CI natijasi hali tekshirilmagan.
Sabab: foydalanuvchi admin mashqining3-qadamida12 belgini qiyin deb8 ni tanladi. Training/stage image yangilandi, ma’lumot/parollar reset qilinmadi. Keyingi: foydalanuvchi o‘qituvchi yaratishni davom ettiradi. O02 yo‘riqnoma bilan mashq davomida, P7 yopilmagan.

## 2026-11-18 — guruh workspace va responsive UX

- Natija: current teacher/student ko‘rinishi,3 bosqichli onboarding,3 ish bo‘limi va alohida tarix/settings. Student yaratishdan shu guruhga qaytish, date preview, grouping va mobil yaxshilanishlar.
- Sabab: foydalanuvchi guruhi screenshotida teacher yo‘q paytda jadval CTA va tarixlar chalkashligini bildirdi, tuzatishni boshlashni so‘radi.
- Commit/PR: d4b29c062ee2413639685bcd26a5c2cf33a8dbec push, draft PR#7 baseP6. Branch codex/p7-verification; merge yo‘q.
- Tekshiruv:124 umumiy PostgreSQL testi va keyingi draft/arxiv asserts bilan academics42 PASS; lint/drift/deploy PASS. Group E2E teacher→new student roundtrip→enrollment→schedule,4 states×4 viewport/date/settings/JS/overflow PASS. UX targeted+admin9+teacher6 regression PASS. History row count va teacher403 tests PASS.
- To‘siq: O02 yordamsiz real admin mashqi pending, user hozir qo‘llanma bilan sinayapti; P7/P8 production va real import yakunlangan deb belgilanmaydi. Native sana ko‘rinishi brauzerga bog‘liq, yonida aniq sana preview bor.
- Keyingi: user mavjud guruhni refresh qilib teacher tanlashdan davom etadi, qolgan real feedback va P7 gate ko‘rigi. Runtime refresh bazani reset qilmadi. Remote CI natijasi keyin qayd etiladi.

Remote CI44262011563 completed/success, kod d4b29c062ee2413639685bcd26a5c2cf33a8dbec:124 test, lint/migration/static/deploy PASS. Training integrity39 model PASS.

## 2026-11-18 — D11 ota-ona kontakti

User talabi: ota yoki ona telefoni va kontakt egasining ism-familiyasi majburiy; shu ma’lumot o‘z guruhidagi teacherga ham oddiy matn ko‘rinadi. Qo‘ng‘iroq tugmasi yo‘q. Student o‘z telefoni/izohi/finance va begona contactlar teacherga ochilmaydi.

Migration0005 main/training/benchga qo‘llandi. Eski kontaktlar/yozuvlar saqlandi, fake backfill qilinmadi; legacy yetishmayotgan kontakt yangi enrollmentdan oldin to‘ldiriladi. Admin uchun completion/edit→guruhga qaytish yo‘li bor. Teacherga legacy freeform noto‘g‘ri raqam qiymati uzatilmaydi. [D11 dalil](PARENT_CONTACTS.md).

Kod2b2f4d5984e016619657d5eb5f00520ae8dd9f15 va03164d76ed6d86a5f1b39a9201fdd688ba5f0517 push; mavjud draft PR#7 baseP6.127 lokal test16.856s, lint/drift/deploy PASS. Parent-contact browser va group E2E responsive regression PASS; integrity39 model PASS. CI2b2f4d5 success (126 test), oxirgi03164d7 CI hali tekshirilmoqda. Migratsiyadan oldin training dump olindi; bu arxiv restore qilinmagan. O02 user guided mashq davomida, P7 yordamsiz qabul mezoni pending.

Sabab: user bog‘lanish uchun kontakt majburiyligini, teacher ham ko‘rishini va qo‘ng‘iroq tugmasi kerak emasligini tasdiqladi. Keyingi: user student formasini refresh qilib guardian ma’lumotlari bilan biriktirishni davom ettiradi; O02 guided mashq feedback.

Remote CI44265526341 completed/success, kod03164d76ed6d86a5f1b39a9201fdd688ba5f0517:127 test, lint/migration/static/deploy PASS.


## Haftalik jadval — 2026-11-18

Sabab: user bir kunli dropdown va oxirgi sana noaniqligini ko‘rsatdi.

2026-11-18 — Haftalik jadvalda bir nechta kun: checkboxlar, Dush/Chor/Jum va Sesh/Pay/Shan tanlovlari, inclusive oxirgi sana izohi va darslar soni preview. Bir kun band bo‘lsa barcha tanlangan kunlar atomik rollback; eski jadval almashtirish bir hafta kuni uchun qoladi. Guruh oxirgi sanada yopilmaydi. Training/stage yangilandi, mavjud user ma’lumotlari saqlandi. 130 PostgreSQL testi21.450s, lint/drift/deploy va synthetic group E2E/6 dars/320-390-768-1440/JS/overflow PASS. Migration kerak emas. O02 guided mashq davomida, yordamsiz acceptance pending; P7 yopilmadi. Keyingi: user formani refresh qilib uch kunni belgilaydi, sana oralig‘i va vaqtni tekshirib saqlaydi. Kod 1f3212650002fff35f5acefd09a6c0f9a10d5d1a push; GitHub CI44284810693 completed/success; PR https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/7 draft/baseP6.


## 2026-11-18 — Teacher workspace

Sabab: user reference rasmdagi bir joyda davomat/coin qulayligini Sarhadga moslashni so‘radi.

Teacher guruh ekranida o‘z guruhlari orasida almashish, bugungi dars tanlash, har o‘quvchi yonida davomat/coin qoldig‘i/bugun teacher bergan coin va inline award bor. Parent kontakt ochiladigan oddiy matn, tel tugmasi yo‘q. Coin AJAX faqat coin qismini yangilaydi, saqlanmagan davomat tanlovi yo‘qolmaydi; no-JS oddiy POST fallback bor. Har ikki yozish mavjud transaction/audit/idempotency/authorization servislaridan foydalanadi. Coin dars sanasiga bog‘lanmagan. Tarix alohida ko‘rish uchun mavjud; finance/payroll chiqmaydi.

133 PostgreSQL testi20.241s PASS; lint/drift/deploy PASS. Teacher workspace inline attendance/coin3/history/unsaved attendance preservation, parent contact va 320/390/768/1440 layout PASS; teacher6 sahifa regression va parent contacts regression PASS. Faqat synthetic training yozuvlari. Migration yo‘q. Training/stage yangilandi. Kod5820dbb1027ee4258eca65f905adfafb09659c44 push, mavjud draft PR#7/baseP6; CI44287710472 completed/success. Blocker: O02 yordamsiz mashq pending. Keyingi: user teacher ekranini tekshiradi.


## 2026-11-18 — Management daily group

Sabab: user admin/superadminni ham kundalik oqimga moslash va complexlikdan qochishni so‘radi.

Admin va superadmin guruhida Davomat va coin asosiy bo‘limi: bugungi dars tanlash, yo‘qlama, har o‘quvchi hamyoni va inline coin. Uchta tab saqlandi; student edit/coin correction ochiladigan Tahrirlashda, tarif va enrollment yakunlash O‘quvchilarni boshqarishda. Guruh sozlamalari/jadval/tarix avvalgi vakolatlari bilan saqlandi. Bo‘sh coin kategoriyasi yashirildi. Shared kundalik template teacher bilan bir xil oqimni beradi, ammo management endpoint teacherga GET/POST403. Admin davomat sababi majburiy; oldingi darsni sababli tahrirlash mavjud audited endpoint orqali. Coin transaction/audit/idempotency saqlandi, AJAX saqlanmagan yo‘qlamani yo‘qotmaydi.

136 PostgreSQL testi22.140s, lint/drift/deploy PASS. Admin/superadmin attendance sababli save, missing reason400, coin idempotent replay, wrong-group/future/inactive/teacher deny va past correction regression PASS. Management browser inline attendance/coin/unsaved choices/edit-tariff-history, superadmin page va 320/390/768/1440 expanded controls PASS; group setup E2E4 states x4 viewports va teacher workspace regression PASS. Synthetic training only. Training/stage yangilandi, migration yo‘q. Mavjud draft PR#7/baseP6, kod ec4f633f36f5d59fa4f0c5208ec3ba348bcc3aab push; CI44290002180 completed/success. Blocker O02 yordamsiz mashq pending. Keyingi: user admin guruh ekranidan davom etadi.


## 2026-11-18 — user-requested main merge

Sabab: user main ga merge qilishni aniq so‘radi.

Foydalanuvchining aniq so‘rovi bilan barcha accumulated P1–P7 kodlari PR#7 orqali main ga merge qilindi. Merge9c17641be9daabfb12b986e119bbd074b0c99a8f, sourcec99d5db4dac0f74d53bfc041eddd9b82c9c5d9c4. Oddiy merge commit ishlatildi:41 source commit/author tarixi saqlandi. PR#1 GitHub tomonidan merged deb yopildi; PR#2–6 superseded sifatida yopildi, har birining head ancestry main ichida tekshirildi. Lokal branch endi main. Branchlar o‘chirilmagan.

Source head CI44290273462 completed/success; avvalgi136 test va management/teacher/group responsive E2E PASS. Merge natijasi API merged=true va origin/main SHA bilan tekshirildi. Main merge CI44295221281 push completed/success; checkpointcc4ccb50ed8192a4ab4a3b7c66cfa955d16a896c CI44295382307 push completed/success. Merge production deploy yoki O02/P7 completion emas. Blocker: O02 yordamsiz acceptance pending, P7 yopilmadi. Keyingi: main da takomillashtirishni davom ettirish.

## 2026-11-18 — teacher kundalik qulayligi

O‘qituvchi guruhlari kartasida bugungi dars, xona va o‘quvchilar soni; kundalik ekranda katta davomat tugmalari, Barchasi keldi, qidiruv, belgilanganlar soni va coin 1/5/10 tez tanlovi qo‘shildi.

Sabab: foydalanuvchi reference qulayligi asosida mustaqil Sarhad dizaynini so‘radi. No-JS select/POST, sabab, idempotency va server authorization saqlandi; moliya projectionga qo‘shilmadi.

Commit: ce2687de26f63cbad17293feb1c4f22e56f25826; codex/teacher-workspace-ux, lokal commit, yangi PR yo‘q.

Tekshiruv: 136 PostgreSQL testi 21.403s PASS; ruff va diff check PASS. Teacher workspace va teacher6 sahifa Edge E2E PASS: 320/390/768/1440, coin saqlashda yo‘qlama tanlovi saqlanadi, bugun save, kecha/ertaga read-only, finance403/begona404. Mobil screenshot ko‘rib chiqildi. Faqat sun’iy training.

To‘siq: O02/P7 hali pending; production/real import yo‘q. Windows psycopg DLL policy sabab backend testlari Dockerda bajarildi. Remote push/PR/CI bu sessiyada bajarilmadi.

Keyingi: Training http://127.0.0.1:8001/ da teacher guruhlaridan yangilangan oqimni ko‘rish va feedback; O02 mustaqil admin mashqi.


## 2026-11-18 — teacher oylik davomat jurnali

Teacher guruhi oy sanalari ustunli jurnalga o‘tkazildi: ism ostida doimiy ota-ona kontakti, yashil/qizil davomat tugmalari va bitta satrda bugungi/jami coin hamda miqdor-sabab bilan inline award.

Sabab: user reference rasmini aniqlashtirib, sana ustunlari, ochiq raqam va coins bir satrda bo‘lishini so‘radi. Dizayn Sarhad brendi bilan mustaqil. Teacher faqat Toshkent bugungi dars rosteri katagini saqlaydi; server ChoiceField + mavjud authorization/transaction/version/audit servisi ishlaydi. Boshqa sanalar o‘qish uchun. Coin idempotency, scope va sabab saqlandi.

Commit: 9737729abf74552cd1026e7d0e79fd1fe7263530; codex/teacher-workspace-ux, lokal commit; yangi PR yo‘q.

Tekshiruv: 138 PostgreSQL testi 20.474s PASS; ruff/diff check PASS. Edge register E2E: cell autosave/readback, bugungi/jami coin +3, kontakt ochiq, eski oy read-only va coin mavjud, foreign404, 320/390/768/1440 ichki scroll va sahifada overflow yo‘q. Teacher6 sahifa va admin/superadmin regression PASS. Desktop/mobile screenshot ko‘rib chiqildi. Faqat sun’iy training.

To‘siq: O02/P7 pending; production/real import yo‘q. Faqat training yangilandi; stage o‘zgarmadi. Remote push/PR/CI bajarilmadi.

Keyingi: User teacher guruh ekranini refresh qilib oylik jurnal/davomat/coin oqimiga feedback beradi; O02 mustaqil admin mashqi hali qolgan.


## 2026-11-18 — sababsiz coin berish

Coin berishda sabab maydoni va majburiyligi olib tashlandi; teacher faqat miqdor bilan award qiladi.

Sabab: user aniq tuzatishi. Award formda sabab yo‘q; service bo‘sh sababni qabul qiladi, muallif/vaqt/miqdor/audit/idempotency saqlanadi. Reversal va moliyaviy tuzatish sabablari o‘z talablarida qoladi.

Commit: e1b4144d12354b0bc2fdf25218b43e4a6f0ab992 (lokal), codex/teacher-workspace-ux; yangi PR/push yo‘q.

Tekshiruv: 138 PostgreSQL testi 20.667s PASS; yakuniy 27 coin/workspace testi 3.158s PASS; register va teacher6 Edge E2E PASS, sababsiz award va idempotent replay tekshirildi; lint/diff PASS.

To‘siq: O02/P7 pending, production yo‘q. Keyingi: teacher sahifasini refresh qilib miqdor bilan coin beradi.

## 2026-11-19 — ishlar ko‘rigi

- Natija. Coin sahifasidagi yo‘riqnoma va mustaqil admin mashqi amaldagi formaga va oylik jurnalga moslandi.
- Sabab. Eski matn sabab kiritish va jurnal qo‘llamaydigan «Kechikdi» amalini ko‘rsatgan.
- Commit. `975912e910ce791175a23230f8e57d9a1c8633bf`, lokal `codex/teacher-workspace-ux`.
- Tekshiruv. Training login HTTP 200, diff check PASS. Umumiy test bazasi to‘qnashuvidan keyin unikal PostgreSQL bazasida 138 test PASS.
- Ochiq. O02 real foydalanuvchi mashqi va tashqi staging. Keyingi qadam — ADMIN_PRACTICE.md bo‘yicha sun’iy training mashqi.


## 2026-11-19 — baza va sanalar auditi

Uch lokal bazada sana/schema/ledger read-only auditi PASS; jurnal sanalari DB bilan aynan mos; source backup39 jadval bilan yangi bazaga tiklandi. Production blockers aniqlandi va sinov muhiti banneri qo‘shildi.

Sabab: user real foydalanish uchun baza va sanalarni to‘liq tekshirishni so‘radi. Batafsil docs/DATABASE_AUDIT.md.

Commit: e87eca9be969b9732e5cf11535baa782bfb3cef2, lokal codex/teacher-workspace-ux; PR/push yo‘q.

Tekshiruv: 138 PostgreSQL testi30.934s; accounts/workspace25; register4 viewport; DB/UI4 sana teng; uch bazada integrity/migration/constraint PASS; source restore39 model, login/migration PASS25.945s; deploy/lint/drift PASS.

To‘siq: Productionga tayyor emas: runtime superuser, training/source DEBUG, offsite avtomatik backup yo‘q, bo‘sh kontaktlar, real import va O02/P7/P8 pending. Stage eski image bilan bench; yangilanmadi.

Keyingi: Production uchun cheklangan runtime rol/config, hosting/backup qarorlari, real jadval/o‘quvchilar va kontaktlarni tayyorlash; O02 acceptance. Training bazasini production deb ishlatmaslik.


## 2026-11-19 — Suriladigan oylik teacher jurnali

Teacher jurnali ixchamlashtirildi. Oy darslari ustunlari ikki tomonga suriladi, keng ekranda ism va coin qismi joyida qoladi. Eski roster tarixi saqlanadi.

Foydalanuvchi oylik sanalar real jadvalga mos chiqishini va Modme misolidagi surish qulayligini Sarhad UI uchun so‘radi.

139 PostgreSQL testi PASS. Edge 320/390/768/1440 va 1100 px oqimlari, ikki tomonga surish, sana ustunlari faqat seshanba/payshanba/shanba, kelasi oy read-only, sababsiz coin PASS. Training ledger 39 jadval PASS. Demo darslari oylar bo‘yicha 5, 14 va 8, amaldagi jadval servisi orqali.

Real import va production hali ochiq. Eski demo qisqa jadval bilan saqlandi. Yangi haftalik namuna faqat trainingga qo‘shildi.

preview-teacher hisobida Jurnal sinovi guruhini ochib keyingi oy ustunlarini ko‘rib chiqish. Shu bo‘limdagi fikrlar yopilgach keyingi modulga o‘tish.

061d8ae86fbe08362caca522940b909974fac1b4 lokal. Yangi PR yo‘q.



## 2026-11-19 — Modme kuzatuvi va Sarhad LC jurnal navigatsiyasi

- Sabab — Foydalanuvchi Modme kabinetidagi ish oqimlarini faqat kuzatish hamda Sarhad LC o‘zgarishlarini bitta ro‘yxatda ketma-ket yuritishni so‘radi.
- Natija va tekshiruv — Bosh sahifadan jurnalga havola, bugungi dars ustuniga o‘tish va guruh coin reytingi havolasi kiritildi. 140 PostgreSQL testi, Ruff, JS sintaksisi va Edge 320/390/768/1100/1440 px sinovlari o‘tdi. Lokal training yangilandi. [O‘zgarishlar ro‘yxati](MODME_IMPROVEMENTS.md).
- Commit va PR — 0d341dd04a0ccfe251eb33378914b9e23fb9bad9 lokal, codex/teacher-workspace-ux. Yangi PR yo‘q.
- Ochiq — Modme admin, o‘quvchilarni boshqarish, to‘lov va hisobot oqimlari kuzatilmadi. Sarhad LC O02, real import va production ochiq.
- Keyingi qadam — Vakolatli kabinetda boshqaruv oqimlarini faqat ko‘rib chiqish va topilmalarni docs/MODME_IMPROVEMENTS.md dagi ro‘yxatga qo‘shish.


## 2026-11-19 — Front G 3 kuzatuvi, bevosita davomat tanlovi va guruh oyi

- Sabab — Foydalanuvchi Modme chap menyusidagi Front G 3 guruhini batafsil o‘rganib, Sarhad yaxshilanishlarini bitta hujjatda ketma-ket yuritishni so‘radi.
- Natija va tekshiruv — Modme jurnali, baholar, materiallar va imtihonlar faqat ko‘rib chiqildi. Sarhad’da Keldi, Kelmadi va belgini olib tashlash amallari, guruhlar orasida oy saqlanishi qo‘shildi. 140 PostgreSQL testi, Ruff, JS sintaksisi va Edge 320/390/768/1440 px sinovlari o‘tdi. Lokal training yangilandi. [O‘zgarishlar ro‘yxati](MODME_IMPROVEMENTS.md).
- Commit va PR — a894e760fbe13b92ec673d8c646bbc6dce6e5671 lokal, codex/teacher-workspace-ux. Yangi PR yo‘q.
- Ochiq — Baholar, materiallar va imtihonlar uchun Sarhad talablari belgilanmagan. Modme admin, to‘lov va hisobot oqimlari kuzatilmadi. Sarhad O02, real import va production ochiq.
- Keyingi qadam — Keyingi kuzatuv topilmalarini docs/MODME_IMPROVEMENTS.md hujjatida davom ettirish.


## 2026-11-19 — To‘rtta Modme guruhi solishtirildi va Sarhad menyusiga guruh havolalari qo‘shildi

- Sabab — O‘qituvchi kabinetidagi biriktirilgan guruhlar oqimini o‘rganib, foydali qulayliklarni Sarhad’da ketma-ket qo‘llash.
- Natija va tekshiruv — Sarhad desktop va mobil menyusidan faol biriktirilgan guruh jurnali bir bosishda ochiladi. Joriy guruh ajratiladi va tanlangan oy saqlanadi. 140 PostgreSQL testi, Ruff, git diff va Edge desktop/mobil sinovi o‘tdi. Begona guruh havolasi chiqmaydi va jurnaliga 404 qaytadi. Lokal training yangilandi. [O‘zgarishlar ro‘yxati](MODME_IMPROVEMENTS.md).
- Commit va PR — b6c6862b5d09b4c17e54308757d433a397e22d7f lokal, codex/teacher-workspace-ux. Yangi PR yo‘q.
- Ochiq — Dars mavzulari, baholar, materiallar va imtihonlar uchun Sarhad talablari ochiq. Modme admin, to‘lov va hisobot oqimlari kuzatilmadi.
- Keyingi qadam — Yangi topilmalar va tasdiqlangan talablarni docs/MODME_IMPROVEMENTS.md ro‘yxatida ketma-ket davom ettirish.


## 2026-11-19 — Dars mavzulari, baholar, materiallar va imtihonlar Sarhad’ga qo‘shildi

- Sabab — Foydalanuvchi Modme o‘qituvchi kabinetida kuzatilgan qolgan funksiyalarni ham qo‘llash va saqlashni so‘radi.
- Natija va tekshiruv — Yagona ro‘yxatdagi 7–10-bandlar bajarildi. 143 PostgreSQL testi, Ruff, migratsiya drift, Edge 320/390/768/1440 px va jurnal/coin regressiya tekshiruvlari o‘tdi. 0006 migratsiyasi alohida training bazasida qo‘llandi. [O‘zgarishlar ro‘yxati](MODME_IMPROVEMENTS.md).
- Commit va PR — 158c0616c2056d2307704fdbc0f155ce21301114 lokal, codex/teacher-workspace-ux. Yangi PR yo‘q.
- Ochiq — Modme boshqaruv kabineti kuzatilmadi. Sarhad O02, real import va production ochiq.
- Keyingi qadam — Training guruhida mavzu, baho, havola va imtihon oqimlarini amaliy ko‘rib chiqish.


## 2026-11-19 — Modme asosidagi 1–10-bandlar GitHub main va asosiy lokal bazaga qo‘llandi

- Sabab — Foydalanuvchi tayyor o‘zgarishlarni Sarhad LC’ning asosiy loyihasiga qo‘shishni so‘radi.
- Natija va tekshiruv — PR CI 44537612999 o‘tdi. Lokal main GitHub merge bilan teng. Asosiy lokal baza zaxirasi yangi bazaga tiklanib, 0006 migratsiyasi va yaxlitlik tekshiruvi o‘tdi. So‘ng asosiy lokal bazaga 0006 qo‘llandi, migrate check va yaxlitlik o‘tdi. Localhost 8000 da Edge teacher kirishi, jurnal va to‘rtta o‘quv bo‘limi 390/1440 px da ishladi. Teacher moliya/hisobot uchun 403 oldi. [O‘zgarishlar ro‘yxati](MODME_IMPROVEMENTS.md).
- Commit va PR — b2e2057e41336522ea81bccf553950e26012aa55, https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/8, merged.
- Ochiq — Modme boshqaruv kabineti kuzatilmagan. Production, real import va O02 ochiq.
- Keyingi qadam — Asosiy lokal muhitda yangilangan jurnalni qabul qilish va O02 admin mashqini davom ettirish.


## 2026-11-20 — O02 mashqiga tayyorgarlik

- Sabab — Modme asosidagi relizdan keyin P7 qabul mashqidan davom etish.
- Natija — Training ishga tushdi. Qo‘llanmada takroriy urinish nomlari, majburiy maydonlar va hisobotdagi farq tekshiruvi aniqlandi.
- Tekshiruv — 2241e8b kodi bilan 143 PostgreSQL testi o‘tdi. Edge guruh, teacher jurnal va admin/superadmin oqimlari o‘tdi. O02 hisob-kitobidagi qarz 50 000, coin 100, qoldiq 1, maosh qoldig‘i 20 000 va pul harakati farqi +290 000. Snapshot va CSV mos. Hisob-kitob sinovi rollback qilindi.
- Ochiq — Yordamsiz inson admin mashqi, Modme boshqaruv kabineti, haqiqiy import va production.
- Keyingi qadam — Trainingda mustaqil O02 mashqi natijasini qayd qilish.


## 2026-11-20 — Modme xona jadvali kuzatildi va Sarhad’da sana/xona filtrlari qo‘shildi

- Sabab — Modme kabinetiga qayta kirilgach ko‘rinadigan jadval ish oqimidan davom etish.
- Dalil — 144 PostgreSQL testi, Ruff, migratsiya drift va Edge admin/teacher 320/390/768/1440 px sinovlari o‘tdi. Training yangilandi. O‘qituvchiga begona xona yoki dars chiqmasligi tekshirildi.
- Commit va PR — 1fceb6583b838840601bf89cd204fe58a08e6e03, main. Yangi PR yo‘q.
- Ochiq — Ochiq Modme hisobida boshqaruv, to‘lov va hisobot bo‘limlari ko‘rinmadi. O02 mustaqil admin mashqi ochiq.
- Keyingi qadam — Boshqaruv bo‘limlari vakolatli kabinetda ochilganda faqat kuzatuvni davom ettirish. Sarhad O02 natijasini qayd qilish.


## 2026-11-20 — Davomat Keldi va Kelmadi holatlariga ixchamlashtirildi, dars mavzulari olib tashlandi

- Sabab — Foydalanuvchi Sarhad SRM jurnalida dars mavzusi o‘rniga davomat nazoratiga e’tibor berishni so‘radi.
- Tekshiruv — 146 PostgreSQL testi, Ruff, JS sintaksisi, migratsiya drift va Edge teacher/admin/superadmin oqimlari o‘tdi. 320/390/768/1440 px. Eski Kechikdi va Sababli yozuvlari ko‘rinishda Keldi va Kelmadi hisobida, asl tarix saqlandi. Asosiy lokal va training tayyor.
- Commit va PR — 90cae7dac3fdf9a5d964a88ac4a3e09152ed6ee4 main. Yangi PR yo‘q.
- Ochiq — O02 mustaqil admin mashqi ochiq.
- Keyingi qadam — Yangilangan ikki holatli jurnal bilan O02 mustaqil admin mashqi natijasini qayd qilish.


## 2026-11-20 — Sarhad LC amaldagi arxitekturasi Markdown hujjatiga jamlandi

- Sabab — Foydalanuvchi keyin o‘zi takomillashtirishi uchun to‘liq tahrirlanadigan arxitektura faylini so‘radi.
- Tekshiruv — docs/ARCHITECTURE_CURRENT.md kodning fc4a5c7 holatidan yozildi. 50 havola, 37 domen modeli, 9 bo‘lim, 2 diagramma bloki, README havolasi va Git diff tekshirildi. 8000 va 8001 readiness tayyor.
- Commit va PR — 0d394c57cf3ad37348a2f5a53eeb9205d3a52a73 lokal main. Yangi PR yo‘q.
- Ochiq — Arxitektura hujjati uchun to‘siq bo‘lmadi. O02, tashqi production va haqiqiy import ochiq.
- Keyingi qadam — Hujjatning ochiq qarorlar bo‘limi orqali takomillashtirish taklifini amaldagi ish oqimi va qabul ssenariysiga bog‘lash.


## 2026-11-20 — Sarhad arxitekturasi tanqidiy tekshirildi va kelgusi davomat ro‘yxati tuzatildi

- Sabab — Foydalanuvchi taqdim etgan Markdown hujjatini kod bilan solishtirib, tasdiqlangan kamchilikni loyihaga tatbiq qilishni so‘radi.
- Tekshiruv — 148 PostgreSQL testi, Ruff, migratsiya drift, 53 Markdown havolasi va 37 model nomi tekshirildi. Asosiy bazada kelgusi roster drift 0. Trainingda 3 o‘quvchi satri qo‘shildi, qayta tekshiruv drift 0. Asosiy va training readiness tayyor.
- Commit va PR — 17bc131cf9badf5deb5635aa5ace7a094dce3341 lokal main. Yangi PR yo‘q.
- Ochiq — Bugungi darsga kech biriktirish, teacher almashishi siyosati, production vakolatlari va O02 ochiq.
- Keyingi qadam — Arxitektura hujjatining 9-bo‘limidagi ochiq qarorlarni amaliy foydalanish natijasiga qarab baholash.


## 2026-11-20 — Kelgusi dars ro‘yxati tuzatishi GitHub main tarmog‘ida

- Natija — Kelgusi dars ro‘yxati tuzatishi va arxitektura hujjati GitHub main tarmog‘iga chiqdi
- Sabab — Foydalanuvchi tasdiqlangan lokal o‘zgarishlarni tatbiq qilishni so‘radi.
- Tekshiruv — GitHub main SHA lokal SHA bilan teng. Asosiy va training muhitlari readiness ready qaytardi. Ikkala konteynerdagi academics/services.py SHA256 ishchi nusxaga teng. Shu kod uchun oldingi 148 PostgreSQL testi o‘tgan.
- Commit va PR — 850ff28c9956b66af73c616525be7c6c333d04bd GitHub main. Kod 17bc131. Yangi PR yo‘q.
- Ochiq — Production muhiti ochiq. Bugungi darsga kech biriktirish, teacher almashishi va O02 alohida qarorlar.
- Keyingi qadam — Kelgusi darslar rosteri bilan O02 amaliy natijasini qayd qilish.


## 2026-11-20 — Kelgusi dars jurnalining lokal namoyishi bajarildi

- Sabab — Foydalanuvchi Sarhad’ni lokal holatda ishlatib ko‘rsatishni so‘radi.
- Tekshiruv — Trainingdagi sun’iy guruhda uchta dars avval yaratildi. Keyin biriktirilgan o‘quvchi 21 va 22 noyabr darslariga tushdi, 20 noyabr katagi bo‘sh qoldi. Brauzerda Kelmadi → Keldi saqlandi va sahifa qayta ochilganda Keldi turdi.
- Commit va PR — Namoyish qilingan kod df8852f GitHub main. Ilova kodi o‘zgarmadi.
- Ochiq — Lokal namoyishda to‘siq bo‘lmadi. O02 mustaqil admin mashqi va production ochiq.
- Keyingi qadam — Ochiq training jurnalida foydalanuvchi natijani ko‘rib chiqadi.


## 2026-11-20 — To‘liq oylik jurnal va shu kuni davomatni bekor qilish qo‘shildi

- Sabab — Foydalanuvchi barcha kalendar kunlari, tarixiy davomat, gorizontal surish va rangli belgi bo‘yicha tuzatish so‘radi.
- Tekshiruv — 150 PostgreSQL testi, Ruff, JS, migratsiya drift va Edge 320/390/768/1440 px sinovlari o‘tdi. Fevral 28/29, to‘liq oy, Seshanba/Payshanba/Shanba darslari, o‘tgan kun yozuviga cheklov, hover/fokus va sensor bekor qilish tekshirildi. Ikkala lokal muhit readiness tayyor.
- Commit va PR — 200a3a7022aceb1548e8e4a86f817b88bcd570d5 lokal main. Yangi PR yo‘q.
- Ochiq — O02 mustaqil admin mashqi ochiq. Ushbu o‘zgarish lokal.
- Keyingi qadam — Ochilgan lokal jurnalda yangi kalendarni ko‘rib chiqish.


## 2026-11-20 — Joriy oy jurnali bugungi sanadan ochiladi

- Sabab — Foydalanuvchi jurnal ochilganda yoki yangilanganda bugungi sanani ko‘rishni so‘radi.
- Tekshiruv — Edge’da 320, 390, 768 va 1440 px da ochish, yangilash va bugungi sanaga qaytish o‘tdi. Oyning birinchi, o‘rta va oxirgi kunlari alohida tekshirildi. Node sintaksisi va Ruff o‘tdi.
- Commit — 8056c34e69c1b5d77a64b4a3d8c959072b680877 lokal main.
- Ochiq holat — Lokal ko‘rikka to‘siq yo‘q.
- Keyingi qadam — Natija lokal jurnalda ko‘rishga tayyor.


## 2026-11-20 — Oylik jurnalda faqat dars sanalari qoldirildi

- Sabab — Foydalanuvchi dars bo‘lmaydigan sanalar ustunlarini olib tashlashni so‘radi.
- Tekshiruv — 151 PostgreSQL testi o‘tdi. Edge’da jadvalga mos sanalar, to‘rt ekran o‘lchami, avtomatik surilish, qatnashuv va coin oqimi o‘tdi. Ruff, JS sintaksisi va migratsiya tekshiruvi o‘tdi. Har ikkala lokal xizmat readiness 200.
- Commit — 813e064737fb49e1950e6c642bb0d68c15f915ca lokal main.
- Ochiq holat — Lokal ko‘rikka to‘siq yo‘q.
- Keyingi qadam — Training jurnalida joriy va keyingi oy dars sanalarini ko‘rish.


## 2026-11-20 — Yangi guruh yaratishda dars kunlari majburiy qilindi

- Sabab — Foydalanuvchi dars bo‘ladigan hafta kunlarini guruh ochilganda tanlashni so‘radi.
- Tekshiruv — 152 PostgreSQL testi, Edge admin va teacher oqimi, Ruff va migratsiya drift tekshiruvi o‘tdi. Kun tanlanmasa server 400 qaytardi. Tanlangan kunlar guruh jadvaliga oldindan olindi. Migratsiya asosiy lokal va training bazalariga qo‘llandi.
- Commit — ebddc7eb45aae0cc35397d9700e617ce7b342931 lokal main.
- Ochiq holat — Lokal sinovga to‘siq yo‘q.
- Keyingi qadam — Yangi guruh formasida dars kunlarini belgilab, jadvalga o‘tish.

## 2026-11-20 — Guruh yaratish qarori va jurnal o‘zgarishlari GitHub main’da

- Sabab — Foydalanuvchi D13 qarorini loyihaga qo‘llash, GitHub main’ga yuborish va loyiha qaydlarini saqlashni so‘radi.
- Commit — Guruh kunlari `ebddc7e`, dars sanalari `813e064`.
- Tekshiruv — 152 PostgreSQL testi, Edge admin va teacher oqimi, Ruff va migratsiya tekshiruvi o‘tdi. Migratsiya ikkala lokal bazaga qo‘llangan.
- Ochiq holat — O02 mustaqil admin mashqi.

## 2026-11-20 — Jurnalda coin kiritish aniqroq ko‘rinadi

- Sabab — Kiritilayotgan raqam kichik va coin boshqaruvlari bir tekis ko‘rinmasdi.
- Tekshiruv — Edge’da 5 coin saqlandi, ikkala hisob yangilandi va maydon tozalandi. Coin maketi 320, 390, 768 va 1440 px da, darsga avtomatik surilish bilan birga tekshirildi. 152 PostgreSQL testi, Ruff va JS tekshiruvi o‘tdi.
- Commit — `2505799`.
- Keyingi qadam — Yangilangan lokal jurnalda coin miqdorini kiritib ko‘rish.

## 2026-11-20 — O‘qituvchiga coin ayirish qo‘shildi

- Sabab — Foydalanuvchi o‘qituvchi ham coin ayira olishini so‘radi.
- Tekshiruv — 154 PostgreSQL testi, Ruff va migratsiya tekshiruvi o‘tdi. Edge’da jurnaldan 5 coin qo‘shish, 2 coin ayirish va tarixni o‘qish tekshirildi. Migratsiya ikkala lokal bazaga qo‘llandi.
- Commit — `591a648`.
- Keyingi qadam — Lokal jurnalda **− Coin** orqali ayirishni ko‘rish.
# 2026-11-25 — Umumiy loyiha hisoboti

- Natija va sabab — Foydalanuvchi so‘roviga ko‘ra `PROJECT_REPORT_2026-11-25.md`da funksiyalar, bajarilgan bosqichlar, dalillar, xavflar va keyingi ishlar jamlandi.
- Commit/PR — Hisobot uchun tekshirilgan kod `327eb806eeb43b1a99dbabbe0c17ea0f171976e4`, GitHub main bilan teng; yangi PR yo‘q. Hisobot commitini ushbu faylning Git tarixidan aniqlash mumkin.
- Tekshiruv — Shu commitning CI 45344056259 completed/success; progress va roadmap solishtirildi. Faqat hujjatlar o‘zgardi, ilova testlari qayta bajarilmadi.
- Ochiq — R21/O02, R41, R42; tashqi qaydlar sinxronlangani da’vo qilinmaydi.
- Keyingi qadam — Admin mustaqil mashqi va uning natijasini qayd etish.

## 2026-11-25 — B1/B2 · R41 prod-like asos

- Natija — [R41 Compose](../deploy/docker-compose.prod.yml), Caddy, ichki PostgreSQL tarmog‘i, DB rollari, readiness va [migratsiya tartibi](ops/MIGRATIONS.md). Qaror D20.
- Git — audit merge `e0c15cb`. R41 branch `chore/r41-prod-like`. A bloki [PR #10](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/10) va [yashil CI](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45564583137)da, mustaqil admin natijasi ochiq.
- Buyruqlar — Docker build, Compose `config --quiet`, `up -d --wait db`, `run --rm -T migrate` va `up -d --wait app proxy`. Lokal Caddy CA bilan `/healthz/`, `/readyz/`, `/login/` HTTP 200, HSTS mavjud. `psql` privilege tekshiruvida runtime DML, audit va migration tarixiga cheklov, backup SELECT, runtime ALTER rad etilishi tekshirildi. Test stack to‘xtatildi, volume saqlandi.
- Test — alohida Docker PostgreSQL 18.7da Ruff, drift, deploy check va `manage.py test --noinput --keepdb` 173/173 (42,294 s). İlk urinishlarda shell CRLF va proxy IP ajratish muammolari tuzatildi. Windows TLS revocation farqi lokal CA bilan Python SSL clientda tekshirildi.
- Ochiq — tashqi staging, backup/restore, monitoring, CI/CD, migration xavf gate’i va egasi qabuli. Keyingi qadam — lokal shifrlangan backup va restore.
