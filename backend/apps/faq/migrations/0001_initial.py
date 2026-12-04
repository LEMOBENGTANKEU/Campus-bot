import uuid

import django.core.validators
import django.db.models.functions
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Category',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=80, unique=True, validators=[django.core.validators.MinLengthValidator(3), django.core.validators.MaxLengthValidator(80)])),
                ('icon', models.CharField(choices=[('file', 'Fichier'), ('card', 'Carte'), ('cal', 'Calendrier'), ('award', 'Récompense'), ('bld', 'Bâtiment'), ('grid', 'Grille')], default='grid', max_length=10)),
                ('position', models.PositiveIntegerField(default=0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'db_table': 'categories',
                'ordering': ('position', 'name'),
            },
        ),
        migrations.AddIndex(
            model_name='category',
            index=models.Index(fields=['position', 'name'], name='categories_position_name_idx'),
        ),
        migrations.AddConstraint(
            model_name='category',
            constraint=models.UniqueConstraint(django.db.models.functions.Lower('name'), name='categories_name_ci_unique'),
        ),
        migrations.AddConstraint(
            model_name='category',
            constraint=models.CheckConstraint(check=models.Q(('name__regex', '^.{3,80}$')), name='categories_name_length'),
        ),
        migrations.AddConstraint(
            model_name='category',
            constraint=models.CheckConstraint(check=models.Q(('icon__in', ['file', 'card', 'cal', 'award', 'bld', 'grid'])), name='categories_icon_valid'),
        ),
        migrations.AddConstraint(
            model_name='category',
            constraint=models.CheckConstraint(check=models.Q(('position__gte', 0)), name='categories_position_positive'),
        ),
    ]
