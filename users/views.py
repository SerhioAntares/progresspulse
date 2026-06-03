from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import ProfileEditForm, RegistrationForm
from .models import Profile

def index(request):
    return render(request, 'index.html')

def welcome(request):
    if request.user.plans.exists():
        return redirect('plans')
    return render(request, 'welcome_page.html')

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user)
            return redirect('login')
    else:
        form = RegistrationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def profile_view(request):
    usr = request.user
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, instance=usr)
        if form.is_valid():
            form.save()
            messages.success(request, 'Изменения сохранены')
            return redirect('profile')
    else:
        form = ProfileEditForm(instance=usr)
    return render(request, 'registration/profile.html', {'form': form})