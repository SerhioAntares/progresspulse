"""Вьюхи для приложения workouts.

Содержит все обработчики запросов:
- Аутентификация и управление профилем
- CRUD операции с планами тренировок
- Управление группами и упражнениями
- Логирование тренировок и календарь активности
"""

import calendar
import logging
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Exists, OuterRef
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from workouts.constants import MONTHS, MONTHS_SEL, PLANS_PER_PAGE, WEEKDAYS_SHORT
from workouts.forms import ExerciseFormSet, GroupFormSet, PlanForm
from workouts.models import Exercise, Group, Log, LogStatus, Plan, PlanStatus
from workouts.services import ex_for_day, likes_counter

from .forms import ProfileEditForm, RegistrationForm

logger = logging.getLogger("workouts")


def index(request) -> HttpResponse:
    """Отображает главную страницу."""
    return render(request, "index.html")


def welcome(request) -> HttpResponse:
    """Отображает страницу с инструкцией для новых пользователей.

    Если у пользователя уже есть планы, перенаправляет на список планов.
    """

    if request.user.plans.exists():
        return redirect("plans")
    return render(request, "welcome_page.html")


def register(request) -> HttpResponse:
    """Регистрирует нового пользователя.

    GET:
        Показывает незаполненную форму регистрации.

    POST:
        Проверяет форму, сохраняет пользователя и перенаправляет на страницу входа.

    Возвращает:
        GET: render: registration/register.html с контекстом {'form': form}
        POST: redirect: login (при успехе)
            render: registration/register.html с контекстом {'form': form} (при ошибке)
    """

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = RegistrationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def profile_view(request) -> HttpResponse:
    """Отображает страницу профиля и позволяет изменить адрес электронной почты.

    GET:
        Показывает страницу профиля пользователя с заполненной формой адреса электронной почты.

    POST:
        Сохраняет новый адрес электронной почты.

    Возвращает:
        GET: render: registration/profile.html с контекстом {'form': form}
        POST: redirect: profile
    """

    usr = request.user
    if request.method == "POST":
        form = ProfileEditForm(request.POST, instance=usr)
        if form.is_valid():
            form.save()
            messages.success(request, "Изменения сохранены")
            return redirect("profile")
    else:
        form = ProfileEditForm(instance=usr)
    return render(request, "registration/profile.html", {"form": form})


@login_required
def plan_list(request) -> HttpResponse:
    """Отображает страницу с планами пользователя.

    Возвращает:
        render: plan_list.html с контекстом {'plans': plans}

    Примечание:
        Планы сортируются в следующем порядке: активные, неактивные, завершённые,
        и по алфавиту внутри каждой группы. Очерёдность определена приоритетом планов для пользователя.
    """

    plans = request.user.plans.all()
    plans = plans.annotate(likes_count=Count("liked_users", distinct=True))
    plans = plans.annotate(exercises_count=Count("groups__exercises", distinct=True))
    plans = plans.annotate(groups_count=Count("groups", distinct=True))
    plans = plans.annotate(
        user_liked=Exists(Plan.liked_users.through.objects.filter(plan=OuterRef("pk"), user_id=request.user.id))
    )
    plans = plans.prefetch_related("groups__exercises")
    plans = list(plans)
    order = {PlanStatus.ACTIVE: 1, PlanStatus.INACTIVE: 2, PlanStatus.COMPLETED: 3}
    plans.sort(key=lambda x: (order[x.status], x.name))
    for plan in plans:
        plan.likes_counter = likes_counter(plan, request.user)
    return render(request, "plan_list.html", {"plans": plans})


