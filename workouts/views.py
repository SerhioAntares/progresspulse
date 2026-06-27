from django.shortcuts import render, redirect
from workouts.forms import PlanForm, ExerciseFormSet, GroupFormSet
from workouts.models import Plan, Group, Log, PlanStatus, LogStatus
from datetime import date
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.http import Http404
from django.http import HttpResponseBadRequest
from datetime import date
import calendar
from django.core.paginator import Paginator
from workouts.constants import WEEKDAYS_SHORT, MONTHS, MONTHS_SEL
from django.contrib.auth.decorators import login_required

@login_required
def plan_list(request):
    all_plans = list(request.user.plans.all())
    all_plans.sort(key=lambda x: x.name)
    order = {PlanStatus.ACTIVE: 1, PlanStatus.INACTIVE: 2, PlanStatus.COMPLETED: 3}
    all_plans.sort(key=lambda x: order[x.status()])
    likes_counters = [plan.likes_counter(request.user) for plan in all_plans]
    plans = dict(zip(all_plans, likes_counters))
    
    return render(request, 'plan_list.html', {'plans': plans})

@login_required
def plans_top(request):
    public_plans = Plan.objects.filter(is_public=True)
    public_plans = sorted(public_plans, key = lambda x: x.total_likes(), reverse = True)
    paginator = Paginator(public_plans, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    for plan in page_obj:
        plan.likes_counter = plan.likes_counter(request.user)
    
    return render(request, 'plan_top.html', {'page_obj': page_obj})

@login_required
def plan_create(request):
    if request.method == 'POST': # Если запрос POST
        form = PlanForm(request.POST) # Данные в форме записываем в переменную
        if form.is_valid(): # Если форма заполнена верно
            plan = form.save(commit=False)   # создаем объект, но не сохраняем в БД
            plan.user = request.user # добавляем пользователя
            plan.save() # теперь сохраняем
            request.session['is_edit'] = False
            return redirect('group_form', plan_id=plan.id) # Редирект на комплексы
    else: # Если запрос GET
        form = PlanForm() # Показывам пустую форму
    
    return render(request, 'plan_form.html', {'form': form, 'plan_id': None}) # Рендер страницы plan_form

@login_required
def plan_edit(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id) # Получаем план по id, если id некорректный, то ошибка 404

    if plan.user != request.user: # Если пользователь попытался отредактировать не свой план
        messages.error(request, 'План не является вашим')
        return redirect('plans')

    if request.method == 'POST': # Если запрос POST
        form = PlanForm(request.POST, instance=plan)
        if form.is_valid(): # Если поля заполнены верно
            plan = form.save() # Сохраняем, попутно заносим в переменную, чтобы потом перейти на корректный план

            if request.POST.get('save_and_exit'):
                return redirect('plan_detail', plan_id=plan.id)
            
            request.session['is_edit'] = True
            return redirect('group_form', plan_id=plan.id) # Редирект на комплексы
    else: # Если запрос GET
        form = PlanForm(instance=plan) # Показываем форму с данными редактируемого плана
    
    return render(request, 'plan_form.html', {'form': form, 'plan_id': plan_id}) # Рендер страницы plan_form

@login_required
def group_form(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id, user=request.user) # Получаем план по id, если id некорректный, то ошибка 404
    formset = GroupFormSet(request.POST or None, instance=plan)
    is_edit = request.session.pop('is_edit', False)  # удаляем после чтения
    request.session['is_edit'] = is_edit
    has_errors = False
    
    if request.method == 'POST':
        saved_group_ids = []
        
        for form in formset.forms:
            name = request.POST.get(form.add_prefix('name'), '')
            if name and not form.is_valid():
                has_errors = True
        if has_errors:
            return render(request, 'group_form.html', {
                'formset': formset,
                'plan_id': plan_id,
                'existing_count': plan.groups.count(),
                'is_edit': is_edit,
                'post_data': request.POST.dict()
            })

        for form in formset.forms:
            if form.is_valid() and form.cleaned_data.get('name'):
                group = form.save(commit=False)
                group.plan = plan
                group.save()
                saved_group_ids.append(group.id)
        
        # Удаляем группы, которых нет в сохранённых
        for group in plan.groups.all():
            if group.id not in saved_group_ids:
                group.delete()
        
        # Редирект на упражнения для первой группы
        first_group = plan.groups.first()
        if request.POST.get('save_and_exit'):
            return redirect('plan_detail', plan_id=plan.id)
        return redirect('exercise_form', group_id=first_group.id)
    
    return render(request, 'group_form.html', {'formset': formset, 'plan_id': plan_id, 'existing_count': plan.groups.count(), 'is_edit': is_edit, 'post_data': request.POST.dict()})

@login_required
def exercise_form(request, group_id):
    group = get_object_or_404(Group, id=group_id, plan__user=request.user)
    plan = group.plan
    plan_id = plan.id
    groups = list(plan.groups.all())
    current_index = groups.index(group)
    existing_count = group.exercises.count()
    is_edit = request.session.get('is_edit', False)  # удаляем после чтения
    has_errors = False
    is_last = (current_index == len(groups) - 1)

    if request.method == 'POST':
        formset = ExerciseFormSet(request.POST)
        saved_ids = []
        for form in formset:
            name = request.POST.get(form.add_prefix('name'), '')
            if name and not form.is_valid():
                has_errors = True
            
        if has_errors:
            return render(request, 'exercise_form.html', {
                'formset': formset,
                'group': group,
                'existing_count': existing_count,
                'plan_progress': plan.progress,
                'is_last': is_last,
                'plan_id': plan_id,
                'is_edit': is_edit,
                'post_data': request.POST.dict()
            })
        
        for form in formset:
            if form.is_valid():
                exercise = form.save(commit=False)
                exercise.group = group
                exercise.save()
                saved_ids.append(exercise.id)
        
        for exercise in group.exercises.all():
            if exercise.id not in saved_ids:
                exercise.delete()
        
        if request.POST.get('save_and_exit'):
            return redirect('plan_detail', plan_id=plan.id)
        elif current_index + 1 < len(groups):
            request.session['is_edit'] = is_edit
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
        'is_last': is_last,
        'plan_id': plan_id,
        'is_edit': is_edit,
        'post_data': request.POST.dict()
    })

