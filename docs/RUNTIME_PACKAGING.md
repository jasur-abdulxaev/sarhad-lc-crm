# D19/D25 — runtime image packaging

## 2026-12-04 — Bookworm zlib1g xavfsizlik yangilanishi

[PR #52 CI skani](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/47180658173/job/144518684661) pin qilingan runtime bazasida `zlib1g` uchun CVE-2026-85091 (High) topdi. Runtime build `zlib1g`ni Debian xavfsizlik repozitoriysidan yangilaydi. Lokal yig‘ilgan image’da dpkg `1:1.2.13.dfsg-1+deb12u1` versiyasini ko‘rsatdi. Trivy ignore fayli o‘zgarmadi.

## 2026-11-29 — Bookworm libzstd1 xavfsizlik yangilanishi

[PR #45 CI skani](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/46193027237) pin qilingan runtime bazasida CVE-2026-124851ni topdi. Runtime build `libzstd1`ni Debian xavfsizlik repozitoriysidan yangilaydi. Yig‘ilgan image versiyasi `1.5.4+dfsg2-5+deb12u1`. [Debian DLA-4946-1](https://security-tracker.debian.org/tracker/DLA-4946-1).

## 2026-11-27 — Bookworm PAM xavfsizlik yangilanishi

[CI Trivy](https://github.com/jasur-abdulxaev/sarhad-lc-crm/actions/runs/46001225924/job/140513069577) pin qilingan bazada CVE-2025-6020 bo‘yicha 4 ta High paket topdi. [Debian DLA-4941-1](https://security-tracker.debian.org/tracker/DLA-4941-1) Bookworm uchun tuzatilgan `1.5.2-6+deb12u3` versiyasini ko‘rsatadi. Image build vaqtida `libpam-modules`, `libpam-modules-bin`, `libpam-runtime` va `libpam0g` yangilanadi. Barcha to‘rt paket `deb12u3` ekanini dpkg ko‘rsatdi. PostgreSQL 184/184 (37,431 s), Ruff, drift va deploy check o‘tdi. Trivy ignore fayli bo‘sh qoladi.

2026-11-26. Egasi tasdig‘i bilan PR #21 main’ga squash merge qilindi (`c5b5368`). CVE-2025-47273 uchun 2027-01-24gacha berilgan D19 istisnosi main’dan olib tashlandi. D25 yechimi faol.

[Setuptools rasmiy advisory](https://github.com/pypa/setuptools/security/advisories/GHSA-5rjg-fvgr-3xxf) PackageIndex path traversal uchun, patched version >=78.1.1. Eski image’da pip ichidagi vendored pkg_resources metadata skan istisnosini talab qilgan. Ilova runtime’da paket o‘rnatishga ehtiyoj sezmaydi.

## Yechim va oqibat

Pinned requirements alohida builder bosqichida pip 26.3 orqali pip’siz `/opt/sarhad-venv`ga o‘rnatiladi. Runtime shu venvni oladi. Bazaviy runtime Python’dagi pip va ensurepip chiqariladi. Dependency versiyalari va Python base digest o‘zgarmadi.

Runtime’da `pip install` ishlatilmaydi. Yangi dependency uchun requirements pinini yangilab, yangi image build qilish kerak. Host Python yoki global paketlari o‘zgartirilmadi. CI pip/setuptools/ensurepip va package_index.py yo‘qligini tekshiradi. `.trivyignore.yaml` ro‘yxati bo‘sh.

## Haqiqiy lokal tekshiruv

- `docker build -t sarhad-runtime-cve:local .` muvaffaqiyatli.
- Runtime module check: pip, setuptools, ensurepip import spec yo‘q, stdlib daraxtida package_index.py soni 0.
- Ruff, migration drift, `check --deploy --fail-level WARNING` PASS. Yangi ajratilgan PostgreSQL 18.7da `test --noinput --keepdb`: 178/178, 38,806 s.
- Shu image orqali yangi sun’iy DBda Gunicorn 27.0.1/HTTPS/CSRF oqimi: 384/16/8 profil, 240 dars, parallel attendance302/409, coin retry bitta yozuv, 49 entry/request/award audit va wallet yig‘indilari mos. CSRF403, foreign group404, teacher finance/export403 PASS. Bu smoke, performance before/after taqqoslanishi emas.
- Trivy 0.76.2, image tar orqali, bo‘sh ignore fayli, `--scanners vuln --ignore-unfixed`: fixable HIGH/CRITICAL 0, CVE-2025-47273 0, jami fixable topilma 0. DB UpdatedAt `2026-11-26T01:07:25.616332095Z`, downloaded `2026-11-26T06:50:50Z`.
- Lokal tekshirilgan image ID `sha256:ab880e9fbdd9aef1a9fb0ae7cb892e0eebf7f71fb8f6c119dc8ae2b61d2cf62f`. GitHub CI joriy commitni alohida build va scan qiladi.

Trivy third-party SBOM va vendor severity bo‘yicha standart warning chiqardi. Ular yashirilmadi. Natija fixable topilmalar doirasida; barcha kelajakdagi yoki unpatched zaifliklar yo‘qligi da’vo qilinmaydi. Runtime component absence tekshiruvi skanga qo‘shimcha dalil.

## Qayta tekshirish

1. Joriy koddan image build qiling, CI’dagi module/file absence checkni bajaring.
2. Faqat yangi ajratilgan PostgreSQL test bazasida Ruff, drift/deploy va suite bajaring.
3. [CORE-7](CORE_GUNICORN_PERFORMANCE.md) tartibida yangi benchmark DBda Gunicorn HTTPS smoke bajaring.
4. Image’ni tar orqali Trivyga bering. Bo‘sh ignore fayli, yangilangan DB va `--ignore-unfixed` doirasidagi HIGH/CRITICAL natijasini tekshiring. CVE-2025-47273 alohida qidirilsin.

QA konteynerlari to‘xtatildi, DB/volume o‘chirilmadi. TLS kalitlari va sessionlar repoga/logga yozilmadi. CI workflow o‘zgarishi egasi tomonidan PR #21 uchun aniq tasdiqlandi. Production deploy, real ma’lumot va hosting sozlamalari bu PRga kirmaydi.
