import uuid

from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator, MinLengthValidator
from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower


class Category(models.Model):
    class Icon(models.TextChoices):
        FILE = 'file', 'Fichier'
        CARD = 'card', 'Carte'
        CALENDAR = 'cal', 'Calendrier'
        AWARD = 'award', 'Récompense'
        BUILDING = 'bld', 'Bâtiment'
        GRID = 'grid', 'Grille'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        max_length=80,
        unique=True,
        validators=[
            MinLengthValidator(3),
            MaxLengthValidator(80),
        ],
    )
    icon = models.CharField(
        max_length=10,
        choices=Icon.choices,
        default=Icon.GRID,
    )
    position = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'categories'
        ordering = ('position', 'name')
        constraints = [
            UniqueConstraint(
                Lower('name'),
                name='categories_name_ci_unique',
            ),
            models.CheckConstraint(
                check=models.Q(name__regex=r'^.{3,80}$'),
                name='categories_name_length',
            ),
            models.CheckConstraint(
                check=models.Q(
                    icon__in=['file', 'card', 'cal', 'award', 'bld', 'grid']
                ),
                name='categories_icon_valid',
            ),
            models.CheckConstraint(
                check=models.Q(position__gte=0),
                name='categories_position_positive',
            ),
        ]
        indexes = [
            models.Index(
                fields=['position', 'name'],
                name='categories_position_name_idx',
            ),
        ]

    def clean(self):
        super().clean()
        if self.name:
            self.name = ' '.join(self.name.split())
            if len(self.name) < 3:
                raise ValidationError({
                    'name': 'Le nom de la catégorie doit contenir au moins 3 caractères.',
                })

    def save(self, *args, **kwargs):
        if self.name:
            self.name = ' '.join(self.name.split())
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
