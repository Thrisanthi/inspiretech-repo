from .models import Notification

def get_role_notifications(request):
    user = request.user
    if user.is_admin:
        return Notification.objects.filter(role='admin').order_by('-created_at')
    elif user.role == 'TRAINER':
        return Notification.objects.filter(role='trainer').order_by('-created_at')
    elif user.role == 'STUDENT':
        return Notification.objects.filter(role='student').order_by('-created_at')
    return Notification.objects.none()
