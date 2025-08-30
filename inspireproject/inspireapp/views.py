from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Count
from django.db.models import Q
from django.utils import timezone
from .models import Notification
from .utils import get_role_notifications

from .models import CustomUser, Course, Batch, TrainerAttendance, StudentAttendance, Material, Video, Task, Submission
from .forms import RegisterForm, LoginForm, TrainerForm, StudentForm, CourseForm, BatchForm, MaterialForm, VideoForm, TaskForm, SubmissionForm

def home(request):
    return render(request, 'portal/home.html')

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)   # create user instance
            user.set_password(form.cleaned_data['password1'])  # hash password
            user.save()  # save user to DB
            messages.success(request, "Registration successful. Please login.")
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'portal/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('post_login_redirect')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect('post_login_redirect')
    return render(request, 'portal/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def post_login_redirect(request):
    user = request.user
    print("DEBUG:", user.username, "ROLE =", user.role)  # 👈 will show in terminal

    if user.is_admin:
        return redirect('admin_dashboard')
    elif user.is_trainer:
        return redirect('trainer_dashboard')
    elif user.is_student:
        return redirect('student_dashboard')
    
    return redirect('home')

@login_required
def search_view(request):
    query = request.GET.get("q", "")
    results = []
    if query:
        results = CustomUser.objects.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(role__icontains=query)
        )

    # Decide which base to extend
    if request.user.role == "admin":
        base_template = "portal/admin_base.html"
    elif request.user.role == "trainer":
        base_template = "portal/trainer_base.html"
    else:
        base_template = "portal/student_base.html"

    return render(request, "portal/search_results.html", {
        "query": query,
        "results": results,
        "base_template": base_template
    })


# ---------------- Admin ----------------
  # assuming you have this function

from django.utils import timezone
import json

@login_required
def admin_dashboard(request):
    # Only allow admin users
    if not request.user.is_admin:
        return redirect('post_login_redirect')

    # Counts
    counts = {
        'trainers': CustomUser.objects.filter(role='TRAINER').count(),
        'students': CustomUser.objects.filter(role='STUDENT').count(),
        'courses': Course.objects.count(),
        'batches': Batch.objects.count(),
    }

    # Pie chart: students per course
    course_labels = []
    course_counts = []
    for course in Course.objects.all():
        num_students = CustomUser.objects.filter(
            role='STUDENT', student_profile__batch__course=course
        ).count()
        course_labels.append(course.name)
        course_counts.append(num_students)

    # Line chart: students joined monthly (last 6 months)
    today = timezone.now().date()
    months = []
    monthly_counts = []
    for i in range(5, -1, -1):
        month_start = (today.replace(day=1) - timezone.timedelta(days=30*i)).replace(day=1)
        next_month = (month_start.replace(day=28) + timezone.timedelta(days=4)).replace(day=1)
        count = CustomUser.objects.filter(
            role='STUDENT', date_joined__gte=month_start, date_joined__lt=next_month
        ).count()
        months.append(month_start.strftime('%b %Y'))
        monthly_counts.append(count)

    # Notifications
    notifications = get_role_notifications(request)

    context = {
        'counts': counts,
        'course_labels': json.dumps(course_labels),
        'course_counts': json.dumps(course_counts),
        'months': json.dumps(months),
        'monthly_counts': json.dumps(monthly_counts),
        'notifications': notifications,
    }

    return render(request, 'portal/admin/dashboard.html', context)


# Admin: Trainers CRUD
@login_required
def admin_trainers(request):
    if not request.user.is_admin: return redirect('post_login_redirect')
    trainers = CustomUser.objects.filter(role='TRAINER')
    return render(request, 'portal/admin/trainers.html', {'trainers': trainers})

@login_required
def admin_add_trainer(request):
    if not request.user.is_admin: return redirect('post_login_redirect')
    if request.method == 'POST':
        form = TrainerForm(request.POST)
        if form.is_valid():
            t = form.save(commit=False); t.role='TRAINER'; t.set_password('trainer123'); t.save()
            messages.success(request, 'Trainer added (default password: trainer123).')
            return redirect('admin_trainers')
    else:
        form = TrainerForm()
    return render(request, 'portal/admin/form.html', {'form': form, 'title': 'Add Trainer'})

