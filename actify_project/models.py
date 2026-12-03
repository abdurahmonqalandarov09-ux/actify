from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=13)
    photo = models.ImageField(upload_to='images/', blank=True)
    is_blocked = models.BooleanField(default=False)


    def __str__(self):
        return self.username



class EmailConfirm(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)



    def __str__(self):
        return f'{self.user} - {self.code}'


class Category(models.Model):
    category_name = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return self.category_name



class Issue(models.Model):
    STATUS = [
        ('new', 'Новая'),
        ('accepted', 'Принято'),
        ('rejected', 'Отказано'),
        ('fixed', 'Исправлено'),
    ]
    title = models.CharField(max_length=120)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='issues')
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='issues')
    helper = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='helping')
    photo = models.ImageField(upload_to='issues/')
    location = models.CharField(max_length=120)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS, default='new')

    def __str__(self):
        return self.title





class ReportPhoto(models.Model):
    report = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='images')
    uploaded_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='uploaded_photos')
    caption = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f'Фото к заявке {self.report}'



class Comment(models.Model):
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='comments')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.author}: {self.text[:30]}'





class News(models.Model):
    title = models.CharField(max_length=120)
    text = models.TextField()
    photo = models.ImageField(upload_to='images/', blank=True)
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='news')
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.title





class Announcement(models.Model):
    title = models.CharField(max_length=120)
    text = models.TextField()
    author = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='announcement')
    sent_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.title