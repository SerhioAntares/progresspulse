from django.shortcuts import render, redirect
from workouts.forms import PlanForm, ExerciseFormSet
from workouts.models import Plan, Group, Log
from datetime import date
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.forms import inlineformset_factory
from workouts.forms import GroupForm
from datetime import date
import calendar


def plan_list(request):
    all_plans = list(request.user.plans.all())
    all_plans.sort(key=lambda x: x.name)
    active = []
    inactive = []
    completed = []
    for plan in all_plans:
        if plan.status() == 'active':
            active.append(plan)
        elif plan.status() == 'inactive':
            inactive.append(plan)
        else:
            completed.append(plan)
    result = active + inactive + completed
    likes_counters = []
    for plan in result:
        if plan.user_liked(request.user):
            likes_counter = '❤️ '
        else:
            likes_counter = '♡ '
        likes_counter += str(plan.total_likes())
        likes_counters.append(likes_counter)
    plans = zip(result, likes_counters)
    
    return render(request, 'plan_list.html', {'plans': plans})

def plans_top(request):
    public_plans = Plan.objects.filter(is_public=True)
    public_plans = sorted(public_plans, key = lambda x: x.total_likes(), reverse = True)
    result = public_plans[:100]
    likes_counters = []
    for plan in result:
        if plan.user_liked(request.user):
            likes_counter = '❤️ '
        else:
            likes_counter = '♡ '
        likes_counter += str(plan.total_likes())
        likes_counters.append(likes_counter)
    plans = zip(result, likes_counters)
    
    return render(request, 'plan_top.html', {'plans': plans})

def plan_form(request, plan_id = None):
    if plan_id: # Если передан plan_id, то это процесс редактирования
        plan = get_object_or_404(Plan, id=plan_id) # Получаем план по id, если id некорректный, то ошибка 404

        if plan.user != request.user: # Если пользователь попытался отредактировать не свой план
            messages.error(request, 'План не является вашим')
            return redirect('plans')

        if request.method == 'POST': # Если запрос POST
            form = PlanForm(request.POST, instance=plan)
            if form.is_valid(): # Если поля заполнены верно
                plan = form.save() # Сохраняем, попутно заносим в переменную, чтобы потом перейти на корректный план
                current_count = plan.groups.count() # Текущее количество комплексов
                new_count = plan.number_of_groups # Новое количество комплексов

                if new_count < current_count: # Если новое меньше текущего
                    for group in plan.groups.all()[new_count:]: # В цикле все лишние комплексы
                        group.delete() # Удаляем

                return redirect('group_form', plan_id=plan.id) # Редирект на комплексы
        else: # Если запрос GET
            form = PlanForm(instance=plan) # Показываем форму с данными редактируемого плана
    
    else: # Если не передан plan_id, то процесс создания нового плана
        if request.method == 'POST': # Если запрос POST
            form = PlanForm(request.POST) # Данные в форме записываем в переменную
            if form.is_valid(): # Если форма заполнена верно
                plan = form.save(commit=False)   # создаем объект, но не сохраняем в БД
                plan.user = request.user # добавляем пользователя
                plan.save() # теперь сохраняем
                return redirect('group_form', plan_id=plan.id) # Редирект на комплексы
        else: # Если запрос GET
            form = PlanForm() # Показывам пустую форму
    
    return render(request, 'plan_form.html', {'form': form, 'plan_id': plan_id}) # Рендер страницы plan_form

def group_form(request, plan_id):
    plan = Plan.objects.get(id=plan_id, user=request.user)
    GroupFormSet = inlineformset_factory(
        Plan,          # родительская модель
        Group,         # дочерняя модель
        form=GroupForm,  # форма для дочерней модели
        extra=plan.number_of_groups,  # сколько пустых форм показать
        max_num=plan.number_of_groups,  # максимум форм
        can_delete=False,  # нельзя удалять через чекбокс
    )
    formset = GroupFormSet(request.POST or None, instance=plan)
    
    if request.method == 'POST' and formset.is_valid():
        formset.save()
        first_group = plan.groups.first()
        return redirect('exercise_form', group_id=first_group.id)
    
    return render(request, 'group_form.html', {'formset': formset, 'plan_id': plan_id})

