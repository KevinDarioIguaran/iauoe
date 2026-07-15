from .models import (
    CountYear, CountMonth, CountDay, CountEvent, CountEventDay,
    GregorianYear, GregorianDay, GregorianMonth, GregorianEvent, GregorianEventDay
)


def apply_sabbath(year_obj, DayModel, EventModel, EventDayModel, start_day_number, change_season_months=[1,4,7,10], sabbath_title="Sabbath"):
    all_days = list(
        DayModel.objects
        .filter(month__year=year_obj)
        .order_by('month__number', 'number')
        .select_related('month')
    )

    if not all_days:
        raise ValueError("No days found for this year")

    if start_day_number < 1 or start_day_number > len(all_days):
        raise ValueError("Start day is out of range")

    sabbath_event, _ = EventModel.objects.get_or_create(
        title=sabbath_title,
        defaults={
            "description": "Day of rest",
            "justification": "Weekly count",
        }
    )

    index = start_day_number - 1
    last_reset_month = None

    while index < len(all_days):
        current_day = all_days[index]

        EventDayModel.objects.get_or_create(
            event=sabbath_event,
            day=current_day,
        )

        next_index = index + 7
        if next_index >= len(all_days):
            break

        next_day = all_days[next_index]

        if next_day.month.number in change_season_months and next_day.month.number != last_reset_month:
            reset_day = next(
                d for d in all_days if d.month.number == next_day.month.number and d.number == 3
            )
            index = all_days.index(reset_day)
            last_reset_month = next_day.month.number
        else:
            index = next_index

    return f"Successfully applied Sabbath for year {year_obj.number}"