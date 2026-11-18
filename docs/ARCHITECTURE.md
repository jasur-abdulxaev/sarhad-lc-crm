# Texnik arxitektura — boshlang‘ich taklif

## Tanlov

Django monolit, PostgreSQL, Django templates + zaruratdagi HTMX, bitta web process va DB. Responsive o‘zbekcha interfeys. Django admin ichki texnik boshqaruv uchun; markaz admini va teacher uchun maxsus sodda sahifalar. Auth uchun framework sessioni; public signup yo‘q. API faqat ehtiyoj bo‘yicha, alohida SPA shart emas.

Sabab: kichik markazga bitta deploy va standart relational transaction yetadi. Variantlar: (A) shu monolit; (B) React frontend+alohida API — frontend erkinroq, lekin auth/deploy ikki qatlam; (C) tayyor CRM — tezroq, ammo foydalanuvchi o‘z loyihasini so‘ragan va qat’iy davomat qoidasi alohida. Stack o‘zgartirilsa qaror yozilib, talablar saqlanadi. Supported versiyalar hujjatda taxmin qilinmaydi; P1da rasmiy release/support sahifalari bilan aniqlanadi.

## Modullar

`config`, `accounts`, `academics` (course/room/group/enrollment/session), `attendance`, `billing`, `gamification`, `reporting`, `audit`. Har modul: model/constraint, service (transaction va permission), selectors (ruxsatli o‘qish), views/forms, tests. Business logic template/signal ichiga tarqatilmasin. Raqamli ledgerlar va audit atomik yoziladi. MVPda Redis/Celery/AI shart emas; idempotent management command invoice/session yaratadi, hosting scheduler keyin tanlanadi.

## Ma’lumotlar modeli

Har entityda UUID yoki xavfsiz ichki ID, created_at/updated_at. Instant UTC; o‘quv sana/billing month alohida date. Markaz timezone bir marta Asia/Tashkent.

| Entity | Asosiy maydon va bog‘lanish | Invariant |
| --- | --- | --- |
| User | role, login, active, password hash | Unique login; oxirgi superadmin saqlanadi |
| TeacherProfile | user, name, private_contact | User.role teacher |
| Student | internal_code, name, private_contact, status | Unique code; minimal teacher projection |
| Course | name, default_monthly_price, active | Price >=0 |
| Room | name, capacity, active | Unique name, capacity>0 |
| Group | course, name, capacity, dates, status | Valid date interval |
| TeachingAssignment | teacher, group, effective dates | Effective permission; tarixiy session snapshot |
| ScheduleRule | group, weekday, local_start/end, room, effective dates | Teacher/room overlap bloklanadi |
| LessonSession | group, start/end UTC, local_date, room/teacher snapshot, status | Unique group/start; cancel tarixni saqlaydi |
| Enrollment | student, group, joined/left, price_override | Overlapping same-group active membership yo‘q |
| SessionRoster | session, enrollment, snapshot name/id | Unique session/enrollment |
| Attendance | roster, status, marked_by, version | Unique roster; server date gate |
| Discount | enrollment, type, value, effective dates, reason | Oyda bitta siyosat; 0–100% yoki <=gross |
| Invoice | enrollment, month, gross, discount, net, nullable due | Unique enrollment/month; immutable snapshot |
| InvoiceAdjustment | invoice, signed_amount, reason, actor | Old amount overwrite yo‘q |
| Payment | student, amount, method, received_at, request_key | Positive; unique idempotency key |
| Allocation | payment, invoice, amount | Same student; payment/invoice limitlari |
| Refund | payment, amount, paid_at, reason, key | Refund total<=receipt; allocation reversal |
| Expense | category, amount, paid_at, reversal_of | Append history; double reversal yo‘q |
| SalaryAgreement | teacher, percentage, effective dates | Individual foiz; faqat admin/superadmin |
| Payroll/Payout | teacher, month, accrual snapshot/payment | Unique monthly payroll; payout ledger alohida |
| CoinWallet | student, cached_balance, version | Balance ledger yig‘indisiga teng |
| CoinTransaction | wallet, signed_amount, kind, group, actor, reason, reversal_of, key | Append-only; unique key/reversal |
| Reward | name, coin_price, stock, active | Price>0, stock>=0 |
| Redemption | student, reward, price snapshot, quantity, status, key | Balance+stock atomik; cancel once |
| ReportSnapshot | month, version, formula_version, generated_by | Historical version saqlanadi |
| AuditEvent | actor, action, entity/id, safe before/after, reason, at | Secret/full student payloadsiz |
| IdempotencyRecord | actor, operation, key, payload_hash, result | Unique actor+operation+key; mismatch409 |

## Transaction va parallel ishlash

