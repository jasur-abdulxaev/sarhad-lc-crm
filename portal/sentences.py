"""Sentences and words of the three language games of D81. Written by the agent and to be read by teachers.

The key is the subject's name, as in words.py. Lines go through the same five steps as the questions.
"""
import hashlib
import random

from django.conf import settings

# step|sentence with [wrong>right]: exactly one word is wrong, and only that word can be changed to mend it.
ERRORS = {
    'Ona tili': """
1|Men har kuni [maktapga>maktabga] boraman.
1|Bugun havo juda [isiq>issiq].
1|Bizning [kitop>kitob] javonda turibdi.
1|Laylo [chiroli>chiroyli] rasm chizdi.
1|Onam bozordan [sapzi>sabzi] oldi.
2|Doniyor [do‘kondon>do‘kondan] non oldi.
2|Ular [o‘rmonka>o‘rmonga] sayohat qildi.
2|Bu [masalla>masala] juda oson ekan.
2|Islom [to‘qiz>to‘qqiz] yoshga to‘ldi.
2|Daraxtda [sakiz>sakkiz] ta qush bor.
3|O‘zbekiston – [mustakil>mustaqil] davlat.
3|Kutubxonada [jimlig>jimlik] hukm surardi.
3|Imrona [mukofat>mukofot] oldi.
3|Shahrimizda yangi [shifohona>shifoxona] qurildi.
3|Do‘stimning [maslaxati>maslahati] foydali bo‘ldi.
4|Sayohatdan katta [taasurot>taassurot] oldik.
4|Musobaqada [muvafaqiyat>muvaffaqiyat] qozondik.
4|Mening [singilim>singlim] beshinchi sinfda o‘qiydi.
4|Mening [yurakim>yuragim] tez ura boshladi.
4|Bu masalani birgalikda [muxokama>muhokama] qildik.
5|Olim o‘z [kashfiyotni>kashfiyotini] namoyish qildi.
5|Bu xabardan hamma [tajjubga>taajjubga] tushdi.
5|Yig‘ilishda [mutaxasis>mutaxassis] so‘zga chiqdi.
5|Bu ikki voqea o‘rtasida [munosobat>munosabat] bor.
5|Unga [masuliyatli>mas’uliyatli] vazifa topshirildi.
""",
    'Ingliz tili': """
1|Laylo [go>goes] to school every day.
1|I [is>am] twelve years old.
1|There are three [book>books] on the table.
1|This is [a>an] apple.
1|Islom [have>has] a new bike.
2|We [goed>went] to the park yesterday.
2|Doniyor can [swims>swim] very well.
2|This bag is [biger>bigger] than that one.
2|What [does>do] you do after school?
2|Laylo is [read>reading] a book now.
3|I have [saw>seen] this film before.
3|She was cooking when I [come>came] home.
3|Ibrohim is the [taller>tallest] boy in the class.
3|I am good [in>at] drawing.
3|We have lived here [since>for] ten years.
4|I enjoy [swim>swimming] in the lake.
4|The letter was [wrote>written] by Imrona.
4|I look forward to [see>seeing] you.
4|There isn’t [many>much] milk in the fridge.
4|He didn’t [went>go] to work last Monday.
5|Each of the students [have>has] a laptop.
5|If I had known, I would have [came>come] earlier.
5|The news [are>is] very surprising today.
5|He suggested [go>going] by train.
5|Hardly had we arrived when it [start>started] to rain.
""",
    'Turk tili': """
1|Ben okula [gidiyorim>gidiyorum].
1|Bu bir [kitab>kitap].
1|Evde iki [kediler>kedi] var.
1|Benim adım Laylo, senin [ad>adın] ne?
1|Hava bugün çok [guzel>güzel].
2|Kitaplar [masade>masada] duruyor.
2|Biz Taşkent’te [yaşiyoruz>yaşıyoruz].
2|Annem çarşıdan [ekmak>ekmek] aldı.
2|Çocuklar [bahçeda>bahçede] oynuyor.
2|Bugün [okulde>okulda] sınav var.
3|Bu kalem [öğretmenın>öğretmenin].
3|Dün akşam çok yağmur [yagdı>yağdı].
3|Kardeşim [sekis>sekiz] yaşında.
3|Akşam [yemegi>yemeği] hazır.
3|Sana bir [sorü>soru] sormak istiyorum.
4|Kitabı [okudıktan>okuduktan] sonra uyudum.
4|Hasta [olduğü>olduğu] için gelmedi.
4|Yarın hava [soğük>soğuk] olacak.
4|Bana [yardim>yardım] eder misin?
4|[Herkez>Herkes] sınavı geçti.
5|[Yanlız>Yalnız] kalmak istemiyorum.
5|Bu konuda [yalnış>yanlış] düşünüyorsun.
5|Tren [birkac>birkaç] dakika sonra kalkacak.
5|[Şöför>Şoför] arabayı yavaş sürdü.
5|Size bir [süpriz>sürpriz] hazırladık.
""",
}
# step|sentence without commas / another right order of the same words|what it means in Uzbek. For the native language these are proverbs.
SENTENCES = {
    'Ona tili': """
1|Kitob bilim manbai
1|Oltin olma duo ol
1|Ona yurting oltin beshiging
1|Yetti o‘lchab bir kes
2|Yaxshi so‘z jon ozig‘i
2|Bugungi ishni ertaga qo‘yma
2|Avval o‘yla keyin so‘yla
2|Daraxt bir joyda ko‘karadi
3|Qush uyasida ko‘rganini qiladi
3|Do‘st achitib gapirar dushman kuldirib
3|Olim bo‘lsang olam seniki
3|Birlashgan o‘zar birlashmagan to‘zar
4|Suv keltirgan xor ko‘za sindirgan aziz
4|Yaxshi topib gapirar yomon qopib
4|Yomg‘ir bilan yer ko‘karar duo bilan el
4|Bilagi zo‘r birni yengar bilimi zo‘r mingni
5|Bir kun tuz ichgan joyga qirq kun salom
5|Daryo suvini bahor toshirar odam qadrini mehnat oshirar
5|Ilm olish igna bilan quduq qazish bilan barobar
5|Birovga choh qazisang unga o‘zing yiqilasan / Birovga choh qazisang o‘zing unga yiqilasan
""",
    'Ingliz tili': """
1|I like green apples|Men yashil olmani yaxshi ko‘raman
1|This is my school|Bu mening maktabim
1|She has two brothers|Uning ikkita aka-ukasi bor
1|We are good friends|Biz yaxshi do‘stmiz
2|Where do you live now / Now where do you live|Hozir qayerda yashaysiz?
2|He does not drink coffee|U qahva ichmaydi
2|My father works in a hospital|Otam shifoxonada ishlaydi
2|They are playing football outside / Outside they are playing football|Ular tashqarida futbol o‘ynashyapti
3|What did you do yesterday evening / Yesterday evening what did you do|Kecha kechqurun nima qildingiz?
3|Winter is much colder than autumn|Qish kuzdan ancha sovuq
3|I have never been to London / Never have I been to London|Men Londonda hech qachon bo‘lmaganman
3|You should drink more water|Siz ko‘proq suv ichishingiz kerak
4|If it rains we will stay at home / We will stay at home if it rains|Yomg‘ir yog‘sa, uyda qolamiz
4|The bridge was built last year / Last year the bridge was built|Ko‘prik o‘tgan yili qurilgan
4|She told me that she was tired|U menga charchaganini aytdi
4|I used to play chess every day / Every day I used to play chess|Ilgari har kuni shaxmat o‘ynardim
5|He asked me where I had been|U mendan qayerda bo‘lganimni so‘radi
5|I wish I had more free time|Qaniydi, bo‘sh vaqtim ko‘proq bo‘lsa
5|The harder you work the more you learn|Qancha qattiq mehnat qilsang, shuncha ko‘p o‘rganasan
5|Not only is he clever but he is also kind / Not only is he clever but he also is kind|U nafaqat aqlli, balki mehribon hamdir
""",
    'Turk tili': """
1|Benim adım Laylo|Mening ismim Laylo
1|Bu çok güzel bir ev|Bu juda chiroyli uy
1|Ben çay içiyorum / Çay içiyorum ben|Men choy ichyapman
1|Kitap masanın üstünde|Kitob stol ustida
2|Bugün hava çok sıcak / Hava bugün çok sıcak / Hava çok sıcak bugün|Bugun havo juda issiq
2|Annem mutfakta yemek yapıyor / Mutfakta annem yemek yapıyor / Annem yemek yapıyor mutfakta|Onam oshxonada ovqat pishiryapti
2|Kardeşim yeni okula gidiyor / Yeni okula gidiyor kardeşim / Yeni okula kardeşim gidiyor|Ukam yangi maktabga boryapti
2|Siz nerede yaşıyorsunuz / Nerede yaşıyorsunuz siz|Siz qayerda yashaysiz?
3|Dün akşam çok yağmur yağdı / Dün akşam yağmur çok yağdı / Çok yağmur yağdı dün akşam|Kecha kechqurun ko‘p yomg‘ir yog‘di
3|Bana bir bardak su verir misin / Bir bardak su verir misin bana / Bir bardak su bana verir misin|Menga bir stakan suv bera olasanmi?
3|Türkçe öğrenmek çok kolay / Çok kolay Türkçe öğrenmek|Turk tilini o‘rganish juda oson
3|Bu kitap ondan daha ilginç / Ondan daha ilginç bu kitap|Bu kitob unisidan qiziqroq
4|Yağmur yağarsa evde kalacağız / Evde kalacağız yağmur yağarsa|Yomg‘ir yog‘sa, uyda qolamiz
4|Onu görünce çok sevindim / Çok sevindim onu görünce|Uni ko‘rib, juda xursand bo‘ldim
4|Hasta olduğu için okula gelmedi / Okula hasta olduğu için gelmedi / Okula gelmedi hasta olduğu için|Kasal bo‘lgani uchun maktabga kelmadi
4|Ne zaman geleceğini bana söylemedi / Bana ne zaman geleceğini söylemedi / Ne zaman geleceğini söylemedi bana|Qachon kelishini menga aytmadi
5|Damlaya damlaya göl olur|Toma-toma ko‘l bo‘lur
5|Sakla samanı gelir zamanı|Asragan narsang bir kun asqotadi
5|Bugünün işini yarına bırakma|Bugungi ishni ertaga qo‘yma
5|Bir elin nesi var iki elin sesi var|Qars ikki qo‘ldan chiqadi
""",
}
# The word of the day: five letters each, with its meaning.
DAILY = {
    'Ingliz tili': """apple=olma; bread=non; water=suv; house=uy; table=stol; chair=stul; green=yashil; black=qora; white=oq; brown=jigarrang;
        heart=yurak; light=yorug‘lik; night=tun; mouse=sichqon; horse=ot; sheep=qo‘y; tiger=yo‘lbars; snake=ilon; river=daryo; ocean=okean;
        beach=sohil; cloud=bulut; storm=bo‘ron; earth=yer; world=dunyo; money=pul; price=narx; phone=telefon; clock=devor soati;
        watch=qo‘l soati; music=musiqa; dance=raqs; paper=qog‘oz; story=hikoya; dream=orzu; smile=tabassum; laugh=kulmoq; sleep=uxlamoq;
        drink=ichmoq; speak=gapirmoq; write=yozmoq; learn=o‘rganmoq; teach=o‘rgatmoq; think=o‘ylamoq; begin=boshlamoq; bring=olib kelmoq;
        carry=ko‘tarib yurmoq; build=qurmoq; climb=tirmashib chiqmoq; clean=toza; quick=tez; happy=baxtli; angry=jahli chiqqan; brave=jasur;
        smart=aqlli; sweet=shirin; early=erta; never=hech qachon; today=bugun; month=oy (30 kun); field=dala; grass=o‘t-o‘lan; plant=o‘simlik;
        fruit=meva; lemon=limon; grape=uzum; honey=asal; sugar=shakar; knife=pichoq; spoon=qoshiq; plate=likop, tarelka; glass=shisha; floor=pol;
        guest=mehmon; child=bola; queen=qirolicha; peace=tinchlik; truth=haqiqat; power=kuch; voice=ovoz; train=poyezd; plane=samolyot;
        wheel=g‘ildirak; stone=tosh; metal=metall; north=shimol; south=janub""",
    'Turk tili': """kalem=qalam; kitap=kitob; sabah=ertalab; akşam=kechqurun; deniz=dengiz; nehir=daryo; orman=o‘rmon; yemek=ovqat; ekmek=non;
        çorba=sho‘rva; şeker=shakar; tavuk=tovuq; balık=baliq; koyun=qo‘y; aslan=sher; yılan=ilon; köpek=it; çocuk=bola; kadın=ayol;
        erkek=erkak; insan=inson; dünya=dunyo; güneş=quyosh; çiçek=gul; beyaz=oq; siyah=qora; kolay=oson; güzel=chiroyli; küçük=kichik;
        büyük=katta; hızlı=tez; yavaş=sekin; temiz=toza; sıcak=issiq; soğuk=sovuq; cesur=jasur; mutlu=baxtli; üzgün=xafa; bugün=bugun;
        yarın=ertaga; zaman=vaqt; sınıf=sinf; cevap=javob; bilgi=bilim, ma’lumot; müzik=musiqa; resim=rasm; araba=mashina; sokak=ko‘cha; şehir=shahar;
        bahçe=bog‘; duvar=devor; dolap=shkaf; bıçak=pichoq; kaşık=qoshiq; tabak=likop, tarelka; kavun=qovun; armut=nok; kiraz=gilos; çilek=qulupnay;
        kulak=quloq; bacak=oyoq; vücut=tana; sevgi=muhabbat; barış=tinchlik; hayal=orzu""",
}
KEYS = {'Ingliz tili': ('qwertyuiop', 'asdfghjkl', 'zxcvbnm'), 'Turk tili': ('ertyuıopğü', 'asdfghjklşi', 'zcvbnmöç')}
LETTERS, TRIES, HINT = 5, 6, 3  # after the third miss the meaning is shown