@login_required
def admin_edit_trainer(request, user_id):
    if not request.user.is_admin: return redirect('post_login_redirect')
    trainer = get_object_or_404(CustomUser, pk=user_id, role='TRAINER')
    if request.method == 'POST':
        form = TrainerForm(request.POST, instance=trainer)
        if form.is_valid():
            form.save(); messages.success(request, 'Trainer updated.'); return redirect('admin_trainers')
    else:
        form = TrainerForm(instance=trainer)
    return render(request, 'portal/admin/form.html', {'form': form, 'title': 'Edit Trainer'})

@login_required
def admin_delete_trainer(request, user_id):
    if not request.user.is_admin: return redirect('post_login_redirect')
    get_object_or_404(CustomUser, pk=user_id, role='TRAINER').delete()
    messages.success(request, 'Trainer deleted.')
    return redirect('admin_trainers')

# Admin: Students CRUD
@login_required
def admin_students(request):
    if not request.user.is_admin: return redirect('post_login_redirect')
    students = CustomUser.objects.filter(role='STUDENT').select_related('student_profile')
    return render(request, 'portal/admin/students.html', {'students': students})

@login_required
def admin_add_student(request):
    if not request.user.is_admin: return redirect('post_login_redirect')
    from django import forms
    class _StudentCreateForm(StudentForm):
        batch = forms.ModelChoiceField(queryset=Batch.objects.all(), required=False)
    if request.method == 'POST':
        form = _StudentCreateForm(request.POST)
        if form.is_valid():
            s = form.save(commit=False); s.role='STUDENT'; s.set_password('student123'); s.save()
            # assign batch
            b = form.cleaned_data.get('batch')
            if s.student_profile:
                s.student_profile.batch = b; s.student_profile.save()
            messages.success(request, 'Student added (default password: student123).')
            return redirect('admin_students')
    else:
        form = _StudentCreateForm()
    return render(request, 'portal/admin/form.html', {'form': form, 'title': 'Add Student'})

@login_required
def admin_edit_student(request, user_id):
    if not request.user.is_admin: return redirect('post_login_redirect')
    from django import forms
    student = get_object_or_404(CustomUser, pk=user_id, role='STUDENT')
    class _StudentEditForm(StudentForm):
        batch = forms.ModelChoiceField(queryset=Batch.objects.all(), required=False, initial=getattr(student.student_profile, 'batch', None))
    if request.method == 'POST':
        form = _StudentEditForm(request.POST, instance=student)
        if form.is_valid():
            s = form.save()
            b = form.cleaned_data.get('batch')
            if s.student_profile:
                s.student_profile.batch = b; s.student_profile.save()
            messages.success(request, 'Student updated.')
            return redirect('admin_students')
    else:
        form = _StudentEditForm(instance=student)
    return render(request, 'portal/admin/form.html', {'form': form, 'title': 'Edit Student'})

@login_required
def admin_delete_student(request, user_id):
    if not request.user.is_admin: return redirect('post_login_redirect')
    get_object_or_404(CustomUser, pk=user_id, role='STUDENT').delete()
    messages.success(request, 'Student deleted.')
    return redirect('admin_students')

# Admin: Courses CRUD
@login_required
def admin_courses(request):
    if not request.user.is_admin: return redirect('post_login_redirect')
    courses = Course.objects.all()
    return render(request, 'portal/admin/courses.html', {'courses': courses})

@login_required
def admin_add_course(request):
    if not request.user.is_admin: return redirect('post_login_redirect')
    form = CourseForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save(); messages.success(request, 'Course added.'); return redirect('admin_courses')
    return render(request, 'portal/admin/form.html', {'form': form, 'title': 'Add Course'})

@login_required
def admin_edit_course(request, pk):
    if not request.user.is_admin: return redirect('post_login_redirect')
    course = get_object_or_404(Course, pk=pk)
    form = CourseForm(request.POST or None, instance=course)
    if request.method == 'POST' and form.is_valid():
        form.save(); messages.success(request, 'Course updated.'); return redirect('admin_courses')
    return render(request, 'portal/admin/form.html', {'form': form, 'title': 'Edit Course'})

@login_required
def admin_delete_course(request, pk):
    if not request.user.is_admin: return redirect('post_login_redirect')
    get_object_or_404(Course, pk=pk).delete(); messages.success(request, 'Course deleted.')
    return redirect('admin_courses')

# Admin: Batches CRUD
@login_required
def admin_batches(request):
    if not request.user.is_admin: return redirect('post_login_redirect')
    batches = Batch.objects.select_related('course','trainer').all()
    return render(request, 'portal/admin/batches.html', {'batches': batches})