def plans_top(request) -> HttpResponse:
    """Отображает страницу с топом всех публичных планов на сайте.

    Возвращает:
        render: plan_top.html с контекстом {'page_obj': page_obj}

    Примечание:
        Сортирует планы по количеству лайков, сначала планы с наибольшим количеством.
        Также делит планы на страницы.
    """

    public_plans = Plan.objects.filter(is_public=True).select_related("user")
    public_plans = public_plans.annotate(likes_count=Count("liked_users", distinct=True))
    public_plans = public_plans.annotate(exercises_count=Count("groups__exercises", distinct=True))
    public_plans = public_plans.annotate(groups_count=Count("groups", distinct=True))
    public_plans = public_plans.annotate(
        user_liked=Exists(Plan.liked_users.through.objects.filter(plan=OuterRef("pk"), user_id=request.user.id))
    )
    public_plans = public_plans.prefetch_related("groups__exercises")
    public_plans = list(public_plans)
    public_plans = sorted(public_plans, key=lambda x: x.likes_count, reverse=True)
    for plan in public_plans:
        plan.likes_counter = likes_counter(plan, request.user)
    paginator = Paginator(public_plans, PLANS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "plan_top.html", {"page_obj": page_obj})


@login_required
def plan_create(request) -> HttpResponse:
    """Создаёт новый тренировочный план.

    GET:
        Показывает незаполненную форму.

    POST:
        Проверяет форму, добавляет к ней пользователя, сохраняет и перенаправляет на страницу создания комплексов.

    Возвращает:
        GET: render: plan_form.html с контекстом {'form': form, 'plan_id': None}
        POST: redirect: group_form с параметром plan_id=plan.id
    """

    if request.method == "POST":
        form = PlanForm(request.POST)
        if form.is_valid():
            plan = form.save(commit=False)
            plan.user = request.user
            plan.save()
            logger.info(f"Пользователь {request.user} создал план {plan.id}")
            return redirect("group_form", plan_id=plan.id)
    else:
        form = PlanForm()

    return render(request, "plan_form.html", {"form": form, "plan_id": None})


@login_required
def plan_edit(request, plan_id: int) -> HttpResponse:
    """Редактирует существующий план.

    Аргументы:
        plan_id (int): идентификатор плана

    GET:
        Показывает заполненную форму.

    POST:
        Проверяет форму, сохраняет и перенаправляет на страницу создания
        комплексов или на страницу плана, если передан save_and_exit.

    Возвращает:
        GET: render: plan_form.html с контекстом {'form': form, 'plan_id': plan_id}
        POST: redirect: plan_detail с параметром plan_id=plan.id (если передан save_and_exit)
            redirect: group_form с параметром plan_id=plan.id (если не передан save_and_exit)

    Исключения:
        Http404: когда передан некорректный plan_id
    """

    plan = get_object_or_404(Plan, id=plan_id)

    if plan.user != request.user:
        messages.error(request, "План не является вашим")
        logger.warning(f"Пользователь {request.user} попытался получить доступ к чужому плану (ID: {plan_id})")
        return redirect("plans")

    if request.method == "POST":
        form = PlanForm(request.POST, instance=plan)
        if form.is_valid():
            plan = form.save()
            logger.info(f"Пользователь {request.user} обновил план '{plan.name}' (ID: {plan.id})")

            if request.POST.get("save_and_exit"):
                return redirect("plan_detail", plan_id=plan.id)

            return redirect("group_form", plan_id=plan.id)
    else:
        form = PlanForm(instance=plan)

    return render(request, "plan_form.html", {"form": form, "plan_id": plan_id})


