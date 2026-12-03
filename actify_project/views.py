from random import randint
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q
from .models import *


def home_page(request):
    return render(request, 'home.html', {
        'total': Issue.objects.count(),
        'taken': Issue.objects.filter(status='accepted').count(),
        'fixed': Issue.objects.filter(status='fixed').count(),
        'latest': Issue.objects.select_related('author', 'category').order_by('-created_at')[:6],
        'categories': Category.objects.all(),
    })


def registration(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '')
        photo = request.FILES.get('photo')


        if not username or not password or not email:
            messages.error(request, 'Заполните все поля!')
            return render(request, 'registration.html')
        if len(phone) > 13:
            messages.error(request, 'Телефон не длиннее 13 символов!')
            return render(request, 'registration.html')
        if photo and photo.size > 5 * 1024 * 1024:
            messages.error(request, 'Нельзя загрузить фото больше 5 МБ!')
            return render(request, 'registration.html')

        CustomUser.objects.filter(username=username, is_active=False).delete()
        CustomUser.objects.filter(email=email, is_active=False).delete()

        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Такое имя пользователя уже занято!')
            return render(request, 'registration.html')
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'Такое электронное почта уже занято!')
            return render(request, 'registration.html')

        user = CustomUser.objects.create_user(
        username=username,
        email=email,
        password=password,
        phone=phone,
        is_active=False
    )
        if photo:
            user.photo = photo
        user.save()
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
            confirm = EmailConfirm.objects.filter(user=user, code=code).first()
        if confirm:
            user.is_active = True
            user.save()
            group, created = Group.objects.get_or_create(name='Residents')
            user.groups.add(group)
            confirm.delete()
            login(request, user)
            messages.success(request, 'Ваша почта была подтверждена, Добропожаловать!')
            return redirect('profile')
        messages.error(request, 'Неверный код!')
        return render(request, 'confirm_email.html', {'username': username})
    return redirect('registration')






def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            if user.is_blocked:
                messages.error(request, 'Ваш аккаунт заблокирован!')
                return redirect('login')
            login(request, user)
            return redirect('profile')
        messages.error(request, 'Неверные данные или почта не подтверждена')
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
def edit_profile(request):
    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        show_phone = request.POST.get('show_phone') == 'on'
        photo = request.FILES.get('photo')
        if len(phone) > 13:
            messages.error(request, 'Телефон не длиннее 13 символов!')
            return render(request, 'edit_profile.html')
        if photo and photo.size > 10 * 1024 * 1024:
            messages.error(request, 'Нельзя загрузить фото больше 10 МБ!')
            return render(request, 'edit_profile.html')
        request.user.phone = phone
        # request.user.show_phone = show_phone
        if photo:
            request.user.photo = photo
        request.user.save()
        messages.success(request, 'Профиль обновлён!')
        return redirect('profile')
    return render(request, 'edit_profile.html')










@login_required
def user_profile(request, id):
    person = get_object_or_404(CustomUser, id=id)
    issues = person.issues.order_by('-created_at')
    helped = person.helping.filter(status = 'fixed').count()
    return render(request, 'user_profile.html', {'issues': issues, 'helped': helped, 'person': person})










def administration(user):
    return user.groups.filter(name='Administration').exists()


#Checks if user is blocked
def blocked(request):
    if request.user.is_blocked:
        logout(request)
        messages.error(request, 'Ваш аккаунт был заболокирован!')
        return redirect('login')
    return None







#list of issue
def issue_list(request):
    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '')
    category = request.GET.get('category', '')
    issues = Issue.objects.select_related('author', 'category').order_by('-created_at')
    if query:
        issues = issues.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query))
    if status:
        issues = issues.filter(status=status)
    if category.isdigit():
        issues = issues.filter(category=category)
    return render(request, 'issue_list.html', {
    'issues': issues,
    'categories': Category.objects.all(),
    'query': query,
    'selected_status': status,
    'selected_category': category,
})





def issue_detail(request, id):
    issue = get_object_or_404(Issue, id=id)
    return render(request, 'issue_detail.html', {'issue': issue, 'is_staff_member': administration(request.user)})



@login_required
def issue_create(request):
    redirect_blocked = blocked(request)
    if redirect_blocked:
        return redirect_blocked
    categories = Category.objects.all()
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        location = request.POST.get('location', '').strip()
        category_id = request.POST.get('category')
        photo = request.FILES.get('photo')
        if not title or not description or not location or not category_id or not photo:
            messages.error(request, 'Заполните все поля и добавьте фото!')
            return render(request, 'issue_form.html', {'issue': None, 'categories': categories})
        if photo.size > 10 * 1024 * 1024:
            messages.error(request, 'Нельзя загрузить фото больше 10МБ!')
            return render(request, 'issue_form.html', {'issue': None, 'categories': categories})
        category = get_object_or_404(Category, id=category_id)
        issue = Issue.objects.create(
            title=title,
            description=description,
            location=location,
            category=category,
            author=request.user,
            photo=photo
        )
        messages.success(request, 'Заявка опубликована!')
        return redirect('issue_detail', id=issue.id)
    return render(request, 'issue_form.html', {'issue': None, 'categories': categories})



