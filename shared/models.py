from typing import TYPE_CHECKING
from django.db import models

from django.db import models

class _TimeStampMixin(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True

class _SoftDeleteMixin(models.Model):
    is_deleted = models.BooleanField(default=False)

    def soft_delete(self):
        self.is_deleted = True
        self.save()

    class Meta:
        abstract = True


class BaseModel(_TimeStampMixin,_SoftDeleteMixin):
    if TYPE_CHECKING:
        id: int

    class Meta(_TimeStampMixin.Meta,_SoftDeleteMixin.Meta):
        abstract = True
