import uuid

from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator
from django.db import models


class Conversation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        'authentication.User',
        on_delete=models.CASCADE,
        related_name='conversations',
        db_column='user_id',
    )
    title = models.CharField(
        max_length=80,
        validators=[MaxLengthValidator(80)],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'conversations'
        ordering = ('-updated_at',)
        indexes = [
            models.Index(
                fields=['user', '-updated_at'],
                name='conversations_user_updated_idx',
            ),
        ]

    def clean(self):
        super().clean()
        if self.title:
            self.title = ' '.join(self.title.split())
            if not self.title:
                raise ValidationError({
                    'title': 'Le titre de la conversation ne peut pas etre vide.',
                })

    def save(self, *args, **kwargs):
        if self.title:
            self.title = ' '.join(self.title.split())
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
