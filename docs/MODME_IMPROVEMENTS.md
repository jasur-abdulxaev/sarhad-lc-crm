# Modme kuzatuvi asosida Sarhad LC yaxshilanishlari

2026-11-19 kuni Modme kabinetida jadval, guruhning davomat jurnali va gamifikatsiya bo‘limi kuzatildi. Ko‘rilgan kabinetda guruhlar menyudan ochiladi, jurnal dars sanalari va coin ustunlarini birlashtiradi, gamifikatsiyada reyting ko‘rinadi. Kuzatuv davomida ma’lumotlar o‘zgartirilmadi.

| Tartib | Sarhad LC’dagi bo‘shliq va o‘zgarish | Qabul mezoni | Holat |
| --- | --- | --- | --- |
| 1 | Bosh sahifadagi bugungi dars yonidan oylik jurnalni ochish imkonini berish. | O‘qituvchi bugungi darsdan o‘z guruhining jurnaliga bir bosishda kiradi. Dars tafsiloti va bekor qilingan dars holati ko‘rinadi. | Bajarildi |
| 2 | Ko‘p sanali jurnalda bugungi faol dars ustuniga tez o‘tish tugmasini qo‘shish. | Tugma bugungi faol dars ustunini ko‘rsatadi. Bugungi dars yo‘q yoki boshqa oy ochilgan bo‘lsa, tugma ko‘rinmaydi. | Bajarildi |
| 3 | Jurnaldan shu guruhning mavjud oylik coin reytingiga havola qo‘shish. | Havola aynan ochilgan guruh reytingiga olib boradi. Begona guruhga kirish serverda rad etiladi. | Bajarildi |
| 4 | Front G 3 jurnalidagi alohida davomat amallaridan kelib chiqib, Sarhad’da bugungi katakka bevosita **Keldi** va **Kelmadi** tanlovlarini qo‘shish. | Har bir holat bir bosishda saqlanadi. Belgini olib tashlash va joriy holatni o‘qish mumkin. Oldingi va kelgusi sanalar o‘qish uchun qoladi. | Bajarildi |
| 5 | Sarhad’da guruhlar tugmalari orqali o‘tayotganda ochiq jurnal oyini olib o‘tish. | Tanlangan oy boshqa biriktirilgan guruhda ham ochiladi. Joriy oy tugmasi joriy oyga qaytaradi. | Bajarildi |
| 6 | Modme’dagi kabi biriktirilgan guruhlarni Sarhad asosiy menyusidan bevosita ochish. | Desktop yon menyusi va mobil menyuda faqat faol biriktirilgan guruhlar ko‘rinadi. Havola jurnalni ochadi, ochiq guruh ajratiladi va jurnaldan o‘tilganda tanlangan oy saqlanadi. | Bajarildi |
| 7 | Darsga mavzu yozish va uni oylik jurnalning sana ustunida ko‘rsatish. | O‘qituvchi o‘z guruhidagi bekor qilinmagan dars mavzusini saqlaydi va qayta ochadi. | Bajarildi |
| 8 | Dars baholarini alohida bo‘limda yuritish. | Dars ro‘yxatidagi o‘quvchilar uchun 0–100 ball saqlanadi. Bo‘sh qiymat belgilanmagan holatni ifodalaydi. | Bajarildi |
| 9 | Guruhga onlayn dars va o‘quv materiallari havolasini biriktirish. | O‘qituvchi o‘z guruhida havola qo‘shadi, ochadi, tahrirlaydi va arxivlaydi. | Bajarildi |
| 10 | Darsga imtihon biriktirish va natijalarini yuritish. | Bir darsda bitta imtihon bo‘ladi. Natijalar dars ro‘yxati bo‘yicha saqlanadi va oddiy dars bahosidan alohida ko‘rinadi. | Bajarildi |
| 11 | Modme’dagi xona jadvali asosida Sarhad darslar ro‘yxatiga sana va xona filtrlari qo‘shish. | Sana va xona birga ishlaydi. O‘qituvchi faqat o‘ziga ko‘rinadigan darslar va shu darslarning xonalarini ko‘radi. | Bajarildi |

Sarhad LC’da sanalar bo‘yicha jurnal, ikki tomonga surish, bugungi va jami coin, jurnaldan coin berish hamda guruh reytingi avvaldan mavjud. Yuqoridagi bandlar shu imkoniyatlarga kirishni qisqartiradi.

Tekshiruvda 140 PostgreSQL testi o‘tdi. Edge’da 320, 390, 768, 1100 va 1440 px kengliklarda bosh sahifadan jurnalga o‘tish, bugungi ustunni ko‘rsatish, reyting havolasi va boshqa oyda tugma chiqmasligi tekshirildi. Sarhad LC’ning lokal training muhiti yangilandi.

