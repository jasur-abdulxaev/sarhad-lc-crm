"""What the three thinking games of D80 are made of: dates, groups of words and target numbers.

Written by the agent and to be read by teachers. Everything goes from easy to hard, so a child can begin
and an adult still has something to think about. The key of GROUPS is the subject's name, as in words.py.
"""
import random

# step | year | event. A minus is a year before our era. The steps are the same five as those of questions.
EVENTS = """
1|-776|Birinchi Olimpiya o‘yinlari
1|1336|Amir Temur tug‘ildi
1|1441|Alisher Navoiy tug‘ildi
1|1492|Kolumb Amerikaga yetib bordi
1|1914|Birinchi jahon urushi boshlandi
1|1945|Ikkinchi jahon urushi tugadi
1|1961|Gagarin koinotga uchdi
1|1969|Inson ilk bor Oyga qadam qo‘ydi
1|1991|O‘zbekiston mustaqil bo‘ldi
1|980|Ibn Sino tug‘ildi
2|-44|Yuliy Sezar o‘ldirildi
2|476|G‘arbiy Rim imperiyasi quladi
2|622|Muhammad payg‘ambar Madinaga hijrat qildi
2|810|Imom Buxoriy tug‘ildi
2|1219|Mo‘g‘ullar Xorazmshohlar davlatiga bostirib kirdi
2|1370|Amir Temur hokimiyatga keldi
2|1483|Zahiriddin Muhammad Bobur tug‘ildi
2|1789|Buyuk fransuz inqilobi boshlandi
2|1939|Ikkinchi jahon urushi boshlandi
2|1966|Toshkentda kuchli zilzila bo‘ldi
3|-490|Marafon jangi
3|-329|Aleksandr Makedonskiy So‘g‘dga bostirib kirdi
3|1206|Chingizxon mo‘g‘ullarning ulug‘ xoni bo‘ldi
3|1402|Anqara jangi
3|1405|Amir Temur vafot etdi
3|1449|Mirzo Ulug‘bek o‘ldirildi
3|1453|Usmonlilar Konstantinopolni oldi
3|1526|Bobur Panipat jangida yengdi
3|1776|AQSH mustaqilligini e’lon qildi
3|1865|Rossiya qo‘shini Toshkentni egalladi
3|1903|Aka-uka Raytlar samolyotda uchdi
3|1924|O‘zbekiston SSR tuzildi
3|1977|Toshkent metrosi ochildi
3|1989|Berlin devori quladi
3|1994|So‘m milliy valyuta bo‘ldi
4|552|Turk xoqonligi tuzildi
4|751|Talos jangi
4|800|Buyuk Karl imperator bo‘ldi
4|999|Somoniylar davlati quladi
4|1099|Salibchilar Quddusni egalladi
4|1215|Angliyada Buyuk erkinlik xartiyasi imzolandi
4|1221|Jaloliddin Sind bo‘yida Chingizxon bilan jang qildi
4|1347|Qora o‘lim Yevropaga yetib keldi
4|1395|Amir Temur To‘xtamishni Terek bo‘yida yengdi
4|1398|Amir Temur Hindistonga yurish qildi
4|1498|Vasko da Gama Hindistonga dengizdan yetib bordi
4|1510|Shayboniyxon Marv yaqinida halok bo‘ldi
4|1517|Lyuter 95 tezisini e’lon qildi
4|1815|Vaterloo jangi
4|1861|Rossiyada krepostnoylik bekor qilindi
4|1876|Qo‘qon xonligi tugatildi
4|1917|Turkiston Muxtoriyati e’lon qilindi
4|1930|O‘zbekiston poytaxti Toshkentga ko‘chirildi
4|1957|Birinchi sun’iy yo‘ldosh uchirildi
4|1962|Karib inqirozi
5|1066|Hastings jangi
5|1141|Qatvon jangi
5|1391|Amir Temur To‘xtamishni Qunduzchada yengdi
5|1519|Magellan safari boshlandi
5|1648|Vestfaliya sulhi tuzildi
5|1709|Qo‘qon xonligi tashkil topdi
5|1740|Nodirshoh Buxoro va Xivaga yurish qildi
5|1804|Napoleon imperator bo‘ldi
5|1867|Turkiston general-gubernatorligi tuzildi
5|1868|Buxoro amirligi Rossiyaga qaram bo‘ldi
5|1873|Xiva xonligi Rossiyaga qaram bo‘ldi
5|1898|Dukchi eshon qo‘zg‘oloni
5|1912|Titanik cho‘kdi
5|1916|Turkistonda mardikorlikka qarshi qo‘zg‘olon
5|1920|Buxoro amirligi ag‘darildi
"""

