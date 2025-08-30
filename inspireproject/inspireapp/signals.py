from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser, TrainerProfile, StudentProfile

@receiver(post_save, sender=CustomUser)
def create_profiles(sender, instance, created, **kwargs):
    if created:
        if instance.role == 'TRAINER':
            TrainerProfile.objects.create(user=instance)
        elif instance.role == 'STUDENT':
            StudentProfile.objects.create(user=instance)