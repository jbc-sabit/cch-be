from apps.checker.services import extract_data_from_images
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema, OpenApiExample
from .serializers import ExtractSerializer


@extend_schema(
    summary="Extract information from images",
    description="Extract information from provided images using system and human prompts",
    request=ExtractSerializer,
    responses={
        200: {"type": "object", "properties": {"success": {"type": "boolean"}}},
        400: {"type": "object", "description": "Validation error"},
    },
    examples=[
        OpenApiExample(
            name="Extract Example",
            description="Example request to extract text from images",
            value={
                "image_urls": ["https://example.com/image1.jpg", "https://example.com/image2.jpg"],
                "system_prompt": "You are an expert document analyzer",
                "human_prompt": "Extract all text from these images",
                "document_type": "invoice",
                "model": "gemini-2.5-pro",
            },
            request_only=True,
        ),
        OpenApiExample(
            name="Success Response",
            description="Successful extraction response",
            value=[{"data": "dummy"}],
            response_only=True,
            status_codes=["200"]
        ),
    ]
)
@api_view(['POST'])
def extract(request):
    """
    Extract information from images using provided prompts.
    
    Request body:
    - image_urls: array of URLs
    - system_prompt: string
    - human_prompt: string
    - document_type: string (e.g., invoice, passport, receipt)
    - model: string (e.g., gemini-2.5-pro)
    """
    serializer = ExtractSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    validated_data = serializer.validated_data

    result = extract_data_from_images(
        image_urls=validated_data.get("image_urls"),
        system_prompt=validated_data.get("system_prompt"),
        human_prompt=validated_data.get("human_prompt"),
        document_type=validated_data.get("document_type"),
        model=validated_data.get("model")
    )

    return Response(
        result,
        status=status.HTTP_200_OK
    )
