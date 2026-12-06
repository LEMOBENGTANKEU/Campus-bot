import django.db.models
import django.db.models.deletion
import pgvector.django.vector
from django.db import migrations, models
from pgvector.django import HnswIndex, VectorExtension


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ('faq', '0002_faq'),
    ]

    operations = [
        VectorExtension(),
        migrations.CreateModel(
            name='FaqEmbedding',
            fields=[
                ('faq', models.OneToOneField(db_column='faq_id', on_delete=django.db.models.deletion.CASCADE, primary_key=True, related_name='embedding_record', serialize=False, to='faq.faq')),
                ('embedding', pgvector.django.vector.VectorField(dimensions=768)),
                ('model', models.CharField(max_length=80)),
                ('content_hash', models.CharField(max_length=64)),
                ('embedded_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'db_table': 'faq_embeddings',
            },
        ),
        migrations.AddConstraint(
            model_name='faqembedding',
            constraint=models.CheckConstraint(check=models.Q(('content_hash__regex', '^[0-9a-f]{64}$')), name='faq_embeddings_hash_sha256'),
        ),
        migrations.AddIndex(
            model_name='faqembedding',
            index=HnswIndex(ef_construction=64, fields=['embedding'], m=16, name='faq_embeddings_hnsw_idx', opclasses=['vector_cosine_ops']),
        ),
    ]