def exercise_form(request, group_id):
    group = Group.objects.get(id=group_id, plan__user=request.user)
    plan = group.plan
    existing_count = group.exercises.count()

    if request.method == 'POST':
        formset = ExerciseFormSet(request.POST)
        saved_ids = []
        for form in formset:
            if form.is_valid():
                exercise = form.save(commit=False)
                exercise.group = group
                exercise.save()
                saved_ids.append(exercise.pk)
            
            # Удаляем упражнения, которых нет в сохранённых
        for exercise in group.exercises.all():
            if exercise.pk not in saved_ids:
                exercise.delete()
            
            # Переход к следующему комплексу
        groups = list(plan.groups.all())
        current_index = groups.index(group)
        if current_index + 1 < len(groups):
            return redirect('exercise_form', group_id=groups[current_index + 1].id)
        else:
            return redirect('plan_detail', plan_id=plan.id)
    else:
        formset = ExerciseFormSet(queryset=group.exercises.all())
    
    return render(request, 'exercise_form.html', {
        'formset': formset,
        'group': group,
        'existing_count': existing_count,
        'plan_progress': plan.progress,
    })

def plan_detail(request, plan_id):
    plan = Plan.objects.get(id=plan_id)
    
    # Доступ: свой план или публичный
    if plan.user != request.user and not plan.is_public:
        return redirect('plans')
    
    # Все комплексы с упражнениями
    groups = plan.groups.all()

    if plan.user_liked(request.user):
        likes_counter = '❤️ '
    else:
        likes_counter = '♡ '
    likes_counter += str(plan.total_likes())

    weeks = []
    for w in range(4):
        week = {}
        for day in range(7):
            day_number = day + 7 * w
            day_data = plan.ex_for_day(day_number)
            for name, value in day_data.items():
                if name not in week:
                    week[name] = []
                week[name].append(value)
        weeks.append(week)
    
    return render(request, 'plan_detail.html', {
        'plan': plan,
        'groups': groups,
        'weeks':weeks,
        'likes_counter': likes_counter
    })

def plan_activate(request, plan_id):
    plan = Plan.objects.get(id=plan_id)

    if plan.user != request.user:
        messages.error(request, 'План не является вашим')
        return redirect('plans')
    
    active_count = 0

    for p in request.user.plans.all():
        if p.status() == 'active':
            active_count += 1

    if active_count >= 10:
        messages.error(request, 'Актино слишком много планов')
        return redirect('plans')

    plan.start_date = date.today()
    plan.save()
    messages.success(request, 'План активирован')
    return redirect('plan_detail', plan_id=plan.id)

def plan_deactivate(request, plan_id):
    plan = Plan.objects.get(id=plan_id)

    if plan.user != request.user:
        messages.error(request, 'План не является вашим')
        return redirect('plans')
    
    if request.method == 'POST':
        plan.start_date = None
        plan.save()
        messages.success(request, 'План деактивирован')
        return redirect('plan_detail', plan_id=plan.id)
    
    return render(request, 'plan_deactivate_confirm.html', {'plan': plan,})


def copy_plan(request, plan_id):
    original_plan = Plan.objects.get(id=plan_id)
    new_plan = Plan.objects.create(
        name = original_plan.name,
        description = f"План скопирован от {original_plan.user}\n\n{original_plan.description}",
        user = request.user,
        progress = original_plan.progress,
        is_public = False,
        start_date = None
    )
    messages.success(request, 'План скопирован в ваши планы')
    for original_group in original_plan.groups.all():
        new_group = new_plan.groups.create(
            name=original_group.name,
            monday=original_group.monday,
            tuesday=original_group.tuesday,
            wednesday=original_group.wednesday,
            thursday=original_group.thursday,
            friday=original_group.friday,
            saturday=original_group.saturday,
            sunday=original_group.sunday
        )
    
    # Копируем упражнения в новый комплекс
        for original_exercise in original_group.exercises.all():
            new_group.exercises.create(
                name=original_exercise.name,
                unit=original_exercise.unit,
                base_value=original_exercise.base_value,
                progress=original_exercise.progress
            )


    return redirect('plan_detail', plan_id = new_plan.id)

