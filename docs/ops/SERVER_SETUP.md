# R41 serverni tayyorlash

Server va DNSni egasi yaratadi. Har muhit uchun alohida Compose project, ma’lumot va secretlar kerak.

1. Supportdagi Linux, Docker Engine va Compose v2 o‘rnating. Avtomatik xavfsizlik yangilanishini va disk monitoringini yoqing.
2. Alohida operator hisobiga SSH public key bering. Ishlashi tasdiqlangach parol orqali SSH va root loginini o‘chiring. SSHni boshqaruv tarmog‘i yoki tasdiqlangan IP oralig‘iga cheklang. Internetga ochiq SSH uchun sshd loglari va fail2ban siyosatini tekshiring.
3. Firewall orqali HTTP 80, HTTPS 443 va boshqaruv SSH portini ruxsatlang. PostgreSQL va Gunicorn Docker ichki tarmoqlarida qoladi.
4. Cloudflare DNS’da (D41) domenning A yoki AAAA yozuvlarini serverga yo‘naltiring. Avval **DNS only** holatida qoldiring, shunda Caddy sertifikat oladi. ACME uchun domen portlari tashqaridan ishlashini tekshiring. Proxy keyin yoqilsa, SSL rejimi Full (strict) bo‘lsin.
5. Tasdiqlangan image digestini va [muhit sozlamalarini](ENVIRONMENT.md) tayyorlang. Compose konfiguratsiyasini `config --quiet` bilan tekshiring.
6. `docker compose --env-file <env> -p <project> -f deploy/docker-compose.prod.yml up -d --wait db` buyrug‘i bilan yangi sintetik staging bazasini boshlang. Xuddi shu argumentlar bilan `run --rm migrate`, keyin `up -d --wait app proxy` bajaring.
7. `/healthz/`, `/readyz/`, `/login/` HTTPS statuslari va stagingdagi vakolatli operator smoke natijasini qayd eting.

Lokal prod-like sinov uchun `SARHAD_SITE=https://localhost`, `SARHAD_CADDYFILE=./Caddyfile.local`, `SARHAD_BIND=127.0.0.1` va bo‘sh host portlarini o‘rnating. HTTPSni aynan shu Compose loyihasining Caddy lokal CA sertifikati bilan tekshiring. Lokal CAni productionga ko‘chirmang. Lokal DB faqat sun’iy bo‘lsin.
