from django.utils import timezone
from .models import TrainerAttendance, StudentAttendance

class AttendanceAutoMarkMiddleware:
    '\"\"\"Marks attendance on first request after login, once per day per user.\"\"\"'
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            today = timezone.localdate()
            if user.is_trainer:
                TrainerAttendance.objects.get_or_create(trainer=user, date=today, defaults={'present': True})
            elif user.is_student:
                StudentAttendance.objects.get_or_create(student=user, date=today, defaults={'present': True})
        return response