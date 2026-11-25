# R41 monitoring va alertlar

App stdout/stderr loglaridan `event=http_request` JSON yozuvini qabul qiling. Uning maydonlari request ID, method, route nomi, status va millisekund. Collector log streamini `service=sarhad` hamda `environment=staging|production` bilan belgilang. Caddy/Gunicorn xom access logini shu streamga qo‘shmang. Docker log rotation 10 MB × 5.

| Alert | Boshlang‘ich chegarasi | Oluvchi | Birinchi tekshiruv |
| --- | --- | --- | --- |
| 5xx | 5 daqiqada 2% yuqori, 5 daqiqa davomida | Navbatchi operator | Request ID, readiness, so‘nggi reliz |
| p95 | 2 s dan yuqori, 10 daqiqa davomida | Agent/operator | Sekin route nomi va DB yuklamasi |
| DB yoki schema readiness | Ketma-ket 2 daqiqa | Navbatchi operator | DB health, connection va migratsiya natijasi |
| Disk | 80% dan yuqori, 10 daqiqa | Server egasi | Docker va PostgreSQL disk joyi, retention |
| Backup | 26 soat ichida muvaffaqiyat signali kelmagan | Operator va egasi | Timer, object marker, S3 ruxsat va disk |
| TLS | Bajarilish muddati 14 kundan kam | Server egasi | DNS, ACME va Caddy sertifikat saqlovi |
| Login | 5 daqiqada 20 dan ortiq rad etilgan POST, 5 daqiqa davomida | Vakolatli operator | Throttle, takroriy recovery va real foydalanuvchi uzilishi |

[Prometheus qoidalari](../../deploy/monitoring/prometheus-rules.yml) blackbox `sarhad-readyz`, node exporter `sarhad-node` va heartbeat timestamp metrikasini kutadi. Heartbeat pushning kelmasligini tanlangan servisda alohida signalga ulang. [Loki qoidalari](../../deploy/monitoring/loki-rules.yml) yuqoridagi log stream uchun. Router va oluvchilarni egasi tasdiqlaydi.

Sentry DSN ixtiyoriy. Eventlarda xato turi va qisqartirilgan stack frame kodi bor. Xabar, user, moliyaviy qiymat, URL, cookie, request body, stack local va breadcrumb eventga kiritilmaydi. Trace va SDK log yuborilishi o‘chirilgan. Stagingda sun’iy xato bilan ingest va alertning haqiqiy oluvchiga borishi tasdiqlanadi.

Stagingda readiness uzilishi, 5xx test signali, muddati yaqin test TLS, disk uchun sun’iy threshold va o‘tkazib yuborilgan backup heartbeat orqali yuborish marshrutini tekshiring. Test signallarini productionda yaratish uchun bu yo‘riqnoma ruxsat bermaydi.
