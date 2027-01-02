"""The owner's first gift list (2026-12-24, D58): ten levels from 70 to 600 coins, three gifts each.

Prices are from Uzum Market on that day and show the owner's cost; pupils see only coins.
"""
from hashlib import sha256

from django.conf import settings

UZUM = 'https://uzum.uz/uz/product/'
# photo in static/gifts/uzum, name, coins, price in so'm, page on Uzum
GIFTS = (
    ('ochirgich', 'O‘chiriladigan ruchka, 2 dona', 70, 9800, 'ruchka-ochirgichlli-yozochir-719082?skuId=1638092'),
    ('stiker', 'Eslatma stikerlar', 70, 10880, 'readmark-oqish-uchun-qulay-eslatma-stikerlari-1611025?skuId=5360569'),
    ('gelruchka', 'Baoke Premium gel ruchka', 70, 8790, 'baoke-premium-gelli-ruchkasi-1-mm-1286492?skuId=4293159'),
    ('essential', '4000 Essential English Words', 100, 19200, '4000-essential-english-814009?skuId=2008303'),
    ('kalkulyator', 'Cho‘ntak kalkulyatori', 100, 17590, 'chontak-kalkulyatori-kd1005-2157140?skuId=7728643'),
    ('rubik', 'Rubik kubigi, 3×3', 100, 19790, 'rubik-kubigi-qiyi-441369?skuId=821154'),
    ('lcd', 'LCD yozuv plansheti, 8.5"', 130, 22670, 'bolalar-uchun-grafik-236278?skuId=347878'),
    ('bloknot', 'Shaffof muqovali bloknot', 130, 22440, 'a5-va-b5-2505737?skuId=9084332'),
    ('qalamdon', 'Sig‘imli qalamdon', 130, 27000, 'maktab-anjomlari-uchun-2968906?skuId=10908087'),
    ('marker', 'Pastel markerlar, 4 rang', 160, 29700, 'matn-ajratuvchi-markerlar-1127224?skuId=3428298'),
    ('shopper', 'Matoli shopper sumka', 160, 25000, 'zamonaviy-matoli-sumkashopper-3573141?skuId=13371096'),
    ('daftar', 'A5 daftar, 100 varaq', 160, 34550, 'a5-katakli-daftar-2279114?skuId=8159495'),
    ('kitob', '«Atom odatlar» kitobi, Jeyms Klir', 190, 44150, 'atom-odatlar-jeyms-klir-kitob-ozbek-242602?skuId=361571'),
    ('futbolka', 'Bir rangli futbolka', 190, 23760, 'ayollar-va-erkaklar-2456999?skuId=9149960'),
    ('kepka', 'Kepka', 190, 29390, 'erkaklar-va-ayollar-2932151?skuId=11184777'),
    ('chiroq', '3D tungi chiroq, yulduzli osmon', 220, 49400, 'tungi-chiroq-3d-38807?skuId=55727'),
    ('blaster', 'O‘rgimchak odam blasteri, qo‘lqop', 220, 38910, 'orgimchak-odam-blasteri-1041589?skuId=3103984'),
    ('kimman', '«Men kimman?» stol o‘yini', 220, 44450, 'men-kimman-stol-2864256?skuId=10486966'),
    ('lampa', 'Organayzerli LED stol lampasi', 270, 59990, 'moslashuvchan-oyoqli-va-2747103?skuId=10040210'),
    ('krujka', 'Ism va logotipli krujka', 270, 63360, 'ismli-krujka-tdiu-3693118?skuId=13830011'),
    ('hamyon', 'Hamyon: karta, tanga va pul uchun', 270, 39600, 'kartalar-tanga-va-2131040?skuId=7632420'),
    ('shahar', 'Shahar ryukzagi, Oxford', 330, 78210, 'oxford-shahar-ryukzagi-2429437?skuId=8731045'),
    ('powerbank', 'Power bank, 10 000 mAh', 330, 79150, 'powerbank-10000-mah-3512965?skuId=13146872'),
    ('karnay', 'Simsiz katta karnay, karaoke mikrofoni bilan', 330, 69290, 'simsiz-katta-karnay-2161082?skuId=7744059'),
    ('smartlampa', 'Smart LED lampa', 450, 98990, 'smart-led-lampa-1587982?skuId=12112062'),
    ('noutbuk', 'Noutbuk bo‘limli ryukzak', 450, 117590, 'maktab-va-ofis-2573260?skuId=9354637'),
    ('koptok', 'Futbol to‘pi to‘plami: nasos, sumka, to‘r', 450, 98990, 'futbol-topi-toplam-2747641?skuId=10042267'),
    ('hudi', 'Uniseks oversize hudi', 600, 142210, 'zamonaviy-oversize-xudilar-3182702?skuId=12304171'),
    ('simsiz', 'Honor Choice X7 quloqchin', 600, 147000, 'honor-choice-earbuds-3494062?skuId=13070276'),
    ('soat', 'Smart Watch S12 MAX', 600, 129900, 'smart-soat-smart-watch-s12-max-3431781?skuId=12800937'),
)
# Each photo is the product's own picture from its Uzum page, cut square (the owner's decision, D99). They belong to the sellers.
PHOTOS = settings.BASE_DIR / 'static' / 'gifts' / 'uzum'
# The free photos shown until D99, by the start of their SHA-256. Any other photo was uploaded by management.
FIRST_PHOTOS = frozenset("""
e20c30c50382 79c25064fa26 5a814219f2ee b343a77c90e6 525634cdc4d9 6fc1986c40ca a76ef9dd07e1 64e57b803871 9e7e5aedecfc eec46dfd67b9
5ad9743ea5ae dce75b51bfb4 d6595dbcdd8f 144df4f2973d cbee022f5e2b 8f14d561178a de618b1444aa de898cec3093 1c9a7901d2aa caff8007d5b3
fad4e3c1bb45 18d750d4e45b 58a6742a371d d4bd0d7f2361 5dcb315bb6e6 f0711dc965f1 2cc1fd28fe3c 385d666a87f1 d5bb8db9d953 24e46c382701
""".split())


def photo(slug):
    return (PHOTOS / f'{slug}.jpg').read_bytes()


def renew_photos(model):
    """Put the Uzum photos into a shop that is already filled. A photo management uploaded stays."""
    slugs = {name: slug for slug, name, *_ in GIFTS}
    renewed = 0
    for row in model.objects.filter(reward__name__in=slugs).select_related('reward'):
        if sha256(bytes(row.image)).hexdigest()[:12] in FIRST_PHOTOS:
            row.image = photo(slugs[row.reward.name])
            row.save()
            renewed += 1
    return renewed