# [tag|]name: five words. Groups with the same tag never meet on one board: a word could fit both.
# The first text makes the first board, the second one the harder second board.
GROUPS = {
    'Tarix': ("""
        Samarqand obidalari: Registon; Go‘ri Amir; Bibixonim; Shohi Zinda; Ulug‘bek rasadxonasi
        Buxoro obidalari: Buxoro arki; Minorai Kalon; Labi Hovuz; Somoniylar maqbarasi; Chor Minor
        Xiva obidalari: Ichan qal’a; Kalta Minor; Tosh hovli; Islomxo‘ja minorasi; Ko‘hna Ark
        Buyuk allomalar: Ibn Sino; Beruniy; Al-Xorazmiy; Al-Farg‘oniy; Imom Buxoriy
        Temuriylar: Shohruh; Abu Said; Husayn Boyqaro; Umarshayx; Mironshoh
        Yurtimizdagi qadimgi o‘lkalar: So‘g‘d; Baqtriya; Xorazm; Choch; Marg‘iyona
        Qadimgi Misr: piramida; fir’avn; papirus; sfinks; mumiya
        Qadimgi Rim: Kolizey; gladiator; senat; legion; Sezar
        Qadimgi Yunoniston: Afina; Sparta; Olimpiya; Akropol; Gomer
        O‘zbekiston bayramlari: Navro‘z; Mustaqillik kuni; Konstitutsiya kuni; Xotira va qadrlash kuni; O‘qituvchilar kuni
        """, """
        XVI–XIX asr sulolalari: shayboniylar; ashtarxoniylar; mang‘itlar; minglar; qo‘ng‘irotlar
        Mo‘g‘ullargacha bo‘lgan sulolalar: somoniylar; qoraxoniylar; g‘aznaviylar; saljuqiylar; anushteginiylar
        Jadidlar: Behbudiy; Munavvarqori; Avloniy; Fitrat; Cho‘lpon
        Bosqinchilarga qarshi kurashganlar: To‘maris; Spitamen; Muqanna; Jaloliddin; Temur Malik
        Boburiy hukmdorlar: Humoyun; Akbar; Jahongir; Shoh Jahon; Avrangzeb
        Mashhur janglar: Anqara; Vaterloo; Panipat; Marafon; Stalingrad
        Sayyohlar va dengizchilar: Kolumb; Magellan; Vasko da Gama; Marko Polo; Jeyms Kuk
        AQSH prezidentlari: Vashington; Linkoln; Ruzvelt; Kennedi; Jefferson
        Tarixiy asarlar: Boburnoma; Zafarnoma; Temur tuzuklari; Shajarayi turk; Shayboniynoma
        Ixtirolar: bug‘ mashinasi; telefon; radio; telegraf; porox
        """),
    'Ona tili': ("""
        ot|Ot: kitob; daraxt; maktab; tosh; daryo
        ot|Qarindoshlar: amaki; xola; tog‘a; amma; bobo
        ot|Mevalar: olma; anor; uzum; behi; shaftoli
        Sifat: chiroyli; baland; shirin; keng; aqlli
        Fe’l: yugurdi; yozdi; kuldi; o‘qidi; bordi
        Son: beshta; o‘ninchi; yigirma; uchala; mingta
        Olmosh: men; kim; shu; hamma; o‘zi
        Ravish: kecha; hozir; doim; ataylab; birdan
        Bog‘lovchi: va; ammo; lekin; chunki; yoki
        Undov so‘z: voy; eh; oh; uf; ey
        """, """
        Kelishik qo‘shimchalari: -ning; -ni; -ga; -da; -dan
        Egalik qo‘shimchalari: -im; -ing; -imiz; -ingiz; -si
        Zamon qo‘shimchalari: -di; -yap; -moqda; -gan; -ajak
        Gap bo‘laklari: ega; kesim; to‘ldiruvchi; aniqlovchi; hol
        Badiiy san’atlar: tashbeh; tazod; tajnis; mubolag‘a; tashxis
        She’riy janrlar: g‘azal; ruboiy; tuyuq; muxammas; qasida
        Nasriy janrlar: roman; hikoya; qissa; ertak; latifa
        “Xamsa” dostonlari: Hayrat ul-abror; Farhod va Shirin; Layli va Majnun; Sab’ai sayyor; Saddi Iskandariy
        XX asr adiblari: Abdulla Qodiriy; Oybek; Cho‘lpon; G‘afur G‘ulom; Hamid Olimjon
        Tinish belgilari: nuqta; vergul; tire; ikki nuqta; qo‘shtirnoq
        Kelishik nomlari: tushum; jo‘nalish; chiqish; qaratqich; o‘rin-payt
        Xursandlik iboralari: og‘zi qulog‘ida; boshi ko‘kka yetdi; terisiga sig‘madi; do‘ppisini osmonga otdi
        Jahl iboralari: tepa sochi tikka bo‘ldi; jon-poni chiqdi; qoni qaynadi; zardasi qaynadi
        """),
    'Matematika': ("""
        uzunlik|Uzunlik o‘lchovlari: metr; santimetr; kilometr; millimetr; detsimetr
        uzunlik|1 metrga teng: 100 sm; 10 dm; 1000 mm; 2 ta yarim metr
        vaqt|Vaqt o‘lchovlari: soat; daqiqa; soniya; hafta; asr
        vaqt|1 soatga teng: 60 daqiqa; 3600 soniya; 4 ta chorak soat; 2 ta yarim soat
        vazn|Og‘irlik o‘lchovlari: gramm; kilogramm; tonna; sentner; milligramm
        vazn|1 kilogrammga teng: 1000 gramm; 2 ta yarim kilo; 4 ta 250 gramm; 5 ta 200 gramm
        shakl|Shakllar: uchburchak; kvadrat; doira; romb; trapetsiya
        shakl|Hajmli jismlar: kub; shar; konus; silindr; piramida
        10 000 so‘mga teng: 2 ta 5000 so‘m; 5 ta 2000 so‘m; 10 ta 1000 so‘m; 20 ta 500 so‘m
        20 000 so‘mga teng: 2 ta 10 000 so‘m; 4 ta 5000 so‘m; 10 ta 2000 so‘m; 20 ta 1000 so‘m
        12 ga teng: 3 × 4; 24 : 2; 7 + 5; 20 − 8; 60 : 5
        15 ga teng: 3 × 5; 30 : 2; 8 + 7; 21 − 6; 45 : 3
        18 ga teng: 3 × 6; 36 : 2; 9 + 9; 25 − 7; 90 : 5
        24 ga teng: 3 × 8; 48 : 2; 15 + 9; 31 − 7; 72 : 3
        36 ga teng: 4 × 9; 72 : 2; 17 + 19; 50 − 14; 108 : 3
        """, """
        1/2 ga teng: 0,5; 50%; 3/6; 7/14; 5 : 10
        1/4 ga teng: 0,25; 25%; 2/8; 5/20; 3 : 12
        3/4 ga teng: 0,75; 75%; 6/8; 9/12; 15 : 20
        1/5 ga teng: 0,2; 20%; 2/10; 3/15; 4 : 20
        2/5 ga teng: 0,4; 40%; 4/10; 6/15; 8 : 20
        64 ga teng: 2⁶; 4³; 8²; 128 : 2; 16 × 4
        81 ga teng: 3⁴; 9²; 27 × 3; 162 : 2; 100 − 19
        16 ga teng: 2⁴; 4²; √256; 32 : 2; 80 : 5
        1 ga teng: 7⁰; √1; 1³; 5 : 5; 100%
        5 ga teng: √25; 5¹; 45 : 9; 2² + 1; 3² − 4
        Aylana va doira: radius; diametr; vatar; yoy; sektor
        Uchburchakka oid: mediana; bissektrisa; gipotenuza; katet; o‘rta chiziq
        Tenglama va funksiya: koordinata; argument; ildiz; diskriminant; koeffitsiyent
        """),
    'Ingliz tili': ("""
        Ranglar: red; blue; green; yellow; purple
        Mevalar: apple; banana; grape; pear; cherry
        Hayvonlar: horse; sheep; monkey; bear; wolf
        Oila: aunt; uncle; cousin; nephew; sister
        Ob-havo: rain; snow; wind; fog; storm
        Kiyimlar: shirt; shoes; coat; trousers; scarf
        O‘quv qurollari: pencil; ruler; eraser; notebook; pen
        Tana a’zolari: knee; shoulder; elbow; finger; neck
        Kasblar: nurse; driver; farmer; lawyer; chef
        Transport: bus; train; plane; ship; bicycle
        So‘roq so‘zlar: who; where; why; when; which
        """, """
        O‘tgan zamonda o‘zgarmaydi: cut; put; hit; shut; cost
        Tartibsiz o‘tgan zamon: bought; went; saw; took; wrote
        Modal fe’llar: can; must; should; might; would
        Sanalmaydigan otlar: advice; information; furniture; luggage; money
        Noodatiy ko‘plik: children; mice; geese; teeth; feet
        O‘rin predloglari: under; between; behind; above; near
        Keyin -ing keladi: enjoy; avoid; finish; mind; suggest
        Keyin to keladi: decide; want; hope; promise; agree
        Qarama-qarshilik: however; although; despite; nevertheless; whereas
        “Juda katta”: huge; enormous; giant; massive; vast
        “Xursand”: glad; cheerful; delighted; joyful; pleased
        “Aqlli”: clever; intelligent; bright; brilliant; wise
        Takror ravishlari: always; usually; often; rarely; never
        """),
    'Turk tili': ("""
        Ranglar: kırmızı; mavi; yeşil; sarı; siyah
        Mevalar: elma; armut; üzüm; kiraz; çilek
        Hayvonlar: at; koyun; ayı; kurt; tavşan
        Oila: anne; baba; teyze; amca; kardeş
        Sonlar: beş; yedi; dokuz; on; yirmi
        Hafta kunlari: pazartesi; salı; çarşamba; perşembe; cuma
        Ob-havo: kar; yağmur; rüzgâr; bulut; fırtına
        Kiyimlar: gömlek; ayakkabı; ceket; pantolon; şapka
        Tana a’zolari: göz; kulak; burun; el; ağız
        Maktab: kalem; defter; silgi; sınıf; ders
        """, """
        So‘roq so‘zlar: kim; nerede; niçin; hangi; nasıl
        Bog‘lovchilar: ve; ama; çünkü; fakat; veya
        Kasblar: öğretmen; doktor; aşçı; avukat; berber
        Tuyg‘ular: sevinç; üzüntü; korku; öfke; şaşkınlık
        Payt ravishlari: dün; bugün; şimdi; yarın; sonra
        O‘tgan zamon: geldi; gitti; yazdı; okudu; gördü
        Kelasi zamon: yapacak; gidecek; yazacak; okuyacak; görecek
        Harakat nomi: koşmak; konuşmak; çalışmak; uyumak; yüzmek
        Qayerda?: evde; okulda; bahçede; sokakta; yolda
        Qayerga?: eve; okula; bahçeye; sokağa; yola
        Qayerdan?: evden; okuldan; bahçeden; sokaktan; yoldan
        Taomlar: çorba; pilav; köfte; börek; salata
        """),
}
SIDE = 4  # four groups of four words, and four events in a line
# For each step: the smallest space between two years of a line, and the longest line.
SPACES = ((150, 4000), (60, 1500), (25, 700), (5, 250), (1, 80))


