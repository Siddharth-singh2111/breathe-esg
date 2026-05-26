from django.db import models
from django.contrib.auth.models import User

class Tenant(models.Model):
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class TenantAwareModel(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    class Meta:
        abstract = True

class IngestionJob(TenantAwareModel):
    SOURCE_CHOICES = [
        ('SAP_CSV', 'SAP ALV Export (CSV)'),
        ('UTILITY_CSV', 'Utility Portal Export (CSV)'),
        ('NAVAN_API', 'Navan Travel Webhook (JSON)'),
    ]
    source_type = models.CharField(max_length=50, choices=SOURCE_CHOICES)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.source_type} - {self.started_at.strftime('%Y-%m-%d')}"

class EmissionRecord(TenantAwareModel):
    STATUS_CHOICES = [
        ('PENDING', 'Pending Review'),
        ('FLAGGED', 'Flagged / Suspicious'),
        ('APPROVED', 'Approved by Analyst'),
        ('LOCKED', 'Locked for Audit'),
    ]
    SCOPE_CHOICES = [
        ('SCOPE_1', 'Scope 1: Direct Emissions'),
        ('SCOPE_2', 'Scope 2: Purchased Electricity'),
        ('SCOPE_3', 'Scope 3: Indirect/Value Chain'),
    ]

    job = models.ForeignKey(IngestionJob, on_delete=models.CASCADE, related_name='records')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    scope_category = models.CharField(max_length=50, choices=SCOPE_CHOICES)
    
    raw_payload = models.JSONField(help_text="The exact raw row or object ingested")
    
    activity_date = models.DateField(help_text="Service End Date or Booking Date")
    facility_or_location = models.CharField(max_length=255, null=True, blank=True)
    normalized_quantity = models.FloatField(null=True, blank=True)
    normalized_unit = models.CharField(max_length=50, null=True, blank=True)
    metric_tons_co2e = models.FloatField(null=True, blank=True)

class AuditLog(TenantAwareModel):
    record = models.ForeignKey(EmissionRecord, on_delete=models.CASCADE, related_name='audit_logs')
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    previous_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    notes = models.TextField(blank=True)