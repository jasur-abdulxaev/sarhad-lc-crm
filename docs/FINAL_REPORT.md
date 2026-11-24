# Sarhad LC avtonom sessiyasining yakuni

2026-11-24 yakuniy dalil — [GitHub CI 45334594884](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/45334594884) completed/success. R31 va R40 yopildi. 170 lokal test, hosted test/browser va dependency/image scan o‘tdi.

## 2026-11-24 — davom sessiyasi

R31 yuklama mezoni bajarildi. So‘nggi 1 000 student/50 guruh/20 parallel HTTPS o‘lchovda report p95 1,422 s, coin POST+redirect 0,638 s. Integrity 59 query va 0,519 s. Docker build va 170 test o‘tdi.

R40 oldingi CI topilmalari bo‘yicha pip 26.3ga yangilandi. Setuptools PackageIndex mavjud emasligi CI assertida tekshiriladi; faqat CVE-2025-47273 uchun 2027-01-24gacha muddatli istisno kiritildi. GitHub run `45334594884`ning image/dependency jobi success. To‘liq running browser/test yakuni PROGRESSda saqlanadi. Kod `75f2f0a` va `da3426e`.

Quyidagi 2026-11-23 hisobot o‘sha vaqtdagi holat sifatida saqlandi. R31 va R40ning keyingi natijalari uchun PROGRESSga qarang. O02, tashqi staging va production pilot ochiq. Obsidian/Notionga ushbu sessiya yuborilmadi; loyiha tashqarisiga yozish cheklovi sabab pending sessiya ignored .local’da saqlandi.

2026-11-23, Asia/Tashkent. Zaxira tegi `backup/pre-autopilot-20261122-1301` GitHub’da `d5c30e5` commitiga bog‘langan. Boshlang‘ich 154 test alohida PostgreSQL bazasida o‘tdi. Keep-awake jarayoni boshlanishda tekshirildi va uchta AC quvvat sozlamasi qo‘llandi.

## Yakunlangan ishlar

| Vazifa | Natija | Commit |
| --- | --- | --- |
| R00, R01 | Docker orqali lokal start, jurnal boshqaruvi va 4 ekran kengligidagi testlar | `d5c30e5` |
| R10 | Refund va ajratma vaqt tartibi, oy chegarasidagi credit/payroll regressiyasi, tarixiy xato diagnostikasi | `19da345` |
| R11 | Coin ayirish qaytarilishi uchun to‘g‘ri reconciliation, yangi bazaga 41 jadval fingerprinti bilan restore | `d200e5e` |
| R12 | Superadmin TOTP, takroriy kodni rad qilish, sessiyani bekor qilish va operator orqali faktor almashtirish | `f175b9a` |
| R13 | Ishonchli proxy, lokal TLS, alohida PostgreSQL rollari, teacher CSV 403 | `d1d82cf` |
| R14 | Parallel material tahririda bitta yozuv, HTML/CSV snapshot 400/404, yo‘qolgan coin javobidan keyin ayni kalit bilan qayta yuborish | `41eacec` |
| R20 | UTF-8 CSV dry-run, atomik va takrorlanadigan student importi, qarz/avans reconciliation | `01303b0` |
| R30 | Forma xatolari va dars selektorlarini view’lardan ajratish | `f9f5633` |

## Ochiq to‘siqlar

| Vazifa | Holati va sabab |
| --- | --- |
| R21 | O02 haqiqiy adminning yordamsiz mashqini talab qiladi. Sun’iy brauzer smoke dalili ushbu mezon uchun yetarli emas. |
| R31 | 1 000 o‘quvchi, 50 guruh va 20 parallel foydalanuvchida oxirgi Linux sinovi coin POST+redirect p95 1,66 s va hisobot p95 3,59 s berdi. Mezonlar 1 s va 2 s. Integrity prototipi 59 so‘rovga tushdi va 169 test o‘tdi, HTTP mezoni ochiq qolganidan prototip tahrirlari qaytarildi. Dalillar `51f8299`. |
| R40 | GitHub Actions browser, dependency va image tekshiruvlariga sozlangan. Lokal 168 test, uch rolning Edge smoke sinovi, 13 pinning PyPI tekshiruvi o‘tdi. Trivy mirrorida DNS xatosi, GHCR orqali deadline, ECR orqali EOF yuz berdi. Hosted image skani natijasi tasdiqlanmagan. CI commit `9c93c99`. |
| R41 | Lokal `82ea751` build va 169 test, sanitizatsiyalangan 503/access log, MFA bilan restore va ikkala image `ready`/`login` 200 o‘tdi. 41 fingerprint teng, restore va tekshiruv 7,6 s bo‘ldi. Tashqi stage hosting, alert oluvchisi, shifrlangan offsite saqlov va retention sozlanmagan. Tashqi restore va RPO/RTO dalili kutilmoqda. |
| R42 | Production pilot va haqiqiy import uchun tasdiqlangan ma’lumot manbasi, hosting, O02 hamda R31/R40/R41 dalillari kerak. |

## Avtonom qarorlar va birinchi ko‘rik

- Refund o‘sha paymentdagi keyingi moliyaviy hodisadan oldin sanalanadigan bo‘lsa rad etiladi. Ilgari yozilgan nomuvofiqliklar o‘qish rejimida aniqlanadi.
- Production superadmin TOTPga muhtoj. Birinchi production startdan oldin har bir egaga seed provision, ingress peer IPlari, DB rollari va operator recovery tartibini tekshirish kerak.
- CSV import yangi o‘quvchiga nol ochilish balansi bilan ishlaydi, mavjud qoldiq ledger bilan solishtiriladi. Haqiqiy Excel/daftar mappingi va ochilish yozuvlarini avval dry-run va tasdiqlangan reconciliation bilan yopish kerak.
- Birinchi ko‘rikda R31 yuklama natijalarini va GitHub’dagi R40 image skanini tekshiring. Keyin O02 mashqi va tanlangan hostingdagi offsite restore dalili production qarorini tayyorlaydi.

Qaydlar ushbu sessiyada [progress](PROGRESS.md), [holat](STATUS.md) va [sessiya jurnali](SESSION_LOG.md)da saqlandi. `ALL TASKS DONE` belgisi ushbu avtonom navbatda barcha vazifalar bajarilgan yoki aniq to‘siq bilan qayd etilganini bildiradi.
