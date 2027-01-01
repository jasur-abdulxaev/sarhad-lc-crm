"""Staff alerts in Telegram (D94, D98): an administrator ties their own chat once and hears about every new order
and about a nightly copy that was not made."""
import json
import re
import time
from uuid import UUID

from django.conf import settings
from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.crypto import constant_time_compare, salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from accounts.models import User
from accounts.policies import management_required
from . import telegram
from .models import StaffChat

MINUTES = 10  # how long a link works
START = re.compile(r'/start ([0-9a-f]{32})([0-9a-f]{7})([0-9a-f]{24})')
MANAGERS = (User.Role.ADMIN, User.Role.SUPERADMIN)
_name = ''


def _mark(user, minute):
    # The present chat is a part of it, so a used link does not work again.
    chat = StaffChat.objects.filter(pk=user.pk).values_list('telegram_id', flat=True).first()
    return salted_hmac('staff-chat', f'{user.pk.hex}:{user.session_version}:{minute}:{chat}').hexdigest()[:24]


def _bot_name():
    global _name
    if not _name:
        _name = json.loads(telegram._read(f'bot{settings.TELEGRAM_BOT_TOKEN}/getMe', 10_000))['result']['username']
    return _name


@never_cache
@management_required
@require_GET
def link(request):
    minute = f'{int(time.time() // 60):07x}'
    try:
        name = _bot_name()
    except Exception:  # the address holds the token, so say nothing more
        messages.error(request, 'Telegram javob bermadi. Birozdan keyin qayta urinib ko‘ring.')
        return redirect('profile')
    return redirect(f'https://t.me/{name}?start={request.user.pk.hex}{minute}{_mark(request.user, minute)}')


@management_required
@require_POST
def unlink(request):
    StaffChat.objects.filter(pk=request.user.pk).delete()
    messages.success(request, 'Telegram uzildi.')
    return redirect('profile')


@management_required
@require_POST
def trial(request):
    """The only way to see beforehand that an alert really arrives."""
    chat = StaffChat.objects.filter(pk=request.user.pk).values_list('telegram_id', flat=True).first()
    if not chat or not settings.TELEGRAM_BOT_TOKEN:
        messages.error(request, 'Avval Telegramga ulang.')
    else:
        telegram.send(chat, '✅ Sinov xabari. Muhim xabarlar shu yerga keladi.')
        messages.success(request, 'Yuborildi. Bir necha soniyada Telegramga kelmasa, «Uzish» ni bosib, qayta ulang.')
    return redirect('profile')


def manager_chats():
    chats = StaffChat.objects.filter(user__is_active=True, user__role__in=MANAGERS)
    return set(chats.values_list('telegram_id', flat=True))  # one person may hold both accounts


def bot_reply(message):
    """The answer to a Start button that came from the site; None for every other message."""
    found = START.fullmatch(str(message.get('text') or '').strip())
    if not found:
        return None
    pk, minute, mark = found.groups()
    user = User.objects.filter(pk=UUID(pk), is_active=True, role__in=MANAGERS).first()
    fresh = 0 <= time.time() // 60 - int(minute, 16) <= MINUTES
    if not user or not fresh or not constant_time_compare(mark, _mark(user, minute)):
        return {'text': 'Havola eskirgan. Saytdagi profilingizdan «Telegramga ulash» ni qayta bosing.'}
    StaffChat.objects.update_or_create(user=user, defaults={'telegram_id': message['chat']['id']})
    return {'text': '✅ Ulandi. Sovg‘a buyurtmalari va tungi nusxa olinmasa ogohlantirish shu yerga keladi.'}


def new_order(student, reward):
    if not settings.TELEGRAM_BOT_TOKEN:
        return

    def after_commit():
        text = f'🎁 Yangi buyurtma\n{student.full_name}: {reward.name}, {reward.coin_price} coin.'
        for chat in manager_chats():
            telegram.send(chat, text, **telegram.site_button('Buyurtmani ko‘rish', reverse('coins:redemptions')))
    transaction.on_commit(after_commit, robust=True)
