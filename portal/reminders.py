"""Two Telegram reminders a day: at the hour this person usually plays and in the other half of the day (D62, D95)."""
from collections import Counter, defaultdict
from datetime import timedelta

from django.utils import timezone
from django.utils.html import escape

from academics.lessons import tashkent_today

from .models import DailyQuiz, Player, Round, StudentAccess

FIRST, LAST = 9, 21  # hours: children are not disturbed at night. The same hours are in the Worker's schedule
USUAL = 19  # until we know the person's own hour
MORNING, NOON = 10, 15
LOOK_BACK = 30  # days
# Shown in turn, so the lists share no text.
STREAK = (
    '🔥 {days} kunlik olovingiz o‘chmasin: bitta mashq yetadi.',
    '💪 {days} kundan beri to‘xtamayapsiz. Bugun ham davom etamizmi?',
    '⏳ {days} kunlik olovni saqlashga bir daqiqa kifoya.',
    '🧗 {days} kun yuqoriga chiqdingiz. Bugun yana bir qadam!',
    '🏅 {days} kunlik natijangizga bugun yana bir kun qo‘shing.',
    '🚀 Hozir {days} kun. Ertaga uyg‘onsangiz, {next} kun bo‘lib tursin!',
    '🌋 Olov {days} kundan beri yonyapti. Unga bitta mashq tashlang.',
)
PLAIN = (
    '📚 Choy ichguncha 5 ta savol yechib bo‘lasiz. Boshladikmi?',
    '🏔 Cho‘qqiga qadam-baqadam chiqiladi. Bugungi qadam: 5 ta savol.',
    '🤔 Bugungi savollarni bitta ham xatosiz yecha olasizmi?',
    '🏆 Reyting har kuni o‘zgaradi. Bugun kimni quvib o‘tasiz?',
    '🎮 Dam olyapsizmi? Foydali o‘yin bilan dam oling.',
    '🧠 Miyaga qisqa mashq: 5 ta savol, tamom.',
    '⚡ O‘yinda o‘z rekordingizni yangilay olasizmi?',
    '💡 Kuniga 5 ta savol, bir oyda 150 ta. Bugungisi tayyor.',
    '🏫 Maktablar jangi ketyapti. Jamoangizga XP qo‘shing!',
    '🎯 Kecha bilmaganingizni bugun bilib oling.',
    '👥 Do‘stingiz bilan bellashing: kim ko‘proq topadi?',
    '🌟 Bir daqiqangiz bormi? Bugun yangi olov yoqamiz.',
    '🧩 Bitta savol bor: bugun nechta to‘g‘ri topasiz?',
)

# For those who have already played today.
DONE = (
    '✅ Bugungi ishingiz joyida. Endi bitta o‘yin bilan dam oling.',
    '👏 Bugun zo‘r ishladingiz! Yangi levelni ham sinab ko‘ramizmi?',
    '⭐ Mashq bajarildi. Endi o‘yinda uchta yulduz yig‘ib ko‘ring.',
    '📈 Bugungi XP qo‘shildi. Reytingdagi o‘rningizni ko‘rdingizmi?',
    '🎁 Bugungi uchala vazifani tugatsangiz, yana 10 XP oling.',
)


def hours_for(usual):
    return usual, MORNING if usual >= NOON else USUAL


def text_for(pk, days, today, second=False, done=False):
    """Tomorrow the next text of the list, in the other half of the day one from its middle; people start at different places."""
    texts = DONE if done else STREAK if days else PLAIN
    return texts[(today.toordinal() + pk.int + (len(texts) // 2 if second else 0)) % len(texts)].format(days=days, next=days + 1)


def fire(state):
    """The streak is named in every reminder, also to those who have none yet."""
    days, best = state['current'], state['best']
    if state['done_today']:
        return f'🔥 {days} kunlik olovingiz bugun ham joyida.'
    if days:
        return '🏔 Bu sizning rekordingiz!' if days == best > 1 else f'🏔 Rekordingiz: {best} kun.'
    return f'🔥 Eng uzun olovingiz: {best} kun. Yangilaymizmi?' if best else '🔥 Har kuni bitta mashq qilsangiz, olovingiz o‘sib boradi.'


def message(hour, pk, name, state, today, extra=(), second=False):
    """Telegram HTML: a bold greeting, then today's words and the streak. No state: the person has no questions today."""
    hello = '☀️ Xayrli tong' if hour < 12 else '🌤 Xayrli kun' if hour < 18 else '🌙 Xayrli kech'
    lines, done = list(extra), bool(state and state['done_today'])
    if state:
        lines = [text_for(pk, state['current'], today, second, done), fire(state), *lines]
    title = f'{hello}, {name}!' + (' Bugungi mashq tayyor' if state and not done else '')
    return f'<b>{escape(title)}</b>\n\n' + escape('\n'.join(lines))


def usual_hours(today):
    """{player or pupil: hour} from the last month. Today is left out, so the hour cannot move during the day."""
    seen = defaultdict(set)
    since = today - timedelta(days=LOOK_BACK)
    for player, student, day, moment in Round.objects.filter(day__gte=since, day__lt=today).values_list(
            'player', 'player__student', 'day', 'created_at').iterator():
        seen[student or player].add((day, timezone.localtime(moment).hour))
    for student, day, moment in DailyQuiz.objects.filter(day__gte=since, day__lt=today, finished_at__isnull=False).values_list(
            'student', 'day', 'finished_at').iterator():
        seen[student].add((day, timezone.localtime(moment).hour))
    result = {}
    for who, visits in seen.items():
        (hour, times), = Counter(hour for _, hour in visits).most_common(1)
        if times > 1:  # one evening is not a habit
            result[who] = min(max(hour, FIRST), LAST)
    return result


def due(hour):
    """[(chat, HTML text)] for everybody whose hour it is and who did not turn reminders off."""
    from . import play, practice
    from .contests import current
    today, messages = tashkent_today(), []
    hours = usual_hours(today)
    for access in StudentAccess.objects.filter(telegram_id__isnull=False, reminders_off_at__isnull=True, student__status='active').select_related('student'):
        student = access.student
        usual = hours.get(student.pk, USUAL)
        if hour not in hours_for(usual):
            continue
        state = practice.streak(student) if practice._course_for(student, today) else None
        ending = [f'🏆 {row["contest"].course.name} kontesti bugun tugaydi. Hali qatnashmadingiz.'
            for row in current(student) if row['open'] and not row['days_left'] and not row['entry']]
        if state or ending:
            messages.append((access.telegram_id, message(hour, student.pk, student.full_name, state, today, ending, hour != usual)))
    for player in Player.objects.filter(telegram_id__isnull=False, student__isnull=True, reminders_off_at__isnull=True):
        usual = hours.get(player.pk, USUAL)
        if hour in hours_for(usual):
            messages.append((player.telegram_id, message(hour, player.pk, player.name, play.streak(player), today, second=hour != usual)))
    return messages
