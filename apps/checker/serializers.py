from rest_framework import serializers


class ExtractSerializer(serializers.Serializer):
    image_urls = serializers.ListField(
        child=serializers.URLField(),
        required=True,
        help_text="Array of image URLs to process"
    )
    system_prompt = serializers.CharField(
        required=True,
        help_text="System prompt for the extraction process"
    )
    human_prompt = serializers.CharField(
        required=True,
        help_text="Human prompt for the extraction process"
    )
    document_type = serializers.CharField(
        required=True,
        help_text="Type of document being processed (e.g., invoice, passport, receipt)"
    )
    model = serializers.CharField(
        required=True,
        help_text="Model name to use for extraction (e.g., gemini-2.5-pro)"
    )
    model = serializers.CharField(required=True,help_text="Model name")
