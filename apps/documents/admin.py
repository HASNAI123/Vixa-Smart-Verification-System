from django.contrib import admin
from .models import Document, DocumentData, VerificationResult


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    """
    Admin configuration for Document model.
    """
    list_display = ('original_filename', 'uploaded_by', 'file_type', 'status', 'uploaded_at')
    list_filter = ('status', 'file_type', 'uploaded_at')
    search_fields = ('original_filename', 'uploaded_by__username', 'uploaded_by__email')
    readonly_fields = ('id', 'uploaded_at', 'processed_at')
    ordering = ('-uploaded_at',)
    
    fieldsets = (
        ('Document Info', {
            'fields': ('id', 'uploaded_by', 'file', 'original_filename', 'file_type', 'file_size')
        }),
        ('Status', {
            'fields': ('status', 'uploaded_at', 'processed_at')
        }),
    )


@admin.register(DocumentData)
class DocumentDataAdmin(admin.ModelAdmin):
    """
    Admin configuration for DocumentData model.
    """
    list_display = ('document', 'confidence_score', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('document__original_filename', 'raw_text')
    readonly_fields = ('id', 'created_at')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Document Reference', {
            'fields': ('id', 'document')
        }),
        ('Extracted Data', {
            'fields': ('raw_text', 'entities', 'extracted_fields', 'confidence_score')
        }),
        ('Metadata', {
            'fields': ('created_at',)
        }),
    )


@admin.register(VerificationResult)
class VerificationResultAdmin(admin.ModelAdmin):
    """
    Admin configuration for VerificationResult model.
    """
    list_display = ('document', 'verification_type', 'is_verified', 'confidence_score', 'verified_at')
    list_filter = ('verification_type', 'is_verified', 'verified_at')
    search_fields = ('document__original_filename',)
    readonly_fields = ('id', 'verified_at')
    ordering = ('-verified_at',)
    
    fieldsets = (
        ('Verification Info', {
            'fields': ('id', 'document', 'verification_type')
        }),
        ('Results', {
            'fields': ('is_verified', 'confidence_score', 'verification_details')
        }),
        ('Metadata', {
            'fields': ('verified_at',)
        }),
    )