@login_required
def group_form(request, plan_id: int) -> HttpResponse:
    """Редактирует комплексы в новом или существующем плане.

    Аргументы:
        plan_id (int): идентификатор плана

    GET:
        Показывает форму комплексов, которая относится к плану.
        Если план новый, то комплексов нет, соответственно формы пустые.
        Если план ранее созданный, то формы заполненные.

    POST:
        Проверяет форму, сохраняет комплексы, удаляет убранные комплексы из БД,
        и перенаправляет на страницу добавления упражнений в первый комплекс.
        Если передан save_and_exit, то перенаправляет на страницу подробного просмотра плана.

    Возвращает:
        GET: render: group_form.html с контекстом {'formset': formset, 'plan_id': plan_id,
            'existing_count': plan.groups.count(), 'is_edit': is_edit, 'post_data': request.POST.dict()}
        POST: render: group_form.html с параметрами {
                'formset': formset,
                'plan_id': plan_id,
                'existing_count': plan.groups.count(),
                'is_edit': is_edit,
                'post_data': request.POST.dict()
            } (если есть ошибки)
            redirect: plan_detail с параметром plan_id=plan.id (если передан save_and_exit)
            redirect: exercise_formс параметром group_id=first_group.id (если не передан save_and_exit)


    Исключения:
        Http404: когда передан некорректный plan_id
    """

    plan = get_object_or_404(Plan, id=plan_id, user=request.user)
    formset = GroupFormSet(request.POST or None, instance=plan)
    is_edit = plan.groups.exists()
    has_errors = False

    if request.method == "POST":
        saved_group_ids = []

        for form in formset.forms:
            name = request.POST.get(form.add_prefix("name"), "")
            if name and not form.is_valid():
                has_errors = True
        if has_errors:
            return render(
                request,
                "group_form.html",
                {
                    "formset": formset,
                    "plan_id": plan_id,
                    "existing_count": plan.groups.count(),
                    "is_edit": is_edit,
                    "post_data": request.POST.dict(),
                },
            )

        for form in formset.forms:
            if form.is_valid() and form.cleaned_data.get("name"):
                group = form.save(commit=False)
                group.plan = plan
                group.save()
                saved_group_ids.append(group.id)

        for group in plan.groups.all():
            if group.id not in saved_group_ids:
                group.delete()

        first_group = plan.groups.first()
        if request.POST.get("save_and_exit"):
            return redirect("plan_detail", plan_id=plan.id)
        return redirect("exercise_form", group_id=first_group.id)

    return render(
        request,
        "group_form.html",
        {
            "formset": formset,
            "plan_id": plan_id,
            "existing_count": plan.groups.count(),
            "is_edit": is_edit,
            "post_data": request.POST.dict(),
        },
    )


@login_required
def exercise_form(request, group_id: int) -> HttpResponse:
    """Создаёт новые упражнения или редактирует ранее созданные.

    Аргументы:
        group_id (int): идентификатор комплекса

    GET:
        Показывает форму упражнений, которая относится к комплексу.
        Если план новый, то упражнений нет, соответственно формы пустые.
        Если план ранее созданный, то формы заполненные.

    POST:
        Проверяет и сохраняет упражнения.
        Удаляет упражнения, исключенные при редактировании.
        Перенаправляет:
            - На страницу плана, если передан save_and_exit
            - На упражнения следующего комплекса, если есть
            - На страницу плана, если это последний комплекс

    Возвращает:
        GET: render: exercise_form.html с контекстом {
            'formset': formset,
            'group': group,
            'existing_count': existing_count,
            'plan_progress': plan.progress,
            'is_last': is_last,
            'plan_id': plan_id,
            'is_edit': is_edit,
            'post_data': request.POST.dict()
            })
        POST: render: exercise_form.html с параметрами {
                'formset': formset,
                'group': group,
                'existing_count': existing_count,
                'plan_progress': plan.progress,
                'is_last': is_last,
                'plan_id': plan_id,
                'is_edit': is_edit,
                'post_data': request.POST.dict()
                } (если есть ошибки)
            redirect: plan_detail с параметром plan_id=plan.id (если передан save_and_exit)
            redirect: exercise_form с параметром group_id=groups[current_index + 1].id (если комплекс не последний)
            redirect: plan_detail с параметром plan_id=plan.id (если комплекс последний)


    Исключения:
        Http404: когда передан некорректный group_id
    """

    group = get_object_or_404(Group, id=group_id, plan__user=request.user)
    plan = group.plan
    plan_id = plan.id
    groups = list(plan.groups.all())
    current_index = groups.index(group)
    existing_count = group.exercises.count()
    is_edit = group.exercises.exists()
    has_errors = False
    is_last = current_index == len(groups) - 1

    if request.method == "POST":
        formset = ExerciseFormSet(request.POST, queryset=group.exercises.all())
        saved_ids = []
        for form in formset:
            name = request.POST.get(form.add_prefix("name"), "")
            if name and not form.is_valid():
                has_errors = True

        if has_errors:
            return render(
                request,
                "exercise_form.html",
                {
                    "formset": formset,
                    "group": group,
                    "existing_count": existing_count,
                    "plan_progress": plan.progress,
                    "is_last": is_last,
                    "plan_id": plan_id,
                    "is_edit": is_edit,
                    "post_data": request.POST.dict(),
                },
            )

        for form in formset:
            if form.is_valid():
                exercise = form.save(commit=False)
                exercise.group = group
                exercise.save()
                saved_ids.append(exercise.id)

        for exercise in group.exercises.all():
            if exercise.id not in saved_ids:
                exercise.delete()

        if request.POST.get("save_and_exit"):
            return redirect("plan_detail", plan_id=plan.id)
        elif current_index + 1 < len(groups):
            return redirect("exercise_form", group_id=groups[current_index + 1].id)
        else:
            return redirect("plan_detail", plan_id=plan.id)
    else:
        formset = ExerciseFormSet(queryset=group.exercises.all())

    return render(
        request,
        "exercise_form.html",
        {
            "formset": formset,
            "group": group,
            "existing_count": existing_count,
            "plan_progress": plan.progress,
            "is_last": is_last,
            "plan_id": plan_id,
            "is_edit": is_edit,
            "post_data": request.POST.dict(),
        },
    )


