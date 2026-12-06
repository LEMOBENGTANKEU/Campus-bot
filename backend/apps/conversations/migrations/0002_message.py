import uuid

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ('conversations', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Message',
            fields=[
                (
                    'id',
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                (
                    'role',
                    models.CharField(
                        choices=[
                            ('user', 'Utilisateur'),
                            ('assistant', 'Assistant'),
                        ],
                        max_length=9,
                    ),
                ),
                ('content', models.TextField()),
                (
                    'answer_status',
                    models.CharField(
                        blank=True,
                        choices=[
                            ('answered', 'Répondu'),
                            ('no_answer', 'Sans réponse'),
                        ],
                        max_length=9,
                        null=True,
                    ),
                ),
                (
                    'generation_mode',
                    models.CharField(
                        blank=True,
                        choices=[
                            ('llm', 'LLM'),
                            ('faq_fallback', 'Repli FAQ'),
                        ],
                        max_length=12,
                        null=True,
                    ),
                ),
                (
                    'model',
                    models.CharField(blank=True, max_length=60, null=True),
                ),
                (
                    'latency_ms',
                    models.PositiveIntegerField(blank=True, null=True),
                ),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                (
                    'conversation',
                    models.ForeignKey(
                        db_column='conversation_id',
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='messages',
                        to='conversations.conversation',
                    ),
                ),
            ],
            options={
                'db_table': 'messages',
                'ordering': ('created_at',),
            },
        ),
        migrations.AddConstraint(
            model_name='message',
            constraint=models.CheckConstraint(
                check=models.Q(('role__in', ['user', 'assistant'])),
                name='messages_role_valid',
            ),
        ),
        migrations.AddConstraint(
            model_name='message',
            constraint=models.CheckConstraint(
                check=models.Q(('content__regex', '^.+$')),
                name='messages_content_not_empty',
            ),
        ),
        migrations.AddConstraint(
            model_name='message',
            constraint=models.CheckConstraint(
                check=(
                    models.Q(
                        ('role', 'user'),
                        ('answer_status__isnull', True),
                        ('generation_mode__isnull', True),
                        ('model__isnull', True),
                        ('latency_ms__isnull', True),
                    )
                    | (
                        models.Q(('role', 'assistant'))
                        & models.Q(
                            ('answer_status__in', ['answered', 'no_answer'])
                        )
                        & (
                            (
                                models.Q(('answer_status', 'answered'))
                                & models.Q(
                                    (
                                        'generation_mode__in',
                                        ['llm', 'faq_fallback'],
                                    )
                                )
                            )
                            | (
                                models.Q(('answer_status', 'no_answer'))
                                & models.Q(
                                    ('generation_mode__isnull', True)
                                )
                            )
                        )
                    )
                ),
                name='messages_role_fields_check',
            ),
        ),
        migrations.AddConstraint(
            model_name='message',
            constraint=models.CheckConstraint(
                check=(
                    ~models.Q(('role', 'user'))
                    | models.Q(('content__regex', '^.{1,1000}$'))
                ),
                name='messages_user_content_length',
            ),
        ),
        migrations.AddConstraint(
            model_name='message',
            constraint=models.CheckConstraint(
                check=(
                    models.Q(('latency_ms__isnull', True))
                    | models.Q(('latency_ms__gte', 0))
                ),
                name='messages_latency_positive',
            ),
        ),
        migrations.AddIndex(
            model_name='message',
            index=models.Index(
                fields=['conversation', 'created_at'],
                name='messages_conversation_created_idx',
            ),
        ),
        migrations.AddIndex(
            model_name='message',
            index=models.Index(
                fields=['created_at'],
                name='messages_user_created_idx',
                condition=models.Q(('role', 'user')),
            ),
        ),
        migrations.AddIndex(
            model_name='message',
            index=models.Index(
                fields=['created_at', 'answer_status'],
                name='messages_assistant_status_idx',
                condition=models.Q(('role', 'assistant')),
            ),
        ),
    ]
