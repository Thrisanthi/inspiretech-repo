from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.conf import settings

ROLE_CHOICES = (
    ('ADMIN', 'Admin'),
    ('TRAINER', 'Trainer'),
    ('STUDENT', 'Student'),
)

class CustomUser(AbstractUser):
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='STUDENT')

    @property
    def is_admin(self): return self.role == 'ADMIN'
    @property
    def is_trainer(self): return self.role == 'TRAINER'
    @property
    def is_student(self): return self.role == 'STUDENT'

class Course(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    def __str__(self): return self.name

class Batch(models.Model):
    name = models.CharField(max_length=100)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='batches')
    trainer = models.ForeignKey('CustomUser', on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role':'TRAINER'})
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    def __str__(self): return f"{self.name} - {self.course.name}"

class TrainerProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, primary_key=True, related_name='trainer_profile')
    domain = models.CharField(max_length=100, blank=True)
    experience = models.PositiveIntegerField(default=0)
    contact = models.CharField(max_length=50, blank=True)

class StudentProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, primary_key=True, related_name='student_profile')
    batch = models.ForeignKey(Batch, on_delete=models.SET_NULL, null=True, blank=True, related_name='students')
    contact = models.CharField(max_length=50, blank=True)

class TrainerAttendance(models.Model):
    trainer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role':'TRAINER'})
    date = models.DateField(default=timezone.localdate)
    present = models.BooleanField(default=True)

    class Meta:
        unique_together = ('trainer','date')
        ordering = ['-date']

class StudentAttendance(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role':'STUDENT'})
    date = models.DateField(default=timezone.localdate)
    present = models.BooleanField(default=True)

    class Meta:
        unique_together = ('student','date')
        ordering = ['-date']

class Material(models.Model):
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='materials/')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='materials')
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name='materials', null=True, blank=True)
    uploaded_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, limit_choices_to={'role':'TRAINER'})
    uploaded_at = models.DateTimeField(auto_now_add=True)

class Video(models.Model):
    title = models.CharField(max_length=200)
    url = models.URLField()
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='videos')
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name='videos', null=True, blank=True)
    uploaded_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, limit_choices_to={'role':'TRAINER'})
    uploaded_at = models.DateTimeField(auto_now_add=True)

class Task(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='tasks')
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name='tasks')
    created_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role':'TRAINER'})
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Submission(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role':'STUDENT'})
    answer_text = models.TextField(blank=True)
    file = models.FileField(upload_to='submissions/', null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    score = models.PositiveIntegerField(null=True, blank=True)  # 0-100

    class Meta:
        unique_together = ('task','student')

    @staticmethod
    def progress_for_student(student):
        total = Task.objects.filter(batch=student.student_profile.batch).count()
        done = Submission.objects.filter(student=student).exclude(score__isnull=True).count()
        return (done / total * 100) if total else 0.0
    
class Notification(models.Model):
    ROLE_CHOICES = [
        ("admin", "Admin"),
        ("trainer", "Trainer"),
        ("student", "Student"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications", null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)  # target role
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"[{self.role}] {self.message[:30]}"