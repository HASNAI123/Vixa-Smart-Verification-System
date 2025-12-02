from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.utils import timezone
from django.shortcuts import get_object_or_404
import logging

from .models import Document, DocumentData, VerificationResult
from .serializers import (
    DocumentUploadSerializer,
    DocumentSerializer,
    DocumentListSerializer,
    DocumentDataSerializer,
    VerificationResultSerializer
)
from .services import DocumentAIService, get_mime_type

logger = logging.getLogger(__name__)


class DocumentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for document management and processing.
    
    Endpoints:
    - POST /api/documents/upload/ - Upload a document
    - GET /api/documents/ - List all documents
    - GET /api/documents/{id}/ - Get document details
    - POST /api/documents/{id}/process/ - Process document with Document AI
    - GET /api/documents/{id}/extracted-data/ - Get extracted data
    - GET /api/documents/{id}/verification/ - Get verification results
    - DELETE /api/documents/{id}/ - Delete document
    """
    queryset = Document.objects.all()
    parser_classes = (MultiPartParser, FormParser)
    
    def get_serializer_class(self):
        if self.action == 'upload':
            return DocumentUploadSerializer
        elif self.action == 'list':
            return DocumentListSerializer
        return DocumentSerializer
    
    def get_queryset(self):
        """
        Filter documents by current user.
        """
        queryset = Document.objects.filter(uploaded_by=self.request.user)
        
        # Filter by status
        status_param = self.request.query_params.get('status', None)
        if status_param:
            queryset = queryset.filter(status=status_param.upper())
        
        # Filter by file type
        file_type = self.request.query_params.get('file_type', None)
        if file_type:
            queryset = queryset.filter(file_type=file_type.lower())
        
        # Search by filename
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(original_filename__icontains=search)
        
        return queryset.select_related('uploaded_by').prefetch_related('verification_results')
    
    @action(detail=False, methods=['post'], url_path='upload')
    def upload(self, request):
        """
        Upload a document file.
        """
        serializer = DocumentUploadSerializer(data=request.data, context={'request': request})
        
        if serializer.is_valid():
            document = serializer.save()
            
            # Automatically trigger processing
            self._process_document_async(document)
            
            return Response({
                'id': str(document.id),
                'message': 'Document uploaded successfully',
                'status': document.status,
                'original_filename': document.original_filename,
                'uploaded_at': document.uploaded_at
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], url_path='process')
    def process(self, request, pk=None):
        """
        Manually trigger document processing with Document AI.
        """
        document = self.get_object()
        
        if document.status == 'PROCESSING':
            return Response({
                'message': 'Document is already being processed'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update status to processing
        document.status = 'PROCESSING'
        document.save()
        
        # Process the document
        result = self._process_document_sync(document)
        
        if result['success']:
            return Response({
                'message': 'Document processed successfully',
                'status': document.status,
                'confidence_score': result.get('confidence_score', 0.0)
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'message': 'Document processing failed',
                'error': result.get('error', 'Unknown error')
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['get'], url_path='extracted-data')
    def extracted_data(self, request, pk=None):
        """
        Get extracted data from Document AI.
        """
        document = self.get_object()
        
        try:
            document_data = document.extracted_data
            serializer = DocumentDataSerializer(document_data)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except DocumentData.DoesNotExist:
            return Response({
                'message': 'No extracted data available. Please process the document first.'
            }, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['get'], url_path='verification')
    def verification(self, request, pk=None):
        """
        Get verification results for the document.
        """
        document = self.get_object()
        verification_results = document.verification_results.all()
        
        if not verification_results.exists():
            return Response({
                'message': 'No verification results available. Please process the document first.'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = VerificationResultSerializer(verification_results, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def _process_document_async(self, document):
        """
        Trigger asynchronous document processing.
        For now, this calls the sync method. In production, use Celery or similar.
        """
        # TODO: Implement with Celery for production
        self._process_document_sync(document)
    
    def _process_document_sync(self, document):
        """
        Process document synchronously with Document AI.
        """
        try:
            # Update status
            document.status = 'PROCESSING'
            document.save()
            
            # Initialize Document AI service
            doc_ai_service = DocumentAIService()
            
            # Get file path and MIME type
            file_path = document.file.path
            mime_type = get_mime_type(document.file_type)
            
            # Process the document
            result = doc_ai_service.process_document(file_path, mime_type)
            
            if result['success']:
                # Save extracted data
                document_data, created = DocumentData.objects.update_or_create(
                    document=document,
                    defaults={
                        'raw_text': result.get('raw_text', ''),
                        'entities': result.get('entities', []),
                        'extracted_fields': result.get('extracted_fields', {}),
                        'confidence_score': result.get('confidence_score', 0.0)
                    }
                )
                
                # Run verification
                verification_result = doc_ai_service.verify_document(result)
                
                # Save verification result
                VerificationResult.objects.create(
                    document=document,
                    verification_type=verification_result['verification_type'],
                    is_verified=verification_result['is_verified'],
                    confidence_score=verification_result['confidence_score'],
                    verification_details=verification_result['verification_details']
                )
                
                # Update document status
                document.status = 'VERIFIED' if verification_result['is_verified'] else 'FAILED'
                document.processed_at = timezone.now()
                document.save()
                
                logger.info(f"Successfully processed document {document.id}")
                return {'success': True, 'confidence_score': result.get('confidence_score', 0.0)}
            else:
                # Processing failed
                document.status = 'FAILED'
                document.processed_at = timezone.now()
                document.save()
                
                logger.error(f"Failed to process document {document.id}: {result.get('error')}")
                return {'success': False, 'error': result.get('error', 'Unknown error')}
        
        except Exception as e:
            document.status = 'FAILED'
            document.processed_at = timezone.now()
            document.save()
            
            logger.error(f"Exception processing document {document.id}: {str(e)}")
            return {'success': False, 'error': str(e)}