def plan_detail(request, plan_id: int) -> HttpResponse:
    """Показывает страницу подробного просмотра плана.

    Аргументы:
        plan_id (int): идентификатор плана

    Возвращает:
        render: plan_detail.html с контекстом {
        'plan': plan,
        'groups': groups,
        'weeks':weeks,
        'likes_counter': likes_counter(plan, request.user),
        'weekdays': WEEKDAYS_SHORT,
        'amount_of_weeks': amount_of_weeks,
        'is_owner': is_owner
    })

    Исключения:
        Http404: когда передан некорректный plan_id

    Примечание:
        Если пользователь не является владельцем плана и
        план не публичный, то перенаправляет на страницу планов.
        В цикле собирает информацию о количестве выполнения
        упражнений для каждого дня плана, и передаёт её в шаблон.
    """

    plan = (
        Plan.objects.annotate(
            likes_count=Count("liked_users", distinct=True),
            user_liked=Exists(Plan.liked_users.through.objects.filter(plan=OuterRef("pk"), user_id=request.user.id)),
        )
        .prefetch_related("groups__exercises")
        .select_related("user")
    )
    plan = get_object_or_404(plan, pk=plan_id)
    if plan.user != request.user and not plan.is_public:
        logger.warning(f"Пользователь {request.user} попытался получить доступ к чужому плану (ID: {plan_id})")
        return redirect("plans")

    groups = plan.groups.all()
    is_owner = plan.user == request.user
    # Для активного плана пользователя используем реальный день старта, иначе - понедельник
    if plan.status == PlanStatus.ACTIVE and is_owner:
        start_weekday = plan.start_date.weekday()
    else:
        start_weekday = 0
    # 28 дней укладываются в 4 недели только если старт в понедельник
    if start_weekday == 0:
        amount_of_weeks = 4
    else:
        amount_of_weeks = 5

    weeks = []
    first_week = True
    for w in range(amount_of_weeks):
        week = {}
        for day in range(7):
            day_number = day + 7 * w  # Порядковый номер дня плана, используется для расчёта прогрессии
            day_data = ex_for_day(plan, day_number - start_weekday, day_number)
            for name, value in day_data.items():
                if name not in week:
                    week[name] = []
                if first_week and day < start_weekday or w == 4 and day >= start_weekday:
                    week[name].append(
                        None
                    )  # В дни первой недели до старта плана и в последней после дня старта упражнения не выполняются
                else:
                    week[name].append(value)
        weeks.append(week)
        first_week = False
    return render(
        request,
        "plan_detail.html",
        {
            "plan": plan,
            "groups": groups,
            "weeks": weeks,
            "likes_counter": likes_counter(plan, request.user),
            "weekdays": WEEKDAYS_SHORT,
            "amount_of_weeks": amount_of_weeks,
            "is_owner": is_owner,
        },
    )


