from django.db import models
from django.db.models import Q
from pgvector.django import HnswIndex, VectorField


class FaqEmbedding(models.Model):
    faq = models.OneToOneField(
        'faq.Faq',
        primary_key=True,
        on_delete=models.CASCADE,
        related_name='embedding_record',
        db_column='faq_id',
    )
    embedding = VectorField(dimensions=768)
    model = models.CharField(max_length=80)
    content_hash = models.CharField(max_length=64)
    embedded_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'faq_embeddings'
        constraints = [
            models.CheckConstraint(
                check=Q(content_hash__regex=r'^[0-9a-f]{64}$'),
                name='faq_embeddings_hash_sha256',
            ),
        ]
        indexes = [
            HnswIndex(
                name='faq_embeddings_hnsw_idx',
                fields=['embedding'],
                m=16,
                ef_construction=64,
                opclasses=['vector_cosine_ops'],
            ),
        ]

    def __str__(self):
        return f'Embedding FAQ {self.faq_id}'
