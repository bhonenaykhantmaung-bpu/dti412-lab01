from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, InternshipRequest


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Student Info', {'fields': ('student_id', 'faculty')}),
    )
    list_display = ('username', 'email', 'student_id', 'faculty', 'is_staff')


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'company_name', 'position', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('student__username', 'student__student_id', 'company_name', 'position')