@login_required
def issue_update(request, id):
    redirect_blocked = blocked(request)
    if redirect_blocked:
        return redirect_blocked
    issue = get_object_or_404(Issue, id=id)
    if issue.author != request.user or issue.status != 'new':
        messages.error(request, 'Эту заявку нельзя изменить!')
        return redirect('issue_detail', id=id)
    categories = Category.objects.all()
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        location = request.POST.get('location', '')
        category_id = request.POST.get('category')
        if not title or not description or not location or not category_id:
            messages.error(request, 'Заполните все поля!')
            return render(request, 'issue_update.html', {'issue': issue, 'categories': categories})
        issue.title = title
        issue.description = description
        issue.location = location
        issue.category = get_object_or_404(Category, id=category_id)
        photo = request.FILES.get('photo')
        if photo:
            issue.photo = photo
        issue.save()
        messages.success(request, 'Заявка обновлена!')
        return redirect('issue_detail', id=id)
    return render(request, 'issue_form.html', {'issue': issue, 'categories': categories})



@login_required
def issue_delete(request, id):
    issue = get_object_or_404(Issue, id=id)
    own = issue.author == request.user and issue.status == 'new'
    if not own and not administration(request.user):
        messages.error(request, 'У вас нет прав на удаление!')
        return redirect('issue_detail', id=id)
    if request.method == 'POST':
        issue.delete()
        messages.success(request, 'Заявка удалена!')
        return redirect('issue_list')
    return render(request, 'issue_form.html', {'issue': issue})




@login_required
def add_photo(request, id):
    issue = get_object_or_404(Issue, id=id)
    if request.method == 'POST':
        redirect_blocked = blocked(request)
        if redirect_blocked:
            redirect_blocked
        if issue.author != request.user and issue.helper != request.user:
            messages.error(request, 'Добавить фото могут только автор или исполнитель')
            return redirect('issue_detail', id=id)
        images = request.FILES.getlist('image')
        if not images:
            messages.error(request, 'Добавте фото!')
            return redirect('issue_detail', id=id)
        caption = request.POST.get('caption', '').strip()
        for image in images:
            ReportPhoto.objects.create(
                report = issue,
                image=image,
                uploaded_by = request.user,
                caption = caption,
            )
        messages.success(request, 'Фото добавлено!')
    return redirect('issue_detail', id=id)




@login_required
def take_issue(request, id):
    issue = get_object_or_404(Issue, id=id)
    if request.method == 'POST':
        redirect_blocked = blocked(request)
        if redirect_blocked:
            return redirect_blocked

        if issue.author == request.user:
            messages.error(request, 'Нельзя взять свою заявку!')
        elif issue.status != 'new':
            messages.error(request, 'Эту заявку уже взяли!')
        else:
            issue.helper = request.user
            issue.status = 'accepted'
            issue.save()
            messages.success(request, 'Вы взялись за эту заявку!')
    return redirect('issue_detail', id=id)




@login_required
def release_issue(request, id):
    issue = get_object_or_404(Issue, id=id)
    if request.method == 'POST':
        redirect_blocked = blocked
        if redirect_blocked:
            return redirect_blocked
        issue.helper = None
        issue.status = 'new'
        issue.save()
        messages.success('Это заявка снова свободна!')
    return redirect('issue_detail', id=id)




@login_required
def change_status(request, id):
    issue = get_object_or_404(Issue, id=id)
    if request.method == 'POST':
        redirect_blocked = blocked(request)
        if redirect_blocked:
            return redirect_blocked
        new_status = request.POST.get('status')
        note = request.POST.get('note', '').strip()
        is_admin = administration(request.user)
        if new_status == 'fixed':
            if issue.status != 'accepted':
                messages.error(request, 'Закрыть можно только принятую заявку!')
            elif issue.helper != request.user and not is_admin:
                messages.error(request, 'Заявку может закрыть только исполнитель!')
            else:
                issue.status = 'fixed'
                issue.note = note
                issue.save()
                messages.success(request, 'Заявка отмечено как исправлено!')
        elif new_status == 'rejected':
            if not is_admin:
                messages.error(request, 'Заявку может отклонить только сотрудник!')
            elif issue.status not in ('new', 'accepted'):
                messages.error(request, 'Этой заявке уже нельзя отказать!')
            elif not note:
                messages.error(request, 'Укажите причину отказа!')
            else:
                issue.status = 'rejected'
                issue.note = note
                issue.save()
                messages.success(request, 'Заявка отклонена!')
        else:
            messages.error(request, 'Неверный статус!')
    return redirect('issue_detail', id=id)






@login_required
def add_comment(request, id):
    issue = get_object_or_404(Issue, id=id)
    if request.method == 'POST':
        redirect_blocked = blocked(request)
        if redirect_blocked:
            return redirect_blocked
        text = request.POST.get('text', '').strip()
        if not text:
            messages.error(request, 'Напишите комментариий')
        else:
            Comment.objects.create(
                issue=issue,
                author=request.user,
                text=text
            )
            messages.success(request, 'Комментарий добавлен!')
    return redirect('issue_detail', id=id)



