from django.shortcuts import render, get_object_or_404
from .models import CountEvent, CountEventDay, CountMonthNote, CountYear, CountMonth, CountDay, SeasonChangeEvent
import calendar
import os


def index_view(request, year_number=None):

    if year_number:
        year = get_object_or_404(CountYear, number=year_number)
    else:
        year = CountYear.objects.last()

    if not year or not year.count_resolved_file:
        return render(request, "count/no_data.html")

    if not os.path.exists(year.count_resolved_file):
        return render(request, "count/no_data.html")

    with open(year.count_resolved_file, "r", encoding="utf-8") as f:
        calendar_html = f.read()

    context = {
        "year": year,
        "calendar_html": calendar_html
    }

    return render(request, "count/index.html", context)


def month_detail_view(request, year_number, month_number):
    year = get_object_or_404(CountYear, number=year_number)
    month = get_object_or_404(CountMonth, year=year, number=month_number)
    days = CountDay.objects.filter(month=month).order_by('number')

    event_days = CountEventDay.objects.filter(
        day__month=month
    ).select_related('event', 'day')

    events_in_month = CountEvent.objects.filter(
        event_days__day__month=month
    ).distinct()

    if month.change_season and month.season_change_event:
        seasonal_event = CountEvent.objects.filter(pk=month.season_change_event_id).distinct()
        events_in_month = (events_in_month | seasonal_event).distinct()

    notes = CountMonthNote.objects.filter(month=month)

    days_with_events = []

    events_by_day = {}
    for ed in event_days:
        events_by_day.setdefault(ed.day_id, []).append(ed.event)

    for day in days:
        day_events = events_by_day.get(day.id, [])
        event_titles = [event.title for event in day_events]

        days_with_events.append({
            'day': day,
            'events': day_events,
            'has_events': bool(day_events),
            'event_titles': event_titles,
        })

    context = {
        'year': year,
        'month': month,
        'days_with_events': days_with_events,
        'events': events_in_month,
        'notes': notes,
    }

    return render(request, 'count/month_detail.html', context)


def day_detail_view(request, year_number, month_number, day_number):
    year = get_object_or_404(CountYear, number=year_number)
    month = get_object_or_404(CountMonth, year=year, number=month_number)
    day = get_object_or_404(CountDay, month=month, number=day_number)

    event_days = CountEventDay.objects.filter(day=day).select_related('event')
    events = [ed.event for ed in event_days]

    context = {
        'year': year,
        'month': month,
        'day': day,
        'events': events,
        'event_days': event_days,
    }
    return render(request, 'count/day_detail.html', context)


def event_detail_view(request, pk):
    event = get_object_or_404(CountEvent, id=pk)
    event_days = CountEventDay.objects.filter(event=event).select_related('day__month__year').order_by('day__month__number', 'day__number')

    days_in_event = [ed.day for ed in event_days]

    context = {
        'event': event,
        'event_days': event_days,
        'days_in_event': days_in_event,
        'days_count': len(days_in_event),
    }
    return render(request, 'count/event_detail.html', context)


def calendar_print_view(request, year_number=None):
    if year_number:
        years = get_object_or_404(CountYear, number=year_number)
    else:
        years = CountYear.objects.last()

    if not years:
        return render(request, 'count/no_data.html')

    months = CountMonth.objects.filter(year=years).order_by('number')
    days = CountDay.objects.filter(month__year=years).order_by('number')
    events = CountEvent.objects.filter(event_days__day__month__year=years).distinct()

    months_with_days = []
    for month in months:
        month_days = days.filter(month=month).order_by('number')
        days_with_event_info = []

        for day in month_days:
            has_events = CountEventDay.objects.filter(day=day).exists()
            event_titles = list(
                CountEventDay.objects.filter(day=day).values_list('event__title', flat=True)
            )

            days_with_event_info.append({
                'day': day,
                'has_events': has_events,
                'event_titles': event_titles,
            })

        months_with_days.append({
            'month': month,
            'days': days_with_event_info,
        })

    context = {
        'years': years,
        'months': months,
        'months_with_days': months_with_days,
        'days': days,
        'events': events,
    }
    return render(request, 'count/calendar_print.html', context)



def vs_gregorian_view(request, year_number):
    year = get_object_or_404(CountYear, number=year_number)
   
    if not year or not year.vs_gregorian_file:
        return render(request, "count/no_data.html")

    if not os.path.exists(year.vs_gregorian_file):
        return render(request, "count/no_data.html")

    with open(year.vs_gregorian_file, "r", encoding="utf-8") as f:
        calendar_html = f.read()

    context = {
        "year": year,
        "calendar_html": calendar_html
    }

    return render(request, "count/vs.html", context)