@login_required
@require_POST
def plan_activate(request, plan_id: int) -> HttpResponse:
    """Актвирует план.

    Аргументы:
        plan_id (int): идентификатор плана

    Возвращает:
        redirect: plan_detail с контекстом plan_id=plan.id

    Исключения:
        Http404: когда передан некорректный plan_id

    Примечание:
        Устанавливает дату старта плана на сегодняшнюю.
    """

    plan = get_object_or_404(Plan, id=plan_id)

    if plan.user != request.user:
        messages.error(request, "План не является вашим")
        return redirect("plans")

    plan.start_date = date.today()
    plan.save()
    messages.success(request, "План активирован")
    logger.info(f"Пользователь {request.user} активировал план '{plan.name}' (ID: {plan.id})")
    return redirect("plan_detail", plan_id=plan.id)


@login_required
def plan_deactivate(request, plan_id: int) -> HttpResponse:
    """Деактивирует план.

    Аргументы:
        plan_id (int): идентификатор плана

    GET:
        Показывает страницу подтверждения деактивации плана.

    POST:
        Устанавливает дату старта плана None и перенаправляет на страницу подробного просмотра плана.

    Возвращает:
        GET: render: plan_deactivate_confirm.html с контекстом {'plan': plan}
        POST: redirect: plan_detail с параметром plan_id=plan.id

    Исключения:
        Http404: когда передан некорректный plan_id
    """

    plan = get_object_or_404(Plan, id=plan_id)

    if plan.user != request.user:
        messages.error(request, "План не является вашим")
        return redirect("plans")

    if request.method == "POST":
        plan.start_date = None
        plan.save()
        messages.success(request, "План деактивирован")
        logger.info(f"Пользователь {request.user} деактивировал план '{plan.name}' (ID: {plan.id})")
        return redirect("plan_detail", plan_id=plan.id)

    return render(
        request,
        "plan_deactivate_confirm.html",
        {
            "plan": plan,
        },
    )


@login_required
@require_POST
def copy_plan(request, plan_id: int) -> HttpResponse:
    """Копирует план.

    Аргументы:
        plan_id (int): идентификатор плана

    Возвращает:
        redirect: plan_detail с параметром plan_id=new_plan.id

    Исключения:
        Http404: когда передан некорректный plan_id

    Примечание:
        Владельцем копии плана становится текущий пользователь.
        В начало описания плана добавляет строчку о том,
        у какого пользователя скопирован.
    """

    original_plan = get_object_or_404(Plan.objects.prefetch_related("groups__exercises"), id=plan_id)
    if original_plan.is_public or original_plan.user == request.user:
        new_plan = Plan.objects.create(
            name=original_plan.name,
            description=f"План скопирован от {original_plan.user}\n\n{original_plan.description}",
            user=request.user,
            progress=original_plan.progress,
            is_public=False,
            start_date=None,
        )
        messages.success(request, "План скопирован в ваши планы")
        new_groups = []
        for original_group in original_plan.groups.all():
            new_groups.append(
                Group(
                    plan=new_plan,
                    name=original_group.name,
                    monday=original_group.monday,
                    tuesday=original_group.tuesday,
                    wednesday=original_group.wednesday,
                    thursday=original_group.thursday,
                    friday=original_group.friday,
                    saturday=original_group.saturday,
                    sunday=original_group.sunday,
                )
            )
        Group.objects.bulk_create(new_groups)
        new_exercises = []
        for i, original_group in enumerate(original_plan.groups.all()):
            new_group = new_groups[i]
            for original_exercise in original_group.exercises.all():
                new_exercises.append(
                    Exercise(
                        group=new_group,
                        name=original_exercise.name,
                        unit=original_exercise.unit,
                        base_value=original_exercise.base_value,
                        progress=original_exercise.progress,
                    )
                )
        Exercise.objects.bulk_create(new_exercises)

        return redirect("plan_detail", plan_id=new_plan.id)
    else:
        messages.error(request, "Копировать можно только публичные планы")
        return redirect("home")


