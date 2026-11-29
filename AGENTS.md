# Sarhad LC: Codex ish tartibi

O‘zbekcha muloqot qil. Bu yangi, mustaqil va foydalanuvchi 2026-11-14 kuni asosiy deb belgilagan loyiha. Causar yoki MAROM kodini ko‘chirib almashtirma.

Avval README.md, PROJECT_SPEC.md, docs/ROADMAP.md, docs/DECISIONS.md va docs/STATUS.md ni o‘qi. Tasdiqlangan talab va taklifni farqla. Bosqichlarni dependency tartibida bajar; qilingan ishni test/dalilsiz completed deb belgilama. Bu hujjat ilova allaqachon yaratilgan degani emas.

## O‘zgarmas talablar

- Uch rol: SUPERADMIN (Jasurbek), ADMIN, TEACHER. Adminni faqat superadmin tayinlaydi.
- Teacher faqat o‘ziga biriktirilgan guruh/o‘quvchi doirasida ishlaydi.
- Teacher davomatni faqat server hisoblagan Asia/Tashkent bo‘yicha darsning o‘z sanasida belgilaydi/tahrirlaydi. Kecha/ertaga uchun so‘rovni backend rad etadi.
- Coin berish dars sanasi yoki davomat oynasiga bog‘lanmaydi. Faol teacher o‘zining faol o‘quvchisiga istalgan vaqtda coin bera oladi.
- To‘lov, chegirma, oylik moliya/maosh hisobotlari teacherga API/HTML/export orqali ham chiqmasin.
- Pul va coin o‘zgarishi transaction, audit va idempotency bilan bajarilsin. Tarixiy yozuvni o‘chirish o‘rniga reversal qilinsin.

## Qat’iy joriy ko‘lam — darslar, guruhlar, davomat, gamifikatsiya

- 2026-11-25 ustuvorligi egasi tomonidan tasdiqlangan. Besh kunlik qabulda admin guruh va dars jadvalini yuritadi, teacher o‘z guruhining davomati va coin amallarini bajaradi.
- To‘lovlar, tarif/chegirma, moliyaviy hisobot va maosh rivojlantirilishi egasi qayta ochguncha pauzada. Bu sohalarga yangi funksiya, refaktor, migratsiya yoki real import kiritilmaydi. Tarix himoyasi va teacherning moliyaviy ma’lumotga kira olmasligi regressiya mezoni sifatida tekshiriladi.
- Besh kun ichida asosiy oqimni to‘sayotgan xatolar, rol chegaralari va testlar ustuvor. Vazifa [joriy reja](docs/ROADMAP.md#besh-kunlik-asosiy-oqim-rejasi) va [qabul mezonlari](docs/ACCEPTANCE.md#besh-kunlik-asosiy-oqim-qabuli) bo‘yicha yopiladi. Avtomatik sinov va inson qabuli alohida qayd qilinadi.

## Ish sifati

Brend asset: assets/brand/sarhad-logo-4k-white.png. Foydalanuvchi bergan Sarhad logotipini loyiha davomida ishlat; almashtirib yangi brend yaratma. Assets/brand/README.md dagi oq fon/proportsiya va raster kelib chiqishini saqla.

Server authorization har bir amal va obyekt uchun. Faqat menyuni yashirish yetarli emas. Attendance vaqtini brauzerdan ishonchli deb olma. Cookie/CSRF, login cheklovi, parolni xavfsiz saqlash, login sessiyasini bekor qilishni tekshir. Teacher uchun alohida xavfsiz serializer/view-model ishlat.

Stack hozir tavsiya: Django monolit + PostgreSQL + server templates/HTMX; aniq supported versiyalarni boshlashda rasmiy hujjatlardan tekshir va lock qil. Hosting yoki pullik xizmatni taxmin bilan xarid qilma. Ilovaga ortiqcha AI/microservice/Redis talabini qo‘shma.

## Deploy konfiguratsiyasi PR’lari

2026-11-29 dan agent `deploy/` konfiguratsiyasi PR’larini mustaqil ko‘rib chiqadi. Tegishli lokal sinovlar va PR hamda branch CI yashil bo‘lgach squash merge qiladi. Bu vakolat `deploy/` fayllari uchun alohida egasi tasdig‘i talabini almashtiradi. Production workflow’ning GitHub Environment tasdig‘i va qo‘lda dispatch tartibi amal qiladi. [D34 qarori](docs/DECISIONS.md#d34--deploy-konfiguratsiyasi-prlarini-mustaqil-merge-qilish-2026-11-29).

## Davomiylik

Vault: D:\Obsidian\Second-Brain. Relevant AGENTS.md, 01 Men/Men haqimda.md va 10 Integratsiyalar/registry.json ni o‘qi. Registry ID: sarhad-lc. Hujjatlar bu repoda asosiy texnik manba; Obsidian — loyiha xulosasi, Notion — loyiha markazi. Har bir substantive sessiya yakunida docs/STATUS.md va docs/SESSION_LOG.md ni natija, sabab, haqiqiy commit/PR, tekshiruv, to‘siq va keyingi qadam bilan yangila.

Vault tools/session.py capture --project sarhad-lc --file <session.json> orqali eventni avval lokalga saqla. Mapped Notion hubni fetch qil, event ID yo‘qligini tekshir, notion_content ni append qil, qayta fetch orqali ID ni ko‘rib keyin ack qil. Ulanish bo‘lmasa outbox pending qolsin; sync bo‘ldi deb aytma. Credential, .env qiymati yoki real shaxsiy ma’lumotni hujjat/logga yozma.