@login_required
def admin_add_batch(request):
    if not request.user.is_admin: return redirect('post_login_redirect')
    form = BatchForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save(); messages.success(request, 'Batch added.'); return redirect('admin_batches')
    return render(request, 'portal/admin/form.html', {'form': form, 'title': 'Add Batch'})

@login_required
def admin_edit_batch(request, pk):
    if not request.user.is_admin: return redirect('post_login_redirect')
    batch = get_object_or_404(Batch, pk=pk)
    form = BatchForm(request.POST or None, instance=batch)
    if request.method == 'POST' and form.is_valid():
        form.save(); messages.success(request, 'Batch updated.'); return redirect('admin_batches')
    return render(request, 'portal/admin/form.html', {'form': form, 'title': 'Edit Batch'})

@login_required
def admin_delete_batch(request, pk):
    if not request.user.is_admin: return redirect('post_login_redirect')
    get_object_or_404(Batch, pk=pk).delete(); messages.success(request, 'Batch deleted.')
    return redirect('admin_batches')

# Admin: Attendance views
@login_required
def admin_trainer_attendance(request):
    if not request.user.is_admin: return redirect('post_login_redirect')
    data = TrainerAttendance.objects.select_related('trainer').order_by('-date')[:200]
    return render(request, 'portal/admin/attendance_trainers.html', {'records': data})

@login_required
def admin_student_attendance(request):
    if not request.user.is_admin: return redirect('post_login_redirect')
    data = StudentAttendance.objects.select_related('student').order_by('-date')[:200]
    return render(request, 'portal/admin/attendance_students.html', {'records': data})

# Admin: About views
def admin_about(request):
    return render(request, "portal/admin_about.html")

def admin_settings(request):
    return render(request, "portal/admin_settings.html")

# ---------------- Trainer ----------------
@login_required
def trainer_dashboard(request):
    # Only allow trainer users
    if not request.user.is_trainer:
        return redirect('post_login_redirect')

    trainer = request.user

    # Get batches assigned to this trainer
    batches = Batch.objects.filter(trainer=trainer).select_related('course')
    batch_info = []
    for b in batches:
        students = CustomUser.objects.filter(role='STUDENT', student_profile__batch=b)
        batch_info.append({
            'batch': b,
            'students': students,
            'count': students.count()
        })

    # Progress per student (simple avg of scored submissions / total tasks)
    progress = {}
    for info in batch_info:
        for s in info['students']:
            progress[s.id] = Submission.progress_for_student(s)

    # Role-wise notifications
    notifications = get_role_notifications(request)

    context = {
        'batch_info': batch_info,
        'progress': progress,
        'notifications': notifications,
    }

    return render(request, 'portal/trainer/dashboard.html', context)

@login_required
def trainer_students(request):
    if not request.user.is_trainer: return redirect('post_login_redirect')
    batches = Batch.objects.filter(trainer=request.user)
    students = CustomUser.objects.filter(role='STUDENT', student_profile__batch__in=batches)
    return render(request, 'portal/trainer/students.html', {'students': students})

@login_required
def trainer_tasks(request):
    if not request.user.is_trainer: return redirect('post_login_redirect')
    tasks = Task.objects.filter(created_by=request.user).select_related('batch','course')
    return render(request, 'portal/trainer/tasks.html', {'tasks': tasks})

@login_required
def trainer_add_task(request):
    if not request.user.is_trainer: return redirect('post_login_redirect')
    form = TaskForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        task = form.save(commit=False); task.created_by = request.user; task.save()
        messages.success(request, 'Task created.')
        return redirect('trainer_tasks')
    return render(request, 'portal/trainer/form.html', {'form': form, 'title': 'Add Task'})

@login_required
def trainer_task_submissions(request, task_id):
    if not request.user.is_trainer: return redirect('post_login_redirect')
    task = get_object_or_404(Task, pk=task_id, created_by=request.user)
    subs = task.submissions.select_related('student').all()
    return render(request, 'portal/trainer/submissions.html', {'task': task, 'submissions': subs})

@login_required
def trainer_score_submission(request, submission_id):
    if not request.user.is_trainer: return redirect('post_login_redirect')
    sub = get_object_or_404(Submission, pk=submission_id, task__created_by=request.user)
    if request.method == 'POST':
        try:
            score = int(request.POST.get('score'))
            sub.score = max(0, min(100, score)); sub.save()
            messages.success(request, 'Score updated.')
        except:
            messages.error(request, 'Invalid score.')
        return redirect('trainer_task_submissions', task_id=sub.task.id)
    return render(request, 'portal/trainer/score.html', {'submission': sub})

