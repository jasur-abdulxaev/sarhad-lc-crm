# Teacher oylik jurnali — 2026-11-18

Mening guruhlarim → guruh. Ism ostida ota-ona nomi va telefoni ko‘rinadi, faqat admin tahrirlaydi. Jurnalda tanlangan oyda o‘tilgan yoki rejalashtirilgan dars sanalari hafta kuni bilan ko‘rsatiladi. Saqlangan jadvalga mos darslar o‘z sanasi ustunida vaqt bilan ajralib turadi. Bir kunda bir nechta dars bo‘lsa, har biri shu ustunda alohida belgilanadi. Bugungi dars uchun Keldi va Kelmadi bor. Saqlangach rangli holat ko‘rinadi. Belgini bekor qilish tugmasi kursor yoki klaviatura fokusi bilan chiqadi, sensor ekranda ko‘rinib turadi. Dars kuni belgini bekor qilib, qayta belgilash mumkin. O‘tgan dars davomati o‘qish uchun ochiq. Jadval o‘z oynasida yon tomonga suriladi.

Bugun sizdan va Jami coin yonma-yon. Faqat miqdor shu satrda kiritiladi; sabab so‘ralmaydi, + Coin bosilganda ikkala hisob yangilanadi. Coin darsga/ko‘rilayotgan oyga bog‘liq emas: bugungi va joriy balansni ko‘rsatadi. Telefon ekranida ism ustuni qoladi, jadval ichida gorizontal scroll bor. JSsiz ham oddiy POST ishlaydi. Xato/conflictda holat xabari ko‘rsatiladi; tarixni tekshirmasdan coin qayta berilmasin.

Joriy oy ochilganda yoki yangilanganda bugungi dars qotirilgan ism ustunidan keyingi ko‘rinadigan maydon o‘rtasiga suriladi. Bugun dars bo‘lmasa, oyning navbatdagi darsi yoki oxirgi o‘tilgan darsi ko‘rinadi. Oy chetida jadval mavjud joygacha suriladi. Eski yoki kelgusi oy birinchi darsdan ochiladi.

Coin ayirish uchun jurnaldagi **− Coin** havolasini oching, miqdor va sababni kiriting. Ayirilgan coin jami balansga ta’sir qiladi va tarixda ko‘rinadi. Xato ayirishni administrator tarixdan qaytara oladi.

## 2026-11-18 — teacher oylik davomat jurnali

Teacher guruhi oy sanalari ustunli jurnalga o‘tkazildi: ism ostida doimiy ota-ona kontakti, yashil/qizil davomat tugmalari va bitta satrda bugungi/jami coin hamda faqat miqdor bilan inline award.

Sabab: user reference rasmini aniqlashtirib, sana ustunlari, ochiq raqam va coins bir satrda bo‘lishini so‘radi. Dizayn Sarhad brendi bilan mustaqil. Teacher faqat Toshkent bugungi dars rosteri katagini saqlaydi; server ChoiceField + mavjud authorization/transaction/version/audit servisi ishlaydi. Boshqa sanalar o‘qish uchun. Coin idempotency, scope va sabab saqlandi.

Commit: 9737729abf74552cd1026e7d0e79fd1fe7263530; codex/teacher-workspace-ux, lokal commit; yangi PR yo‘q.

Tekshiruv: 138 PostgreSQL testi 20.474s PASS; ruff/diff check PASS. Edge register E2E: cell autosave/readback, bugungi/jami coin +3, kontakt ochiq, eski oy read-only va coin mavjud, foreign404, 320/390/768/1440 ichki scroll va sahifada overflow yo‘q. Teacher6 sahifa va admin/superadmin regression PASS. Desktop/mobile screenshot ko‘rib chiqildi. Faqat sun’iy training.

To‘siq: O02/P7 pending; production/real import yo‘q. Faqat training yangilandi; stage o‘zgarmadi. Remote push/PR/CI bajarilmadi.

Keyingi: User teacher guruh ekranini refresh qilib oylik jurnal/davomat/coin oqimiga feedback beradi; O02 mustaqil admin mashqi hali qolgan.


## Tarixiy kundalik ekran

# Teacher guruh ish maydoni — 2026-11-18

Teacher guruh ekranida o‘z guruhlari orasida almashish, bugungi dars tanlash, har o‘quvchi yonida davomat/coin qoldig‘i/bugun teacher bergan coin va inline award bor. Parent kontakt ochiladigan oddiy matn, tel tugmasi yo‘q. Coin AJAX faqat coin qismini yangilaydi, saqlanmagan davomat tanlovi yo‘qolmaydi; no-JS oddiy POST fallback bor. Har ikki yozish mavjud transaction/audit/idempotency/authorization servislaridan foydalanadi. Coin dars sanasiga bog‘lanmagan. Tarix alohida ko‘rish uchun mavjud; finance/payroll chiqmaydi.

## Tekshiruv

133 PostgreSQL testi20.241s PASS; lint/drift/deploy PASS. Teacher workspace inline attendance/coin3/history/unsaved attendance preservation, parent contact va 320/390/768/1440 layout PASS; teacher6 sahifa regression va parent contacts regression PASS. Faqat synthetic training yozuvlari. Migration yo‘q. Training/stage yangilandi.

## Davom etish

Teacher: Mening guruhlarim → guruh → Bugungi dars. Har o‘quvchi yonida yo‘qlama tanlanadi; Davomatni saqlash alohida. + Coin berish ochilib miqdor/sabab kiritiladi. Coin hamyonda va tarixda tekshiriladi; dars bo‘lmasa ham ishlaydi. Ota-ona kontakti ochib ko‘riladi. Boshqa sana uchun darslar tarixi faqat ko‘rish imkonini beradi.

O02 user guided mashq davomida; yordamsiz acceptance pending, P7 yopilmadi. Rasm reference sifatida olindi; tashqi dizayn, salary/price va boshqa funksiyalar ko‘chirilmagan.

## 2026-11-19 — Suriladigan oylik teacher jurnali

Teacher jurnali ixchamlashtirildi. Oy darslari ustunlari ikki tomonga suriladi, keng ekranda ism va coin qismi joyida qoladi. Eski roster tarixi saqlanadi.

Foydalanuvchi oylik sanalar real jadvalga mos chiqishini va Modme misolidagi surish qulayligini Sarhad UI uchun so‘radi.

139 PostgreSQL testi PASS. Edge 320/390/768/1440 va 1100 px oqimlari, ikki tomonga surish, sana ustunlari faqat seshanba/payshanba/shanba, kelasi oy read-only, sababsiz coin PASS. Training ledger 39 jadval PASS. Demo darslari oylar bo‘yicha 5, 14 va 8, amaldagi jadval servisi orqali.

Real import va production hali ochiq. Eski demo qisqa jadval bilan saqlandi. Yangi haftalik namuna faqat trainingga qo‘shildi.

preview-teacher hisobida Jurnal sinovi guruhini ochib keyingi oy ustunlarini ko‘rib chiqish. Shu bo‘limdagi fikrlar yopilgach keyingi modulga o‘tish.

061d8ae86fbe08362caca522940b909974fac1b4 lokal. Yangi PR yo‘q.

Sinov guruhini tayyorlash uchun faqat training konteynerida `python manage.py shell -c "exec(open('scripts/seed_register_preview.py', encoding='utf-8').read())"` buyrug‘ini ishlating. So‘ng `scripts/verify_teacher_workspace.py` ikki tomonga surishni ham tekshiradi.
