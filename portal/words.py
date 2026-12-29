"""Words of the matching game (D55): foreign word = Uzbek meaning, five steps from easy to hard.

The key is the subject's name. Both sides are unique inside a subject, so every pair has one answer.
"""

WORDS = {
    'Ingliz tili': (
        """apple=olma; book=kitob; water=suv; mother=ona; father=ota; house=uy; school=maktab; bread=non; milk=sut; cat=mushuk; dog=it;
        sun=quyosh; moon=oy; red=qizil; white=oq; black=qora; tree=daraxt; door=eshik; window=deraza; table=stol; hand=qo‘l; eye=ko‘z;
        friend=do‘st; teacher=o‘qituvchi""",
        """breakfast=nonushta; kitchen=oshxona; winter=qish; summer=yoz; spring=bahor; yesterday=kecha; tomorrow=ertaga; week=hafta;
        weather=ob-havo; rain=yomg‘ir; snow=qor; mountain=tog‘; river=daryo; bridge=ko‘prik; street=ko‘cha; village=qishloq; city=shahar;
        brother=aka-uka; hungry=och; thirsty=chanqagan; clean=toza; cheap=arzon; expensive=qimmat; early=erta""",
        """neighbour=qo‘shni; health=sog‘liq; knowledge=bilim; success=muvaffaqiyat; journey=sayohat; island=orol; forest=o‘rmon;
        weekend=dam olish kuni; dangerous=xavfli; polite=xushmuomala; lazy=dangasa; brave=jasur; honest=halol; to borrow=qarz olmoq;
        to lend=qarz bermoq; to forget=unutmoq; to remember=eslamoq; to choose=tanlamoq; to win=yutmoq; to lose=yutqazmoq; advice=maslahat;
        customer=mijoz; ticket=chipta; luggage=yuk""",
        """environment=atrof-muhit; experience=tajriba; opportunity=imkoniyat; government=hukumat; society=jamiyat; behaviour=xulq-atvor;
        achievement=yutuq; decision=qaror; purpose=maqsad; reason=sabab; quality=sifat; quantity=miqdor; to improve=yaxshilamoq;
        to protect=himoya qilmoq; to compare=taqqoslamoq; to explain=tushuntirmoq; to avoid=chetlab o‘tmoq; confident=o‘ziga ishongan;
        generous=saxiy; patient=sabrli; curious=qiziquvchan; ancient=qadimiy; rarely=kamdan-kam; suddenly=to‘satdan""",
        """to persuade=ishontirmoq; reluctant=istamay turgan; abundant=mo‘l-ko‘l; scarce=taqchil; obstacle=to‘siq; drought=qurg‘oqchilik;
        revenue=daromad; evidence=dalil; consequence=oqibat; assumption=taxmin; inevitable=muqarrar; sustainable=barqaror; to diminish=kamaymoq;
        to enhance=kuchaytirmoq; to postpone=keyinga surmoq; to accomplish=uddalamoq; stubborn=qaysar; humble=kamtar; thorough=puxta;
        reliable=ishonchli; wisdom=donolik; heritage=meros; prejudice=asossiz salbiy fikr; negotiation=muzokara""",
    ),
    'Turk tili': (
        """ekmek=non; su=suv; anne=ona; baba=ota; ev=uy; okul=maktab; elma=olma; kedi=mushuk; köpek=it; güneş=quyosh; kapı=eshik; göz=ko‘z""",
        """kahvaltı=nonushta; kış=qish; yaz=yoz; bahar=bahor; dün=kecha; yarın=ertaga; yağmur=yomg‘ir; köy=qishloq; sokak=ko‘cha; ucuz=arzon;
        pahalı=qimmat; temiz=toza""",
        """komşu=qo‘shni; sağlık=sog‘liq; başarı=muvaffaqiyat; orman=o‘rmon; ada=orol; tembel=dangasa; cesur=jasur; unutmak=unutmoq;
        seçmek=tanlamoq; kazanmak=yutmoq; kaybetmek=yo‘qotmoq; müşteri=mijoz""",
        """çevre=atrof-muhit; deneyim=tajriba; fırsat=imkoniyat; toplum=jamiyat; karar=qaror; amaç=maqsad; sebep=sabab; korumak=himoya qilmoq;
        açıklamak=tushuntirmoq; cömert=saxiy; sabırlı=sabrli; aniden=to‘satdan""",
        """ikna etmek=ishontirmoq; engel=to‘siq; kuraklık=qurg‘oqchilik; kanıt=dalil; sonuç=natija; kaçınılmaz=muqarrar; sürdürülebilir=barqaror;
        ertelemek=keyinga surmoq; inatçı=qaysar; güvenilir=ishonchli; bilgelik=donolik; miras=meros""",
    ),
}


def pairs(subject):
    """{word: (meaning, step)} of one subject; empty when the subject has no word list."""
    found = {}
    for step, text in enumerate(WORDS.get(subject, ()), 1):
        for item in text.split(';'):
            word, meaning = item.split('=')
            found[' '.join(word.split())] = (' '.join(meaning.split()), step)
    return found
