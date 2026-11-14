# Joriy holat

2026-11-14: **P1 lokal funksiyalar tekshirildi; remote CI dalili kutilmoqda.** PostgreSQL 18.7, Python 3.13.18, Django 5.2.19. Login/logout, custom user, uch rol, xodim yaratish/bloklash/reset, majburiy parol almashtirish, login throttle va session revoke bor. P2–P8 NOT STARTED. Production va real import yo‘q.

- `scripts/dev.ps1 test --noinput`: 16 test PASS, haqiqiy PostgreSQL; parallel last-owner testi ham bor.
- `makemigrations --check --dry-run`: PASS; `ruff check .`: PASS.
- `check --deploy --fail-level WARNING` DEBUG=0: PASS; bu production o‘rnatilgani degani emas.
- Edge/Playwright: login → teacher yaratish → majburiy parol o‘zgarishi → mobil sahifa → staff 403 → bloklash/session rad → admin faqat TEACHER yaratishi PASS.
- Mobil 390×844 sahifa ko‘rib chiqildi; gorizontal overflow yo‘q; mavjud Sarhad asset oq fonda ishlatilgan.
- CI konfiguratsiya yozilgan; GitHub Actions yakuniy natijasi hali olinmagan.
- P1 scope helper tekshirildi; real guruh/enrollment object authorization P2/P3da sinovdan o‘tadi. Finance endpointlari hali yo‘q; to‘liq finance isolation dalili P4/P6da olinadi.
- P0da qolgan savollar modul gate bo‘yicha davom etadi. Teacher individual foizi/maoshi faqat boshqaruvga. Proration CRMda, admin tasdig‘i bilan; qat’iy due-date yo‘q; sababsiz absent pullik; sababli chegirma va erta to‘lov coinini admin qo‘lda beradi.

Keyingi ish: remote CI va toza checkoutni tekshirish, keyin P2 kurs/xona/guruh/enrollment. Payroll period/refund/teacher almashishi, jadval cancellation va import mappingi tegishli gate oldidan aniqlanadi. Commit/PR dalili SESSION_LOGda.

Quyidagi qaydlar tarixiy boshlang‘ich holatni aks ettiradi.

## Haqiqiy tekshiruv — 2026-11-14

- 13 Markdown fayldagi lokal havolalar: PASS, broken=0.
- 41 qabul ssenariysi yozildi; ilova hali yo‘qligi sabab ularning bajarilishi NOT RUN.
- Logo: tiklangan 1254×1254 rasmdan 3840×3840 oq fonli PNG eksport; asl 640×640 saqlandi. Native vektor/4K master emas.
- Private GitHub repo va main push: PASS; birinchi commit `0b26348b96f301c8a499ad4ec227569caccf69aa` remote API hamda ls-remote orqali tengligi tekshirildi.
- Notion hub yaratilib qayta o‘qildi; Obsidian registryga sarhad-lc qo‘shildi. Sessiya yetkazish statusi vault outboxda yuritiladi. Notion sahifasining vizual ko‘rinishi tekshirilmagan.

## Rejalashtirish sessiyasi — 2026-11-14

- 4 mahsulotning ochiq rasmiy sahifalari asosida taqqoslash kengaytirildi; kabinet/benchmark tekshirilmagan.
- P0.1–P0.6, ekran oqimlari, talab–test bog‘lanishi, modul gate va import rejasi yozildi.
- Foydalanuvchi tasdiqladi: bitta filial, <400 o‘quvchi, <10 teacher, daftar+Excel; kurs to‘lovi ham, teacher maoshi ham kerak. Maosh formulasi ochiq.
- P0 to‘liq yopilmadi: jarayon savollari va walkthrough qolgan. P1–P8 NOT STARTED; biznes testlari NOT RUN.
- Yangi commit/PR yaratilmagan; o‘zgarishlar lokal ishchi daraxtda. Tekshiruv natijasi SESSION_LOGda.
