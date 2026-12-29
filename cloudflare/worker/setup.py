"""The owner runs this at their own computer. Passwords, codes and the bot token go straight to Cloudflare, never into a file or chat.

    python cloudflare/worker/setup.py egasi    first owner of an empty site
    python cloudflare/worker/setup.py bot      token from @BotFather
"""
import getpass
import json
import re
import secrets
import shutil
import subprocess
import sys
import uuid
from urllib.parse import quote

WORKER = 'sarhad-staging'
WRANGLER = [shutil.which('npx') or 'npx', '-y', 'wrangler@4.176.2']


def wrangler(*args, text=None):
    done = subprocess.run([*WRANGLER, *args, '--name', WORKER], input=text, capture_output=True, encoding='utf-8')
    if done.returncode:
        # Wrangler names what went wrong but never prints the values it was given.
        reason = [line for line in done.stderr.splitlines() if 'ERROR' in line][:2]
        sys.exit('\n'.join(['Cloudflare qabul qilmadi. Internetni tekshirib, qayta urinib ko‘ring.', *reason]))
    return done.stdout


def owner():
    print('Tekshirilmoqda...')
    if 'SARHAD_OWNER_MFA_KEYS' in wrangler('secret', 'list'):
        sys.exit('Egasi hisobi allaqachon tayyorlangan. Hech narsa o‘zgarmadi.')
    login = 'egasi'
    password = 'Sarhad-' + secrets.token_hex(5)
    seed = ''.join(secrets.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ234567') for _ in range(32))
    print('\n1. Telefonda Google Authenticator’ni oching, + ni bosib shu kodni skanerlang:\n')
    try:
        import segno
        segno.make(f'otpauth://totp/{quote("Sarhad LC:" + login)}?secret={seed}&issuer=Sarhad%20LC').terminal(compact=True)
    except ImportError:
        pass
    print('Skaner ishlamasa, «Kalitni kiritish» orqali qo‘lda yozing:', seed)
    print(f'\n2. Yozib oling.  Login: {login}   Vaqtinchalik parol: {password}\n')
    input('Ikkalasini qilib bo‘lgach, Enter bosing (bekor qilish: Ctrl+C): ')
    print('Saqlanmoqda, 10–20 soniya kuting...')
    wrangler('secret', 'bulk', text=json.dumps({'SARHAD_OWNER_MFA_KEYS': json.dumps({str(uuid.uuid4()): seed}),
        'SARHAD_FIRST_OWNER': login, 'SARHAD_FIRST_PASSWORD': password}))
    print('TAYYOR. 1 daqiqadan keyin saytga kiring. Sayt yangi parol so‘raydi.')


def bot():
    token = getpass.getpass('Bot tokenini joylab, Enter bosing (ekranda ko‘rinmaydi): ').strip()
    if not re.fullmatch(r'\d{6,}:[A-Za-z0-9_-]{30,}', token):
        sys.exit('Bu bot tokeniga o‘xshamaydi. BotFather bergan qatorni to‘liq nusxalang.')
    wrangler('secret', 'bulk', text=json.dumps({'TELEGRAM_BOT_TOKEN': token}))
    print('Tayyor. Sayt botni 1–2 daqiqada o‘zi ulaydi.')


if __name__ == '__main__':
    actions = {'egasi': owner, 'bot': bot}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        actions[sys.argv[1]]()
    except (KeyboardInterrupt, EOFError):
        sys.exit('\nBekor qilindi. Hech narsa o‘zgarmadi.')
