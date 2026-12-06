import uuid

import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('faq', '0003_faqfeedback'),
    ]

    operations = [
        migrations.CreateModel(
            name='AcademicEvent',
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
                    'title',
                    models.CharField(
                        max_length=150,
                        validators=[
                            django.core.validators.MinLengthValidator(3),
                            django.core.validators.MaxLengthValidator(150),
                        ],
                    ),
                ),
                ('start_date', models.DateField()),
                ('end_date', models.DateField(blank=True, null=True)),
                (
                    'icon',
                    models.CharField(
                        choices=[
                            ('file', 'Fichier'),
                            ('card', 'Carte'),
                            ('cal', 'Calendrier'),
                            ('award', 'Récompense'),
                            ('bld', 'Bâtiment'),
                            ('grid', 'Grille'),
                        ],
                        default='cal',
                        max_length=10,
                    ),
                ),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'db_table': 'academic_events',
                'ordering': ('start_date', 'title'),
            },
        ),
        migrations.AddConstraint(
            model_name='academicevent',
            constraint=models.CheckConstraint(
                check=models.Q(
                    ('title__regex', '^.{3,150}$'),
                ),
                name='academic_events_title_length',
            ),
        ),
        migrations.AddConstraint(
            model_name='academicevent',
            constraint=models.CheckConstraint(
                check=models.Q(
                    ('icon__in', ['file', 'card', 'cal', 'award', 'bld', 'grid']),
                ),
                name='academic_events_icon_valid',
            ),
        ),
        migrations.AddConstraint(
            model_name='academicevent',
            constraint=models.CheckConstraint(
                check=(
                    models.Q(('end_date__isnull', True))
                    | models.Q(('end_date__gte', models.F('start_date')))
                ),
                name='academic_events_end_date_valid',
            ),
        ),
        migrations.AddIndex(
            model_name='academicevent',
            index=models.Index(
                fields=['start_date', 'end_date'],
                name='academic_events_dates_idx',
            ),
        ),
    ]
