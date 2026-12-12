from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .models import Animal, AuditLog

@receiver(pre_save, sender=Animal)
def track_animal_status_change(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old_instance = Animal.objects.get(pk=instance.pk)
        if old_instance.status != instance.status:
            instance._old_status = old_instance.status
    except Animal.DoesNotExist:
        pass

@receiver(post_save, sender=Animal)
def log_animal_status_change(sender, instance, created, **kwargs):
    if created:
        AuditLog.objects.create(
            user=None,
            action=f"Создано животное: {instance.name}",
            object_type="Animal",
            object_id=instance.pk
        )
    elif hasattr(instance, '_old_status'):
        AuditLog.objects.create(
            user=None,
            action=f"Статус изменён: {instance._old_status} -> {instance.status}",
            object_type="Animal",
            object_id=instance.pk
        )