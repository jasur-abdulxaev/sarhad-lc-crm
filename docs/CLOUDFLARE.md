# Cloudflare imkoniyatlari va Sarhad

2026-12-22 da rasmiy hujjatlar bo‘yicha ko‘rib chiqildi. Narxlar o‘zgarishi mumkin: https://developers.cloudflare.com

## Ishlatamiz

| Xizmat | Sarhadda nima qiladi | Narx |
|---|---|---|
| Workers | Saytning kirish nuqtasi | Workers Paid, oyiga $5 dan |
| Static Assets | CSS, JS, rasmlar | bepul |
| Durable Objects | Django va asosiy baza | Paid ichida: 1 mln so‘rov, 400 000 GB-s, 5 GB |
| D1 | Har kungi zaxira nusxa | Paid ichida: 5 GB |
| Cron Triggers | Tungi zaxira, muzlagan coinlar, uyg‘otish | Paid ichida |
| Images | O‘quvchi va sovg‘a rasmini kesish | oyiga 5 000 tagacha bepul |
| Workers Logs | Xatolarni ko‘rish | Paid ichida chegaralangan hajm |

## Domen olingandan keyin

- **Registrar va DNS:** domenni tannarxida olish.
- **SSL/TLS, DDoS himoyasi:** avtomatik, bepul.
- **WAF rate limiting:** login sahifasiga bitta bepul qoida.
- **Turnstile:** parol terib ko‘ruvchi botlarga qarshi, bepul (20 tagacha vidjet).
- **Web Analytics:** cookie’siz tashrif statistikasi, bepul.
- **Email Routing:** `info@domen` manzilini Gmail’ga yo‘naltirish, bepul.

## Keyinroq foyda berishi mumkin

- **R2:** video yoki katta o‘quv materiallari paydo bo‘lsa (10 GB bepul).
- **Queues:** Telegram xabarlari ko‘payib, qayta yuborish kerak bo‘lsa.
- **Cloudflare Access:** xodimlar paneliga ikkinchi eshik.
- **Workers AI:** masalan, o‘qituvchiga test qoralamasi. O‘quvchi ma’lumoti yuborilmaydi.

## Hozir kerak emas

KV, Hyperdrive, Containers, Vectorize, Stream, Realtime, Load Balancing, Argo, Waiting Room, Zaraz, Zero Trust tarmoq xizmatlari va Enterprise mahsulotlari. Bitta markaz uchun ular murakkablik qo‘shadi, foyda bermaydi.

## Internetga chiqarish tartibi

1. Egasi Workers Paid’ni yoqadi.
2. D1 bazasi yaratiladi va uning ID’si `cloudflare/worker/wrangler.jsonc` ga yoziladi.
3. `sh cloudflare/worker/build.sh ./build`, `build` ichida kutubxonalar va deploy:
   `uv pip install --python-platform linux --target python_modules --only-binary :all: django==5.2.20 tzdata pyotp==2.12.1 workers-runtime-sdk==1.9.7`, `touch python_modules/pyvenv.cfg`, `npx wrangler@4.176.2 deploy`. (`pywrangler` ham shuni qiladi, lekin Windows uni bloklaydi.) Sirlar: `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`.
4. Birinchi ega: egasi o‘zi `python cloudflare/worker/setup.py egasi` ni ishga tushiradi. Bo‘sh bazada superadmin `egasi` va administrator `admin` yaratiladi, ikkalasi birinchi kirishda parolini almashtiradi. Vaqtinchalik parollar `.local/kirish.html` da. Keyin shu fayl va `SARHAD_FIRST_*` sirlari o‘chiriladi. Bot tokeni: `python cloudflare/worker/setup.py bot`.
5. Tungi nusxa ogohlantirishi (D98): egasi saytdagi profilida «Telegramga ulash» ni, keyin «Sinov xabarini yuborish» ni bosadi. Alohida sir kerak emas.
6. Tekshiruv: login, coin poygasi, D1 nusxasi, sovuq start, haqiqiy telefon va Telegram.

## Nusxadan tiklash

1. `wrangler.jsonc` da `SARHAD_OBJECT` yangi nom oladi (masalan `centre-2`), `SARHAD_RESTORE_DAY` ga nusxa kuni yoziladi (`2027-01-15`).
2. Deploy qilinadi va sayt ochiladi: yangi bo‘sh bazaga o‘sha kunning nusxasi yuklanadi. Eski baza o‘zgarmaydi.
3. O‘quvchilar soni va pul tekshiriladi, keyin `SARHAD_RESTORE_DAY` olib tashlanadi.
4. Mashq qilindi (2026-12-29, haqiqiy Cloudflare, alohida vaqtinchalik nusxa, namuna ma’lumot): 835 yozuv 2,7 s da nusxalandi, yangi bazaga 11 s da tiklandi. Tiklangan 832 yozuv nusxa bilan SHA-256 bo‘yicha aynan bir xil, qolgan 3 tasi ataylab ko‘chirilmaydigan kirish hisoblagichi (`accounts.loginthrottle`).