Modme’ning admin, o‘quvchi boshqaruvi, to‘lov va hisobot oqimlari ushbu kabinetda kuzatilmadi. Ular ko‘rilganda topilmalar shu hujjatga qo‘shiladi.

## 2026-11-19 — Front G 3 guruh sahifasi

- Chap menyuda biriktirilgan guruhlar alohida havola. Front G 3 sahifasida guruh ro‘yxati, telefon ustuni va davomat jurnali bor.
- 1320 px kenglikda jurnal gorizontal suriladi. Noyabr uchun 12 dars sanasi seshanba, payshanba va shanbaga to‘g‘ri keladi. Sana ustunlaridan keyin **Today**, **Current** va **Coin** turadi. Davomat katagida **Was** va **Not** alohida tugma. Coin miqdori qatorning o‘zida kiritiladi.
- 390 px kenglikda desktop jurnali yashiringan, uch ustunli ro‘yxat ko‘rinadi. Sarhad’da gorizontal jurnal mobil ekranda ham mavjud.
- **Grade** yorlig‘i sana ustunli jadvalni ochadi. **Online lessons and materials** yorlig‘ida dars qo‘shish boshqaruvi bor. **Exams** yorlig‘ida bu kuzatuvda jadval yoki amal ko‘rinmadi. Uch bo‘lim bo‘yicha Sarhad talabi hali belgilanmagan.
- Kuzatuvda menyu va yorliqlar ochildi. Davomat, coin, baho, kontakt yoki boshqa yozuvga o‘zgartirish kiritilmadi.

Sarhad tekshiruvi: 140 PostgreSQL testi o‘tdi. Edge’da **Kelmadi → Keldi → Belgilanmagan** ketma-ketligi saqlandi va qayta ochildi. 320, 390, 768 va 1440 px kengliklarda amallar bosilishi, guruhlar o‘rtasida oy saqlanishi, coin berish, eski/kelgusi davomatning o‘qish rejimi va begona guruh uchun 404 tekshirildi.

## 2026-11-19 — qolgan biriktirilgan guruhlar

G2, front-5 va front G 6 jurnallari ham ochildi. Noyabr uchun tegishlicha 13, 12 va 12 dars ustuni ko‘rindi. Uchalasida coin ustuni va dars mavzusi boshqaruvi bor. Guruh sahifalari o‘rtasida chap menyudan bevosita yurish mumkin. Dars mavzusi qayerda saqlanishi va Sarhad’da kim uni tahrirlashi bo‘yicha talab ochiq.

Sarhad tekshiruvi: 140 PostgreSQL testi va Ruff o‘tdi. Edge’da desktop va mobil menyudan jurnal ochilishi, joriy guruh ajratilishi, oy saqlanishi, begona guruh havolasi chiqmasligi va uning manziliga 404 qaytishi tekshirildi.

## 2026-11-19 — dars mazmuni va baholash

Sarhad’da 7–10-bandlar guruh sahifasidagi alohida bo‘limlardan ochiladi. O‘qituvchi faqat o‘z faol guruhida, mavzu va baholash uchun o‘z darslari doirasida ishlaydi. Oddiy baho va imtihon natijasi dars kuni yoki undan keyin kiritiladi. Kelgusi imtihonga nom berish mumkin. Havolalar HTTP/HTTPS bo‘lishi kerak, arxivlangan havola tahrir uchun saqlanadi. Sarhad’da bu bosqichda video va fayllar havola orqali biriktiriladi.

143 PostgreSQL testi, Ruff va migratsiya tekshiruvi o‘tdi. Alohida training bazasida 0006 migratsiyasi qo‘llandi. Edge’da mavzu jurnalda ko‘rindi, oddiy baho va imtihon natijasi alohida saqlandi, havola arxivlandi va begona guruh 404 qaytardi. 320, 390, 768 va 1440 px kengliklarda sahifalar tekshirildi.

## 2026-11-20 — Xonalar bo‘yicha jadval

Modme kabinetida dars jadvali vaqt ustunlari va xona satrlari bilan ko‘rindi. Ko‘rinadigan menyu biriktirilgan guruhlar, gamifikatsiya va hisobga tegishli bo‘limlarni qamrab oldi. Boshqaruv, to‘lov va hisobot menyulari ochilmadi.

Sarhad’da **Darslar va davomat** sahifasida istalgan dars sanasi va xona tanlanadi. **Bugun** tugmasi faol xona filtrini saqlaydi. **Filtrlarni tozalash** sana va xonani bekor qiladi. O‘qituvchi uchun ruxsat doirasi amaldagi darslar selektori bilan tekshiriladi. 144 PostgreSQL testi, Ruff va migratsiya tekshiruvi o‘tdi.
