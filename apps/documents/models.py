from django.db import models
from django.conf import settings
import uuid
import os


def document_upload_path(instance, filename):
    """
    Generate upload path for documents.
    Format: documents/{user_id}/{uuid}_{filename}
    """
    ext = filename.split('.')[-1]
    new_filename = f"{uuid.uuid4()}_{filename}"
    return os.path.join('documents', str(instance.uploaded_by.id), new_filename)


class Document(models.Model):
    """
    Model to store uploaded documents.
    """
    STATUS_CHOICES = [
        ('UPLOADED', 'Uploaded'),
        ('PROCESSING', 'Processing'),
        ('VERIFIED', 'Verified'),
        ('FAILED', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    file = models.FileField(upload_to=document_upload_path)
    original_filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=50)
    file_size = models.IntegerField(help_text='File size in bytes')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='UPLOADED')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'documents'
        verbose_name = 'Document'
        verbose_name_plural = 'Documents'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.original_filename} - {self.status}"


class DocumentData(models.Model):
    """
    Model to store extracted data from Document AI.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.OneToOneField(
        Document,
        on_delete=models.CASCADE,
        related_name='extracted_data'
    )
    raw_text = models.TextField(blank=True)
    entities = models.JSONField(default=dict, help_text='Extracted entities from Document AI')
    confidence_score = models.FloatField(default=0.0, help_text='Overall confidence score')
    extracted_fields = models.JSONField(default=dict, help_text='Key-value pairs extracted from document')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'document_data'
        verbose_name = 'Document Data'
        verbose_name_plural = 'Document Data'
    
    def __str__(self):
        return f"Data for {self.document.original_filename}"


class VerificationResult(models.Model):
    """
    Model to store document verification results.
    """
    VERIFICATION_TYPES = [
        ('ID_CHECK', 'ID Verification'),
        ('FORM_VALIDATION', 'Form Validation'),
        ('INVOICE_CHECK', 'Invoice Verification'),
        ('GENERAL', 'General Verification'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name='verification_results'
    )
    verification_type = models.CharField(max_length=50, choices=VERIFICATION_TYPES)
    is_verified = models.BooleanField(default=False)
    confidence_score = models.FloatField(default=0.0)
    verification_details = models.JSONField(default=dict, help_text='Detailed verification information')
    verified_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'verification_results'
        verbose_name = 'Verification Result'
        verbose_name_plural = 'Verification Results'
        ordering = ['-verified_at']
    
    def __str__(self):
        return f"{self.verification_type} - {'Verified' if self.is_verified else 'Not Verified'}"