@login_required
def plan_delete(request, plan_id: int) -> HttpResponse:
    """Удаляет план.

    Аргументы:
        plan_id (int): идентификатор плана

    GET:
        Показывает страницу подтверждения удаления плана.

    POST:
        Удаляет план и перенаправляет на список планов.

    Возвращает:
        GET: render: plan_delete_confirm.html с контекстом {'plan': plan,}
        POST: redirect: plans


    Исключения:
        Http404: когда передан некорректный plan_id
    """

    plan = get_object_or_404(Plan, id=plan_id)

    if plan.user != request.user:
        messages.error(request, "План не является вашим")
        logger.warning(f"Пользователь {request.user} попытался получить доступ к чужому плану (ID: {plan_id})")
        return redirect("plans")

    if request.method == "POST":
        plan.delete()
        messages.success(request, "План удалён")
        logger.warning(f"Пользователь {request.user} удалил план '{plan.name}'")
        return redirect("plans")

    return render(
        request,
        "plan_delete_confirm.html",
        {
            "plan": plan,
        },
    )


@login_required
@require_POST
def plan_publish(request, plan_id: int) -> HttpResponse:
    """Переключает публичность плана.

    Аргументы:
        plan_id (int): идентификатор плана

    POST:
        Переключает публичность плана, перенаправляет
        пользователя на страницу подробного просмотра плана.

    Возвращает:
        redirect: plan_detail с параметром plan_id=plan.id

    Исключения:
        Http404: когда передан некорректный plan_id
    """

    plan = get_object_or_404(Plan, id=plan_id)

    if plan.user != request.user:
        messages.error(request, "План не является вашим")
        return redirect("plans")

    plan.is_public = not plan.is_public
    plan.save()
    if plan.is_public:
        messages.success(request, "План опубликован")
        logger.info(f"Пользователь {request.user} опубликовал план '{plan.name}' (ID: {plan.id})")
    else:
        messages.success(request, "План снят с публикации")
        logger.info(f"Пользователь {request.user} снял с публикации план '{plan.name}' (ID: {plan.id})")
    return redirect("plan_detail", plan_id=plan.id)


@login_required
def today_workout(request) -> HttpResponse:
    """Показывает страницу плана тренировки на сегодня.

    Возвращает:
        render: today_workout.html с контекстом {'ex_to_do': ex_to_do, 'has_log': has_log}

    Примечание:
        ex_for_day вызывается для каждого активного плана. Это не N+1 так как prefetch работает.
    """

    ex_to_do = []
    users_plans = request.user.plans.prefetch_related("groups__exercises")
    for plan in users_plans:
        if plan.status == PlanStatus.ACTIVE:
            for ex, value in ex_for_day(plan, (date.today() - plan.start_date).days, date.today().weekday()).items():
                if value is not None:
                    ex_to_do.append((ex[0], value))
    has_log = Log.objects.filter(user=request.user, date=date.today()).exists()
    return render(request, "today_workout.html", {"ex_to_do": ex_to_do, "has_log": has_log})


@login_required
@require_POST
def log_a_day(request) -> HttpResponse:
    """Создаёт или обновляет запись о тренирововчном дне.

    POST:
        Создаёт или обновляет запись об указанном тренировочном дне,
        перенаправляет на страницу календаря.

    Возвращает:
        redirect: activity_calendar
        redirect: activity_calendar_by_date/int(year)/int(month)

    Исключения:
        HttpResponseBadRequest: когда передана некорректная дата
    """

    day = request.POST.get("day")
    year = request.POST.get("year")
    month = request.POST.get("month")
    status = request.POST.get("status")
    if status not in (
        LogStatus.DONE,
        LogStatus.PARTIAL,
        LogStatus.UNDONE,
        LogStatus.REST,
    ):
        return HttpResponseBadRequest("Некорректный статус")
    try:
        year_int = int(year) if year else date.today().year
        month_int = int(month) if month else date.today().month
        day_int = int(day) if day else date.today().day
        date_to_log = date(year_int, month_int, day_int)
    except (ValueError, TypeError):
        return HttpResponseBadRequest("Некорректная дата")

    if year:
        link = reverse("activity_calendar_by_date", kwargs={"year": year_int, "month": month_int})
    else:
        link = reverse("activity_calendar")

    Log.objects.update_or_create(user=request.user, date=date_to_log, defaults={"status": status})
    messages.success(request, "День отмечен")
    return redirect(link)


