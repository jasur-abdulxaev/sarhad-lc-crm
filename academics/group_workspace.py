"""Management group workspace: current work first, dated history separately."""

from django.core.paginator import Paginator
from django.urls import reverse
from django.utils import timezone


def workspace(group, query):
    today = timezone.localdate()
    as_of = max(today, group.start_date)
    assignments = list(group.assignments.select_related("teacher"))
    enrollments = list(group.enrollments.select_related("student").order_by("student__full_name", "pk"))
    teacher = next(
        (
            row
            for row in assignments
            if row.start_date <= as_of and (row.end_date is None or row.end_date >= as_of)
        ),
        None,
    )
    members = [
        row
        for row in enrollments
        if row.join_date <= as_of and (row.leave_date is None or row.leave_date >= as_of)
    ]
    from billing.selectors import payment_marks
    marks = payment_marks(row.student_id for row in members)
    for row in members:
        row.pay = marks.get(str(row.student_id))
    teacher_ready = bool(teacher and teacher.teacher.is_active)
    upcoming = group.lessons.filter(local_date__gte=as_of).exclude(status="cancelled")
    has_lessons = upcoming.exists()
    can_setup = group.status in ("draft", "active") and (group.end_date is None or group.end_date >= today)
    next_step = (
        "teacher"
        if not teacher_ready
        else "students"
        if not members
        else "schedule"
        if not has_lessons or group.status != "active"
        else None
    )
    next_url = next_title = next_text = ""
    if can_setup and next_step == "teacher":
        if teacher:
            next_url = reverse("staff-state", args=[teacher.teacher_id])
            next_title = "O‘qituvchi hisobini faollashtiring"
            next_text = "Biriktirilgan o‘qituvchi bloklangan. Avval uning hisob holatini tekshiring."
        else:
            next_url = reverse("academics:relation-add", args=[group.pk, "assignments"])
            next_title = "O‘qituvchini biriktiring"
            next_text = "Darslarni boshlash uchun guruhga o‘qituvchi tanlang."
    elif can_setup and next_step == "students":
        next_url = reverse("academics:relation-add", args=[group.pk, "enrollments"])
        next_title = "O‘quvchilarni qo‘shing"
        next_text = "Yangi o‘quvchi yarating yoki mavjud ro‘yxatdan guruhga qo‘shing."
    elif can_setup and next_step == "schedule":
        next_url = (
            reverse("academics:schedule-create") + "?group=" + str(group.pk)
            if group.status == "active"
            else reverse("academics:edit", args=["groups", group.pk])
        )
        next_title = "Jadval tuzing" if group.status == "active" else "Guruhni faollashtiring"
        next_text = (
            "Dars kunlari, vaqt va xonani belgilang."
            if group.status == "active"
            else "Holatni Faol qilib saqlang, so‘ng jadval tuzing."
        )
    tab = query.get("tab", "students")
    if tab not in ("students", "schedule", "history"):
        tab = "students"
    all_lessons = query.get("period") == "all"
    lessons = group.lessons.all() if all_lessons else group.lessons.filter(local_date__gte=today)
    return {
        "tab": tab,
        "as_of": as_of,
        "today": today,
        "teacher_period": teacher,
        "teacher_ready": teacher_ready,
        "member_count": len(members),
        "can_setup": can_setup,
        "ready": can_setup and next_step is None,
        "next_step": next_step if can_setup else None,
        "next_url": next_url,
        "next_title": next_title,
        "next_text": next_text,
        "steps": [
            ("1", "O‘qituvchi", teacher_ready),
            ("2", "O‘quvchilar", bool(members)),
            (
                "3",
                "Faollashtirish va jadval" if group.status == "draft" else "Jadval",
                has_lessons and group.status == "active",
            ),
        ],
        "members": Paginator(members, 25).get_page(query.get("page")),
        "assignment_history": Paginator(assignments, 20).get_page(query.get("teachers_page")),
        "enrollment_history": Paginator(enrollments, 20).get_page(query.get("history_page")),
        "lessons_page": Paginator(
            lessons.select_related("teacher", "room").order_by("local_date", "starts_at", "pk"), 15
        ).get_page(query.get("lessons_page")),
        "all_lessons": all_lessons,
    }