def plan_detail(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id) # Получаем план по id, если id некорректный, то ошибка 404
    
    # Доступ: свой план или публичный
    if plan.user != request.user and not plan.is_public:
        return redirect('plans')
    
    # Все комплексы с упражнениями
    groups = plan.groups.prefetch_related('exercises')

    is_owner = plan.user == request.user

    if plan.status() == PlanStatus.ACTIVE and is_owner:
        start_weekday = plan.start_date.weekday()
    else:
        start_weekday = 0

    if start_weekday == 0:
        amount_of_weeks = 4
    else:
        amount_of_weeks = 5

    weeks = []
    first_week = True
    for w in range(amount_of_weeks):
        week = {}
        for day in range(7):
            day_number = day + 7 * w
            day_data = plan.ex_for_day(day_number - start_weekday, day_number)
            for name, value in day_data.items():
                if name not in week:
                    week[name] = []
                if first_week and day < start_weekday or w == 4 and day >= start_weekday:
                    week[name].append(None)
                else:
                    week[name].append(value)
        weeks.append(week)
        first_week = False
    return render(request, 'plan_detail.html', {
        'plan': plan,
        'groups': groups,
        'weeks':weeks,
        'likes_counter': plan.likes_counter(request.user),
        'weekdays': WEEKDAYS_SHORT,
        'amount_of_weeks': amount_of_weeks,
        'is_owner': is_owner
    })

@login_required
def plan_activate(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id) # Получаем план по id, если id некорректный, то ошибка 404

    if plan.user != request.user:
        messages.error(request, 'План не является вашим')
        return redirect('plans')

    plan.start_date = date.today()
    plan.save()
    messages.success(request, 'План активирован')
    return redirect('plan_detail', plan_id=plan.id)

