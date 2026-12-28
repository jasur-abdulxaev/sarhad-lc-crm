"""Badges with six stages and one overall rank (D75–D77). Both are counted from portal/effort.py, nothing is stored."""
from . import effort

LEVELS = ('', 'Bronza', 'Kumush', 'Oltin', 'Yoqut', 'Olmos', 'Afsona')
PLAY = (  # open to everybody: name, icon, what is counted, what to do, how many for each stage
    ('Olov', 'flame', 'streak', '{} kun ketma-ket savol yeching', (3, 7, 30, 60, 120, 365)),
    ('Bilimdon', 'book', 'right', '{} ta to‘g‘ri javob toping (kuniga {} tagacha)', (50, 250, 1000, 3000, 6000, 10000)),
    ('Bexato', 'star', 'perfect', '{} marta 5 savolni xatosiz yeching (kuniga {} tagacha)', (1, 10, 50, 150, 400, 900)),
    ('O‘yinchi', 'game', 'games', '{} ta o‘yinni tugating (kuniga {} tagacha)', (5, 30, 150, 500, 1000, 1800)),
    ('Vazifachi', 'check', 'quests', '{} kun hamma vazifani bajaring', (1, 10, 50, 100, 200, 300)),
)
CENTRE = (  # only for pupils of Sarhad
    ('Intizomli', 'calendar', 'row', '{} ta darsga ketma-ket keling', (5, 10, 30, 60, 100, 150)),
    ('A’lochi', 'cap', 'exams', 'imtihondan {} marta 90 yoki undan ko‘p ball oling', (1, 3, 10, 15, 20, 25)),
    ('Faol o‘quvchi', 'coin', 'coins', 'darslarda {} coin yig‘ing', (100, 300, 600, 1000, 1800, 3000)),
    ('Do‘stlar', 'friends', 'joined', '{} ta do‘stingiz havolangizdan kirib, o‘ynasin', (5, 10, 20, 50)),
)
LOOKS = {4: (0, 1, 3, 5, 6)}  # a badge of four stages takes bigger steps, so its last one is also Afsona (D86)
# Points of effort for one of each. The first four can be earned by everybody, the rest only by a pupil.
POINTS = (('days', 'Faol kun', 10), ('right', 'To‘g‘ri javob', 1), ('games', 'O‘yin', 3), ('quests', 'Kunlik vazifalar', 15),
    ('lessons', 'Darsga kelish', 20), ('exams', 'Imtihondan 90+', 50), ('coins', 'Darsda olingan coin', 2), ('friends', 'O‘quvchi bo‘lgan do‘st', 50))
FOR_ALL = 4
SHOWN = 4  # so many badges fit in one row of the profile
# Every line of a stage must be reached. The last two stages need lessons and coins, so they belong to pupils.
RANKS = (
    {'points': 150, 'days': 5}, {'points': 700, 'days': 20}, {'points': 2500, 'days': 50}, {'points': 6000, 'days': 100},
    {'points': 12000, 'days': 180, 'lessons': 60, 'coins': 500}, {'points': 20000, 'days': 300, 'lessons': 120, 'coins': 1000},
)
NEEDS = {'points': 'Mehnat bali', 'days': 'Faol kun', 'lessons': 'Kelgan dars', 'coins': 'Darsda olingan coin'}


def _row(plan, found):
    name, icon, what, about, goals = plan
    have = found[what]
    step, looks = sum(have >= goal for goal in goals), LOOKS.get(len(goals), range(len(LEVELS)))
    goal, level = goals[min(step, len(goals) - 1)], looks[step]
    return {'name': name, 'icon': icon, 'what': what, 'step': step, 'level': level, 'title': LEVELS[level], 'full': step == len(goals),
        'next': LEVELS[looks[min(step + 1, len(goals))]], 'about': about.format(goal, effort.A_DAY.get(what)), 'have': min(have, goal), 'goal': goal}


def rank(found, pupil):
    """The overall rank. Stages are climbed one by one: a missing line stops the climb, however many points there are."""
    points = sum(found[what] * worth for what, _, worth in POINTS)
    have, level = {**found, 'points': points}, 0
    while level < len(RANKS) and all(have[what] >= goal for what, goal in RANKS[level].items()):
        level += 1
    goals = RANKS[level] if level < len(RANKS) else {}
    return {'name': 'Toifa', 'icon': 'peak', 'level': level, 'title': LEVELS[level], 'full': not goals, 'next': LEVELS[level + 1] if goals else '',
        'points': points, 'needs': [{'text': NEEDS[what], 'have': min(have[what], goal), 'goal': goal, 'ready': have[what] >= goal} for what, goal in goals.items()],
        'closed': not pupil and 'lessons' in goals,
        'parts': [{'text': text, 'worth': worth, 'most': effort.A_DAY.get(what), 'points': found[what] * worth}
            for what, text, worth in (POINTS if pupil else POINTS[:FOR_ALL])]}


def of(player):
    """The rank and every badge of a pupil or a guest. `near` is the badge stage that needs the least more work."""
    found = effort.of(player)
    rows = [_row(plan, found) for plan in PLAY]
    centre = [_row(plan, found) for plan in CENTRE] if player.student_id else []
    both, top = rows + centre, rank(found, bool(player.student_id))
    earned = sorted((row for row in [top, *both] if row['level']), key=lambda row: -row['level'])  # the rank goes first among equals
    # The phone compares this with what it saw last time and tells about a new stage (miniapp.js).
    seen = ','.join(f"{row['name']}:{row['level']}" for row in [top, *both])
    return {'rank': top, 'stages': [{'level': level, 'title': title, 'icon': top['icon']} for level, title in enumerate(LEVELS) if level],
        'play': rows, 'centre': centre, 'rows': [top, *both], 'locked': 0 if centre else len(CENTRE), 'done': sum(row['step'] for row in both),
        'all': sum(len(plan[-1]) for plan in (PLAY + CENTRE if centre else PLAY)), 'near': max((row for row in both if not row['full']), key=lambda row: row['have'] / row['goal'], default=None),
        'best': earned[:SHOWN], 'more': len(earned[SHOWN:]), 'seen': seen, 'account': str(player.pk)}