def events():
    """[(step, year, text)]"""
    rows = [line.split('|') for line in EVENTS.split('\n') if line]
    return [(int(step), int(year), text) for step, year, text in rows]


def year_name(year):
    return f'mil. avv. {-year}-yil' if year < 0 else f'{year}-yil'


def lines(steps=(1, 1, 2, 2, 3, 3, 4, 4, 5, 5)):
    """A line of four [text, year], mixed, for each of the steps."""
    known, made, seen = events(), [], set()
    for number, step in enumerate(steps, 1):
        space, longest = SPACES[step - 1]
        pool = [(year, text) for level, year, text in known if level <= step]
        while len(made) < number:
            line = sorted(random.sample(pool, SIDE))
            years = [year for year, _ in line]
            if years[-1] - years[0] > longest or min(b - a for a, b in zip(years, years[1:])) < space or tuple(years) in seen:
                continue
            seen.add(tuple(years))
            random.shuffle(line)
            made.append([[text, year] for year, text in line])
    return made


def groups(subject):
    """Two lists, easy and hard: [(tag, name, words)]."""
    found = []
    for text in GROUPS.get(subject, ()):
        rows = []
        for line in filter(None, map(str.strip, text.split('\n'))):
            head, words = line.split(': ', 1)
            tag, _, name = head.rpartition('|')
            rows.append((tag or name, name, [word.strip() for word in words.split(';')]))
        found.append(rows)
    return found


