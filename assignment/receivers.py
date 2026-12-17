from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import AuditEntry, Sample


@receiver(post_save, sender=Sample, dispatch_uid="assignment.audit_sample_creation")
def audit_sample_creation(sender, instance, created, raw, using, **kwargs):
    if created and not raw:
        AuditEntry.objects.using(using).create(sample=instance)
