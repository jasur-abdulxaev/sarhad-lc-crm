"""The owner runs this at their own computer. The bot token goes straight to Cloudflare; the first passwords and
the phone code also land on one local page, to be deleted after the first login. Nothing is printed.

    python cloudflare/worker/setup.py egasi    first owner and administrator of an empty site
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
from pathlib import Path

WORKER = 'sarhad-staging'
PAGE = Path(__file__).resolve().parents[2] / '.local' / 'kirish.html'  # git-ignored, needs `pip install segno`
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
    import segno
    seed = ''.join(secrets.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ234567') for _ in range(32))
    password, admin_password = ('Sarhad-' + secrets.token_hex(5) for _ in range(2))
    code = segno.make('otpauth://totp/Sarhad%20LC:egasi?secret=' + seed + '&issuer=Sarhad%20LC').svg_inline(scale=5)
    PAGE.parent.mkdir(exist_ok=True)
    PAGE.write_text(f'''<!doctype html><html lang="uz"><meta charset="utf-8"><title>Sarhad LC kirish</title>
<style>body{{font:18px/1.6 system-ui;max-width:640px;margin:32px auto;padding:0 16px}}code{{font-size:20px;background:#eee;padding:2px 8px;overflow-wrap:anywhere}}</style>
<h1>Sarhad LC: birinchi kirish</h1><p>Bu sahifani hech kimga yubormang. Parollar bir martalik: sayt birinchi kirishda yangisini so‘raydi.</p>
<h2>1. Telefon kodi</h2><p>Google Authenticator’da + ni bosib skanerlang:</p>{code}<p>Skaner ishlamasa, kalit: <code>{seed}</code></p>
<h2>2. Superadmin (siz)</h2><p>Login: <code>egasi</code><br>Parol: <code>{password}</code><br>Tasdiqlash kodi: telefondagi 6 raqam</p>
<h2>3. Administrator</h2><p>Login: <code>admin</code><br>Parol: <code>{admin_password}</code><br>Tasdiqlash kodi: bo‘sh qoladi</p></html>''', encoding='utf-8')
    wrangler('secret', 'bulk', text=json.dumps({'SARHAD_OWNER_MFA_KEYS': json.dumps({str(uuid.uuid4()): seed}),
        'SARHAD_FIRST_OWNER': 'egasi', 'SARHAD_FIRST_PASSWORD': password, 'SARHAD_FIRST_ADMIN_PASSWORD': admin_password}))
    print('TAYYOR. Login va parollar shu sahifada, kirib bo‘lgach uni o‘chiring:', PAGE)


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
