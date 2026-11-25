# P8 xavfsizlik ko‘rigi

2026-11-25. Kod va sun’iy fixture doirasi. Tashqi staging sozlamalari R41 qabulida tekshiriladi.

| Band | Topilma | Daraja va holat | Dalil yoki keyingi qadam |
| --- | --- | --- | --- |
| Login rate limiting | PostgreSQL account va IP bucketlari. 5 xatodan keyin 15 daqiqa. | Nazorat mavjud | `accounts.services.attempt_login`, auth regressiyalari |
| Parol reset | Ochiq self-service reset yo‘li yo‘q. Owner/admin vakolati va audit bor. | Nazorat mavjud | `/staff/<id>/reset/`. Recovery javobgarligi runbookda |
| Akkaunt va sessiya | Bloklash va reset session versionni yangilaydi. 8 soat va brauzer yopilganda cookie expiry sozlangan. | Nazorat mavjud | Middleware va settings. Idle timeout siyosatini egasi pilotda ko‘radi |
| Parol siyosati | Minimum 8, common/numeric/similarity validatorlari. | Kelishilgan D10 | D10, parol o‘zgarishi va reset testlari |
| Owner MFA | Production owner TOTP, anti-replay lock va revoke | Nazorat mavjud, tashqi smoke kutilmoqda | MFA testlari, R41 operator recovery |
| CSRF va scoped access | Mutatsiya CSRF; teacher moliya route va foreign object’lari serverda rad | Nazorat mavjud | Finance matritsasi, teacher scope testlari, CI browser smoke |
| XSS va CSV | Django template autoescape, material URL policy. CSV formulasi prefikslari apostrof bilan yopiladi | Nazorat mavjud | Finance matritsasi; rich text yoki upload qo‘shilsa yangi review |
| Fayl yuklash | MVP shakllari hostingga foydalanuvchi faylini olmaydi | Joriy ko‘lam | Reverse proxy body limiti, kelajak upload alohida siyosat |
| Audit | App amallari auditga yoziladi. R41 runtime audit UPDATE/DELETE va migration yozuviga vakolat bermaydi | Tashqi role proof kutilmoqda | PR #11 va audit quyilgan sinovlar |
| Xato va telemetry | Sanitizatsiyalangan readiness, R41 faqat nomlangan route va allowlistdagi Sentry freymlarini yuboradi | Lokal test, tashqi ingest kutilmoqda | R41 monitoring branch va alert sinovi |
| Dependency/image | Pin, CI skan va 2027-01-24gacha D19 istisnosi | Rolling review | D19 candidate natijasi va CI |

Taklif etilgan maxfiylik muddati: staging log 14 kun, production operatsion log 30 kun, Sentry 30 kun. Pul/coin audit tarixi va rasmiy hujjat saqlash muddatini alohida egasi tasdiqlaydi. Shaxsiy ma’lumot o‘rniga request ID va route nomi ishlatiladi.
