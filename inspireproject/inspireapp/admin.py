from django.contrib import admin
from .models import CustomUser, Course, Batch, TrainerAttendance, StudentAttendance, Material, Video, Task, Submission
from django.contrib.auth.admin import UserAdmin

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Role', {'fields': ('role',)}),)
    list_display = ('username','email','role','is_active','is_staff')

admin.site.register(Course)
admin.site.register(Batch)
admin.site.register(TrainerAttendance)
admin.site.register(StudentAttendance)
admin.site.register(Material)
admin.site.register(Video)
admin.site.register(Task)
admin.site.register(Submission)