@login_required
@require_POST
def log_delete(request) -> HttpResponse:
    """Удаляет запись о тренировочном дне.

    POST:
        Если переданы day, month, year — удаляет запись за указанный день
        и редиректит в календарь. Иначе — удаляет за сегодня и редиректит
        на страницу today_workout.

    Возвращает:
        redirect: today_workout или activity_calendar_by_date
    """

    day = request.POST.get("day")
    month = request.POST.get("month")
    year = request.POST.get("year")

    if day and month and year:
        try:
            date_to_delete = date(int(year), int(month), int(day))
        except (ValueError, TypeError):
            return HttpResponseBadRequest("Некорректная дата")
        link = reverse("activity_calendar_by_date", kwargs={"year": int(year), "month": int(month)})
    else:
        date_to_delete = date.today()
        link = reverse("today_workout")
    Log.objects.filter(user=request.user, date=date_to_delete).delete()
    messages.success(request, "Запись отменена")
    return redirect(link)


@login_required
def activity_calendar(request, year: int | None = None, month: int | None = None) -> HttpResponse:
    """Показывает календарь активности.

    Аргументы:
        year (int, optional): год
        month (int, optional): месяц

    Возвращает:
        render: activity_calendar.html с контекстом:
            - Календарь с данными о тренировках (activity_calendar)
            - Параметры текущего месяца для навигации (year, month, text_date, next, prev)
            - Информация о выбранном дне (selected_day, selected_text_date, has_log)

    Исключения:
        HttpResponseBadRequest: когда передана некорректная дата
    """

    selected_day = request.GET.get("day")
    has_log = False
    if year is None and month is None:
        year = date.today().year
        month = date.today().month

    if selected_day:
        try:
            has_log = Log.objects.filter(user=request.user, date=date(year, month, int(selected_day))).exists()
        except ValueError:
            return HttpResponseBadRequest("Некорректная дата")

    if year < 1 or month < 1 or year > 9999 or month > 12:
        return HttpResponseBadRequest("Некорректный год или месяц")

    text_date = MONTHS[month - 1] + " " + str(year)
    selected_text_date = str(selected_day) + " " + MONTHS_SEL[month - 1]

    next_month = month + 1
    if next_month > 12:
        next_year = year + 1
        next_month = 1
    else:
        next_year = year
    next = reverse(
        "activity_calendar_by_date",
        kwargs={"year": int(next_year), "month": int(next_month)},
    )

    prev_month = month - 1
    if prev_month < 1:
        prev_year = year - 1
        prev_month = 12
    else:
        prev_year = year
    prev = reverse(
        "activity_calendar_by_date",
        kwargs={"year": int(prev_year), "month": int(prev_month)},
    )

    logs_queryset = Log.objects.filter(user=request.user, date__year=year, date__month=month)
    logs_by_date = {log.date: log for log in logs_queryset}

    blank = calendar.monthcalendar(year, month)
    activity_calendar = []
    for week in blank:
        temp = []
        for day in week:
            if day != 0:
                log = logs_by_date.get(date(year, month, day))
            else:
                log = None
            if log:
                log = LogStatus(log.status)
            temp.append((day, log))
        activity_calendar.append(temp)
    return render(
        request,
        "activity_calendar.html",
        {
            "activity_calendar": activity_calendar,
            "year": year,
            "month": month,
            "weekdays": WEEKDAYS_SHORT,
            "selected_day": selected_day,
            "selected_text_date": selected_text_date,
            "next": next,
            "prev": prev,
            "text_date": text_date,
            "has_log": has_log,
        },
    )


@login_required
@require_POST
def like_plan(request, plan_id: int) -> HttpResponse:
    """Ставит или убирает лайк плану.

    Аргументы:
        plan_id (int): идентификатор плана

    Возвращает:
        redirect: plan_detail с контекстом plan_id = plan_id

    Исключения:
        Http404: когда передан некорректный plan_id
    """

    plan = get_object_or_404(Plan, id=plan_id)
    if plan.is_user_liked(request.user):
        plan.liked_users.remove(request.user)
    else:
        plan.liked_users.add(request.user)
    return redirect("plan_detail", plan_id=plan_id)
