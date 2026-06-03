from django.contrib import admin
from django.urls import path, include
from users import views as users_views
from workouts import views as workouts_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', users_views.index, name='home'),
    path('register/', users_views.register, name = 'register'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('profile/', users_views.profile_view, name='profile'),
    path('plans/', workouts_views.plan_list, name='plans'),
    path('create/', workouts_views.plan_create, name='plan_create'),
    path('plans/<int:plan_id>/edit/', workouts_views.plan_edit, name = 'plan_edit'),
    path('plans/<int:plan_id>/groups/', workouts_views.group_form, name='group_form'),
    path('groups/<int:group_id>/exercises/', workouts_views.exercise_form, name='exercise_form'),
    path('plans/<int:plan_id>/', workouts_views.plan_detail, name='plan_detail'),
    path('plans/<int:plan_id>/activate/', workouts_views.plan_activate, name='plan_activate'),
    path('plans/<int:plan_id>/deactivate/', workouts_views.plan_deactivate, name = 'plan_deactivate'),
    path('plans/<int:plan_id>/copy/', workouts_views.copy_plan, name = 'copy_plan'),
    path('plans/<int:plan_id>/delete/', workouts_views.plan_delete, name = 'plan_delete'),
    path('today/', workouts_views.today_workout, name='today_workout'),
    path('today/log/', workouts_views.log_a_day, name='log_a_day'),
    path('today/log/delete/', workouts_views.log_today_delete, name='log_today_delete'),
    path('activity_calendar/', workouts_views.activity_calendar, name='activity_calendar'),
    path('activity_calendar/<int:year>/<int:month>/', workouts_views.activity_calendar, name='activity_calendar_by_date'),
    path('plans/<int:plan_id>/like/', workouts_views.like_plan, name = 'like_plan'),
    path('plans/top', workouts_views.plans_top, name='plans_top'),
    path('welcome/', users_views.welcome, name='welcome')
]
