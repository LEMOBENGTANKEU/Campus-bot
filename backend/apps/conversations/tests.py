from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.authentication.models import User

from .models import Conversation


class ConversationModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='student@example.com',
            password='test-password',
            matricule='ST1234',
            full_name='Student Test',
            program='Informatique',
        )

    def test_create_conversation(self):
        conversation = Conversation.objects.create(
            user=self.user,
            title='Comment effectuer mon inscription ?',
        )

        self.assertEqual(conversation.user, self.user)
        self.assertEqual(
            conversation.title,
            'Comment effectuer mon inscription ?',
        )
        self.assertIsNotNone(conversation.created_at)
        self.assertIsNotNone(conversation.updated_at)

    def test_title_is_trimmed_and_normalized(self):
        conversation = Conversation.objects.create(
            user=self.user,
            title='  Comment   effectuer mon   inscription ?  ',
        )

        self.assertEqual(
            conversation.title,
            'Comment effectuer mon inscription ?',
        )

    def test_empty_title_is_rejected(self):
        conversation = Conversation(
            user=self.user,
            title='   ',
        )

        with self.assertRaises(ValidationError):
            conversation.full_clean()

    def test_deleting_user_cascades_conversations(self):
        conversation = Conversation.objects.create(
            user=self.user,
            title='Question sur les examens',
        )

        self.user.delete()

        self.assertFalse(
            Conversation.objects.filter(pk=conversation.pk).exists()
        )
