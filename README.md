# Sarhad LC CRM

O‘quv markazni boshqarish: guruhlar, xonalar, davomat, oylik to‘lov, chegirma va coin rag‘batlantirish.

![Sarhad Learning Center](assets/brand/sarhad-logo-4k-white.png)

Brend: [3840×3840 logotip](assets/brand/sarhad-logo-4k-white.png), [foydalanish va kelib chiqish](assets/brand/README.md).

**Holat:** 2026-11-14 — ish foydalanuvchining “go maqsad sari” so‘rovi bilan davom ettirildi. P1 tekshirilgan; P2 kurs/xona/guruh/o‘quvchi, vaqtli biriktirish va teacher minimal ko‘rinishlari qurildi, lokal DB va brauzer tekshiruvi o‘tdi. Remote P2 CI holati docs/STATUS.md da. P3–P8 hali bajarilmagan; production va real import yo‘q. **Vaqtincha PAUSED — foydalanuvchining oxirgi ko‘rsatmasi; qaytish nuqtasi P3.**

## O‘qish tartibi

1. [PROJECT_SPEC.md](PROJECT_SPEC.md) — to‘liq talablar va biznes qoidalari.
2. [docs/ROADMAP.md](docs/ROADMAP.md) — bajarish bosqichlari, vazifalar va qabul mezonlari.
3. [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — taklif etilgan texnologiya, ma’lumotlar modeli va xavfsizlik.
4. [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md) — asosiy sinov ssenariylari.
5. [docs/RESEARCH.md](docs/RESEARCH.md) — o‘rganilgan mahsulotlar va qarorlar asoslari.
6. [docs/OPERATIONS.md](docs/OPERATIONS.md) — admin bilan ishlash, reliz va tiklash tartibi.
7. [docs/DECISIONS.md](docs/DECISIONS.md) — taxminlar va aniqlashtiriladigan qarorlar.
8. [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md) — GitHub, Obsidian va Notion manzillari.

## Joriy yo‘nalish

2026-11-14 kungi so‘rov bo‘yicha avval [batafsil reja](docs/PLANNING.md) va [mahsulotlar tadqiqoti](docs/RESEARCH.md) ko‘rib chiqiladi. P0ning keyingi modullarga tegishli savollari ochiq. Foydalanuvchining davom ettirish ko‘rsatmasi bilan P1 qurildi. Bitta filial, 400 tadan kam o‘quvchi, 10 tadan kam teacher; daftar + Exceldan migratsiya kerak. Kurs to‘lovi ham, teacher maoshi ham qamrovda; maosh har teacher uchun individual foizda, amalda tushgan puldan; period/refund chekka qoidalari ochiq.

## Tarixiy P1 boshlang‘ich topshirig‘i

> AGENTS.md va README.md dagi hujjatlarni o‘qi. docs/ROADMAP.md dagi 1-bosqichni bajar: loyiha skeleti, lokal ishga tushirish, PostgreSQL, kirish va uch rolni serverda tekshirish. PROJECT_SPEC.md dagi tasdiqlangan qoidalarni saqla. Taklif etilgan stackdan foydalan; birinchi bosqichga to‘sqinlik qilmaydigan ochiq biznes savollari uchun ishni to‘xtatma. Natijani haqiqiy test bilan tekshir, docs/STATUS.md ni yangila va loyiha sessiyasini Obsidian/Notion tartibida saqla. Keyingi bosqichni boshlashdan oldin joriy bosqich qabul mezonlarini yakunla.

Hujjatlardagi barcha pul/coin misollari sun’iy; haqiqiy o‘quvchi ma’lumotlarini repoga kiritmang. Muddat, budjet, production domeni va hosting tanlanmagan.

## Lokal ishga tushirish (PowerShell)

Python 3.13, Docker Desktop ishlayotgan bo‘lsin. Tekshirilgan muhit: Python 3.13.18, Django 5.2.19, PostgreSQL 18.7.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` ichidagi secret va DB parolini tasodifiy lokal qiymatlarga almashtiring; fayl Gitga kirmaydi. So‘ng:

```powershell
docker compose up -d --wait
.\scripts\dev.ps1 migrate --noinput
.\scripts\dev.ps1 bootstrap_owner
.\scripts\dev.ps1 runserver 127.0.0.1:8000
```

Brauzer: http://127.0.0.1:8000/ . `bootstrap_owner` parolni interaktiv oladi, tayyor umumiy parol yo‘q. Superadmin admin yaratadi; admin teacher yaratadi. Yangi xodim birinchi kirishda parolini almashtiradi. Bu lokal development server; production server emas.

```powershell
.\scripts\dev.ps1 test --noinput
.\scripts\dev.ps1 makemigrations --check --dry-run
.\.venv\Scripts\ruff.exe check .
```

Ixtiyoriy, faqat sun’iy lokal demo va Edge bilan brauzer sinovi:

```powershell
.\scripts\dev.ps1 shell -c "exec(open('scripts/seed_demo.py', encoding='utf-8').read())"
.\.venv\Scripts\python.exe -m pip install -r requirements-browser.txt
.\.venv\Scripts\python.exe scripts/verify_browser.py
```

Demo parollari ignored `.local/demo-credentials.json`ga tasodifiy yaratiladi. Sinov yangi sun’iy teacher hisobini yaratib bloklaydi; real bazada ishlatmang. `seed_demo` qayta ishga tushirilganda mavjud hisoblarni almashtirmaydi. DB to‘xtatish: `docker compose stop`; volume saqlanadi. `docker compose down -v` ma’lumotlarni o‘chiradi va odatiy ish tartibida qo‘llanmaydi.

Framework manbalari (2026-11-14 tekshirildi): [Django support](https://www.djangoproject.com/download/), [Python compatibility](https://docs.djangoproject.com/en/5.2/releases/5.2/), [PostgreSQL support](https://www.postgresql.org/support/versioning/). Dependencylar `requirements.txt`da aniq pin qilingan; yangilash alohida test bilan bajariladi.

## Markaz ma’lumotlari (P2)

Admin dashboardidan kurslar → xonalar → o‘qituvchilar → guruhlar → o‘quvchilar oqimini bajaring. Guruh kartasida teacher biriktirish va o‘quvchi qo‘shish amallari bor. Ro‘yxatlar qidiruv, holat filtri va 25 tadan sahifalash bilan ishlaydi. Arxiv yozuvlarni o‘chirmaydi.

Biriktirishning oxirgi sanasi ham faol kun hisoblanadi. Teacher almashganda eski davrni yakunlab, keyingi kundan yangi teacher biriktiring. Enrollment ham alohida tarixiy davrlar bilan yuritiladi; turli guruhlarda o‘qish mumkin. Student statusini o‘zgartirish enrollment sanasini avtomatik o‘zgartirmaydi; guruhdan chiqishda tegishli davrni ham yakunlang.

Teacher “Mening guruhlarim”da faqat server sanasiga mos faol biriktirishlarni ko‘radi. Narx, kontakt, ota-ona kontakti va ichki izoh teacher ko‘rinishiga uzatilmaydi. Davomat/coin keyingi bosqichlarda ulanadi. Xona guruh egasi sifatida emas, P3 dars jadvaliga biriktiriladi.

P2 migratsiyasi PostgreSQL `btree_gist` extensionini o‘rnatadi. Production migration roli uchun extension yaratish vakolati yoki administrator tomonidan oldindan o‘rnatish talab qilinadi; runtime foydalanuvchiga doimiy superuser berilmaydi.

P2 brauzer sinovi (faqat lokal sun’iy bazada, server ishlayotganida):

```powershell
.\.venv\Scripts\python.exe scripts/verify_academics_browser.py
```
