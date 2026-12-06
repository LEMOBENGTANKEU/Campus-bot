from django.db import IntegrityError
from django.test import TestCase
from django.db import transaction

from apps.authentication.models import User

from datetime import date

from django.core.exceptions import ValidationError

from .models import AcademicEvent, Category, Faq, FaqFeedback


class FaqFeedbackModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='student@example.com',
            password='test-password',
            matricule='ST1234',
            full_name='Student Test',
            program='Informatique',
        )
        self.category = Category.objects.create(name='Inscriptions')
        self.faq = Faq.objects.create(
            category=self.category,
            question='Comment effectuer mon inscription ?',
            answer='Vous devez fournir les pieces demandees au service de scolarite.',
        )

    def test_one_feedback_per_user_and_faq(self):
        FaqFeedback.objects.create(
            faq=self.faq,
            user=self.user,
            is_helpful=True,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                FaqFeedback.objects.create(
                    faq=self.faq,
                    user=self.user,
                    is_helpful=False,
                )

    def test_feedback_can_be_updated(self):
        feedback = FaqFeedback.objects.create(
            faq=self.faq,
            user=self.user,
            is_helpful=True,
        )

        feedback.is_helpful = False
        feedback.save(update_fields=['is_helpful', 'updated_at'])
        feedback.refresh_from_db()

        self.assertFalse(feedback.is_helpful)

    def test_deleting_faq_or_user_cascades_feedback(self):
        feedback = FaqFeedback.objects.create(
            faq=self.faq,
            user=self.user,
            is_helpful=True,
        )

        feedback.faq.delete()
        self.assertFalse(FaqFeedback.objects.filter(pk=feedback.pk).exists())


class AcademicEventModelTests(TestCase):
    def test_create_event_with_end_date(self):
        event = AcademicEvent.objects.create(
            title='Semaine des examens',
            start_date=date(2026, 12, 10),
            end_date=date(2026, 12, 17),
            icon=AcademicEvent.Icon.CALENDAR,
        )

        self.assertEqual(event.title, 'Semaine des examens')
        self.assertEqual(event.end_date, date(2026, 12, 17))

    def test_create_event_without_end_date(self):
        event = AcademicEvent.objects.create(
            title='Ouverture des inscriptions',
            start_date=date(2027, 1, 5),
        )

        self.assertIsNone(event.end_date)
        self.assertEqual(event.icon, AcademicEvent.Icon.CALENDAR)

    def test_clean_rejects_end_date_before_start_date(self):
        event = AcademicEvent(
            title='Periode incorrecte',
            start_date=date(2027, 2, 10),
            end_date=date(2027, 2, 9),
        )

        with self.assertRaises(ValidationError):
            event.full_clean()

    def test_short_title_is_rejected(self):
        event = AcademicEvent(
            title='AB',
            start_date=date(2027, 3, 1),
        )

        with self.assertRaises(ValidationError):
            event.full_clean()
