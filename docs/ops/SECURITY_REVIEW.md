# P8 xavfsizlik ko‘rigi

2026-11-25, yangilangan 2026-12-14 (D37, D38). Kod va sun’iy fixture doirasi. Tashqi staging sozlamalari R41 qabulida tekshiriladi.

| Band | Topilma | Daraja va holat | Dalil yoki keyingi qadam |
| --- | --- | --- | --- |
| Login rate limiting | 15 daqiqalik oynada login+IP 5, login 20, IP 30 xato (D37). | Nazorat mavjud | `accounts.services.attempt_login`, auth regressiyalari |
| Parol reset | Ochiq self-service reset yo‘li yo‘q. Owner/admin vakolati va audit bor. | Nazorat mavjud | `/staff/<id>/reset/`. Recovery javobgarligi runbookda |
| Akkaunt va sessiya | Bloklash va reset session versionni yangilaydi. 8 soat va brauzer yopilganda cookie expiry sozlangan. | Nazorat mavjud | Middleware va settings. Idle timeout siyosatini egasi pilotda ko‘radi |
| Parol siyosati | Minimum 8, common/numeric/similarity validatorlari. | Kelishilgan D10 | D10, parol o‘zgarishi va reset testlari |
| Owner MFA | Production owner TOTP, anti-replay lock va revoke | Nazorat mavjud, tashqi smoke kutilmoqda | MFA testlari, R41 operator recovery |
| CSRF va scoped access | Mutatsiya CSRF; teacher moliya route va foreign object’lari serverda rad | Nazorat mavjud | Finance matritsasi, teacher scope testlari, CI browser smoke |
| XSS va CSV | Django template autoescape, material URL policy. CSV formulasi prefikslari apostrof bilan yopiladi | Nazorat mavjud | Finance matritsasi; rich text yoki upload qo‘shilsa yangi review |
| Fayl yuklash | MVP shakllari hostingga foydalanuvchi faylini olmaydi | Joriy ko‘lam | Reverse proxy body limiti, kelajak upload alohida siyosat |
| Audit | App amallari auditga yoziladi. R41 runtime audit UPDATE/DELETE va migration yozuviga vakolat bermaydi | Tashqi role proof kutilmoqda | PR #11 va audit quyilgan sinovlar |
| Xato va telemetry | Sanitizatsiyalangan readiness, faqat nomlangan route va allowlistdagi Sentry freymlari. Production `django.security` hodisalari allowlist JSON qatorida (D38) | Lokal test, tashqi ingest kutilmoqda | `accounts/test_observability.py`, alert sinovi |
| Dependency/image | Pin, har PR va oyda bir marta CI skan, Dependabot oylik PR (bittadan) | Rolling review | `ci.yml` advisory-scan, `.github/dependabot.yml` |

Taklif etilgan maxfiylik muddati: staging log 14 kun, production operatsion log 30 kun, Sentry 30 kun. Pul/coin audit tarixi va rasmiy hujjat saqlash muddatini alohida egasi tasdiqlaydi. Shaxsiy ma’lumot o‘rniga request ID va route nomi ishlatiladi.
