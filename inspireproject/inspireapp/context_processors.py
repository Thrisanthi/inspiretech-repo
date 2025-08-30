from .models import Notification

def role_based_notifications(request):
    if not request.user.is_authenticated:
        return {"notifications": []}

    role = getattr(request.user, "role", None)  # assuming you have role field
    if role:
        notifications = Notification.objects.filter(role=role).order_by("-created_at")[:5]
    else:
        notifications = []

    return {"notifications": notifications}
