from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models 
from django.core.validators import RegexValidator, MinLengthValidator
from django.utils.translation import gettext_lazy as _ 
from django.utils import timezone
from datetime import timedelta
from django.conf import settings 
import secrets
import hashlib
import hmac

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_("El usuario debe tener un correo electrónico."))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password, code=None, **extra_fields):

        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_verified', True)

        if not extra_fields.get('is_staff'):
            raise ValueError(_("El superusuario debe tener is_staff=True."))
        if not extra_fields.get('is_superuser'):
            raise ValueError(_("El superusuario debe tener is_superuser=True."))

        return self.create_user(email, password, **extra_fields)

class CustomUser(AbstractBaseUser, PermissionsMixin):

    id = models.AutoField(primary_key=True, unique=True, verbose_name=_("ID"), help_text=_("ID del usuario"))
   
    email = models.EmailField(
        max_length=255,
        unique=True,
        error_messages={
            "unique": _("Este correo electrónico ya está registrado."),
        },
    )

    first_name = models.CharField(
        max_length=50,
        verbose_name=_("Primer nombre"),
        help_text=_("Primer nombre del usuario."),
        validators=[
            MinLengthValidator(2, _("El primer nombre debe tener al menos 2 caracteres.")),
        ],
        blank=False,
    )

    last_name = models.CharField(
        max_length=50,
        verbose_name=_("Primer apellido"),
        help_text=_("Primer apellido del usuario."),
        validators=[
            MinLengthValidator(2, _("El primer apellido debe tener al menos 2 caracteres.")),
        ],
        blank=False,
    )

    phone_number = models.CharField(
        max_length=15,
        blank=True,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message=_("El número de teléfono debe ser en el formato: '+999999999'. Hasta 15 dígitos permitidos."),
            )
        ],
        help_text=_("Número de teléfono en formato internacional."),
    )

    profile_image = models.ImageField(
        upload_to='profile_images/', 
        blank=True, 
        null=True,
        verbose_name=_("Imagen de perfil"),
        help_text=_("Imagen de perfil del usuario.")
    )

    is_profile_image_public = models.BooleanField(
        default=True,
        verbose_name=_("¿Imagen de perfil pública?"),
        help_text=_("Determina si la imagen de perfil es visible para otros usuarios."),
    )

    is_verified = models.BooleanField(default=False, verbose_name=_("¿Cuenta verificada?"))

    is_active = models.BooleanField(default=True, verbose_name=_("¿Activo?"))
    is_staff = models.BooleanField(default=False, verbose_name=_("¿Es staff?"))

    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name=_('groups'),
        blank=True,
        help_text=_('The groups this user belongs to.'),
        related_name="customuser_groups",
        related_query_name="customuser",
    )
    
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name=_('user permissions'),
        blank=True,
        help_text=_('Specific permissions for this user.'),
        related_name="customuser_permissions",
        related_query_name="customuser",
    )

    bio = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Biografía"),
        help_text=_("Una breve descripción sobre el usuario."),

    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']  

    objects = CustomUserManager()

    class Meta:
        verbose_name = _("Usuario")
        verbose_name_plural = _("Usuarios")
        ordering = ["email"]
        
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"

class PendingUser(models.Model):
    email      = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150)
    last_name  = models.CharField(max_length=150)
    password   = models.CharField(max_length=128)
    token_hash = models.CharField(max_length=64, unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = _("Usuario pendiente")
        verbose_name_plural = _("Usuarios pendientes")

    def save(self, *args, **kwargs):
        self.email = self.email.lower().strip()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_token() -> str:
        """
            Opaque token of 32 bytes. It only exists in RAM and in the user's email.
        """
        return secrets.token_urlsafe(32)

    @staticmethod
    def hash_token(token: str) -> str:
        """
            HMAC-SHA256 with SECRET_KEY as the salt.
            What persists in the database is the hash—never the original token. Resistant to rainbow tables even if the database is compromised.
        """
        return hmac.new(
            settings.SECRET_KEY.encode(),
            token.encode(),
            hashlib.sha256,
        ).hexdigest()

    @staticmethod
    def verify_token(raw_token: str, stored_hash: str) -> bool:
        """
            Constant-time comparison.
            hmac.compare_digest prevents timing attacks by measuring time differences.
        """
        expected = PendingUser.hash_token(raw_token)
        return hmac.compare_digest(expected, stored_hash)

    def is_expired(self) -> bool:
        timeout = getattr(settings, "ACTIVATION_TIMEOUT_SECONDS", 3600)
        return timezone.now() > self.created_at + timedelta(seconds=timeout)

    def __str__(self):
        return f"PendingUser({self.email})"

class EmailChangeCode(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    email = models.EmailField()
    token = models.CharField(max_length=6, unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = _("Código de cambio de correo electrónico")
        verbose_name_plural = _("Códigos de cambio de correo electrónico")

    def is_expired(self) -> bool:
        timeout = getattr(settings, "EMAIL_CHANGE_TIMEOUT_SECONDS", 3600)
        return timezone.now() > self.created_at + timedelta(seconds=timeout)

    def __str__(self):
        return f"EmailChangeCode({self.user.email} -> {self.email})"