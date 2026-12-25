"""Three tasks of the day, the same for everybody (D56). Practice, games and a pupil's five daily questions count; nothing is stored but the reward."""
from django.db.models import Count, Q, Sum

from academics.lessons import tashkent_today
from .models import DailyQuiz, Player, Round

QUEST = 'quest'  # the reward is a Round of its own, so it lands in every rating
XP = 10
RIGHT, GAMES, XP_GOAL = 20, 2, 25


def today(player):
    """[{'text', 'done', 'goal', 'ready', 'part'}] and whether the reward was given."""
    from .games import NAMES
    rows = Round.objects.filter(player=player, day=tashkent_today(), finished_at__isnull=False).order_by()
    found = rows.exclude(kind=QUEST).aggregate(right=Sum('right'), xp=Sum('xp'), games=Count('kind', filter=Q(kind__in=NAMES), distinct=True))
    quiz = player.student_id and DailyQuiz.objects.filter(student=player.student_id, day=tashkent_today(), finished_at__isnull=False).first()
    if quiz:
        found.update(right=(found['right'] or 0) + quiz.right, xp=(found['xp'] or 0) + quiz.xp)
    tasks = [{'text': text, 'done': min(done or 0, goal), 'goal': goal, 'ready': (done or 0) >= goal, 'part': min(done or 0, goal) * 100 // goal}
        for text, done, goal in ((f'{RIGHT} ta to‘g‘ri javob toping', found['right'], RIGHT),
            (f'{GAMES} xil o‘yin o‘ynang', found['games'], GAMES), (f'{XP_GOAL} XP yig‘ing', found['xp'], XP_GOAL))]
    return {'tasks': tasks, 'done': sum(task['ready'] for task in tasks), 'given': rows.filter(kind=QUEST).exists(), 'xp': XP, 'right': found['right'] or 0}


def reward(player, course):
    """Called with the player locked, after a round is closed. Gives the reward once a day: XP, and full lives to a guest."""
    from django.utils import timezone
    from . import play
    now = today(player)
    if now['given'] or now['done'] < len(now['tasks']):
        return False
    Round.objects.create(player=player, course=course, kind=QUEST, day=tashkent_today(), xp=XP, finished_at=timezone.now())
    player.lives, player.lives_at = play.HALVES, None
    player.save(update_fields=['lives', 'lives_at', 'updated_at'])
    return True


def after_quiz(quiz):
    """The daily questions may be the last task of the day, after the games."""
    player = Player.objects.select_for_update().filter(student=quiz.student_id).first()
    return bool(player) and reward(player, quiz.course)