def boards(subject, texts=(0, 1)):
    """Boards from the easy (0) or the hard (1) text: {'tiles': 16 words, 'groups': [[name, places]]}."""
    made, known = [], groups(subject)
    for text in texts:
        rows = known[text]
        rows, chosen, tags = random.sample(rows, len(rows)), [], set()
        for tag, name, words in rows:
            if tag not in tags and len(chosen) < SIDE:
                tags.add(tag)
                chosen.append((name, random.sample(words, SIDE)))
        tiles = [word for _, words in chosen for word in words]
        random.shuffle(tiles)
        made.append({'tiles': tiles, 'groups': [[name, sorted(tiles.index(word) for word in words)] for name, words in chosen]})
    return made


# For each step: how many numbers, the largest number, the signs and the largest target.
TARGETS = ((3, 9, '+−', 20), (3, 9, '+−×', 50), (4, 9, '+−×', 60), (4, 12, '+−×:', 100), (5, 12, '+−×:', 120))


def count(first, sign, second):
    """The result, or None when it is below zero or not whole: such steps are not allowed in the game."""
    if sign == '+':
        return first + second
    if sign == '−':
        return first - second if first >= second else None
    if sign == '×':
        return first * second
    return first // second if sign == ':' and second and first % second == 0 else None


def target(step):
    """[numbers, target, one solution]; every number is used once."""
    size, largest, signs, limit = TARGETS[step - 1]
    while True:
        numbers = [random.randint(2, largest) for _ in range(size)]
        parts, used = [(number, str(number)) for number in numbers], set()
        while len(parts) > 1:
            first, second = (parts.pop(random.randrange(len(parts))) for _ in range(2))
            sign = random.choice(signs)
            value = count(first[0], sign, second[0])
            if not value or value > limit or (sign == ':' and value == 1):
                break
            used.add(sign)
            parts.append((value, f'({first[1]} {sign} {second[1]})'))
        else:
            value, text = parts[0]
            hard = step < 2 or '×' in used or ':' in used
            if hard and value > largest and value not in numbers:
                return [numbers, value, text[1:-1]]


def targets(steps=(1, 1, 2, 2, 3, 3, 4, 4, 5, 5)):
    return [target(step) for step in steps]


def solves(numbers, goal, steps):
    """Did these steps [[place, sign, place]] use every number and reach the goal? A result takes the next free place."""
    left = dict(enumerate(numbers))
    for number, (first, sign, second) in enumerate(steps, len(numbers)):
        if first == second or first not in left or second not in left:
            return False
        value = count(left.pop(first), sign, left.pop(second))
        if value is None:
            return False
        left[number] = value
    return list(left.values()) == [goal]
