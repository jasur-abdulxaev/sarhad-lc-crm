"""Mended questions of the ready bank (D96), for databases that were filled before the mend.

The button of D92 only adds questions, so a corrected line would never reach a running site. The migrations
0015 of both schemas call mend(). A place that a teacher has already changed is left alone.
"""

# subject: {question as it was: ((as it was, as it is now), ...)}. A pair is the question itself, an option or the note.
FIXES = {
    'Ingliz tili': {
        'Have you ___ eaten sushi?': (('never', 'before'),),
        'We met three years ___.': (('before', 'past'),),
        'While I ___ dinner, the light went out.': (('cooked', 'have cooked'),),
        'Turn ___ the light, please. It’s dark.': (('up', 'over'),),
        'What does "borrow" mean?': (('to buy something', 'to buy something in a shop'), ('to break something', 'to break something by accident'),
            ('to give a present', 'to give somebody a present')),
        'He said that he ___ tired.': (('He said that he ___ tired.', 'He said that he ___ tired and went home.'),),
        'I ___ TV when you called me.': (('watched', 'watch'),),
        'If she had studied, she ___ the exam.': (('If she had studied, she ___ the exam.', 'If she had studied, she ___ last week’s exam.'),),
        'She came ___ with a great idea.': (('over', 'off'),),
    },
    'Ona tili': {
        'Nuqta o‘rniga mos qo‘shimchani toping: Islom... daftari yangi.': (('Nuqta o‘rniga mos qo‘shimchani toping: Islom... daftari yangi.',
            'Nuqtalar o‘rniga mos qo‘shimchani toping: Islom... daftari yangi.'),),
        'Nuqta o‘rniga mos qo‘shimchani toping: Men kitob... o‘qib bo‘ldim.': (('Nuqta o‘rniga mos qo‘shimchani toping: Men kitob... o‘qib bo‘ldim.',
            'Nuqtalar o‘rniga mos qo‘shimchani toping: Men kitob... o‘qib bo‘ldim.'),),
        '"Qo‘l uchida" iborasining ma’nosi qaysi?': (('juda tez', 'juda tez, shoshib'), ('mehr bilan', 'mehr bilan, astoydil'),
            ('yashirincha', 'yashirin, bildirmay')),
        '"Uchovi" qanday son?': (('-ov, -ovlon qo‘shimchalari jamlovchi sonni yasaydi.', '-ov, -ovlon, -ala qo‘shimchalari jamlovchi sonni yasaydi.'),),
    },
    'Tarix': {
        'Amir Temur 1402-yilda Anqara jangida kimni yenggan?': (('Shohrux', 'Shohruh'),),
        'Muqanna qo‘zg‘oloni kimlarning hukmronligiga qarshi bo‘lgan?': (('Arab xalifaligiga', 'arab xalifaligiga'),),
        'Somoniylar davlatining poytaxti qaysi shahar bo‘lgan?': (('Samarqand', 'Hirot'),),
        '"Qadimgi xalqlardan qolgan yodgorliklar" asarining muallifi kim?': (('Al-Farobiy', 'Al-Forobiy'),),
        '"Shajarayi turk" asarini yozgan Xiva xoni kim?': (('Abulg‘oziy Bahodirxon', 'Abulg‘ozi Bahodirxon'),),
    },
    'Turk tili': {
        'İbrohim ev___ . (uyda)': (('İbrohim ev___ . (uyda)', 'İbrohim ev___. (uyda)'),),
        'Sınıfın ___ çalışkan öğrencisi Islom.': (('Sınıfın ___ çalışkan öğrencisi Islom.', 'Sınıfın ___ çalışkan öğrencisi İslom.'), ('çok', 'gibi')),
        '"Göz atmak" iborasi nimani bildiradi?': (('yig‘lamoq', 'uzoq vaqt yig‘lamoq'), ('uxlamoq', 'ko‘zini yumib uxlamoq'),
            ('qidirmoq', 'yo‘qolgan narsani qidirmoq')),
        '"İğneyle kuyu kazmak" iborasi nimani bildiradi?': (('tez ishlamoq', 'ishni tez va oson bitirmoq'),
            ('igna yo‘qotmoq', 'mayda narsani yo‘qotib qo‘ymoq'), ('bekor o‘tirmoq', 'hech ish qilmay bekor o‘tirmoq')),
    },
}
PLACES = ('text', 'option_1', 'option_2', 'option_3', 'option_4', 'explanation')


def mend(question):
    """Take the model, so that a migration can pass its own. Running it again changes nothing."""
    for subject, fixes in FIXES.items():
        for text, pairs in fixes.items():
            now = dict(pairs)
            for row in question.objects.filter(course__name__iexact=subject, text=text):
                changed = [place for place in PLACES if getattr(row, place) in now]
                for place in changed:
                    setattr(row, place, now[getattr(row, place)])
                if 'text' in changed and question.objects.filter(course=row.course_id, text=row.text).exists():
                    continue
                if changed and len({row.option_1, row.option_2, row.option_3, row.option_4}) == 4:
                    row.save(update_fields=changed)