def _climb(text, level=None):
    """Two lines of every step, easy ones first; or every line of one level."""
    rows = [line.split('|') for line in text.split('\n') if line]
    if level:
        rows = [row for row in rows if row[0] == str(level)]
        return random.sample(rows, len(rows))
    return [row for step in '12345' for row in random.sample([row for row in rows if row[0] == step], 2)]


def _mend(sentence):
    """[words, place of the wrong one, the right word]."""
    before, rest = sentence.split('[')
    pair, after = rest.split(']')
    wrong, right = pair.split('>')
    return [f'{before}{wrong}{after}'.split(), len(before.split()), right]


def errors(subject, level=None):
    return [_mend(sentence) for _, sentence in _climb(ERRORS[subject], level)]


def sentences(subject, level=None):
    """[mixed words, the sentence, its meaning]."""
    made = []
    for _, sentence, *meaning in _climb(SENTENCES[subject], level):
        sentence = sentence.split(' / ')[0]
        words = sentence.split()
        while ' '.join(words) == sentence:
            random.shuffle(words)
        made.append([words, sentence, meaning[0] if meaning else ''])
    return made


def fits(subject, sentence, words):
    """Is this one of the right orders of the sentence? Capital letters do not matter: another word may come first."""
    known = (line.split('|')[1].split(' / ') for line in SENTENCES[subject].split('\n') if line)
    orders = next((orders for orders in known if orders[0] == sentence), [sentence])
    return ' '.join(words).casefold() in [order.casefold() for order in orders]


def daily(subject):
    """[(word, meaning)]"""
    return [tuple(' '.join(part.split()) for part in item.split('=')) for item in DAILY[subject].split(';')]


def word_of(subject, day):
    """The same word for everybody. The order comes from the secret key: the list itself can be read on GitHub."""
    rows = daily(subject)
    turn, place = divmod(day.toordinal(), len(rows))
    seed = hashlib.sha256(f'{settings.SECRET_KEY}:{subject}:{turn}'.encode()).hexdigest()
    random.Random(seed).shuffle(rows)  # noqa: S311 - a puzzle, not a password
    return list(rows[place])


def marks(guess, word):
    """For each letter: g - right place, y - in the word elsewhere, x - not in the word."""
    found = ['g' if a == b else 'x' for a, b in zip(guess, word, strict=True)]
    left = [b for a, b in zip(guess, word, strict=True) if a != b]
    for place, letter in enumerate(guess):
        if found[place] == 'x' and letter in left:
            found[place] = 'y'
            left.remove(letter)
    return ''.join(found)
