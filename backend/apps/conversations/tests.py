from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.authentication.models import User

from .models import Conversation, Message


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


class MessageModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='message@example.com',
            password='test-password',
            matricule='MS1234',
            full_name='Message Test',
            program='Informatique',
        )
        self.conversation = Conversation.objects.create(
            user=self.user,
            title='Question sur les examens',
        )

    def test_create_user_message_and_touch_conversation(self):
        previous_updated_at = self.conversation.updated_at

        message = Message.objects.create(
            conversation=self.conversation,
            role=Message.Role.USER,
            content='  Quels sont les documents requis ?  ',
        )

        self.conversation.refresh_from_db()
        self.assertEqual(
            message.content,
            'Quels sont les documents requis ?',
        )
        self.assertEqual(
            self.conversation.updated_at,
            message.created_at,
        )
        self.assertGreater(
            self.conversation.updated_at,
            previous_updated_at,
        )

    def test_create_answered_assistant_message(self):
        message = Message.objects.create(
            conversation=self.conversation,
            role=Message.Role.ASSISTANT,
            content='Vous devez fournir une piece d identité.',
            answer_status=Message.AnswerStatus.ANSWERED,
            generation_mode=Message.GenerationMode.LLM,
            model='gemini-flash',
            latency_ms=240,
        )

        self.assertEqual(message.answer_status, 'answered')
        self.assertEqual(message.generation_mode, 'llm')

    def test_create_no_answer_assistant_message(self):
        message = Message.objects.create(
            conversation=self.conversation,
            role=Message.Role.ASSISTANT,
            content='Je ne trouve pas de réponse pertinente.',
            answer_status=Message.AnswerStatus.NO_ANSWER,
        )

        self.assertIsNone(message.generation_mode)

    def test_user_message_rejects_assistant_fields(self):
        message = Message(
            conversation=self.conversation,
            role=Message.Role.USER,
            content='Question',
            answer_status=Message.AnswerStatus.ANSWERED,
        )

        with self.assertRaises(ValidationError):
            message.full_clean()

    def test_answered_message_requires_generation_mode(self):
        message = Message(
            conversation=self.conversation,
            role=Message.Role.ASSISTANT,
            content='Réponse',
            answer_status=Message.AnswerStatus.ANSWERED,
        )

        with self.assertRaises(ValidationError):
            message.full_clean()

    def test_delete_conversation_cascades_messages(self):
        message = Message.objects.create(
            conversation=self.conversation,
            role=Message.Role.USER,
            content='Question',
        )

        self.conversation.delete()

        self.assertFalse(Message.objects.filter(pk=message.pk).exists())
