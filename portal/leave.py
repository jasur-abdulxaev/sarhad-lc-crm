"""A guest confirms the phone number through Telegram and may then delete the account (D62)."""
import re

from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods

from . import services
from .models import Player

ASK = '/tasdiqlash'  # what a guest without the Mini App writes to the bot


def _confirm(sender, phone):
    """Mark the guest whose number Telegram has just vouched for. False when there is no such account."""
    guests, now = Player.objects.filter(student__isnull=True), timezone.now()
    own = guests.filter(telegram_id=sender).first()
    if own is None:  # joined in a browser: the number is all we know
        return guests.filter(phone=phone).update(phone_verified_at=now) > 0
    if own.phone != phone and (own.age or 0) <= Player.CHILD:
        return False  # a child's account keeps the parent's number, so the parent confirms it
    # An adult who mistyped the number at the start gets the real one.
    return guests.filter(pk=own.pk).update(phone=phone, phone_verified_at=now) > 0


def bot_reply(message):
    """The bot's answer to the request and to the shared number; None when the message is about something else."""
    contact = message.get('contact')
    if contact is None:
        if str(message.get('text', '')).strip().split('@')[0] != ASK:
            return None
        return {'text': 'Raqam sizniki ekanini tasdiqlash uchun pastdagi tugmani bosing.',
            'reply_markup': {'keyboard': [[{'text': '📱 Raqamimni yuborish', 'request_contact': True}]],
                'resize_keyboard': True, 'one_time_keyboard': True}}
    closed = {'remove_keyboard': True}
    sender = (message.get('from') or {}).get('id')
    # Anybody can forward somebody's contact: Telegram vouches only for the sender's own number.
    if not sender or contact.get('user_id') != sender:
        return {'text': 'Faqat o‘zingizning raqamingizni tugma orqali yuboring.', 'reply_markup': closed}
    number = re.sub(r'\D', '', str(contact.get('phone_number', '')))
    if len(number) == 12 and _confirm(sender, f'+998 {number[3:5]} {number[5:8]} {number[8:10]} {number[10:]}'):  # as JoinForm keeps it
        return {'text': '✅ Raqamingiz tasdiqlandi. Ilovada Profil sahifasini oching.', 'reply_markup': closed}
    return {'text': 'Bu raqam bilan ochilgan hisob topilmadi. Hisob ota-onangiz raqamiga ochilgan bo‘lsa, '
        f'ota-onangiz o‘z Telegramidan shu botga {ASK} deb yozsin.', 'reply_markup': closed}


def _guest(request):
    from .play_views import current_player
    player = current_player(request)
    # A pupil's record belongs to the centre: the number is known there and the account is not theirs to delete.
    return player, None if player and not player.student_id else redirect('portal:profile' if player else 'portal:join')


@require_GET
def verify(request):
    from .play_views import context
    player, away = _guest(request)
    if away or player.phone_verified_at:
        return away or redirect('portal:profile')
    return render(request, 'portal/verify.html', context(player, tab='profile', ask=ASK, leaving='delete' in request.GET))


@require_http_methods(['GET', 'POST'])
def page(request):
    """Two questions, two answers: only the second «yes» deletes."""
    from .play_views import COOKIE, context
    player, away = _guest(request)
    if away:
        return away
    if not player.phone_verified_at:
        return redirect('/app/profile/verify/?delete=1')
    answer = request.POST.get('answer')
    if request.method == 'POST' and answer == 'really':
        with transaction.atomic():
            guest = Player.objects.select_for_update(of=('self',)).get(pk=player.pk)
            if guest.student_id is None and guest.phone_verified_at:
                services.erase(guest)
                gone = render(request, 'portal/leave_done.html', {'student': None})
                gone.delete_cookie(COOKIE, path='/app/', samesite='Lax')
                return gone
        return redirect('portal:profile')
    return render(request, 'portal/leave.html', context(player, tab='profile', again=answer == 'yes'))