def plan_delete(request, plan_id):
    plan = Plan.objects.get(id=plan_id)

    if plan.user != request.user:
        messages.error(request, 'План не является вашим')
        return redirect('plans')

    if request.method == 'POST':
        plan.delete()
        messages.success(request, 'План удалён')
        return redirect('plans')

    return render(request, 'plan_delete_confirm.html', {'plan': plan,})

def today_workout(request):
    ex_to_do = []
    for plan in request.user.plans.all():
        if plan.status() == 'active':
            for ex, value in  plan.ex_for_day((date.today() - plan.start_date).days).items():
                if value != '-':
                    ex_to_do.append((ex, value))
    has_log = Log.objects.filter(user=request.user, date=date.today()).exists()
    if not ex_to_do and not has_log:
        Log.objects.create(user = request.user, date = date.today(), status = 'rest')
        messages.success(request, 'Отдых отмечен')
        has_log = True
    return render(request, 'today_workout.html', {'ex_to_do': ex_to_do, 'has_log': has_log})

def log_a_day(request):
    if request.method == 'POST':
        day = request.POST.get('day')
        year = request.POST.get('year')
        month = request.POST.get('month')
        status = request.POST.get('status')
        if not year:
            year = date.today().year
            link = '/activity_calendar'
        else:
            link = '/activity_calendar/' + str(year) + '/' + str(month) + '/'
        if not month:
            month = date.today().month
        if not day:
            day = date.today().day
        date_to_log = date(int(year), int(month), int(day))
        if status in ('done', 'partial', 'undone', 'rest'):
            if Log.objects.filter(user=request.user, date=date_to_log).exists():
                Log.objects.filter(user=request.user, date=date_to_log).delete()
            Log.objects.create(user = request.user, date = date_to_log, status = status)
            messages.success(request, 'День отмечен')
    return redirect(link)

def log_today_delete(request):
    if request.method == 'POST':
        Log.objects.filter(user = request.user, date = date.today()).delete()
        messages.success(request, 'Запись отменена')
    return redirect('today_workout')

def activity_calendar(request, year=None, month=None):
    if year == None:
        year = date.today().year
        month = date.today().month

    selected_day = request.GET.get('day')

    text_date = ('Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь')[month-1] + ' ' + str(year)
    selected_text_date = str(selected_day) + ' ' + ('Января', 'Февраля', 'Марта', 'Апреля', 'Мая', 'Июня', 'Июля', 'Августа', 'Сентября', 'Октября', 'Ноября', 'Декабря')[month-1]

    next_month = month + 1
    if next_month > 12:
        next_year = year + 1
        next_month = 1
    else:
        next_year = year
    next = '/activity_calendar/' + str(next_year) + '/' + str(next_month)

    prev_month = month - 1
    if prev_month < 1:
        prev_year = year - 1
        prev_month = 12
    else:
        prev_year = year
    prev = '/activity_calendar/' + str(prev_year) + '/' + str(prev_month)

    blank = calendar.monthcalendar(year, month)
    activity_calendar = []
    for week in blank:
        temp = []
        for day in week:
            if day != 0:
                log = Log.objects.filter(user = request.user, date = date(year, month, day)).first()
            else:
                log = None
            if log:
                log = log.status
            else:
                log = None
            temp.append((day, log))
        activity_calendar.append(temp)
    return render(request, 'activity_calendar.html', {'activity_calendar': activity_calendar, 'year': year, 'month': month, 'selected_day': selected_day, 'selected_text_date': selected_text_date, 'next': next, 'prev': prev, 'text_date': text_date})

def like_plan(request, plan_id):
    plan = Plan.objects.get(id=plan_id)
    if request.user.is_authenticated:
        if plan.user_liked(request.user):
            plan.liked_users.remove(request.user)
        else:
            plan.liked_users.add(request.user)
    return redirect('plan_detail', plan_id = plan_id)