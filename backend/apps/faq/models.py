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


class Faq(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='faqs',
        db_column='category_id',
    )
    question = models.CharField(
        max_length=300,
        unique=True,
        validators=[
            MinLengthValidator(3),
            MaxLengthValidator(300),
        ],
    )
    answer = models.TextField(
        validators=[
            MinLengthValidator(15),
            MaxLengthValidator(5000),
        ],
    )
    is_published = models.BooleanField(default=True)
    view_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'faqs'
        ordering = ('-updated_at',)
        constraints = [
            UniqueConstraint(
                Lower('question'),
                name='faqs_question_ci_unique',
            ),
            models.CheckConstraint(
                check=models.Q(question__regex=r'^.{3,300}$'),
                name='faqs_question_length',
            ),
            models.CheckConstraint(
                check=models.Q(answer__regex=r'^.{15,5000}$'),
                name='faqs_answer_length',
            ),
            models.CheckConstraint(
                check=models.Q(view_count__gte=0),
                name='faqs_view_count_positive',
            ),
        ]
        indexes = [
            models.Index(
                fields=['category'],
                name='faqs_category_idx',
            ),
            models.Index(
                fields=['-updated_at'],
                name='faqs_published_updated_idx',
                condition=models.Q(is_published=True),
            ),
            models.Index(
                fields=['-view_count'],
                name='faqs_published_views_idx',
                condition=models.Q(is_published=True),
            ),
        ]

    def clean(self):
        super().clean()
        if self.question:
            self.question = ' '.join(self.question.split())
            if len(self.question) < 3:
                raise ValidationError({
                    'question': 'La question doit contenir au moins 3 caractères.',
                })
        if self.answer:
            self.answer = self.answer.strip()
            if not 15 <= len(self.answer) <= 5000:
                raise ValidationError({
                    'answer': 'La réponse doit contenir entre 15 et 5000 caractères.',
                })

    def save(self, *args, **kwargs):
        if self.question:
            self.question = ' '.join(self.question.split())
        if self.answer:
            self.answer = self.answer.strip()
        super().save(*args, **kwargs)

    def increment_view_count(self):
        type(self).objects.filter(pk=self.pk).update(
            view_count=models.F('view_count') + 1
        )
        self.refresh_from_db(fields=['view_count'])

    def __str__(self):
        return self.question


class FaqFeedback(models.Model):
    faq = models.ForeignKey(
        Faq,
        on_delete=models.CASCADE,
        related_name='feedback',
        db_column='faq_id',
    )
    user = models.ForeignKey(
        'authentication.User',
        on_delete=models.CASCADE,
        related_name='faq_feedback',
        db_column='user_id',
    )
    is_helpful = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'faq_feedback'
        ordering = ('-updated_at',)
        constraints = [
            UniqueConstraint(
                fields=['faq', 'user'],
                name='faq_feedback_faq_user_unique',
            ),
        ]
        indexes = [
            models.Index(
                fields=['faq', 'is_helpful'],
                name='faq_feedback_faq_help_idx',
            ),
        ]

    def __str__(self):
        feedback = 'utile' if self.is_helpful else 'inutile'
        return f'{self.user_id} - {self.faq_id}: {feedback}'
