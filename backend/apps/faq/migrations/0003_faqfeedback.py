import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('authentication', '0001_initial'),
        ('faq', '0002_faq'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='FaqFeedback',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                (
                    'is_helpful',
                    models.BooleanField(),
                ),
                (
                    'created_at',
                    models.DateTimeField(auto_now_add=True),
                ),
                (
                    'updated_at',
                    models.DateTimeField(auto_now=True),
                ),
                (
                    'faq',
                    models.ForeignKey(
                        db_column='faq_id',
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='feedback',
                        to='faq.faq',
                    ),
                ),
                (
                    'user',
                    models.ForeignKey(
                        db_column='user_id',
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='faq_feedback',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                'db_table': 'faq_feedback',
                'ordering': ('-updated_at',),
            },
        ),
        migrations.AddConstraint(
            model_name='faqfeedback',
            constraint=models.UniqueConstraint(
                fields=('faq', 'user'),
                name='faq_feedback_faq_user_unique',
            ),
        ),
        migrations.AddIndex(
            model_name='faqfeedback',
            index=models.Index(
                fields=['faq', 'is_helpful'],
                name='faq_feedback_faq_help_idx',
            ),
        ),
    ]
