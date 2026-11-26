# O02 texnik sinov jadvali

2026-11-25. Har mashq sun’iy fixture ustida Django HTTP test client va servis qatlamida sinovdan o‘tkazildi. Mustaqil admin natijasi [qabul qaydida](ACCEPTANCE_LOG.md) yuritiladi. [Besh mashq yo‘riqnomasi](../ADMIN_PRACTICE.md)

| Mashq | Qadamlar | Kutilgan natija | Texnik natija | Holat | Muammo va daraja |
| --- | --- | --- | --- | --- | --- |
| 1 | Admin login → teacher, kurs, xona, guruh, o‘quvchi → assignment va enrollment | Yangi teacher parolini almashtiradi. O‘quvchi guruhga birikadi | Admin login 302, barcha yozuvlar yaratildi, teacher parolini almashtirish majburiy | O‘tdi | Qidiruv va navigatsiya admin mashqida tekshiriladi |
| 2 | Teacher login → parolni almashtirish → darsdan oldin coin → bugun va ertangi dars → kelgan/yo‘q/bekor qilish | Coin 100, bugun tahrirlanadi, ertaga saqlanmaydi, begona guruh va moliya yopiq | Coin 100. Besh ketma-ket davomat holati saqlandi. Ertangi so‘rov 400, begona guruh 404, moliya va CSV 403 | O‘tdi | Katakning klaviatura va sensor qulayligi admin mashqida tekshiriladi |
| 3 | 10% chegirma → invoice preview/issue → ikki to‘lov → refund | 450 000 so‘m invoice, qarz 0 va refunddan keyin 50 000 | Gross 500 000, chegirma 50 000, qarz 0 → 50 000, to‘lov qaydi saqlandi | O‘tdi | Texnik sinovda nuqson qayd qilinmadi |
| 4 | 80 coinlik bitta sovg‘a → topshirish → bekor qilish va bir kalit bilan retry | Hamyon 100 → 20 → 100, stock 1 → 0 → 1 | Hamyon va stock kutilgan qiymatlarda, takroriy bekor qilishda o‘zgarish yo‘q | O‘tdi | Texnik sinovda nuqson qayd qilinmadi |
| 5 | 30% kelishuv → payroll sync → maosh to‘lovi va xarajat → snapshot CSV → teacher deny | Ulush 120 000, qoldiq 20 000, sof cash farqi +290 000, CSV teng, teacher 403 | To‘rt jamlanma va snapshot CSV teng. Qoldiq 20 000. Teacherning payroll, kelishuv, report va CSV manzillari 403 | O‘tdi | Texnik sinovda nuqson qayd qilinmadi |

## Training reset

Linux yoki Git Bash ichida `ENV=training bash scripts/training_reset.sh` buyrug‘ini ishga tushiring. Windows PowerShell’da `$env:ENV = 'training'` dan keyin `python scripts/training_reset.py` ishlaydi. Docker Desktop Linux konteynerlari rejimida bo‘lsin.

Skript `sarhad-training` Compose loyihasida yangi sun’iy baza yaratadi va readiness o‘tgach uni [8002-portdagi training](http://127.0.0.1:8002/)ga ulaydi. Oldingi bazalar saqlanadi. Mavjud ochiq mashq paytida resetni boshlashdan oldin natijani qayd eting. Joriy akkaunt faylining yo‘li konsolda ko‘rinadi. Uni `.local` ichida saqlang.

Fixture 3 kurs, 4 xona, 6 guruh, 40 o‘quvchi va 4 o‘qituvchini o‘z ichiga oladi. `O02-DEMO-01` da qarz, `02` da avans, `03` da faol muzlatish, `40` da arxiv holati bor. Mashq uchun o‘z urinish belgingiz bilan yangi yozuvlar yarating.

Regression buyrug‘i `python manage.py test academics.test_o02 --noinput --keepdb`. [Test kodi](../../academics/test_o02.py) · [Birinchi kun qo‘llanmasi](ADMIN_FIRST_DAY.md)
