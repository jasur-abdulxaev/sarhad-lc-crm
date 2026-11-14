# Sessiyalar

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
