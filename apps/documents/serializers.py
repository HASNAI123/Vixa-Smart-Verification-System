from rest_framework import serializers
from .models import Document, DocumentData, VerificationResult
from django.conf import settings


class DocumentUploadSerializer(serializers.ModelSerializer):
    """
    Serializer for document upload.
    """
    file = serializers.FileField()
    
    class Meta:
        model = Document
        fields = ('file',)
    
    def validate_file(self, value):
        # Validate file size
        if value.size > settings.MAX_UPLOAD_SIZE:
            raise serializers.ValidationError(
                f"File size exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE / (1024*1024)}MB"
            )
        
        # Validate file type
        file_extension = value.name.split('.')[-1].lower()
        if file_extension not in settings.ALLOWED_FILE_TYPES:
            raise serializers.ValidationError(
                f"File type '.{file_extension}' is not allowed. Allowed types: {', '.join(settings.ALLOWED_FILE_TYPES)}"
            )
        
        return value
    
    def create(self, validated_data):
        file = validated_data['file']
        document = Document.objects.create(
            uploaded_by=self.context['request'].user,
            file=file,
            original_filename=file.name,
            file_type=file.name.split('.')[-1].lower(),
            file_size=file.size,
            status='UPLOADED'
        )
        return document


class DocumentDataSerializer(serializers.ModelSerializer):
    """
    Serializer for document extracted data.
    """
    class Meta:
        model = DocumentData
        fields = ('id', 'raw_text', 'entities', 'confidence_score', 'extracted_fields', 'created_at')
        read_only_fields = ('id', 'created_at')


class VerificationResultSerializer(serializers.ModelSerializer):
    """
    Serializer for verification results.
    """
    class Meta:
        model = VerificationResult
        fields = ('id', 'verification_type', 'is_verified', 'confidence_score', 'verification_details', 'verified_at')
        read_only_fields = ('id', 'verified_at')


class DocumentListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for document list view.
    """
    uploaded_by_username = serializers.CharField(source='uploaded_by.username', read_only=True)
    
    class Meta:
        model = Document
        fields = ('id', 'original_filename', 'file_type', 'file_size', 'status', 'uploaded_at', 'uploaded_by_username')
        read_only_fields = fields


class DocumentSerializer(serializers.ModelSerializer):
    """
    Full document serializer with related data.
    """
    uploaded_by_username = serializers.CharField(source='uploaded_by.username', read_only=True)
    uploaded_by_email = serializers.CharField(source='uploaded_by.email', read_only=True)
    extracted_data = DocumentDataSerializer(read_only=True)
    verification_results = VerificationResultSerializer(many=True, read_only=True)
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Document
        fields = (
            'id', 'original_filename', 'file_type', 'file_size', 'status',
            'uploaded_at', 'processed_at', 'uploaded_by_username', 'uploaded_by_email',
            'file_url', 'extracted_data', 'verification_results'
        )
        read_only_fields = fields
    
    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and hasattr(obj.file, 'url'):
            if request:
                return request.build_absolute_uri(obj.file.url)
            return obj.file.url
        return None