- Redeem: wallet va reward row `SELECT FOR UPDATE`; balans/stock tekshirish; ledger+redemption+stock+audit bir transaction. Bir xil lock tartibi, deadlock uchun bounded retry.
- Payment/refund: payment/invoice rowlarni lock qil; allocation/refund yig‘indisini transaction ichida tekshir. Unique request key internetdagi retryga qarshi.
- Jadval: appdagi overlap check yolg‘iz yetmaydi; PostgreSQL interval exclusion constraint yoki teacher+room lock bilan konflikt tekshiruvini serializatsiya qilish. Shu kunning session yaratish va reschedule poygasini test qilish.
- Invoice/session generation unique constraint bilan qayta bajarilganda duplicate chiqarmaydi. Reporting consistent snapshot transactionidan o‘qiydi.
- Davomat optimistic version: kutilgan version mos bo‘lmasa409; date va permission yozish vaqtida qayta tekshiriladi.
- Idempotency records muhim ledger bilan birga saqlanadi; moliyaviy keylar muddati tugab duplicatega yo‘l ochmasin. Bulk atomic.

## HTTP kontrakt namunasi

Bu endpointlar majburiy alohida REST layer emas; server view amal kontrakti sifatida ham qo‘llanadi. Barcha mutation POST/PATCH va CSRF himoyali.

| Amal | Ruxsat | Muhim validatsiya |
| --- | --- | --- |
| POST /staff/teachers | Admin+ | Role hardcoded TEACHER, inputdan escalation yo‘q |
| POST /groups, /schedule | Admin+ | Collision, effective dates, capacity |
| GET /teacher/groups | Teacher | Faqat assignmentdagi guruhlar |
| PUT /sessions/{id}/attendance | Admin+ yoki tegishli teacher | Date gate, roster, version, cancellation |
| POST /students/{id}/coins | Admin+ yoki tegishli teacher | Positive amount, reason, group scope, key |
| POST /coin-transactions/{id}/reverse | Admin+ | Original/reversal uniqueness, reason |
| POST /redemptions | Admin+ | Balance/stock lock, key |
| POST /invoices/generate, /payments, /refunds | Admin+ | Period/snapshot/allocation/key |
| GET /reports/monthly, /reports/export | Admin+ | Teacher403, no-store, CSV safety |

Unauthorized401/login redirect, denied403, foreign object404, invalid422 yoki form400 (bittasi izchil tanlanadi), conflict409. UI vakolatni chiroyli tushuntiradi; API private resource borligini sizdirmaydi.

## Test va deploy

Unit: fee/discount/report formulas/date policy. Integration: haqiqiy PostgreSQL constraints, row locks, transaction isolation, object access, duplicate submit. Browser E2E: uch rol, mobil davomat, admin onboarding. CI: lint, tests, migration drift, dependency scan; test uchun sun’iy seed. SQLite concurrency dalili sifatida qabul qilinmaydi.

Production topologiya: TLS reverse proxy → WSGI/ASGI web → private PostgreSQL; static assets public, uploads private. Development debug productionda o‘chiq, env secretlari deploy tizimida, migration alohida release step. Hosting vendor va hajmi hali tanlanmagan. Observability: health/readiness, structured sanitized errors, DB backup va failure signal; xodim/o‘quvchi kontaktlari logda yo‘q.

## P2 amaliy aniqliklar — 2026-11-14

TeachingAssignment/Enrollment end sanasi inclusive; `daterange(start,end,[])` GiST exclusion constraint bilan bir guruhdagi ustma-ust davrlar rad etiladi (enrollmentda student ham teng). Group row lock capacity yozuvlarini turli adminlarda serializatsiya qiladi. Teacher querysi assignment oralig‘ini bitta correlated EXISTS bilan tekshiradi; boshqa teacherning joriy assignmenti eski teacherga ruxsat bermaydi. Teacherga model obyektlari emas, minimal dict projection beriladi.

P2da operativ AuditEvent academicsda turadi; credentials/contacts/student full payload auditga ko‘chirilmaydi. Before/after faqat safe maydonlar; archive/close reason bilan. Billing/coin auditlari keyingi modullarda atomik shu shaklda bog‘lanadi. Django admin sayti hozir umuman ulanmagan; custom management ekranlari ishlaydi. `btree_gist` extensionini migratsiyada yaratish yoki oldindan o‘rnatish zarur.

## 2026-11-18 — D11 ota-ona kontakti

Student.parent_contact va parent_contact_name yangi yaratish/tahrir hamda yangi enrollmentda majburiy. Eski yozuvlar bo‘sh qiymat bilan saqlanadi, yetishmagan kontakt belgilanadi; fake backfill yo‘q. Telefon format validator7–15 raqam va odatiy separatorlarni qabul qiladi, mamlakat cheklovi yo‘q. Teacher safe dict projectioniga faqat o‘zining scoped o‘quvchisi uchun shu ikki maydon qo‘shildi; own phone/notes/finance hali yopiq. Foydalanuvchi talabi bilan plain text, qo‘ng‘iroq tugmasi yo‘q. Migration0005.
