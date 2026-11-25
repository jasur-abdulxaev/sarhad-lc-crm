# R41 migratsiya tartibi

Har relizni avval sun’iy stagingda joriy reliz bazasining nusxasiga qo‘llang.

1. **Expand.** Nullable ustun yoki yangi jadval qo‘shing. Ilovaning oldingi image’i yangi sxemada ishlashini tekshiring.
2. **Ko‘chirish.** Kerakli backfillni kichik partiyalarda va o‘lchanadigan lock vaqti bilan bajaring. Ledger tarixiga ta’sir qiladigan o‘zgarishlar uchun egasi qarori va reversal yo‘li kerak.
3. **Contract.** Eski yozuv yo‘li va maydonni alohida relizda, rollback oynasi tugagandan keyin, tasdiq bilan olib tashlang.
4. Relizda avval oldingi image digestini qayd eting, backupni tekshiring, migrator orqali migratsiya qiling va yangi app readiness va smoke o‘tgach qabul qiling.

Riskli belgilar: `RemoveField`, `DeleteModel`, type change, nullable → NOT NULL, indeksni katta jadvalda bloklovchi shaklda yaratish, `RunSQL` yoki `RunPython`dagi katta DDL/DML, o‘zgarishlar bilan tugamaydigan yoki ortga mos bo‘lmagan migration. Lock tavakkalini `sqlmigrate` va staging nusxasida ko‘ring. Productionga chiqishdan oldin egasi tasdig‘i talab qilinadi.

Migrator schema objectlariga egalik qiladi. Runtime DML huquqlariga ega va triggerlar ledger tarixini himoya qiladi. Backup roli app jadvallarini o‘qiydi. [Muhit va rollar](ENVIRONMENT.md)
