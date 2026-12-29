"""How each game is played (D83): shown before the first game, while no clock is running yet.

Every game has three short steps and one worked example. A tile is (text, state) or (text, state, small number):
the states are ok, bad, near and '' (untouched).
"""
from . import games

HOW = {
    games.WORD: (('5 harfli so‘z yozing va OK ni bosing.', 'Harflar rangini ko‘ring va keyingi so‘zni shunga qarab tanlang.',
        '6 ta urinishda yashirin so‘zni toping. Vaqt chegarasi yo‘q.'),
        'Yashirin so‘z: brown. Siz bring deb yozdingiz', (('b', 'ok'), ('r', 'ok'), ('i', ''), ('n', 'near'), ('g', '')),
        'Yashil: harf o‘z joyida. Sariq: harf bor, lekin boshqa joyda. Kulrang: bunday harf yo‘q.'),
    games.GROUPS: (('Yuqorida qaysi guruh kerakligi yoziladi.', 'Shu guruhga kiradigan 4 tasini bosing va Tekshirish ni bosing.',
        'Qiyin levellarda guruh nomi yozilmaydi: bir-biriga o‘xshash 4 tasini o‘zingiz topasiz.'),
        'Toping: Mevalar', (('olma', 'ok'), ('daryo', ''), ('anor', 'ok'), ('maktab', ''), ('tosh', ''), ('uzum', 'ok'), ('kitob', ''), ('behi', 'ok')),
        'Olma, anor, uzum, behi – to‘rttasi ham meva.'),
    games.TARGET: (('Sonni bosing, keyin amalni, keyin ikkinchi sonni.', 'Chiqqan natija bilan yana davom eting.',
        'Hamma sonni bir martadan ishlating, oxirida kerakli javob chiqsin.'),
        'Javobi 20 chiqsin', (('8', 'ok', '1'), ('3', 'ok', '2'), ('4', 'ok', '3')), '8 × 3 = 24, keyin 24 − 4 = 20.'),
    games.ORDER: (('To‘rtta voqeani o‘qing.', 'Eng eskisini birinchi bosing, keyin undan keyingisini.', 'To‘rtinchisini bossangiz, javob tekshiriladi.'),
        'Eskisidan yangisiga bosing', (('O‘zbekiston mustaqil bo‘ldi', 'ok', '3'), ('Amir Temur tug‘ildi', 'ok', '1'), ('Toshkent metrosi ochildi', 'ok', '2')),
        '1336-yil, 1977-yil, 1991-yil.'),
    games.MATH: (('Misolni yeching.', 'To‘rtta javobdan to‘g‘risini bosing.', 'Vaqt tugaguncha iloji boricha ko‘p yeching.'),
        '7 + 5 = ?', (('11', ''), ('12', 'ok'), ('13', ''), ('10', '')), '7 + 5 = 12.'),
    games.SPRINT: (('Savolni o‘qing.', 'To‘rtta javobdan to‘g‘risini bosing.', 'Vaqt tugaguncha iloji boricha ko‘p savol yeching.'),
        'O‘zbekiston poytaxti qaysi shahar?', (('Samarqand', ''), ('Toshkent', 'ok'), ('Buxoro', ''), ('Xiva', '')), 'To‘g‘ri javob: Toshkent.'),
    games.TRUTH: (('Savol va uning ostidagi javobni o‘qing.', 'Javob to‘g‘ri bo‘lsa Rost ni, noto‘g‘ri bo‘lsa Yolg‘on ni bosing.', 'Tez qaror qiling, vaqt kam.'),
        'Bir haftada necha kun bor? Javob: 8 kun', (('Rost', ''), ('Yolg‘on', 'ok')), 'Haftada 7 kun bor, demak bu yolg‘on.'),
    games.FIND: (('Gapni o‘qing.', 'Xato yozilgan bitta so‘zni bosing.', 'To‘g‘risi darrov ko‘rsatiladi.'),
        'Xato so‘zni bosing', (('Men', ''), ('har', ''), ('kuni', ''), ('maktapga', 'bad'), ('boraman', '')), 'Maktapga emas, maktabga.'),
    games.BUILDING: (('Yuqorida gapning ma’nosi yoziladi.', 'So‘zlarni to‘g‘ri tartibda bosing.', 'Adashsangiz, tepadagi so‘zni bosing: u joyiga qaytadi.'),
        'Bugungi ishni keyinga surma', (('ishni', 'ok', '2'), ('qo‘yma', 'ok', '4'), ('Bugungi', 'ok', '1'), ('ertaga', 'ok', '3')), 'Bugungi ishni ertaga qo‘yma.'),
    games.MATCH: (('Bitta so‘zni bosing.', 'Keyin uning tarjimasini bosing.', 'Hamma so‘zga juftini toping.'),
        'So‘z va tarjimasini toping', (('book', 'ok'), ('quyosh', ''), ('sun', ''), ('kitob', 'ok')), 'Book – kitob.'),
    games.SPELL: (('O‘zbekcha so‘zni o‘qing.', 'Harflarni ketma-ket bosib tarjimasini yig‘ing.', 'Adashsangiz, harfni yana bosing: u qaytadi.'),
        'Kitob', (('k', 'ok', '4'), ('o', 'ok', '2'), ('b', 'ok', '1'), ('o', 'ok', '3')), 'Kitob – book.'),
}
MATHS = (('Yuqorida qaysi javob kerakligi yoziladi.', 'Javobi shunga teng bo‘lgan 4 tasini bosing va Tekshirish ni bosing.', 'Keyin navbatdagi guruh so‘raladi. Jami 4 ta guruh.'),
    'Toping: 12 ga teng', (('3 × 4', 'ok'), ('8 + 7', ''), ('24 : 2', 'ok'), ('3 × 5', ''), ('30 : 2', ''), ('7 + 5', 'ok'), ('21 − 6', ''), ('20 − 8', 'ok')),
    'To‘rttasining ham javobi 12.')


def how(kind, course):
    steps, task, tiles, answer = MATHS if kind == games.GROUPS and course.name == games.MATH_SUBJECT else HOW[kind]
    return {'steps': steps, 'task': task, 'answer': answer, 'tiles': [{'text': text, 'state': state, 'mark': ''.join(mark)} for text, state, *mark in tiles]}
