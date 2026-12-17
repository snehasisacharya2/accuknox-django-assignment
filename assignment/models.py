from django.db import models


class Sample(models.Model):
    label = models.CharField(max_length=100)


class AuditEntry(models.Model):
    sample = models.ForeignKey(Sample, on_delete=models.CASCADE)
