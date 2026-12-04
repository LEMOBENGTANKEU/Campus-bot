import uuid

import django.core.validators
import django.db.models
import django.db.models.deletion
import django.db.models.functions
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('faq', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Faq',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('question', models.CharField(max_length=300, unique=True, validators=[django.core.validators.MinLengthValidator(3), django.core.validators.MaxLengthValidator(300)])),
                ('answer', models.TextField(validators=[django.core.validators.MinLengthValidator(15), django.core.validators.MaxLengthValidator(5000)])),
                ('is_published', models.BooleanField(default=True)),
                ('view_count', models.PositiveIntegerField(default=0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('category', models.ForeignKey(db_column='category_id', on_delete=django.db.models.deletion.PROTECT, related_name='faqs', to='faq.category')),
            ],
            options={
                'db_table': 'faqs',
                'ordering': ('-updated_at',),
            },
        ),
        migrations.AddIndex(
            model_name='faq',
            index=models.Index(fields=['category'], name='faqs_category_idx'),
        ),
        migrations.AddIndex(
            model_name='faq',
            index=models.Index(condition=models.Q(('is_published', True)), fields=['-updated_at'], name='faqs_published_updated_idx'),
        ),
        migrations.AddIndex(
            model_name='faq',
            index=models.Index(condition=models.Q(('is_published', True)), fields=['-view_count'], name='faqs_published_views_idx'),
        ),
        migrations.AddConstraint(
            model_name='faq',
            constraint=models.UniqueConstraint(django.db.models.functions.Lower('question'), name='faqs_question_ci_unique'),
        ),
        migrations.AddConstraint(
            model_name='faq',
            constraint=models.CheckConstraint(check=models.Q(('question__regex', '^.{3,300}$')), name='faqs_question_length'),
        ),
        migrations.AddConstraint(
            model_name='faq',
            constraint=models.CheckConstraint(check=models.Q(('answer__regex', '^.{15,5000}$')), name='faqs_answer_length'),
        ),
        migrations.AddConstraint(
            model_name='faq',
            constraint=models.CheckConstraint(check=models.Q(('view_count__gte', 0)), name='faqs_view_count_positive'),
        ),
    ]
