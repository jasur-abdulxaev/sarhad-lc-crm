# R41 backup va restore

## Backup

1. Egasi S3-mos bucket yaratadi. Upload roli faqat kerakli prefixga PutObject va operatsion HEAD uchun cheklangan huquq oladi. Restore roli GetObject/ListBucket bilan alohida. Bucket lifecycle, versioning va alert egasini yozing.
2. Vakolatli operator age key pair yaratadi. Backup uchun public recipient ishlatiladi. Private identity alohida secret store va avariya uchun nazoratli zaxirada turadi. Restore drillga faqat vaqtincha read-only ulansin.
3. [Deploy env namunasidagi](../../deploy/.env.example) backup qiymatlarini server secret store’dan bering. `docker compose -p <project> -f deploy/docker-compose.prod.yml build backup`, so‘ng `run --rm --no-deps backup` orqali qo‘lda sinang.
4. Dumper bitta PostgreSQL snapshotidan `pg_dump -Fc` va 41-jadval fingerprintini oladi. Ularni tmpfs’da yig‘adi, age bilan shifrlaydi va shifrlangan obyektni rclone orqali yuklaydi. SHA-256 marker fayli oxirida uzatiladi. Restore faqat marker mavjud obyektni oladi.
5. Linuxda [systemd timer](../../deploy/systemd/sarhad-backup@.timer) va [service](../../deploy/systemd/sarhad-backup@.service) fayllarini `/etc/systemd/system/`ga `0644` ruxsati bilan o‘rnating va `systemctl daemon-reload`ni bajaring. Har bir muhitning tasdiqlangan checkoutini `/opt/sarhad/staging` yoki `/opt/sarhad/production`da saqlang. Xizmat `/etc/sarhad/<muhit>.env` va `/etc/sarhad/backup-<muhit>.env` fayllarini o‘qiydi. Ikkinchi faylga shu muhitning S3 prefixi, yuklash roli va age recipientini bering. Compose uchun kerakli `SARHAD_IMAGE` tasdiqlangan reliz digestiga teng bo‘lsin. Backup image’ni aynan shu loyiha va checkoutdan quring.
   - Stagingda `systemctl start sarhad-backup@staging.service` bilan bir martalik backup o‘tkazing. S3 marker va [Node Exporter orqali heartbeat](ALERTS.md#sozlash-va-lokal-tekshiruv)ni tekshiring. So‘ng `systemctl enable --now sarhad-backup@staging.timer` orqali kunlik 02:00 Asia/Tashkent rejimini yoqing.
   - Production timeri `sarhad-backup@production.timer`. Vakolatli operator uni staging restore dalili va egasi tasdig‘idan keyin tegishli hostda yoqadi. Eski `sarhad-backup.timer` o‘rnatilgan bo‘lsa, yangi timer tekshirilgach eski jadvalni o‘chiring.
   - Heartbeat to‘xtagandagi alertni sun’iy stagingda va tegishli oluvchi bilan tekshiring.
6. Taklif etilgan retention 35 kunlik nusxalar. Uni bucket lifecycle orqali o‘rnating. Skript bucket va tarixiy obyektlarni o‘chirmaydi.

Taklif etilgan **RPO ≤24 soat, RTO ≤4 soat**. Kunlik backup bu RPOning jadval maqsadi. Backup uzilishi, katta hajm va tashqi tiklash alohida o‘lchanadi. Backup hajmi oshsa tmpfs, xotira chegarasi va backup oynasini qayta hisoblang.

## Restore drill

- Faqat alohida test yoki staging PostgreSQL hostidan foydalaning. Source va restore hostlari boshqa IPga yechilishi shart. Skript yangi `sarhad_restore_<id>` bazasini yaratadi. Mavjud bazaga restore yoki drop bajarmaydi.
- Backup image’ga ikki host va S3-mos endpointga marshrut bering. Restore operatoriga vaqtinchalik CREATEDB roli, restore identity va sun’iy admin loginini secret store orqali bering.
- `SARHAD_RESTORE_ENV=staging`, `RESTORE_PGHOST`, `RESTORE_PGPORT`, `RESTORE_PGUSER`, `RESTORE_PGPASSWORD`, `RESTORE_AGE_IDENTITY_FILE`, `SARHAD_DRILL_USERNAME`, `SARHAD_DRILL_PASSWORD` ni runner muhitida sozlang. Compose `run` uchun restore o‘zgaruvchilarini nomi bilan `-e` orqali uzating va identity faylini `-v <identity>:/keys/drill.age:ro` bilan ulang. `RESTORE_AGE_IDENTITY_FILE=/keys/drill.age` konteyner ichidagi manzil. `docker compose … run --rm --no-deps -e SARHAD_RESTORE_ENV -e RESTORE_PGHOST -e RESTORE_PGPORT -e RESTORE_PGUSER -e RESTORE_PGPASSWORD -e RESTORE_AGE_IDENTITY_FILE -e SARHAD_DRILL_USERNAME -e SARHAD_DRILL_PASSWORD -v <identity>:/keys/drill.age:ro backup restore` oxirgi markerli obyektni oladi. Restore operatori uchun `RCLONE_CONFIG_OFFSITE_ACCESS_KEY_ID` va `RCLONE_CONFIG_OFFSITE_SECRET_ACCESS_KEY` ham o‘qish rolining qiymatlari bilan uzatiladi. Maxsus nusxa uchun `--object <archive>`.
- JSON natijada fingerprintlar, migratsiya, login, readiness va o‘tgan vaqt bo‘lishi kerak. JSONdagi mahalliy restore vaqti tashqi RTO ko‘rsatkichi sifatida ishlatilmaydi.
- Chiqish kodi 0 bo‘lmasa S3 obyekt/marker, identity, restore DB roli va sun’iy loginni tekshiring. Nosoz drill yangi ajratilgan bazada qoladi. Uni tahlil qilish va disk saqlash tartibini operator kelishadi.

### Tanlov

Custom-format pg_dump kichik markaz uchun boshlang‘ich yechim. pgBackRest va WAL arxivi qisqaroq RPO yoki point-in-time recovery talab etilganda ko‘rib chiqiladi. U DB qo‘shimcha sozlamalari, retention va tiklash jarayoni testlarini talab qiladi. [PostgreSQL pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html) · [rclone S3](https://rclone.org/s3/)
