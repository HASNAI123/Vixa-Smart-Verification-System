from google.cloud import documentai_v1 as documentai
from google.api_core.client_options import ClientOptions
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class DocumentAIService:
    """
    Service class for Google Document AI integration.
    """
    
    def __init__(self):
        self.project_id = settings.GOOGLE_CLOUD_PROJECT_ID
        self.location = settings.DOCUMENT_AI_LOCATION
        self.processor_id = settings.DOCUMENT_AI_PROCESSOR_ID
        
        # Initialize Document AI client
        if self.project_id and self.processor_id:
            opts = ClientOptions(api_endpoint=f"{self.location}-documentai.googleapis.com")
            self.client = documentai.DocumentProcessorServiceClient(client_options=opts)
            self.processor_name = self.client.processor_path(
                self.project_id, self.location, self.processor_id
            )
        else:
            self.client = None
            logger.warning("Google Document AI credentials not configured")
    
    def process_document(self, file_path, mime_type):
        """
        Process a document using Google Document AI.
        
        Args:
            file_path: Path to the document file
            mime_type: MIME type of the document
        
        Returns:
            dict: Processed document data including text, entities, and confidence
        """
        if not self.client:
            logger.error("Document AI client not initialized")
            return {
                'success': False,
                'error': 'Document AI not configured. Please set up Google Cloud credentials.'
            }
        
        try:
            # Read the file
            with open(file_path, 'rb') as document_file:
                document_content = document_file.read()
            
            # Configure the process request
            raw_document = documentai.RawDocument(
                content=document_content,
                mime_type=mime_type
            )
            
            request = documentai.ProcessRequest(
                name=self.processor_name,
                raw_document=raw_document
            )
            
            # Process the document
            result = self.client.process_document(request=request)
            document = result.document
            
            # Extract data
            extracted_data = {
                'success': True,
                'raw_text': document.text,
                'entities': self.extract_entities(document),
                'extracted_fields': self.extract_fields(document),
                'confidence_score': self.calculate_confidence(document),
                'pages': len(document.pages) if document.pages else 0
            }
            
            logger.info(f"Successfully processed document with {extracted_data['pages']} pages")
            return extracted_data
            
        except Exception as e:
            logger.error(f"Error processing document: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def extract_entities(self, document):
        """
        Extract entities from the processed document.
        
        Args:
            document: Processed document from Document AI
        
        Returns:
            list: List of extracted entities
        """
        entities = []
        
        if hasattr(document, 'entities') and document.entities:
            for entity in document.entities:
                entity_data = {
                    'type': entity.type_,
                    'mention_text': entity.mention_text if hasattr(entity, 'mention_text') else '',
                    'confidence': entity.confidence if hasattr(entity, 'confidence') else 0.0,
                }
                
                # Add normalized value if available
                if hasattr(entity, 'normalized_value') and entity.normalized_value:
                    entity_data['normalized_value'] = entity.normalized_value.text
                
                entities.append(entity_data)
        
        return entities
    
    def extract_fields(self, document):
        """
        Extract key-value pairs from the document.
        
        Args:
            document: Processed document from Document AI
        
        Returns:
            dict: Dictionary of extracted fields
        """
        fields = {}
        
        # Extract from form fields if available
        if hasattr(document, 'pages') and document.pages:
            for page in document.pages:
                if hasattr(page, 'form_fields') and page.form_fields:
                    for field in page.form_fields:
                        field_name = self._get_text(field.field_name, document.text) if hasattr(field, 'field_name') else ''
                        field_value = self._get_text(field.field_value, document.text) if hasattr(field, 'field_value') else ''
                        
                        if field_name and field_value:
                            fields[field_name.strip()] = field_value.strip()
        
        return fields
    
    def _get_text(self, layout, full_text):
        """
        Extract text from a layout object.
        
        Args:
            layout: Layout object from Document AI
            full_text: Full document text
        
        Returns:
            str: Extracted text
        """
        if not layout or not hasattr(layout, 'text_anchor'):
            return ''
        
        text_anchor = layout.text_anchor
        if not text_anchor or not hasattr(text_anchor, 'text_segments'):
            return ''
        
        text = ''
        for segment in text_anchor.text_segments:
            start_index = int(segment.start_index) if hasattr(segment, 'start_index') else 0
            end_index = int(segment.end_index) if hasattr(segment, 'end_index') else 0
            text += full_text[start_index:end_index]
        
        return text
    
    def calculate_confidence(self, document):
        """
        Calculate overall confidence score for the document.
        
        Args:
            document: Processed document from Document AI
        
        Returns:
            float: Average confidence score
        """
        confidences = []
        
        # Get confidence from entities
        if hasattr(document, 'entities') and document.entities:
            for entity in document.entities:
                if hasattr(entity, 'confidence'):
                    confidences.append(entity.confidence)
        
        # Get confidence from pages
        if hasattr(document, 'pages') and document.pages:
            for page in document.pages:
                if hasattr(page, 'form_fields') and page.form_fields:
                    for field in page.form_fields:
                        if hasattr(field, 'field_name') and hasattr(field.field_name, 'confidence'):
                            confidences.append(field.field_name.confidence)
                        if hasattr(field, 'field_value') and hasattr(field.field_value, 'confidence'):
                            confidences.append(field.field_value.confidence)
        
        # Calculate average
        if confidences:
            return sum(confidences) / len(confidences)
        
        return 0.0
    
    def verify_document(self, document_data):
        """
        Run verification logic on extracted document data.
        
        Args:
            document_data: Extracted data from Document AI
        
        Returns:
            dict: Verification results
        """
        verification_results = {
            'is_verified': False,
            'verification_type': 'GENERAL',
            'confidence_score': document_data.get('confidence_score', 0.0),
            'verification_details': {}
        }
        
        # Basic verification: Check if we have extracted text
        if document_data.get('raw_text'):
            verification_results['verification_details']['has_text'] = True
        else:
            verification_results['verification_details']['has_text'] = False
        
        # Check if we have entities
        entities = document_data.get('entities', [])
        verification_results['verification_details']['entity_count'] = len(entities)
        
        # Check if we have extracted fields
        fields = document_data.get('extracted_fields', {})
        verification_results['verification_details']['field_count'] = len(fields)
        
        # Simple verification logic: Document is verified if confidence > 0.7 and has text
        confidence = document_data.get('confidence_score', 0.0)
        has_text = verification_results['verification_details']['has_text']
        
        if confidence > 0.7 and has_text:
            verification_results['is_verified'] = True
        
        verification_results['verification_details']['threshold_met'] = confidence > 0.7
        
        return verification_results


def get_mime_type(file_extension):
    """
    Get MIME type from file extension.
    
    Args:
        file_extension: File extension (e.g., 'pdf', 'png')
    
    Returns:
        str: MIME type
    """
    mime_types = {
        'pdf': 'application/pdf',
        'png': 'image/png',
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'tiff': 'image/tiff',
        'tif': 'image/tiff',
    }
    
    return mime_types.get(file_extension.lower(), 'application/octet-stream')
