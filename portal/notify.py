"""Messages to pupils. Sent after commit, and only when the bot is configured and the pupil signed in."""
from django.conf import settings
from django.db import transaction

from . import telegram


def _queue(student_id, text):
    if not settings.TELEGRAM_BOT_TOKEN:
        return

    def after_commit():
        from .models import StudentAccess
        chat = StudentAccess.objects.filter(pk=student_id, telegram_id__isnull=False).values_list('telegram_id', flat=True).first()
        if chat:
            telegram.send(chat, text)
    transaction.on_commit(after_commit, robust=True)


def coins_changed(student_id, amount, balance):
    text = f'🎉 +{amount} coin oldingiz!' if amount > 0 else f'{-amount} coin ayirildi.'
    _queue(student_id, f'{text}\nHamyoningizda: {max(balance, 0)} coin.')


def contest_won(student_id, course, place, prize, balance):
    _queue(student_id, f'🏆 {course} kontestida {place}-o‘rin! +{prize} coin.\nHamyoningizda: {max(balance, 0)} coin.')


def friend_enrolled(student_id, friend, amount, balance):
    _queue(student_id, f'🤝 {friend} Sarhad o‘quvchisi bo‘ldi! Taklifingiz uchun +{amount} coin.\nHamyoningizda: {max(balance, 0)} coin.')


def friend_came(player, friend):
    """To a guest, whose chat is on the player."""
    if settings.TELEGRAM_BOT_TOKEN and player.telegram_id:
        transaction.on_commit(lambda: telegram.send(player.telegram_id, f'❤️ {friend} siz bilan! Jonlaringiz 100% to‘ldi, o‘yinni davom ettiring.'), robust=True)


def order_delivered(redemption):
    _queue(redemption.entry.wallet_id, f'🎁 «{redemption.reward_name}» sizga topshirildi. Muborak bo‘lsin!')


def order_cancelled(redemption, balance):
    from .models import RewardOrder
    if RewardOrder.objects.filter(pk=redemption.pk).exists():
        _queue(redemption.entry.wallet_id, f'«{redemption.reward_name}» buyurtmasi bekor qilindi, coinlar qaytarildi.\n'
            f'Hamyoningizda: {max(balance, 0)} coin.')
