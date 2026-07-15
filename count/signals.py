import calendar
import os
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import (
    CountYear, CountMonth, CountDay, CountEventDay, CountEvent,
    GregorianYear, GregorianMonth, GregorianDay,
    GregorianEvent, GregorianEventDay,
    SeasonChangeEvent, SEASON_CHANGE_MONTHS,
)
from .utils import apply_counting_year, MONTHS_ORDER
from .apply_sabbath import apply_sabbath


def _regenerate_calendar(year):
    if not year or not year.pk:
        return
    fresh_year = CountYear.objects.get(pk=year.pk)
    apply_counting_year(fresh_year)


@receiver(post_save, sender=CountYear)
def create_calendar_structure(sender, instance, created, **kwargs):
    if created:
        season_event = SeasonChangeEvent.objects.first()
        if not season_event:
            season_event = SeasonChangeEvent.objects.create(
                title='𐤁𐤀𐤔 𐤇𐤃𐤔',
                description='Evento que marca el cambio de estación en los meses 1, 4, 7 y 10',
                justification='Cambio de estación en el calendario hebreo',
                color_count='#D69500',
            )

        for month_number in range(1, 13):
            month = CountMonth.objects.create(year=instance, number=month_number)
            for day_number in range(1, 31):
                CountDay.objects.create(month=month, number=day_number)

            if month_number in SEASON_CHANGE_MONTHS:
                CountMonth.objects.filter(pk=month.pk).update(
                    change_season=True,
                    season_change_event=season_event
                )

        CountYear.objects.filter(pk=instance.pk).update(created=True)
        instance.created = True
        instance.refresh_from_db()

        gregorian_year = GregorianYear.objects.filter(number=instance.number).first()
        if not gregorian_year:
            gregorian_year = GregorianYear.objects.create(number=instance.number)

        for idx, greg_month_num in enumerate(MONTHS_ORDER, start=1):
            g_year = instance.number if greg_month_num >= 10 else instance.number + 1
            greg_month, _ = GregorianMonth.objects.get_or_create(
                year=gregorian_year,
                number=idx,
                defaults={'change_season': (idx == 1 or idx == 4 or idx == 7 or idx == 10)},
            )
            days_in_month = calendar.monthrange(g_year, greg_month_num)[1]
            existing = set(
                GregorianDay.objects.filter(month=greg_month).values_list('number', flat=True)
            )
            to_create = [
                GregorianDay(month=greg_month, number=d)
                for d in range(1, days_in_month + 1)
                if d not in existing
            ]
            GregorianDay.objects.bulk_create(to_create)
        CountEvent.objects.get_or_create(
            title="𐤔𐤁𐤕 𐤔𐤋𐤅𐤌",
            defaults={
                "description": "Evento semanal del Sabbath",
                "justification": "Séptimo día de descanso",
                "color_count": "#6C63FF",
            },
        )

        GregorianEvent.objects.get_or_create(
            title="Sabbath",
            defaults={
                "description": "Weekly Sabbath",
                "justification": "Seventh day of rest",
                "color_gregorian": "#6C63FF",  # usa el nombre correcto del campo
            },
        )

        apply_sabbath(
            instance,
            CountDay,
            CountEvent,
            CountEventDay,
            start_day_number=3,
            sabbath_title="𐤔𐤁𐤕 𐤔𐤋𐤅𐤌",
        )

        apply_sabbath(
            gregorian_year,
            GregorianDay,
            GregorianEvent,
            GregorianEventDay,
            start_day_number=3,
            sabbath_title="Sabbath",
        )

        apply_counting_year(instance)


@receiver(post_delete, sender=CountYear)
def delete_calendar_file(sender, instance, **kwargs):
    for fpath in [instance.count_resolved_file, instance.vs_gregorian_file]:
        if fpath:
            try:
                if os.path.exists(fpath):
                    os.remove(fpath)
            except Exception:
                pass


@receiver(post_save, sender=CountMonth)
def month_updated(sender, instance, created, **kwargs):
    if not created:
        _regenerate_calendar(instance.year)


@receiver(post_delete, sender=CountMonth)
def month_deleted(sender, instance, **kwargs):
    _regenerate_calendar(instance.year)


@receiver(post_save, sender=CountDay)
def day_updated(sender, instance, created, **kwargs):
    if not created:
        _regenerate_calendar(instance.month.year)


@receiver(post_delete, sender=CountDay)
def day_deleted(sender, instance, **kwargs):
    _regenerate_calendar(instance.month.year)


@receiver(post_save, sender=CountEventDay)
def event_day_updated(sender, instance, **kwargs):
    year = CountYear.objects.get(months__days=instance.day)
    _regenerate_calendar(year)


@receiver(post_delete, sender=CountEventDay)
def event_day_deleted(sender, instance, **kwargs):
    try:
        year = CountYear.objects.get(months__days=instance.day)
        _regenerate_calendar(year)
    except CountYear.DoesNotExist:
        pass


@receiver(post_save, sender=CountEvent)
def event_updated(sender, instance, **kwargs):
    from django.db import models
    years = CountYear.objects.filter(
        created=True
    ).filter(
        models.Q(months__days__events__event=instance) |
        models.Q(months__season_change_event=instance)
    ).distinct()
    for year in years:
        apply_counting_year(year)


@receiver(post_delete, sender=CountEvent)
def event_deleted(sender, instance, **kwargs):
    from django.db import models
    years = CountYear.objects.filter(
        created=True
    ).filter(
        models.Q(months__days__events__event=instance) |
        models.Q(months__season_change_event=instance)
    ).distinct()
    for year in years:
        apply_counting_year(year)


@receiver(post_save, sender=SeasonChangeEvent)
def season_event_updated(sender, instance, **kwargs):
    years = CountYear.objects.filter(
        created=True,
        months__season_change_event=instance
    ).distinct()
    for year in years:
        apply_counting_year(year)


@receiver(post_delete, sender=SeasonChangeEvent)
def season_event_deleted(sender, instance, **kwargs):
    years = CountYear.objects.filter(
        created=True,
        months__season_change_event=instance
    ).distinct()
    for year in years:
        apply_counting_year(year)
