# P8 topshirish ro‘yxati

| Band | Egasi | Holat | Tugadi mezoni |
| --- | --- | --- | --- |
| R41 repo konfiguratsiyasi | Agent | Main’da. Lokal TLS/DB rollari, restore, monitoring va release smoke dalillari bor | [PR #11](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/11), [#12](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/12), [#24](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/24), [#25](https://github.com/jasur-abdulxaev/sarhad-lc-crm/pull/25) |
| Tashqi staging va monitoring | Jasurbek, operator | Ochiq | Server/DNS, TLS, runner, DB rollari va ishlaydigan staging. Sinov alerti oluvchiga yetgan |
| Offsite va recovery | Jasurbek, operator | Ochiq | Bucket, kalit saqlovi, retention va alohida hostda restore hisobotida vaqt/fingerprint mos. RPO/RTO yozma tasdiq |
| O02 va D24 | Admin, teacher | Mustaqil qabul ochiq | [O02](../ADMIN_PRACTICE.md) va [D24](../acceptance/CORE_HANDOVER.md) jadvallari bajaruvchi tomonidan to‘ldirilgan |
| R42 | Jasurbek, vakolatli operator | [Sun’iy preview dalili](../migration/R42_SYNTHETIC.md) bor, real import pauzada | Egasi ko‘lamni ochib, mapping, qoldiq siyosati, real dry-run va nol reconciliation farqini tasdiqlaydi |
| Pilot | Jasurbek, admin | [Reja taklifi](../pilot/PILOT_PLAN.md) tayyor, egasi qarori ochiq | Guruh, davomiylik va GO/NO-GO mezoni yozma kelishiladi. Yakunda egasi imzolaydi |

[Runbook](../ops/RUNBOOK.md) · [Admin](../users/ADMIN_GUIDE.md) · [Teacher](../users/TEACHER_GUIDE.md)
