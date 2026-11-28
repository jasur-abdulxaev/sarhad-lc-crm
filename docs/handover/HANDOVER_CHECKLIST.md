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


## Tashqi stagingni boshlash tartibi

2026-11-27. GitHub repo API tekshiruvida `staging` va `production` Environment’lari topilmadi, ro‘yxatdagi self-hosted runnerlar 0 va uchta release flagdan birortasi yoqilmagan. [Production tasdiq tekshiruvi](../ops/RELEASE.md#production-tasdiq-tekshiruvi) main’da.

1. **Egasi** tasdiqlangan staging Linux hostini, DNS/TLS manzilini va S3-mos offsite saqlovni ajratadi. Staging DB va sun’iy admin hisobi uchun operatorni belgilaydi.
2. **Operator** GitHub’da staging Environment va `sarhad-staging` labeli bilan Linux runnerni ro‘yxatga oladi. Runner holatini GitHub’da `Idle` sifatida ko‘radi. Serverda Compose, Caddy, ajratilgan DB rollari va secret store ni [muhit tartibi](../ops/ENVIRONMENT.md) bo‘yicha sozlaydi. [GitHub runner yo‘riqnomasi](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/add-runners)
3. **Egasi va operator** repo publish flagini yoqib, [birinchi staging bootstrapini](../ops/RELEASE.md#bosh-staging-bazasida-birinchi-reliz) bajaradi. Admin login va HTTPS smoke o‘tgach staging flagini yoqadi. Yashil main CI’dan keyin staging workflow havolasi, aniq SHA/digest, TLS/readyz va sun’iy login hamda darslar smoke natijasini yozadi.
4. **Operator** [alert](../ops/ALERTS.md) va [offsite restore](../ops/BACKUP_RESTORE.md) sinovlarini bajaradi. Alert turi, qabul vaqti va oluvchi, restore fingerprinti, nusxa yoshi va tiklash vaqtini qayd qiladi. **Egasi** retention va RPO/RTOni yozma tasdiqlaydi.
5. **Egasi** production Environment’ni required reviewer va faqat main qoidasiga moslab, staging hamda restore dalilini ko‘rgach production flag bo‘yicha qaror qiladi. [GitHub Environment yo‘riqnomasi](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)

Topshirish qaydiga staging URL, runner holati, CI/digest, alert va offsite dalil havolalari kerak. Token, parol, age private key yoki haqiqiy o‘quvchi yozuvlarini qaydga qo‘shmang.
