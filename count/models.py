from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

SEASON_CHANGE_MONTHS = [1, 4, 7, 10]


class SeasonEventManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset()


class CountEvent(models.Model):
    title = models.CharField(max_length=255, verbose_name='Título')
    description = models.TextField(verbose_name='Descripción')
    justification = models.TextField(verbose_name='Justificación')
    image = models.ImageField(upload_to='calendar/events/', blank=True, null=True, verbose_name='Imagen')
    attachment = models.FileField(upload_to='calendar/attachments/', blank=True, null=True, verbose_name='Archivo adjunto')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    color_count = models.CharField(max_length=7, default='#000000', verbose_name='Color del contador')

    class Meta:
        verbose_name = 'Hebreo Evento'
        verbose_name_plural = 'Hebreo Eventos'
        ordering = ['title']

    def __str__(self):
        return self.title


class SeasonChangeEvent(CountEvent):
    objects = SeasonEventManager()

    class Meta:
        verbose_name = 'Evento de Cambio de Estación'
        verbose_name_plural = 'Eventos de Cambio de Estación'

    def __str__(self):
        return f"Cambio de Estación - {self.title}"


class CountYear(models.Model):
    number = models.PositiveIntegerField(unique=True, validators=[MinValueValidator(1)], verbose_name='Año')
    count_resolved_file = models.CharField(max_length=255, blank=True, null=True)
    vs_gregorian_file = models.CharField(max_length=255, blank=True, null=True)
    created = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Hebreo Año'
        verbose_name_plural = 'Hebreo Años'
        ordering = ['number']

    def __str__(self):
        return f"Año {self.number}"


class CountMonth(models.Model):
    year = models.ForeignKey(CountYear, on_delete=models.CASCADE, related_name='months', verbose_name='Año')
    number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)], verbose_name='Mes')
    change_season = models.BooleanField(default=False, verbose_name='Cambio de estación')
    season_change_event = models.ForeignKey(CountEvent, on_delete=models.SET_NULL, blank=True, null=True, related_name='season_change_event', verbose_name='Evento de cambio de estación')

    class Meta:
        verbose_name = 'Hebreo Mes'
        verbose_name_plural = 'Hebreo Meses'
        ordering = ['year', 'number']
        unique_together = ('year', 'number')

    def __str__(self):
        return f"Mes {self.number} - Año {self.year.number}"


class CountDay(models.Model):
    month = models.ForeignKey(CountMonth, on_delete=models.CASCADE, related_name='days', verbose_name='Mes')
    number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(30)], verbose_name='Día')

    class Meta:
        verbose_name = 'Hebreo Día'
        verbose_name_plural = 'Hebreo Días'
        ordering = ['month', 'number']
        unique_together = ('month', 'number')

    def __str__(self):
        return f"{self.month} - Día {self.number}"


class CountEventDay(models.Model):
    event = models.ForeignKey(CountEvent, on_delete=models.CASCADE, related_name='event_days', verbose_name='Evento')
    day = models.ForeignKey(CountDay, on_delete=models.CASCADE, related_name='events', verbose_name='Día')

    class Meta:
        verbose_name = 'Hebreo Día del Evento'
        verbose_name_plural = 'Hebreo Días del Evento'
        unique_together = ('event', 'day')

    def __str__(self):
        return f"{self.event.title} {self.day}"


class CountMonthNote(models.Model):
    year = models.ForeignKey(CountYear, on_delete=models.CASCADE, related_name='month_notes', verbose_name='Año')
    month = models.ForeignKey(CountMonth, on_delete=models.CASCADE, related_name='month_notes', verbose_name='Mes')
    notes = models.TextField(verbose_name='Notas')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Hebreo - Nota del Mes'
        verbose_name_plural = 'Hebreo - Notas del Mes'
        unique_together = ('year', 'month')
        ordering = ['year', 'month']

    def __str__(self):
        return f"{self.year.number} - {self.month.number}: {self.notes[:50]}..."



class GregorianYear(models.Model):
    number = models.PositiveIntegerField(unique=True, validators=[MinValueValidator(1)], verbose_name='Año')
    count_resolved_file = models.CharField(max_length=255, blank=True, null=True)
    vs_gregorian_file = models.CharField(max_length=255, blank=True, null=True)
    created = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Gregoriano  Año'
        verbose_name_plural = 'Gregoriano  Años'
        ordering = ['number']

    def __str__(self):
        return f"Año Gregoriano {self.number}"


class GregorianMonth(models.Model):
    year = models.ForeignKey(GregorianYear, on_delete=models.CASCADE, related_name='months', verbose_name='Año')
    number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)], verbose_name='Mes')
    change_season = models.BooleanField(default=False, verbose_name='Cambio de estación')
    season_change_event = models.ForeignKey('self', on_delete=models.SET_NULL, blank=True, null=True, verbose_name='Evento de cambio de estación')

    class Meta:
        verbose_name = 'Gregoriano Mes'
        verbose_name_plural = 'Gregoriano Meses'
        ordering = ['year', 'number']
        unique_together = ('year', 'number')

    def __str__(self):
        return f"Mes Gregoriano {self.number} - Año {self.year.number}"


class GregorianDay(models.Model):
    month = models.ForeignKey(GregorianMonth, on_delete=models.CASCADE, related_name='days', verbose_name='Mes')
    number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(31)], verbose_name='Día')

    class Meta:
        verbose_name = 'Gregoriano Día'
        verbose_name_plural = 'Gregoriano Días'
        ordering = ['month', 'number']
        unique_together = ('month', 'number')

    def __str__(self):
        return f"{self.month} - Día {self.number}"


class GregorianEvent(models.Model):
    title = models.CharField(max_length=255, verbose_name='Título')
    description = models.TextField(verbose_name='Descripción')
    justification = models.TextField(verbose_name='Justificación')
    image = models.ImageField(upload_to='calendar/events/', blank=True, null=True, verbose_name='Imagen')
    attachment = models.FileField(upload_to='calendar/attachments/', blank=True, null=True, verbose_name='Archivo adjunto')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    color_count = models.CharField(max_length=7, default='#000000', verbose_name='Color del contador')

    class Meta:
        verbose_name = 'Gregoriano Evento'
        verbose_name_plural = 'Gregoriano Eventos'
        ordering = ['title']

    def __str__(self):
        return self.title


class GregorianEventDay(models.Model):
    event = models.ForeignKey(GregorianEvent, on_delete=models.CASCADE, related_name='event_days', verbose_name='Evento')
    day = models.ForeignKey(GregorianDay, on_delete=models.CASCADE, related_name='events', verbose_name='Día')

    class Meta:
        verbose_name = 'Gregoriano Día del Evento'
        verbose_name_plural = 'Gregoriano Días del Evento'
        unique_together = ('event', 'day')

    def __str__(self):
        return f"{self.event.title} {self.day}"
