# R42 import va reconciliation

## Tayyorgarlik

1. Egasi ustun nomlari, valyuta, hisob kesish sanasi va majburiy maydonlarni tasdiqlaydi. Manba fayli vakolatli operatorning himoyalangan lokal papkasida qoladi. Ishchi CSV Excel’dan UTF-8 chiqariladi. Eski CSV uchun cp1251 ham mavjud.
2. [Mapping namunasi](../../import/mapping.example.yaml) JSON sintaksisidagi YAML fayl. Qavs, qo‘shtirnoq va vergullarni saqlang. Manba ustun nomlarini o‘ng tarafda moslang.
3. `python scripts/normalize_import.py <manba.csv> --mapping <mapping.yaml> --output <lokal.csv>`. UTF-8 BOM, cp1251, vergul, nuqta-vergul yoki tab bilan ishlaydi. Latin/Kirill saqlanadi, whitespace va apostroflar bir xillashtiriladi. Mahalliy 9 xonali telefon +998ga o‘tadi. Oila telefoni takrorlanishi mumkin. Ichki kod noyob.
4. Ixtiyoriy kesish sanasi dd.mm.yyyy yoki yyyy-mm-dd ko‘rinishida tekshiriladi va bir fayl bo‘yicha bir xil bo‘lishi kerak. Bu qiymat audit uchun manbada turadi. O‘quvchi profiliga sana import qilinmaydi.

## Ijro

- Preview va per-row CSV: `python manage.py import_students <lokal.csv> --actor <vakolatli-operator> --report <mahalliy-reconciliation.csv>`. CSVda qator raqami, mavjud/yangi holat, source va ledger qarz/avansi hamda rad sababi bor. Sarlavhadan keyingi qatorlarni `match` bo‘yicha sanang va to‘rtta summani jamlang. Barcha farqlar nol, rad qatorlari 0 va manba qatorlari soni mos bo‘lmaguncha apply kutiladi.
- Egasi tasdig‘idan keyin kelishilgan oynani yopish, backup markerini tekshirish, tasdiqlangan CSVning o‘zini ishlatish va UUID batch ajratish. `python manage.py import_students <lokal.csv> --actor <operator> --apply --batch <uuid>`. Bir xil batch va faylni takrorlash yangi o‘quvchi qo‘shmaydi.
- Applydan keyin xuddi shu CSV bilan yangi reconciliation faylga dry-run qaytaring. Import soni va qoldiq farqini solishtiring. Barcha real ishlarni vakolatli operator alohida qabul oynasida bajaradi.

## Qaytarish

`python manage.py rollback_student_import --actor <operator> --batch <uuid> --reason <izoh>` preview. Egasi qaroridan so‘ng `--apply` ishlatiladi. Boshlang‘ich batchdagi yangi, hali bog‘lanmagan yozuvlar arxivlanadi va auditga reversal yozuvi qo‘shiladi. Enrollment, to‘lov, coin yoki keyingi tahrir mavjud bo‘lsa batch to‘xtaydi. Moliyaviy tuzatishda mavjud reversal jarayoni va egasi tasdig‘i talab qilinadi. Oldingi batch qayta ochilmaydi.

`ENV=test sh scripts/import_rollback_rehearsal.sh` buyruği faqat sun’iy PostgreSQL uchun.
