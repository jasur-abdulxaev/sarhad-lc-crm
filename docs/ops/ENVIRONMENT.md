# R41 muhit o‘zgaruvchilari

Staging va production bir Compose fayldan foydalanadi. Har muhitning qiymatlari o‘zining server secret store yoki cheklangan ruxsatli env faylidan olinadi. [Namuna](../../deploy/.env.example)

| Nomi | Majburiy | Maqsad va manba |
| --- | --- | --- |
| SARHAD_IMAGE | Ha | CI tasdiqlagan immutable image digest yoki reliz tegi |
| SARHAD_DOMAIN, SARHAD_SITE | Ha | Django Host va Caddy TLS manzili. DNS egasi tasdiqlaydi |
| DJANGO_CSRF_TRUSTED_ORIGINS | Ha | Vergul bilan ajratilgan HTTPS originlar. Domen shifrlash konfiguratsiyasiga mos |
| DJANGO_SECRET_KEY | Ha | Har muhit uchun alohida tasodifiy app kaliti, secret store. Kamida 50 belgi, masalan 32 tasodifiy baytning 64 belgili hex ifodasi |
| TELEGRAM_BOT_TOKEN | Ixtiyoriy | O‘quvchi botining tokeni (BotFather). Bo‘sh bo‘lsa Mini App ishlaydi, Telegram xabarlari yuborilmaydi |
| SARHAD_OWNER_MFA_KEYS | Owner login uchun | Owner UUID → Base32 seed JSON; egasi va vakolatli operator boshqaradi |
| PGDATABASE | Ixtiyoriy | Default `sarhad`. Har Compose loyihasida alohida volume |
| SARHAD_DB_ADMIN_PASSWORD | Ha | Boshlang‘ich postgres operator roli, secret store |
| SARHAD_RUNTIME_DB_PASSWORD | Ha | DML runtime roli, secret store |
| SARHAD_MIGRATOR_DB_PASSWORD | Ha | Schema egasi bo‘lgan migrator, release jarayoni |
| SARHAD_BACKUP_DB_PASSWORD | Ha | Faqat o‘qish uchun backup roli, backup operatori |
| SARHAD_PROXY_IP, SARHAD_PROXY_SUBNET, SARHAD_PROXY_DYNAMIC_RANGE | Ixtiyoriy | X-Forwarded sarlavhalariga ishonch uchun Caddy peer, tarmoq CIDR va Caddy IP’ni o‘z ichiga olmaydigan dinamik IP oralig‘i |
| SARHAD_BIND, SARHAD_HTTP_PORT, SARHAD_HTTPS_PORT | Ixtiyoriy | Proxy bind manzili va portlar. Lokal bind 127.0.0.1 |
| SARHAD_CADDYFILE | Ixtiyoriy | Standart Caddyfile ACME ishlatadi. Lokal sinovda `./Caddyfile.local` |

DB rollari yangi volume birinchi marta ishga tushganda yaratiladi. Parol rotatsiyasini vakolatli operator DB roli va secret store’da birga bajaradi. Init skript birinchi startdan keyin avtomatik qayta qo‘llanmaydi. Env faylni repoga yoki Compose konfiguratsiyasining to‘liq chiqishini logga qo‘shmang. `docker compose config --quiet` bilan konfiguratsiyani tekshiring.

Env fayl build contextdan tashqaridagi secret store’da yoki ignored `.local/`da bo‘lsin. `.dockerignore` barcha darajadagi `.env`, `.env.*`, `*.env`, `*.env.*` fayllari hamda `.local`, `.venv`, `.git`ni chiqaradi. CI image ichidagi `/app`da env fayli qolmaganini tekshiradi. Sinovda ishlatilgan marker maxfiy bo‘lmagan, haqiqiy secret bilan probe bajarilmadi. Compose shell muhitini env fayldan yuqori qo‘yadi, shuning uchun lokal sinovda barcha tanlangan qiymatlar process muhitiga ham aniq o‘rnatiladi. `config --quiet` ishlating, to‘liq interpolatsiyalangan konfiguratsiyani logga chiqarmang.
