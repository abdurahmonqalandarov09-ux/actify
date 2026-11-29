from random import randint
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.core.mail import send_mail
from django.conf import settings
from .models import *


def home_page(request):
    return render(request, 'home.html')


def registration(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if not username or not password or not email:
            messages.error(request, 'Заполните все поля!')
            return render(request, 'registration.html')

        CustomUser.objects.filter(username=username, is_active=False).delete()
        CustomUser.objects.filter(email=email, is_active=False).delete()

        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Такое имя пользователя уже занято!')
            return render(request, 'registration.html')
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'Такое электронное почта уже занято!')
            return render(request, 'registration.html')

        user = CustomUser.objects.create(
            username=username,
            email=email,
            password=password,
            is_active=False
        )
        code = str(randint(100000, 999999))
        EmailConfirm.objects.update_or_create(user=user, defaults={'code': code})
        send_mail(
            'Код подверждение Actify',
            f'Ваш код подтверждение: {code}',
            settings.DEFAULT_FROM_EMAIL,
            [email],
        )
        return render(request, 'confirm_email.html', {'username': username})
    return render(request, 'registration.html')


def confirm_email(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        code = request.POST.get('code', '').strip()
        user = CustomUser.objects.filter(username=username, is_active=False).first()
        confirm = None
        if user:
            confirm = CustomUser.objects.filter(user=user, code=code).first()
        if confirm:
            user.is_active = True
            user.save()
            group, created = Group.objects.get_or_create(name='Residents')
            user.groups.add(group)
            confirm.delete()
            login(request, user)
            messages.success('Ваша почта была подтверждена, Доюропожаловать!')
            return redirect('profile')
        messages.error('Неверный код!')
        return render(request, 'confirm_email.html', {'username': username})
    return redirect('registration')



def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, passowrd=password)
        if user:
            login(request, user)
            return redirect('profile')
        messages.error('Неверные данные или почта не подверждена')
        return redirect('login')
    return render(request, 'login.html')



@login_required
def logout_user(request):
    logout(request)
    return redirect('login')


@login_required
def profile(request):
    return render(request, 'profile.html')



@login_required
def user_profile(request, id):
    person = get_object_or_404(CustomUser, id=id)
    issues = person.issues.order_by('-created_by')
    helped = person.helping.filter(staus = 'fixed').count()
    return render(request, 'user_profile.html', {'issues': issues, 'helped': helped})