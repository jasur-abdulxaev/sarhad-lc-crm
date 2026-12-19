from django.conf import settings
from django.urls import reverse

from .policies import is_management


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
    if is_management(user):
        sections.extend([('Markaz', [
            ('Guruhlar', 'academics:list', ['groups'], 'groups', ['/center/groups/', '/center/periods/']),
            ('O‘quvchilar', 'academics:list', ['students'], 'users', ['/center/students/']),
            ('O‘qituvchilar', 'academics:teachers', None, 'teacher', ['/center/teachers/']),
            ('Kurslar', 'academics:list', ['courses'], 'book', ['/center/courses/']),
            ('Xonalar', 'academics:list', ['rooms'], 'room', ['/center/rooms/']),
        ]), ('Boshqaruv', [
            ('To‘lovlar', 'billing:index', None, 'wallet', ['/billing/']),
            ('Qarzdorlar', 'billing:debtors', None, 'chart', ['/billing/debtors/']),
            ('Hisobot va maosh', 'reports:index', None, 'chart', ['/reports/']),
            ('Xodimlar', 'staff-list', None, 'shield', ['/staff/']),
            ('Amallar tarixi', 'academics:audit', None, 'history', ['/center/audit/']),
        ])])
    else:
        sections[0][1].insert(1, ('Mening guruhlarim', 'academics:teaching-groups', None, 'groups', ['/center/teaching/']))
        sections.append(('Hisob', [('Mening profilim', 'profile', None, 'teacher', ['/profile/'])]))
    navigation, current = [], 'Sarhad LC'
    for heading, items in sections:
        links = []
        for label, route, args, icon, prefixes in items:
            active = any(request.path == prefix if prefix == '/' else request.path.startswith(prefix) for prefix in prefixes)
            link = {'label': label, 'url': reverse(route, args=args), 'icon': icon, 'active': active}
            links.append(link)
            if active:
                current = label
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
    rail = None
    if not is_management(user):
        # Owner decision 2026-12-19: teachers see only their groups; everything else lives inside a group.
        rail = [dict(label=group['label'], url=group['url'], icon='groups', active=group['active'])
                for link in navigation[0]['items'] for group in link.get('groups', [])]
    name = user.get_full_name() or user.username
    return {'environment_notice': environment_notice, 'workspace': {'navigation': navigation, 'current': current, 'name': name,
        'initial': name[:1].upper(), 'role': user.get_role_display(), 'rail': rail,
        'home_url': reverse('profile') if rail is not None else reverse('dashboard')}}
