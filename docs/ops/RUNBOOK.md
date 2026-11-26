# Sarhad LC operatsion runbook

## Deploy

1. Operator egasi tasdiqlagan SHA va yashil CI dalilini qayd qiladi. Stagingda faqat sun’iy hisob va ma’lumot ishlating. Server, DNS, TLS, alohida DB rollari va runner sozlamalari [muhit tartibida](ENVIRONMENT.md).
2. [Release tartibi](RELEASE.md) bo‘yicha staging digestini tekshiring. Readiness, login va darslar jadvali sinovini qayd qiling. Sentry, disk, readiness va heartbeat sinovlarining oluvchiga yetganini [alert tartibi](ALERTS.md) bo‘yicha tekshiring.
3. Productionga o‘tishdan oldin egasi qabul ro‘yxati, restore, migratsiya mosligi, oldingi digest va GitHub Environment tasdig‘ini tekshiradi. Tasdiqlangan release tag orqali production workflow ishga tushiriladi. [Migratsiya tartibi](MIGRATIONS.md)
4. Relizdan keyin readiness, login sahifasi, 5xx va DB holatini tekshiring. Reliz SHA, digest, muhit, UTC+05:00 vaqti, natija va CI havolasini saqlang.

## Recover va rollback

- Smoke xatosidan keyin oxirgi tasdiqlangan digestga qaytish uchun recover qo‘llanadi. Avvalgi muvaffaqiyatli relizga qaytish uchun rollback qo‘llanadi. Operator joriy sxemaga moslikni stagingda dalillab, [release buyruqlaridan](RELEASE.md) tegishlisini tanlaydi.
- Qaytishdan so‘ng readiness va stagingdagi dars, davomat hamda coin oqimlarini qayta tekshiring. Sxema mos kelmasa egasi forward fix yoki alohida restore variantini tanlaydi.

## Backup va restore

1. Muvaffaqiyat heartbeatini va shifrlangan obyektning SHA-256 markerini kuzating. Retention uchun 35 kun, RPO ≤24 soat va RTO ≤4 soat taklif qilingan. Egasi ularni qabulda belgilaydi.
2. [Backup va restore tartibi](BACKUP_RESTORE.md) bo‘yicha boshqa test/staging hostida yangi bazaga tiklang. Restore hisoboti, fingerprint mosligi, migratsiya, login, readiness, nusxa yoshi va tiklash vaqtini qayd qiling. [Lokal drill](DR_DRILL_2026-11-26.md) 41 fingerprintni tekshirgan.

## Incident

| Vaqt | Mas’ul | Amal |
| --- | --- | --- |
| 0–5 daqiqa | Operator | Alertni tan oling. Vaqt, muhit, ta’sir, request ID va reliz digestini qayd qiling. Ma’lumot yoki rol chegarasi buzilgan bo‘lsa ta’sirlangan amalni egasi bilan cheklang. |
| 5–10 daqiqa | Operator | So‘nggi reliz, readiness, DB/disk, backup marker va Sentry xato turini tekshiring. Xavfsiz tiklash variantini taklif qiling. |
| 10–15 daqiqa | Egasi va operator | Recover, rollback yoki forward fix bo‘yicha qaror qiling. Ta’sirlangan admin/teacherga holat va keyingi xabar vaqtini yetkazing. |

Blocker sifatida kirish, davomat yoki coin to‘liq ishlamay qolishi, ruxsatsiz ma’lumot ko‘rinishi yoki ledger nomuvofiqligini qayd qiling. Major — asosiy oqim qisman ishlashi. Minor — cheklangan UI yoki hujjat muammosi. Coin yoki audit tarixining tuzatishi tegishli reversal orqali bajariladi.

Incident qaydiga sabab, ta’sir, tekshirilgan tuzatish, tiklash vaqti, egasi va keyingi vazifani kiriting. Request body, hisob paroli va shaxsiy ma’lumot log yoki issue’ga kiritilmaydi. [Topshirish ro‘yxati](../handover/HANDOVER_CHECKLIST.md)

## Xavfsizlik ko‘rigi

| Nazorat | Repo dalili va tashqi tekshiruv |
| --- | --- |
| Kirish limiti | PostgreSQL’da akkaunt va IP bo‘yicha hisoblanadi. 5 muvaffaqiyatsiz urinishdan keyin 15 daqiqalik blok faollashadi. [Test](../../accounts/tests.py). Stagingda haqiqiy proxy orqali IP ajratilishini tasdiqlang. |
| Sessiya | 8 soatlik sessiya, brauzer yopilishida cookie muddati tugaydi. HTTPS’da Secure, sessiya cookie’sida HttpOnly. Parol reset va hisob holati o‘zgarishi faol sessiyalarni bekor qiladi. [Sozlama](../../config/settings.py) · [Test](../../accounts/tests.py) |
| Parol va owner MFA | Eng kam 8 belgi. Keng tarqalgan, faqat raqamli yoki user atributiga juda o‘xshash parol validatorlardan o‘tmaydi. Owner MFA va sessiya recovery dalili [testda](../../accounts/test_owner_mfa.py). |
| Audit ko‘rinishi | Boshqaruv roli Amallar tarixi sahifasini ko‘radi. Teacher uchun URL rad etiladi. [Rol testi](../../academics/tests.py). Runtime roli auditni tahrirlash va o‘chirish huquqiga ega emas. [DB rollari dalili](LOCAL_VALIDATION_2026-11-26.md) |
