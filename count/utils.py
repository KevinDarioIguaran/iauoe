import calendar
import os
from django.template.loader import render_to_string
from django.conf import settings
from django.db.models import Prefetch
from .models import (
    CountYear, CountMonth, CountDay, CountEventDay, CountEvent,
    GregorianYear,
)

MONTHS_ORDER = [10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8, 9]


def _build_greg_days_sequence(hebrew_year):
    greg_days = []
    for greg_month in MONTHS_ORDER:
        g_year = hebrew_year if greg_month >= 10 else hebrew_year + 1
        days_in_month = calendar.monthrange(g_year, greg_month)[1]
        for d in range(1, days_in_month + 1):
            greg_days.append(d)
    return greg_days


def _base_prefetches():
    event_days_prefetch = Prefetch(
        'events',
        queryset=CountEventDay.objects.select_related('event'),
    )
    days_prefetch = Prefetch(
        'days',
        queryset=CountDay.objects.prefetch_related(event_days_prefetch).order_by('number'),
    )
    return days_prefetch


def apply_counting_year(year):
    if isinstance(year, int):
        year = CountYear.objects.get(number=year)

    apply_counting_gregorian_year(year)

    days_prefetch = _base_prefetches()

    months = (
        CountMonth.objects
        .filter(year=year)
        .select_related('season_change_event')
        .prefetch_related(days_prefetch)
        .order_by('number')
    )

    months_with_days = []
    for month in months:
        season_change_event = None
        if month.change_season and month.season_change_event:
            season_change_event = month.season_change_event
        greg_year = year.number if month.number >= 10 else year.number + 1
        first_weekday = calendar.monthrange(greg_year, month.number)[0]
        offset_range = range(first_weekday)

        days_with_event_info = []
        for day in month.days.all():
            event_days = day.events.all()
            first_event = event_days[0].event if event_days else None
            days_with_event_info.append({
                "day": day,
                "has_events": bool(event_days),
                "event_titles": [e.event.title for e in event_days],
                "event_color": first_event.color_count if first_event else "#000000",
            })

        months_with_days.append({
            "month": month,
            "days": days_with_event_info,
            "season_change_event": season_change_event,
            "offset_range": offset_range,
        })

    context = {
        "year": year,
        "months": months,
        "months_with_days": months_with_days,
        "days": CountDay.objects.filter(month__year=year).order_by('number'),
        "events": CountEvent.objects.filter(event_days__day__month__year=year).distinct(),
    }

    html = render_to_string("partials/count/_count_template.html", context)
    directory = os.path.join(settings.MEDIA_ROOT, "counts")
    os.makedirs(directory, exist_ok=True)
    filename = f"count_calendar_year_{year.number}.html"
    filepath = os.path.join(directory, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)
    year.count_resolved_file = filepath
    year.save(update_fields=["count_resolved_file"])
    generate_vs_gregorian_html(year)
    return filepath


def apply_counting_gregorian_year(year):
    if isinstance(year, int):
        year = CountYear.objects.get(number=year)

    greg_year_obj = GregorianYear.objects.filter(number=year.number).first()
    if not greg_year_obj:
        return

    greg_days_sequence = _build_greg_days_sequence(year.number)

    days_prefetch = _base_prefetches()
    hebrew_months = (
        CountMonth.objects
        .filter(year=year)
        .select_related('season_change_event')
        .prefetch_related(days_prefetch)
        .order_by('number')
    )

    greg_index = 0
    months_with_days = []

    for month in hebrew_months:
        season_change_event = None
        if month.change_season and month.season_change_event:
            season_change_event = month.season_change_event
        season_greg_days = []
        if month.change_season:
            for _ in range(4):
                season_greg_days.append(
                    greg_days_sequence[greg_index] if greg_index < len(greg_days_sequence) else '?'
                )
                greg_index += 1

        days_with_info = []
        for day in month.days.all():
            greg_day = greg_days_sequence[greg_index] if greg_index < len(greg_days_sequence) else '?'
            greg_index += 1
            event_days = day.events.all()
            first_event = event_days[0].event if event_days else None
            days_with_info.append({
                'day': day,
                'greg_day': greg_day,
                'has_events': bool(event_days),
                'event_titles': [e.event.title for e in event_days],
                'event_color': first_event.color_count if first_event else '#000000',
            })

        months_with_days.append({
            'month': month,
            'days': days_with_info,
            'season_change_event': season_change_event,
            'season_greg_days': season_greg_days,
        })

    context = {
        'year': year,
        'months_with_days': months_with_days,
    }

    html = render_to_string('partials/count/_gregorian_template.html', context)
    directory = os.path.join(settings.MEDIA_ROOT, 'counts')
    os.makedirs(directory, exist_ok=True)
    filename = f'gregorian_calendar_year_{year.number}.html'
    filepath = os.path.join(directory, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)

    greg_year_obj.count_resolved_file = filepath
    greg_year_obj.save(update_fields=['count_resolved_file'])
    return filepath


def generate_vs_gregorian_html(year):
    if isinstance(year, int):
        year = CountYear.objects.get(number=year)

    greg_days_sequence = _build_greg_days_sequence(year.number)

    days_prefetch = _base_prefetches()
    hebrew_months = (
        CountMonth.objects
        .filter(year=year)
        .select_related('season_change_event')
        .prefetch_related(days_prefetch)
        .order_by('number')
    )

    greg_index = 0
    months_with_days = []

    for month in hebrew_months:
        season_change_event = None
        if month.change_season and month.season_change_event:
            season_change_event = month.season_change_event
        season_greg_days = []
        if month.change_season:
            for _ in range(4):
                season_greg_days.append(
                    greg_days_sequence[greg_index] if greg_index < len(greg_days_sequence) else '?'
                )
                greg_index += 1

        days_with_info = []
        for day in month.days.all():
            greg_day = greg_days_sequence[greg_index] if greg_index < len(greg_days_sequence) else '?'
            greg_index += 1
            event_days = day.events.all()
            first_event = event_days[0].event if event_days else None
            days_with_info.append({
                'day': day,
                'greg_day': greg_day,
                'has_events': bool(event_days),
                'event_titles': [e.event.title for e in event_days],
                'event_color': first_event.color_count if first_event else '#000000',
            })

        months_with_days.append({
            'month': month,
            'days': days_with_info,
            'season_change_event': season_change_event,
            'season_greg_days': season_greg_days,
        })

    day_headers = [
        ('𐤉𐤅𐤌 𐤀', 'Lun'),
        ('𐤉𐤅𐤌 𐤁', 'Mar'),
        ('𐤉𐤅𐤌 𐤂', 'Mié'),
        ('𐤉𐤅𐤌 𐤃', 'Jue'),
        ('𐤉𐤅𐤌 𐤄', 'Vie'),
        ('𐤉𐤅𐤌 𐤅', 'Sáb'),
        ('𐤉𐤅𐤌 𐤆', 'Dom'),
    ]

    context = {
        'year': year,
        'months_with_days': months_with_days,
        'day_headers': day_headers,
    }

    html = render_to_string('partials/count/_vs_template.html', context)
    directory = os.path.join(settings.MEDIA_ROOT, 'counts')
    os.makedirs(directory, exist_ok=True)
    filename = f'vs_gregorian_calendar_year_{year.number}.html'
    filepath = os.path.join(directory, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)

    year.vs_gregorian_file = filepath
    year.save(update_fields=['vs_gregorian_file'])
    return filepath
