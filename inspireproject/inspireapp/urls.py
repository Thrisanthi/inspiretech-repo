from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('post-login-redirect/', views.post_login_redirect, name='post_login_redirect'),
    path("search/", views.search_view, name="search"),

    # Admin dashboard + CRUD
    path('admins/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admins/trainers/', views.admin_trainers, name='admin_trainers'),
    path('admins/trainers/add/', views.admin_add_trainer, name='admin_add_trainer'),
    path('admins/trainers/<int:user_id>/edit/', views.admin_edit_trainer, name='admin_edit_trainer'),
    path('admins/trainers/<int:user_id>/delete/', views.admin_delete_trainer, name='admin_delete_trainer'),

    path('admins/students/', views.admin_students, name='admin_students'),
    path('admins/students/add/', views.admin_add_student, name='admin_add_student'),
    path('admins/students/<int:user_id>/edit/', views.admin_edit_student, name='admin_edit_student'),
    path('admins/students/<int:user_id>/delete/', views.admin_delete_student, name='admin_delete_student'),

    path('admins/courses/', views.admin_courses, name='admin_courses'),
    path('admins/courses/add/', views.admin_add_course, name='admin_add_course'),
    path('admins/courses/<int:pk>/edit/', views.admin_edit_course, name='admin_edit_course'),
    path('admins/courses/<int:pk>/delete/', views.admin_delete_course, name='admin_delete_course'),

    path('admins/batches/', views.admin_batches, name='admin_batches'),
    path('admins/batches/add/', views.admin_add_batch, name='admin_add_batch'),
    path('admins/batches/<int:pk>/edit/', views.admin_edit_batch, name='admin_edit_batch'),
    path('admins/batches/<int:pk>/delete/', views.admin_delete_batch, name='admin_delete_batch'),

    path('admins/attendance/trainers/', views.admin_trainer_attendance, name='admin_trainer_attendance'),
    path('admins/attendance/students/', views.admin_student_attendance, name='admin_student_attendance'),
    path("admins/about/", views.admin_about, name="admin_about"),
    path("admins/settings/", views.admin_settings, name="admin_settings"),

    # Trainer panel
    path('trainer/dashboard/', views.trainer_dashboard, name='trainer_dashboard'),
    path('trainer/students/', views.trainer_students, name='trainer_students'),
    path('trainer/tasks/', views.trainer_tasks, name='trainer_tasks'),
    path('trainer/tasks/add/', views.trainer_add_task, name='trainer_add_task'),
    path('trainer/tasks/<int:task_id>/submissions/', views.trainer_task_submissions, name='trainer_task_submissions'),
    path('trainer/submissions/<int:submission_id>/score/', views.trainer_score_submission, name='trainer_score_submission'),
    path('trainer/materials/', views.trainer_materials, name='trainer_materials'),
    path('trainer/materials/add/', views.trainer_add_material, name='trainer_add_material'),
    path('trainer/videos/', views.trainer_videos, name='trainer_videos'),
    path('trainer/videos/add/', views.trainer_add_video, name='trainer_add_video'),
    path('trainer/batches/', views.trainer_batches, name='trainer_batches'),

    # Student panel
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/tasks/', views.student_tasks, name='student_tasks'),
    path('student/tasks/<int:task_id>/submit/', views.student_submit_task, name='student_submit_task'),
    path('student/materials/', views.student_materials, name='student_materials'),
    path('student/videos/', views.student_videos, name='student_videos'),
]