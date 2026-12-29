from django.conf import settings
from django.urls import reverse
from django.utils import timezone

from .policies import is_management


# Owner request 2026-12-19: a light seasonal animation in the top bar only.
SEASONS = {
    'winter': ('❄\ufe0e', '❅\ufe0e', '❆\ufe0e'),
    'spring': ('🌸', '🌼', '🌸'),
    'summer': ('🦋', '✦', '✧'),
    'autumn': ('🍂', '🍁', '🍂'),
}
SEASON_BY_MONTH = {12: 'winter', 1: 'winter', 2: 'winter', 3: 'spring', 4: 'spring', 5: 'spring',
                   6: 'summer', 7: 'summer', 8: 'summer', 9: 'autumn', 10: 'autumn', 11: 'autumn'}


RAIL_LABELS = {'Bosh sahifa': 'Bosh sahifa', 'Darslar va davomat': 'Darslar', 'Coin va mukofotlar': 'Coin',
               'Hisobot va maosh': 'Hisobot', 'Amallar tarixi': 'Tarix'}


def season(request):
    key = SEASON_BY_MONTH[timezone.localdate().month]
    if settings.DEBUG and request.GET.get('season') in SEASONS:
        key = request.GET['season']  # local preview of the other seasons
    glyphs = SEASONS[key]
    return {'key': key, 'flakes': [glyphs[index % len(glyphs)] for index in range(14)]}


