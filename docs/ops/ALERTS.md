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

[Prometheus qoidalari](../../deploy/monitoring/prometheus-rules.yml) blackbox `sarhad-readyz`, Node Exporter `sarhad-node` va backup vaqt metrikasini kutadi. [Loki qoidalari](../../deploy/monitoring/loki-rules.yml) yuqoridagi log stream uchun. Router va oluvchilarni egasi tasdiqlaydi.

Sentry DSN ixtiyoriy. Eventlarda xato turi va qisqartirilgan stack frame kodi bor. Xabar, user, moliyaviy qiymat, URL, cookie, request body, stack local va breadcrumb eventga kiritilmaydi. Trace va SDK log yuborilishi o‘chirilgan. Stagingda sun’iy xato bilan ingest va alertning haqiqiy oluvchiga borishi tasdiqlanadi.

Stagingda readiness uzilishi, 5xx test signali, muddati yaqin test TLS, disk uchun sun’iy threshold va o‘tkazib yuborilgan backup heartbeat orqali yuborish marshrutini tekshiring. Test signallarini productionda yaratish uchun bu yo‘riqnoma ruxsat bermaydi.


## Sozlash va lokal tekshiruv

- [Prometheus namunasi](../../deploy/monitoring/prometheus.example.yml) bitta muhit uchun. Staging va production uchun alohida konfiguratsiya va qoida baholashdan foydalaning. Targetlar va muhit labelini almashtiring. [Blackbox moduli](../../deploy/monitoring/blackbox.yml) HTTPS, HTTP 200 va `ready` javobini birga talab qiladi. Ichki CA ishlatilsa uning ishonch zanjirini exporterga bering.
- Backup systemd xizmati muvaffaqiyatli tugaganda `/var/lib/sarhad-backup/<muhit>/sarhad-backup.prom`ga Unix timestamp sekundlarida `sarhad_backup_last_success_timestamp_seconds` metrikasini yozadi. Shu hostdagi Node Exporter uchun `--collector.textfile.directory=/var/lib/sarhad-backup/staging` yoki production yo‘lini ko‘rsating. Bir hostda ikkala muhit bo‘lsa, muhitlarni alohida exporter targetlari orqali ajrating. Metrika yo‘q yoki 26 soatdan eskirgan bo‘lsa, 10 daqiqadan keyin alert ishlaydi. RPO alohida qabul qilinadi. [Node Exporter textfile qo‘llanmasi](https://github.com/prometheus/node_exporter#textfile-collector).
- Maxsus HTTPS heartbeat adapteri uchun `BACKUP_HEARTBEAT_URL` ixtiyoriy. Prometheus konfiguratsiyasida bitta muhitdan metrikani bitta manbadan oling.
- [Alertmanager namunasi](../../deploy/monitoring/alertmanager.example.yml) Prometheus’dan kelgan alertni operator webhook’iga uzatadi. Har muhitga egasi tasdiqlagan HTTPS endpointni secret store’dan `/run/secrets/sarhad-alert-webhook-url` sifatida read-only ulang. Endpoint Alertmanager JSON formatini qabul qilishi kerak. Prometheus misolidagi `alertmanager:9093`ni shu muhitning ichki manziliga moslang. Stagingda `firing` va `resolved` xabarlarini oluvchi tasdiqlaydi. [Alertmanager webhook konfiguratsiyasi](https://prometheus.io/docs/alerting/latest/configuration/#webhook_config).
- Prometheus katalogida `promtool check config prometheus.example.yml` va `promtool test rules prometheus-rules.test.yml` ishlating. Blackbox uchun `blackbox_exporter --config.file=blackbox.yml --config.check`. Loki qoidalarini vaqtinchalik nusxada `lokitool rules lint loki-rules.yml` bilan tekshiring. Lint fayl formatini qayta yozishi mumkin.
- Compose ilovaga `app_egress` tarmog‘i orqali chiqish marshruti beradi. Hosting darajasida ruxsat etilgan Sentry endpointini cheklashni operator sozlaydi. DSN secret store orqali beriladi.
- Lokal regressiya Django 500 javobidan chiqqan Sentry eventini in-memory transportda o‘qiydi. URL/so‘rov qiymati, cookie, forma qiymati va maxfiy local marker yo‘qligi tekshiriladi. Tashqi collector va alert oluvchilarini egasi bilan sozlang.
