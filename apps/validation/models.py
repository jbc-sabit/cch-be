from django.db import models
from shared.models import BaseModel

class ValidationDocument(BaseModel):
    document_type = models.TextField()
    document_url= models.TextField()
    document_title= models.TextField()

# Create your models here.
class ValidationRules(BaseModel):
    class RuleNames(models.TextChoices):
        REQUIRED= "required", "required",
        MATCH="match", "match",
        COLOR_MATCH="color_match", "color_match",

    field_name = models.TextField(max_length=50)
    validation_document= models.ForeignKey(to=ValidationDocument,on_delete=models.CASCADE) 

     # rules = 
     # [
     #   {
     #       'rule_name': 'required'
     #   },
     #   {
     #       'rule_name': 'match',
     #       'value': '10002'
     #   },
     #   {
     #      'rule_name': 'overwrite'
     #   },
     #   {
     #      'rule_name': 'color_match',
     #      'value': 'black'
     #   }
     #]
    rules = models.JSONField(default=list)

    class Meta(BaseModel.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["validation_document_id", "field_name"],
                name="unique_document_field",
            )
        ]