@login_required
def my_issues(request):
    issues = request.user.issues.select_related('author', 'category').order_by('-created_at')
    helping = request.user.helping.select_related('author', 'category').order_by('-created_at')
    return render(request, 'my_issues.html', {'issues': issues, 'helping': helping})








@login_required
def users_list(request):
    if not administration(request.user):
        messages.error(request, 'У вас нет доступа!')
        return redirect('home')
    users = CustomUser.objects.exclude(id=request.user.id).order_by('username')
    return render(request, 'users_list.html', {'users': users})








@login_required
def block_user(request, id):
    if not administration(request.user):
        messages.error(request, 'У вас нет доступа!')
        return redirect('home')
    person = get_object_or_404(CustomUser, id=id)
    if request.method == 'POST':
        if person == request.user or person.is_superuser:
            messages.error(request, 'Этого пользователя заблокировать нельзя!')
        else:
            person.is_blocked = not person.is_blocked
            person.save()
            if person.is_blocked:
                messages.success(request, f'{person.username} заблокирован!')
            else:
                messages.success(request, f'{person.username} разблокирован!')
    return redirect('users_list')







@login_required
def category_list(request):
    if not administration(request.user):
        messages.error(request, 'У вас нет доступа!')
        return redirect('home')
    if request.method == 'POST':
        name = request.POST.get('category_name', '').strip()
        if not name:
            messages.error(request, 'Введите название категории!')
        elif Category.objects.filter(category_name__iexact=name).exists():
            messages.error(request, 'Такая категория уже есть!')
        else:
            Category.objects.create(category_name=name)
            messages.success(request, 'Категория добавлена!')
        return redirect('category_list')
    categories = Category.objects.order_by('category_name')
    return render(request, 'categories.html', {'categories': categories})







@login_required
def category_delete(request, id):
    if not administration(request.user):
        messages.error(request, 'У вас нет доступа!')
        return redirect('home')
    category = get_object_or_404(Category, id=id)
    if request.method == 'POST':
        if category.issues.exists():
            messages.error(request, 'В этой категории есть заявки, удалить нельзя!')
        else:
            category.delete()
            messages.success(request, 'Категория удалена!')
    return redirect('category_list')










from django.core.mail import send_mass_mail

@login_required
def announcement_create(request):
    if not administration(request.user):
        messages.error(request, 'У вас нет доступа!')
        return redirect('home')
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        text = request.POST.get('text', '').strip()
        if not title or not text:
            messages.error(request, 'Заполните тему и текст!')
            return render(request, 'announcement_form.html')
        emails = CustomUser.objects.filter(
            is_active=True, is_blocked=False
        ).exclude(email='').values_list('email', flat=True)
        letters = [(f'ЧистоДвор: {title}', text, settings.DEFAULT_FROM_EMAIL, [e]) for e in emails]
        try:
            sent = send_mass_mail(letters)
        except Exception:
            messages.error(request, 'Не удалось отправить письма. Проверьте настройки почты.')
            return render(request, 'announcement_form.html')
        Announcement.objects.create(title=title, text=text, author=request.user, sent_count=sent)
        messages.success(request, f'Оповещение отправлено: {sent} получателей!')
        return redirect('announcement_list')
    return render(request, 'announcement_form.html')






def news_list(request):
    news_items = News.objects.select_related('author').order_by('-created_at')
    return render(request, 'news_list.html', {'news_items': news_items})


def news_detail(request, id):
    item = get_object_or_404(News, id=id)
    return render(request, 'news_detail.html', {
        'item': item,
        'is_staff_member': administration(request.user),
    })






@login_required
def news_create(request):
    redirect_blocked = blocked(request)
    if redirect_blocked:
        return redirect_blocked
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        text = request.POST.get('text', '').strip()
        photo = request.FILES.get('photo')
        if not title or not text:
            messages.error(request, 'Заполните заголовок и текст!')
            return render(request, 'news_form.html')
        if photo and photo.size > 10 * 1024 * 1024:
            messages.error(request, 'Нельзя загрузить фото больше 10 МБ!')
            return render(request, 'news_form.html')
        item = News.objects.create(title=title, text=text, author=request.user, photo=photo)
        messages.success(request, 'Новость опубликована!')
        return redirect('news_detail', id=item.id)
    return render(request, 'news_form.html')






@login_required
def news_delete(request, id):
    item = get_object_or_404(News, id=id)
    if item.author != request.user and not administration(request.user):
        messages.error(request, 'У вас нет прав на удаление!')
        return redirect('news_detail', id=id)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Новость удалена!')
    return redirect('news_list')






@login_required
def announcement_list(request):
    if not administration(request.user):
        messages.error(request, 'У вас нет доступа!')
        return redirect('home')
    announcements = Announcement.objects.select_related('author').order_by('-created_at')
    return render(request, 'announcement_list.html', {'announcements': announcements})
