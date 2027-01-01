# Admin bilan ishlash va production topshirish

Lokal ilova ishlayapti; training/bench ishlab turibdi, tashqi production ishga tushirilmagan. 2026-11-19 baza/sana va production to‘siqlari: [DATABASE_AUDIT.md](DATABASE_AUDIT.md).

## Lokal ishga tushirish

[README’dagi Docker yo‘riqnomasi](../README.md#lokal-ishga-tushirish-powershell-va-docker) DB, migratsiya, lokal Gunicorn va test buyruqlarini bir joyda beradi. Birinchi startdan keyin `/health/ready/` va `/login/` 200 qaytarishini tekshiring. Readiness DB ulanishini tekshiradi. Sxemani `migrate` qadami tayyorlaydi. Lokal HTTP uchun `DJANGO_DEBUG=1` qo‘llanadi.

## Dastlabki sozlash

Cloudflare’dagi saytda superadmin faqat login va parol bilan kiradi (D97, `wrangler.jsonc` da `SARHAD_OWNER_MFA: "0"`). `"1"` qilinsa yoki sozlama yozilmasa, production superadmin TOTP bilan kiradi. Deploy secret store’da `SARHAD_OWNER_MFA_KEYS` JSON mappingidan foydalaning: kalit hisob UUIDsi, qiymat authenticatorga xavfsiz yetkazilgan 32 belgili tasodifiy Base32 seed. Lokal sun’iy sinovda `SARHAD_OWNER_MFA=1` uni yoqadi. Seed yo‘q yoki mos kelmasa superadmin login rad etiladi.

Authenticator yo‘qolsa vakolatli operator hisob egasini tasdiqlaydi, yangi seedni secret store orqali barcha workerga tarqatadi va `python manage.py revoke_owner_sessions <login>` bilan eski sessiyalarni bekor qiladi. Yangi authenticator bilan kirishni va avvalgi sessiyaning rad etilishini tekshiring.

Superadmin admin yaratadi → admin teacher/kurs/xona kiritadi → guruh va jadval tuzadi → o‘quvchilarni biriktiradi → narx/chegirma siyosatini tekshiradi → sinov invoice/payment/coin yozuvlarini sun’iy muhitda bajaradi. Productionga demo ma’lumotni aralashtirmaslik.

## Kundalik

### CSV importi

Excel yoki daftardagi ustunlarni UTF-8 CSVga quyidagi sarlavha bilan ko‘chiring:

```csv
internal_code,full_name,phone,parent_contact_name,parent_contact,notes,status,debt_uzs,credit_uzs
```

`status` qiymatlari `active`, `paused`, `left`, `archived`. Telefon va raqamlarni Excel eksportidan oldin matn formatida saqlang. Qarz va avans butun UZSda beriladi. Avval `docker compose run --rm runner python manage.py import_students .local/students.csv --actor <admin-login>` orqali tekshiring. Natijada yangi va mavjud o‘quvchilar soni hamda deklaratsiya qilingan va solishtirilgan balans yig‘indilari chiqadi. Mos kelsa `--apply` faqat yangi o‘quvchilarni qo‘shadi. Bir xato butun yozuvni bekor qiladi. Mavjud o‘quvchi rekvizitlari mos bo‘lsa o‘zgarishsiz qoladi. Haqiqiy fayl, mapping va moliyaviy ochilish yozuvlari production pilotidan oldin alohida tasdiqlanadi.

Admin: bugungi jadvaldagi konflikt/cancellation, unmarked davomat, qabul qilingan to‘lovlar, qarzdorlar va anomal coin. Teacher: bugungi dars → roster → davomat → saqlangan holat; coin istalgan vaqtda alohida amal. Xato davomat ertasi kuni admin tomonidan sabab bilan tuzatiladi.

## Oy yakuni

Invoice va receiptlarni markaz manbasi bilan solishtirish → chegirma/credit/refundlarni tekshirish → payroll ishlatilsa payoutni solishtirish → coin ledger/stock reconciliation → boshqaruv hisoboti eksporti → snapshot freeze. Farq topilsa yozuvni o‘chirmasdan correction/reversal. Teacherga moliya eksporti jo‘natilmaydi.

## Admin o‘qitish va qabul mashqi

Admin qo‘llanmani o‘qib yordamsiz: teacher yaratadi, xona/guruh/jadval qo‘shadi, studentni guruhga qo‘shadi, chegirma va qisman payment qayd etadi, noto‘g‘ri paymentni refund bilan tuzatadi, sovg‘a topshiradi, old davomatni sababli tuzatadi va oy hisobotini oladi. Kuzatuvchi qiyin joylarni yozadi; har bir oqim muvaffaqiyatli bo‘lgach topshirish qaydi. O‘qitish sessiyasi hali o‘tkazilmagan.

## Backup va tiklash

Taklif etilgan production maqsadi: kundalik shifrlangan DB backup, alohida storage, saqlash muddati pilotda tanlanadi; RPO<=24soat, RTO<=4soat maqsad, hali o‘lchanmagan. Faqat Git repo DB backup emas. DB, private media va restore uchun zarur config sxemasi qamrab olinadi, credential alohida secret managerda. Avtomatik backup tanlangan hostingda alohida o‘rnatilib, xatosi bildirilishi kerak; bu Markdown uni yoqmaydi.

Restore drill: ishlab turgan DBga yozmasdan yangi muhit → backup hash tekshir → restore → migration holati → superadmin kirish → student/session soni → payment/allocation/refund va coin balans yig‘indisi → smoke → actual vaqt va dalil. Backupning o‘zi tiklash sinovi emas.

## Reliz va rollback

GitHub Actions sun’iy bazada owner, admin va teacher browser smoke, Python advisory va container image tekshiruvlarini bajaradi. Image tekshiruvi tuzatishi mavjud High/Critical topilmalarni reliz dalili sifatida ko‘radi. [PyPA audit](https://github.com/pypa/gh-action-pip-audit/tree/v1.1.0) · [Trivy](https://github.com/aquasecurity/trivy-action/releases/tag/v0.36.0)

Production DB uchun migrator schema va jadval egasi bo‘ladi. Runtime login roliga `NOSUPERUSER NOCREATEROLE NOCREATEDB NOREPLICATION NOBYPASSRLS`, schema uchun faqat `USAGE`, kerakli jadvallarga `SELECT, INSERT, UPDATE, DELETE`, sequencelarga `USAGE, SELECT` bering. Runtime rol migrator a’zosi bo‘lmasin, schema `CREATE`, jadval `TRUNCATE` va triggerlarni boshqarish huquqi berilmasin. Backup roli uchun kerakli jadval va sequencelarda o‘qish huquqi yetarli. Default privilege va `btree_gist` migratsiya oldidan DBA tomonidan tekshiriladi.

HTTPS ingress Django’ga faqat o‘zining peer IP manzilidan ulansin. `SARHAD_TRUSTED_PROXY_IPS`ga ingressning aniq IP manzillarini kiriting. Ingress kiruvchi forwarding sarlavhalarini almashtirib, bitta `X-Forwarded-Proto` va bitta `X-Forwarded-For` uzatadi. Ilova faqat ko‘rsatilgan proxy qiymatlarini qabul qiladi. Production PostgreSQL uchun CA sozlangach `PGSSLMODE=verify-full` ishlating.

CI green → staging migratsiya → demo+ACCEPTANCE → DB backup → production migration → smoke. Destructive migration faqat alohida kelishuv bilan. Rollbackda eski kod yangi sxemaga mosligi oldindan tekshiriladi; backup restore yangi yozuvlarni yo‘qotishi mumkinligi sabab ma’lumotni ko‘r-ko‘rona orqaga qaytarmaslik. Production real write smoke yozuvlarini ham tarixni buzmasdan izohli reversal qilish.

## Hodisalar

### Monitoring va stage sinovi

- `/health/live/` jarayonni, `/health/ready/` DBni tekshiradi. Readiness 503 bo‘lsa Gunicorn stderrda `database_readiness_unavailable` yozuvi paydo bo‘ladi. Operator ketma-ket 503 javoblari, 5xx darajasi va backup vazifasi natijasini tanlangan monitoring tizimiga ulang.
- Gunicorn access logida usul, URL path, status va ishlash vaqti bor. Query string va cookie yozilmaydi. Keyingi incidentda tashqi monitor vaqtini shu log bilan solishtiring.
- Stage’da har reliz uchun eski va yangi image digestini yozing, yangi ajratilgan DBga backup tiklang, migratsiya va smoke o‘tkazing. Rollbackda avval eski image yangi sxemada ishlashini sun’iy nusxada tekshiring. Mos kelmasa rollback o‘rniga forward migration yoki tasdiqlangan tiklash yo‘li tanlanadi.
- Tashqi shifrlangan backup manzili, retention, alert oluvchisi va RPO/RTO hosting tanlangach belgilanadi. Tashqi saqlovdan qayta olish, hash, restore, login, moliya reconciliation va ketgan vaqt alohida qayd qilinadi.

Ruxsatsiz kirish: hisob/sessionni revoke, logni sanitizatsiya bilan saqla, actor scope aniqlanadi. Pul/coin farqi: tegishli mutationni vaqtincha yop, ledger reconciliation, sabab va correction yozuvi. Production muammo, mas’ul shaxs, vaqt va keyingi qadam sessionga yoziladi. Real parol/token yoki student ro‘yxatini chat/Notionga ko‘chirmaslik.
