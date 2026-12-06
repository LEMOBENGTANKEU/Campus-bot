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


class Message(models.Model):
    class Role(models.TextChoices):
        USER = 'user', 'Utilisateur'
        ASSISTANT = 'assistant', 'Assistant'

    class AnswerStatus(models.TextChoices):
        ANSWERED = 'answered', 'Répondu'
        NO_ANSWER = 'no_answer', 'Sans réponse'

    class GenerationMode(models.TextChoices):
        LLM = 'llm', 'LLM'
        FAQ_FALLBACK = 'faq_fallback', 'Repli FAQ'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages',
        db_column='conversation_id',
    )
    role = models.CharField(
        max_length=9,
        choices=Role.choices,
    )
    content = models.TextField()
    answer_status = models.CharField(
        max_length=9,
        choices=AnswerStatus.choices,
        blank=True,
        null=True,
    )
    generation_mode = models.CharField(
        max_length=12,
        choices=GenerationMode.choices,
        blank=True,
        null=True,
    )
    model = models.CharField(max_length=60, blank=True, null=True)
    latency_ms = models.PositiveIntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'messages'
        ordering = ('created_at',)
        constraints = [
            models.CheckConstraint(
                check=models.Q(role__in=['user', 'assistant']),
                name='messages_role_valid',
            ),
            models.CheckConstraint(
                check=models.Q(content__regex=r'^.+$'),
                name='messages_content_not_empty',
            ),
            models.CheckConstraint(
                check=(
                    models.Q(
                        role='user',
                        answer_status__isnull=True,
                        generation_mode__isnull=True,
                        model__isnull=True,
                        latency_ms__isnull=True,
                    )
                    | (
                        models.Q(role='assistant')
                        & models.Q(answer_status__in=['answered', 'no_answer'])
                        & (
                            (
                                models.Q(answer_status='answered')
                                & models.Q(
                                    generation_mode__in=['llm', 'faq_fallback']
                                )
                            )
                            | (
                                models.Q(answer_status='no_answer')
                                & models.Q(generation_mode__isnull=True)
                            )
                        )
                    )
                ),
                name='messages_role_fields_check',
            ),
            models.CheckConstraint(
                check=(
                    ~models.Q(role='user')
                    | models.Q(content__regex=r'^.{1,1000}$')
                ),
                name='messages_user_content_length',
            ),
            models.CheckConstraint(
                check=(
                    models.Q(latency_ms__isnull=True)
                    | models.Q(latency_ms__gte=0)
                ),
                name='messages_latency_positive',
            ),
        ]
        indexes = [
            models.Index(
                fields=['conversation', 'created_at'],
                name='messages_conversation_created_idx',
            ),
            models.Index(
                fields=['created_at'],
                name='messages_user_created_idx',
                condition=models.Q(role='user'),
            ),
            models.Index(
                fields=['created_at', 'answer_status'],
                name='messages_assistant_status_idx',
                condition=models.Q(role='assistant'),
            ),
        ]

    def clean(self):
        super().clean()

        if self.role == self.Role.USER:
            self.content = self.content.strip()
            if not self.content:
                raise ValidationError({
                    'content': 'Le contenu du message ne peut pas etre vide.',
                })
            if len(self.content) > 1000:
                raise ValidationError({
                    'content': 'Un message utilisateur ne peut pas depasser 1000 caracteres.',
                })
            if any(
                value is not None
                for value in (
                    self.answer_status,
                    self.generation_mode,
                    self.model,
                    self.latency_ms,
                )
            ):
                raise ValidationError(
                    'Les champs de reponse sont reserves aux messages assistant.'
                )

        if self.role == self.Role.ASSISTANT:
            if self.answer_status not in (
                self.AnswerStatus.ANSWERED,
                self.AnswerStatus.NO_ANSWER,
            ):
                raise ValidationError({
                    'answer_status':
                        'Un message assistant doit avoir un statut de reponse.',
                })
            if self.answer_status == self.AnswerStatus.ANSWERED:
                if self.generation_mode not in (
                    self.GenerationMode.LLM,
                    self.GenerationMode.FAQ_FALLBACK,
                ):
                    raise ValidationError({
                        'generation_mode':
                            'Un message avec reponse doit avoir un mode de generation.',
                    })
            elif self.generation_mode is not None:
                raise ValidationError({
                    'generation_mode':
                        'Le mode de generation doit etre nul sans reponse.',
                })

        if not self.content or not self.content.strip():
            raise ValidationError({
                'content': 'Le contenu du message ne peut pas etre vide.',
            })

        if self.latency_ms is not None and self.latency_ms < 0:
            raise ValidationError({
                'latency_ms': 'La latence ne peut pas etre negative.',
            })

    def save(self, *args, **kwargs):
        if self.role == self.Role.USER and self.content:
            self.content = self.content.strip()
        super().save(*args, **kwargs)

        Conversation.objects.filter(pk=self.conversation_id).update(
            updated_at=self.created_at
        )
        self.conversation.updated_at = self.created_at

    def __str__(self):
        return f'{self.role}: {self.content[:50]}'
