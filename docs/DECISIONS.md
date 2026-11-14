# Qarorlar va ochiq savollar

Sana: 2026-11-14. User-stated talablar PROJECT_SPEC.md §2 da. Bu jadvaldagi takliflar egasi bilan kelishilmaguncha tasdiqlangan siyosat emas. P1–P3 ishini to‘xtatmaydigan savollar javobsiz bo‘lsa davom etiladi; production oldida relevant gate yopiladi.

| ID | Savol | Boshlang‘ich taklif | Qachon zarur |
| --- | --- | --- | --- |
| Q01 | Oylik summa kurs to‘lovimi, teacher maoshimi yoki ikkisi? | To‘lov MVPda; fixed maosh alohida optional | P4/payroll oldidan |
| Q02 | Oy o‘rtasida kirish/chiqish va pause qanday hisoblanadi? | To‘liq oy + sababli manual adjustment | P4 pilot oldidan |
| Q03 | To‘lov muddati va chegirma turlari? | Oy10; bitta foiz/yoki fixed discount | P4 |
| Q04 | O‘z vaqtida kelish uchun avtomatik coin kerakmi? | Yo‘q; teacher manual award | P5 |
| Q05 | Coin miqdorlari va sovg‘a ta’minoti? | Admin sozlaydi, namunalar production policy emas | P5/pilot |
| Q06 | Teacherga vaqt limiti bo‘lmagan coin, miqdor limiti ham yo‘qmi? | Vaqt limiti yo‘q; miqdor default cheklanmaydi, anomal signal | P5 |
| Q07 | Teacher darsdan oldin o‘sha kuni yo‘qlama qilishi mumkinmi? | Ha, kalendar kun ichida; alohida soat cheklovi yo‘q | P3 |
| Q08 | Maosh fixed, foiz yoki dars soniga bog‘liqmi? | Siyosat tasdiqlanmaguncha avtomatik formula yo‘q | Payroll |
| Q09 | Filial/student/teacher soni va real hosting budget? | Bir filial; test hajmi real son emas | Staging |
| Q10 | Ma’lumot saqlash muddati va mas’ul admin kim? | Egasi tayinlaydi; ism/kontakt o‘ylab topilmaydi | Production |
| Q11 | Domain, hosting, backup joyi va MFA usuli? | Vendor tanlanmagan, xarid qilinmagan | Production |
| Q12 | Reyting va excuse foizi markazga mosmi? | Guruh/oy earn reytingi; excused denominator ichida | Pilot |

## D01 — sodda monolit

Taklif, hali kod yozilmagan. Django/PostgreSQL + templates. Sabab va variantlar ARCHITECTURE.md va RESEARCH.md da. Qayta ko‘rish signali: jamoaning tasdiqlangan boshqa stack tajribasi, mobil offline zarurati yoki real ko‘lam o‘lchovi.

## D02 — loyiha mustaqil

Foydalanuvchi 2026-11-14 kuni Sarhad LC ni asosiy loyiha deb belgiladi. Yangi papka/repo va bitta mapped Notion hub. Boshqa loyihalar tarixi va kodiga tegilmaydi. GitHub repo private default, real o‘quvchi ma’lumoti kiritilmaydi.
