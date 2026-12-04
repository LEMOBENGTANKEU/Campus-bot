import re
import uuid

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator
from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("L'adresse e-mail est obligatoire.")

        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.full_clean(exclude={'groups', 'user_permissions'})
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('role', 'student')
        extra_fields.setdefault('is_active', True)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('role', 'admin')
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('role') != 'admin':
            raise ValueError("Un superutilisateur doit avoir le role admin.")
        if extra_fields.get('is_superuser') is not True:
            raise ValueError("Un superutilisateur doit avoir is_superuser=True.")

        return self._create_user(email, password, **extra_fields)

    def get_by_natural_key(self, email):
        return self.get(email__iexact=email)


class User(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        STUDENT = 'student', 'Étudiant'
        MODERATOR = 'moderator', 'Modérateur'
        ADMIN = 'admin', 'Administrateur'

    class Language(models.TextChoices):
        FRENCH = 'fr', 'Français'
        ENGLISH = 'en', 'English'

    class Theme(models.TextChoices):
        SYSTEM = 'system', 'Système'
        LIGHT = 'light', 'Clair'
        DARK = 'dark', 'Sombre'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, max_length=254)
    matricule = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(
        max_length=150,
        validators=[MinLengthValidator(3)],
    )
    program = models.CharField(max_length=100)
    study_level = models.CharField(max_length=30, blank=True, null=True)
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.STUDENT,
    )
    is_active = models.BooleanField(default=True)
    language = models.CharField(
        max_length=2,
        choices=Language.choices,
        default=Language.FRENCH,
    )
    theme = models.CharField(
        max_length=6,
        choices=Theme.choices,
        default=Theme.SYSTEM,
    )
    notifications_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['matricule', 'full_name', 'program']

    class Meta:
        db_table = 'users'
        indexes = [
            models.Index(fields=['role'], name='users_role_idx'),
        ]
        constraints = [
            UniqueConstraint(
                Lower('email'),
                name='users_email_ci_unique',
            ),
            models.CheckConstraint(
                check=models.Q(full_name__regex=r'^.{3,}$'),
                name='users_full_name_min_length',
            ),
            models.CheckConstraint(
                check=models.Q(matricule__regex=r'^[A-Z]{2,4}[0-9]{4,}$'),
                name='users_matricule_format',
            ),
            models.CheckConstraint(
                check=models.Q(role__in=['student', 'moderator', 'admin']),
                name='users_role_valid',
            ),
            models.CheckConstraint(
                check=models.Q(language__in=['fr', 'en']),
                name='users_language_valid',
            ),
            models.CheckConstraint(
                check=models.Q(theme__in=['system', 'light', 'dark']),
                name='users_theme_valid',
            ),
        ]

    def clean(self):
        super().clean()

        if self.email:
            self.email = self.email.strip().lower()
        if self.matricule:
            self.matricule = self.matricule.strip().upper()
        if self.full_name:
            self.full_name = self.full_name.strip()
        if self.program:
            self.program = self.program.strip()

        if self.matricule and not re.fullmatch(r'[A-Z]{2,4}[0-9]{4,}', self.matricule):
            raise ValidationError({
                'matricule': 'Le matricule doit commencer par 2 à 4 lettres majuscules puis au moins 4 chiffres.'
            })

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.email.strip().lower()
        if self.matricule:
            self.matricule = self.matricule.strip().upper()
        if self.full_name:
            self.full_name = self.full_name.strip()
        if self.program:
            self.program = self.program.strip()
        super().save(*args, **kwargs)

    @property
    def is_staff(self):
        return self.role == self.Role.ADMIN

    def get_full_name(self):
        return self.full_name

    def get_short_name(self):
        return self.full_name