@login_required
def plan_deactivate(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id) # Получаем план по id, если id некорректный, то ошибка 404

    if plan.user != request.user:
        messages.error(request, 'План не является вашим')
        return redirect('plans')
    
    if request.method == 'POST':
        plan.start_date = None
        plan.save()
        messages.success(request, 'План деактивирован')
        return redirect('plan_detail', plan_id=plan.id)
    
    return render(request, 'plan_deactivate_confirm.html', {'plan': plan,})

@login_required
def copy_plan(request, plan_id):
    original_plan = get_object_or_404(Plan, id=plan_id) # Получаем план по id, если id некорректный, то ошибка 404
    if original_plan.is_public or original_plan.user == request.user:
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
    else:
        messages.error(request, 'Копировать можно только публичные планы')
        return redirect('home')

@login_required
def plan_delete(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id) # Получаем план по id, если id некорректный, то ошибка 404

    if plan.user != request.user:
        messages.error(request, 'План не является вашим')
        return redirect('plans')

    if request.method == 'POST':
        plan.delete()
        messages.success(request, 'План удалён')
        return redirect('plans')

    return render(request, 'plan_delete_confirm.html', {'plan': plan,})

@login_required
def today_workout(request):
    ex_to_do = []
    for plan in request.user.plans.all():
        if plan.status() == PlanStatus.ACTIVE:
            for ex, value in  plan.ex_for_day((date.today() - plan.start_date).days, date.today().weekday()).items():
                if value != None:
                    ex_to_do.append((ex[0], value))
    has_log = Log.objects.filter(user=request.user, date=date.today()).exists()
    return render(request, 'today_workout.html', {'ex_to_do': ex_to_do, 'has_log': has_log})

@login_required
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
        try:
            date_to_log = date(int(year), int(month), int(day))
        except ValueError:
            return HttpResponseBadRequest("Некорректная дата")
        
        if status in (LogStatus.DONE.value, LogStatus.PARTIAL.value, LogStatus.UNDONE.value, LogStatus.REST.value):
            if Log.objects.filter(user=request.user, date=date_to_log).exists():
                Log.objects.filter(user=request.user, date=date_to_log).delete()
            Log.objects.create(user = request.user, date = date_to_log, status = status)
            messages.success(request, 'День отмечен')
        if status == 'delete':
            if Log.objects.filter(user=request.user, date=date_to_log).exists():
                Log.objects.filter(user=request.user, date=date_to_log).delete()
            messages.success(request, 'Запись отменена')
    return redirect(link)

@login_required
def log_delete(request, date = date.today()):
    if request.method == 'POST':
        Log.objects.filter(user = request.user, date = date).delete()
        messages.success(request, 'Запись отменена')
    return redirect('today_workout')

@login_required
def activity_calendar(request, year=None, month=None):
    selected_day = request.GET.get('day')
    has_log = False
    if year == month == None:
        year = date.today().year
        month = date.today().month
    
    if selected_day:
        try:
            has_log = Log.objects.filter(user=request.user, date=date(year, month, int(selected_day))).exists()
        except ValueError:
            return HttpResponseBadRequest("Некорректная дата")


    if year < 1 or month < 1 or year > 9999 or month > 12:
        return HttpResponseBadRequest("Некорректный год или месяц")

    text_date = MONTHS[month-1] + ' ' + str(year)
    selected_text_date = str(selected_day) + ' ' + MONTHS_SEL[month-1]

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
                log = LogStatus(log.status)
            temp.append((day, log))
        activity_calendar.append(temp)
    return render(request, 'activity_calendar.html', {
        'activity_calendar': activity_calendar, 
        'year': year, 
        'month': month, 
        'weekdays': WEEKDAYS_SHORT, 
        'selected_day': selected_day, 
        'selected_text_date': selected_text_date, 
        'next': next, 
        'prev': prev, 
        'text_date': text_date,
        'has_log': has_log
        })

@login_required
def like_plan(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id) # Получаем план по id, если id некорректный, то ошибка 404
    if request.user.is_authenticated:
        if plan.is_user_liked(request.user):
            plan.liked_users.remove(request.user)
        else:
            plan.liked_users.add(request.user)
    return redirect('plan_detail', plan_id = plan_id)