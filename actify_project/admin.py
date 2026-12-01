from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, EmailConfirm, Category, Issue, ReportPhoto, Comment


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_active', 'is_blocked')
    list_filter = ('is_active', 'is_blocked', 'groups')
    fieldsets = UserAdmin.fieldsets + (('Дополнительно', {'fields': ('phone', 'photo', 'is_blocked')}),)


class IssueAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'helper', 'status', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'description', 'location')


class ReportPhotoInline(admin.TabularInline):
    model = ReportPhoto
    extra = 0


class IssueAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'helper', 'status', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'description', 'location')
    inlines = [ReportPhotoInline]



admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(EmailConfirm)
admin.site.register(Category)
admin.site.register(Issue, IssueAdmin)
admin.site.register(ReportPhoto)
admin.site.register(Comment)