@login_required
def trainer_materials(request):
    if not request.user.is_trainer: return redirect('post_login_redirect')
    mats = Material.objects.filter(uploaded_by=request.user).select_related('course','batch')
    return render(request, 'portal/trainer/materials.html', {'materials': mats})

@login_required
def trainer_add_material(request):
    if not request.user.is_trainer: return redirect('post_login_redirect')
    form = MaterialForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        m = form.save(commit=False); m.uploaded_by = request.user; m.save()
        messages.success(request, 'Material uploaded.'); return redirect('trainer_materials')
    return render(request, 'portal/trainer/form.html', {'form': form, 'title': 'Upload Material'})

@login_required
def trainer_videos(request):
    if not request.user.is_trainer: return redirect('post_login_redirect')
    vids = Video.objects.filter(uploaded_by=request.user).select_related('course','batch')
    return render(request, 'portal/trainer/videos.html', {'videos': vids})

@login_required
def trainer_add_video(request):
    if not request.user.is_trainer: return redirect('post_login_redirect')
    form = VideoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        v = form.save(commit=False); v.uploaded_by = request.user; v.save()
        messages.success(request, 'Video added.'); return redirect('trainer_videos')
    return render(request, 'portal/trainer/form.html', {'form': form, 'title': 'Upload Video'})

@login_required
def trainer_batches(request):
    if not request.user.is_trainer: return redirect('post_login_redirect')
    batches = Batch.objects.filter(trainer=request.user).select_related('course')
    return render(request, 'portal/trainer/batches.html', {'batches': batches})

# ---------------- Student ----------------
@login_required
def student_dashboard(request):
    # Only allow student users
    if not request.user.is_student:
        return redirect('post_login_redirect')

    s = request.user
    batch = getattr(s.student_profile, 'batch', None)

    # Tasks and submissions
    tasks = Task.objects.filter(batch=batch)
    submissions = Submission.objects.filter(student=s)

    # Materials and videos (batch-specific + course-wide)
    mats = Material.objects.filter(batch=batch)
    if batch and batch.course:
        mats |= Material.objects.filter(batch__isnull=True, course=batch.course)

    vids = Video.objects.filter(batch=batch)
    if batch and batch.course:
        vids |= Video.objects.filter(batch__isnull=True, course=batch.course)

    # Student progress
    progress = Submission.progress_for_student(s)

    # Notifications
    notifications = get_role_notifications(request)

    context = {
        'task_count': tasks.count(),
        'submission_count': submissions.count(),
        'material_count': mats.count(),
        'video_count': vids.count(),
        'progress': progress,
        'notifications': notifications,
    }

    return render(request, 'portal/student/dashboard.html', context)


@login_required
def student_tasks(request):
    if not request.user.is_student: return redirect('post_login_redirect')
    batch = getattr(request.user.student_profile, 'batch', None)
    tasks = Task.objects.filter(batch=batch).select_related('course','batch','created_by')
    subs = Submission.objects.filter(student=request.user)
    submitted_ids = set(subs.values_list('task_id', flat=True))
    return render(request, 'portal/student/tasks.html', {'tasks': tasks, 'submitted_ids': submitted_ids})

@login_required
def student_submit_task(request, task_id):
    if not request.user.is_student: return redirect('post_login_redirect')
    task = get_object_or_404(Task, pk=task_id)
    sub, created = Submission.objects.get_or_create(task=task, student=request.user)
    form = SubmissionForm(request.POST or None, request.FILES or None, instance=sub)
    if request.method == 'POST' and form.is_valid():
        form.save(); messages.success(request, 'Submission saved.'); return redirect('student_tasks')
    return render(request, 'portal/student/form.html', {'form': form, 'title': f'Submit: {task.title}'})

@login_required
def student_materials(request):
    if not request.user.is_student: return redirect('post_login_redirect')
    batch = getattr(request.user.student_profile, 'batch', None)
    mats = Material.objects.filter(batch=batch) | Material.objects.filter(batch__isnull=True, course=batch.course if batch else None)
    return render(request, 'portal/student/materials.html', {'materials': mats})

@login_required
def student_videos(request):
    if not request.user.is_student: return redirect('post_login_redirect')
    batch = getattr(request.user.student_profile, 'batch', None)
    vids = Video.objects.filter(batch=batch) | Video.objects.filter(batch__isnull=True, course=batch.course if batch else None)
    return render(request, 'portal/student/videos.html', {'videos': vids})