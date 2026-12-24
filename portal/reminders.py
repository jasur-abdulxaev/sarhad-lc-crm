"""One Telegram reminder a day, at the hour this person usually plays, never with yesterday's words (D62)."""
from collections import Counter, defaultdict
from datetime import timedelta

from django.utils import timezone

from academics.lessons import tashkent_today

from .models import DailyQuiz, Player, Round, StudentAccess

FIRST, LAST = 9, 21  # hours: children are not disturbed at night. The same hours are in the Worker's schedule
USUAL = 19  # until we know the person's own hour
LOOK_BACK = 30  # days
# Shown in turn, so the two lists share no text.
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
    '🏫 Maktablar jangi ketyapti. Jamoangizga ball qo‘shing!',
    '🎯 Kecha bilmaganingizni bugun bilib oling.',
    '👥 Do‘stingiz bilan bellashing: kim ko‘proq topadi?',
    '🌟 Bir daqiqangiz bormi? Bugun yangi olov yoqamiz.',
    '🧩 Bitta savol bor: bugun nechta to‘g‘ri topasiz?',
)


def text_for(pk, days, today):
    """Tomorrow the next text of the list; people start at different places."""
    texts = STREAK if days else PLAIN
    return texts[(today.toordinal() + pk.int) % len(texts)].format(days=days, next=days + 1)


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
    """[(chat, text)] for everybody whose hour it is, who has not played today and did not turn reminders off."""
    from . import play, practice
    from .contests import current
    today, messages = tashkent_today(), []
    hours = usual_hours(today)
    played = Round.objects.filter(day=today, finished_at__isnull=False).values('player')
    done = DailyQuiz.objects.filter(day=today, finished_at__isnull=False).values('student')
    for access in StudentAccess.objects.filter(telegram_id__isnull=False, reminders_off_at__isnull=True, student__status='active').exclude(
            student__in=done).select_related('student'):
        student = access.student
        if hours.get(student.pk, USUAL) != hour:
            continue
        lines = []
        if practice._course_for(student, today):
            state = practice.streak(student)
            lines.append(text_for(student.pk, 0 if state['done_today'] else state['current'], today))
        lines += [f'🏆 {row["contest"].course.name} kontesti bugun tugaydi. Hali qatnashmadingiz.'
            for row in current(student) if row['open'] and not row['days_left'] and not row['entry']]
        if lines:
            messages.append((access.telegram_id, '\n'.join([f'{student.full_name}!', *lines])))
    for player in Player.objects.filter(telegram_id__isnull=False, student__isnull=True, reminders_off_at__isnull=True).exclude(pk__in=played):
        if hours.get(player.pk, USUAL) == hour:
            messages.append((player.telegram_id, f'{player.name}!\n' + text_for(player.pk, play.streak(player)['current'], today)))
    return messages