def workspace(request):
    environment_notice = {
        'training': 'Sinov muhiti · Mashq uchun ajratilgan baza. Asosiy baza emas.',
        'bench': 'Yuklama sinovi muhiti · Kundalik ish uchun foydalanmang.',
        'development': 'Lokal ishlab chiqish muhiti · Ishga tushirish hali yakunlanmagan.',
    }.get(settings.RUNTIME_ENVIRONMENT, '')
    user = request.user
    if not user.is_authenticated:
        return {'workspace': None, 'environment_notice': environment_notice}
    sections = [('Ish maydoni', [
        ('Bosh sahifa', 'dashboard', None, 'home', ['/']),
        ('Darslar va davomat', 'academics:lessons', None, 'calendar', ['/center/lessons/', '/center/schedules/']),
        ('Coin va mukofotlar', 'coins:index', None, 'coin', ['/coins/']),
    ])]
    if user.role == user.Role.SUPERADMIN:
        # D40 (owner 2026-12-21): the owner oversees - numbers, money, people and history. Daily work
        # (lessons, coins, courses, rooms, taking payments) is the administrator's menu. The owner keeps
        # full server rights from PROJECT_SPEC §3, so those pages still open by direct link when needed.
        sections = [('Nazorat', [
            ('Bosh sahifa', 'dashboard', None, 'home', ['/']),
            ('Hisobot va maosh', 'reports:index', None, 'chart', ['/reports/']),
            ('Qarzdorlar', 'billing:debtors', None, 'alert', ['/billing/debtors/']),
        ]), ('Markaz', [
            ('Guruhlar', 'academics:list', ['groups'], 'groups', ['/center/groups/', '/center/periods/', '/app/access/group/']),
            ('O‘quvchilar', 'academics:list', ['students'], 'users', ['/center/students/', '/billing/import/']),
            ('O‘qituvchilar', 'academics:teachers', None, 'teacher', ['/center/teachers/']),
        ]), ('Boshqaruv', [
            ('Xodimlar', 'staff-list', None, 'shield', ['/staff/']),
            ('Amallar tarixi', 'academics:audit', None, 'history', ['/center/audit/']),
        ])]
    elif is_management(user):
        # Owner request 2026-12-21: the admin menu keeps only daily work. Rarely used setup (courses, rooms,
        # coin catalogue, report and payroll, history) lives on one Sozlamalar page; staff is the teacher list.
        sections = [('Kundalik ish', [
            ('Bosh sahifa', 'dashboard', None, 'home', ['/']),
            ('Darslar va davomat', 'academics:lessons', None, 'calendar', ['/center/lessons/', '/center/schedules/']),
            ('Guruhlar', 'academics:list', ['groups'], 'groups', ['/center/groups/', '/center/periods/', '/app/access/group/']),
            ('O‘quvchilar', 'academics:list', ['students'], 'users', ['/center/students/', '/billing/import/']),
            ('Qiziqqanlar', 'portal:leads', None, 'plus', ['/app/leads/', '/app/levels/']),
            ('Buyurtmalar', 'coins:redemptions', None, 'gift', ['/coins/redemptions/']),
            ('Fikrlar', 'portal:messages', None, 'chat', ['/app/messages/']),
        ]), ('Pul', [
            ('To‘lovlar', 'billing:index', None, 'wallet', ['/billing/']),
            ('Qarzdorlar', 'billing:debtors', None, 'alert', ['/billing/debtors/']),
        ]), ('Markaz', [
            ('O‘qituvchilar', 'academics:teachers', None, 'teacher', ['/center/teachers/', '/staff/']),
            ('Sozlamalar', 'settings-hub', None, 'settings', ['/settings/', '/center/courses/', '/center/rooms/',
                                                              '/coins/', '/reports/', '/center/audit/', '/app/questions/', '/app/contests/']),
        ])]
    else:
        sections[0][1].insert(1, ('Mening guruhlarim', 'academics:teaching-groups', None, 'groups', ['/center/teaching/']))
        sections[0][1].insert(2, ('Oyligim', 'reports:mine', None, 'wallet', ['/reports/mine/']))
        sections[0][1].append(('Savollar', 'portal:questions', None, 'book', ['/app/questions/', '/app/levels/']))
        sections.append(('Hisob', [('Mening profilim', 'profile', None, 'teacher', ['/profile/'])]))
    navigation, current = [], 'Sarhad LC'
    for heading, items in sections:
        links = []
        for label, route, args, icon, prefixes in items:
            matched = [len(prefix) for prefix in prefixes
                       if (request.path == prefix if prefix == '/' else request.path.startswith(prefix))]
            link = {'label': label, 'url': reverse(route, args=args), 'icon': icon, 'active': bool(matched),
                    'match': max(matched, default=0)}
            if route == 'portal:messages':
                from portal.models import Feedback
                link['count'] = Feedback.objects.filter(seen_at__isnull=True).count()
            elif route == 'coins:redemptions':
                from portal.services import pending_orders
                link['count'] = pending_orders().count()
            links.append(link)
            if route == 'academics:teaching-groups':
                from academics.selectors import current_groups

                groups = []
                for group_id, name in current_groups(user).values_list('pk', 'name'):
                    url = reverse('academics:teaching-group', args=[group_id])
                    group_active = request.path.startswith(url)
                    groups.append({'label': name, 'url': url, 'active': group_active})
                    if group_active:
                        current = name
                        link['active'] = False
                link['groups'] = groups
        navigation.append({'heading': heading, 'items': links})
    # Only the most specific match lights up: /billing/debtors/ is Qarzdorlar, not also To‘lovlar (owner 2026-12-21).
    best = max((link['match'] for section in navigation for link in section['items']), default=0)
    for section in navigation:
        for link in section['items']:
            if link['active'] and link.pop('match') < best:
                link['active'] = False
            link.pop('match', None)
            if link['active']:
                current = link['label']
            for group in link.get('groups', []):
                if group['active']:
                    current = group['label']
    if current == 'Sarhad LC' and request.path.startswith(('/profile/', '/password/')):
        current = 'Profilni tahrirlash' if request.path.startswith('/profile/edit/') else 'Mening profilim'
    rail = None
    if is_management(user):
        # Owner request 2026-12-21: management gets the same slim rail as teachers, every section one click away.
        rail = [dict(item, label=RAIL_LABELS.get(item['label'], item['label']), title=item['label'], divider=index > 0 and position == 0)
                for index, section in enumerate(navigation) for position, item in enumerate(section['items'])]
    else:
        # Owner decision 2026-12-19: teachers see only their groups; everything else lives inside a group.
        rail = [dict(label=group['label'], title=group['label'], url=group['url'], icon='groups', active=group['active'])
                for link in navigation[0]['items'] for group in link.get('groups', [])]
    name = user.get_full_name() or user.username
    return {'environment_notice': environment_notice, 'workspace': {'navigation': navigation, 'current': current, 'name': name,
        'initial': name[:1].upper(), 'role': user.get_role_display(), 'rail': rail,
        'avatar': f"{reverse('profile-photo', args=[user.pk])}?v={user.photo_version}" if user.photo_version else '',
        'home_url': reverse('dashboard') if is_management(user) else reverse('profile'), 'home_title': 'Bosh sahifa' if is_management(user) else 'Mening profilim', 'rail_compact': is_management(user), 'season': season(request)}}
