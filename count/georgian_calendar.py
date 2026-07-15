import calendar

class GregorianYear:
    def __init__(self, number):
        if number < 1:
            raise ValueError("El año debe ser mayor que 0")
        self.number = number
        self.months = []

    def add_month(self, month):
        self.months.append(month)

    def __str__(self):
        return f"Año Gregoriano {self.number}"


class GregorianMonth:
    month_names = {i: calendar.month_name[i] for i in range(1, 13)}

    def __init__(self, number, year, change_season=False):
        if not 1 <= number <= 12:
            raise ValueError("Mes debe estar entre 1 y 12")
        self.number = number
        self.year = year
        self.change_season = change_season
        self.days = []
        year.add_month(self)

    def add_day(self, day):
        self.days.append(day)

    def name(self):
        return self.month_names[self.number]

    def __str__(self):
        return f"{self.name()} {self.year.number}"


class GregorianDay:
    def __init__(self, number, month):
        if not 1 <= number <= 31:
            raise ValueError("Día debe estar entre 1 y 31")
        self.number = number
        self.month = month
        month.add_day(self)

    def __str__(self):
        return f"{self.month} - Día {self.number}"


# Ejemplo de uso
year = GregorianYear(2026)

# Orden personalizado de meses (octubre a septiembre)
months_order = [10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8, 9]

# Crear meses
for m in months_order:
    GregorianMonth(m, year)

# Imprimir calendario ordenado
with open("calendario_ordenado.txt", "w", encoding="utf-8") as f:
    for m in year.months:
        f.write(f"\n{m.name()} {year.number}\n")
        f.write(calendar.month(year.number, m.number))