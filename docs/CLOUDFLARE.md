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
3. `sh cloudflare/worker/build.sh`, sirlar `wrangler secret put` bilan, so‘ng staging deploy.
4. Ma’lumot kerak bo‘lsa: `python manage.py export_data FAYL`, keyin bo‘sh bazaga `cloudflare.transfer.load`. Bulutdagi obyektga yuklash yo‘li staging bosqichida qo‘shiladi.
5. Tekshiruv: login, coin poygasi, D1 nusxasi, sovuq start, haqiqiy telefon va Telegram.
