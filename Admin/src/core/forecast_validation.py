"""Validaciones y advertencias del pronóstico (RF 2.1). No depende de Flask."""
import math
import re
from dataclasses import dataclass
from datetime import date, time

# Tramos de cada día, en el orden en que se muestran.
PERIODS_BY_DAY = {
    1: ("manana", "tarde", "noche"),
    2: ("madrugada", "manana", "tarde", "noche"),
    3: ("madrugada_manana", "tarde_noche"),
    4: ("madrugada_manana", "tarde_noche"),
}
# Sólo los tramos de estos días llevan temperatura propia.
DAYS_WITH_SLOT_TEMPERATURE = (1, 2)

RAINY_CONDITIONS = (
    "lluvias", "lluvias aisladas", "lloviznas", "lluvias y tormentas",
    "lluvias y tormentas aisladas", "tormentas aisladas",
)
CONDITIONS = (
    "despejado", "ligeramente nublado", "algo nublado", "parcialmente nublado",
    "cubierto", "neblinas", "nieblas", *RAINY_CONDITIONS,
)
PROBABILITIES = ("sin_probabilidad", "0", "0-10", "10-40", "40-70", "70-100")
WIND_INTENSITIES = ("leves", "moderados", "regulares", "fuertes")
WIND_DIRECTIONS = (
    "norte", "noreste", "este", "sudeste", "sur", "sudoeste", "oeste", "noroeste",
)

# Pares (mínima, máxima) según si la ciudad distingue zona urbana y suburbana.
SINGLE_TEMPERATURES = (("min", "max"),)
SPLIT_TEMPERATURES = (("min_urban", "max_urban"), ("min_suburban", "max_suburban"))

MAX_DESCRIPTION = 2000
REQUIRED = "Este campo es obligatorio."


@dataclass(frozen=True)
class ForecastInput:
    publication_date: date
    publication_time: time
    description: str | None
    # Por día: {"temperatures": {...}, "slots": [{...}]}
    days: dict[int, dict]


class ForecastValidationError(ValueError):
    def __init__(self, fields):
        super().__init__("Revisá los datos del pronóstico.")
        self.fields = fields


def validate_forecast_input(data: dict, splits_urban_suburban: bool) -> ForecastInput:
    """Normaliza la solicitud o informa todos los campos inválidos juntos."""
    fields = {}
    publication_date = _read_date(data.get("publication_date"), fields)
    publication_time = _read_time(data.get("publication_time"), fields)
    description = _read_description(data.get("description"), fields)

    pairs = SPLIT_TEMPERATURES if splits_urban_suburban else SINGLE_TEMPERATURES
    temperatures_by_day = _by_key(
        data.get("daily_temperatures"), "day", PERIODS_BY_DAY, "daily_temperatures", fields
    )
    slots_by_day = _by_key(data.get("days"), "day", PERIODS_BY_DAY, "days", fields)

    days = {}
    for day in PERIODS_BY_DAY:
        temperatures = {}
        if day in temperatures_by_day:
            temperatures = _read_temperatures(
                temperatures_by_day[day], pairs, f"daily_temperatures.{day}", fields
            )
        slots = []
        if day in slots_by_day:
            slots = _read_slots(slots_by_day[day].get("slots"), day, temperatures, fields)
        days[day] = {"temperatures": temperatures, "slots": slots}

    if fields:
        raise ForecastValidationError(fields)
    return ForecastInput(publication_date, publication_time, description, days)


def forecast_warnings(days: dict[int, dict]) -> list[dict]:
    """Advertencias que no bloquean la carga. Recibe `ForecastInput.days`."""
    warnings = []

    def warn(code, field, message):
        warnings.append({"code": code, "field": field, "message": message})

    for day, content in days.items():
        for name, value in content["temperatures"].items():
            field = f"daily_temperatures.{day}.{name}"
            if name.startswith("min") and value < -10:
                warn("low_temperature", field,
                     f"La temperatura mínima del Día {day} ({value:g} °C) es inferior a -10 °C.")
            if name.startswith("max") and value > 45:
                warn("high_temperature", field,
                     f"La temperatura máxima del Día {day} ({value:g} °C) supera los 45 °C.")
        for slot in content["slots"]:
            gusts = slot["gusts_kmh"]
            field = f"days.{day}.slots.{slot['period']}.wind.gusts_kmh"
            if gusts is not None and gusts < 0:
                warn("negative_gusts", field,
                     f"Las ráfagas del Día {day} tienen un valor negativo.")
            if gusts is not None and gusts > 150:
                warn("high_gusts", field,
                     f"Las ráfagas del Día {day} superan los 150 km/h: posible error de tipeo.")
    return warnings


# ---------------------------------------------------------------- lectura

def _is_number(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _read_number(value, field, fields, *, required=True):
    if value is None or value == "":
        if required:
            fields[field] = REQUIRED
        return None
    if not _is_number(value):
        fields[field] = "Ingresá un número."
        return None
    return float(value)


def _read_choice(value, choices, field, fields, *, required=True):
    if value is None or value == "":
        if required:
            fields[field] = REQUIRED
        return None
    if not isinstance(value, str) or value not in choices:
        fields[field] = "Elegí un valor de la lista."
        return None
    return value


def _read_date(value, fields):
    if value is None or value == "":
        fields["publication_date"] = REQUIRED
        return None
    try:
        if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError
        result = date.fromisoformat(value)
        # Margen para calcular las fechas de los días 2 a 4.
        if result.year > 9998:
            raise ValueError
        return result
    except ValueError:
        fields["publication_date"] = "Ingresá una fecha válida (AAAA-MM-DD)."
        return None


def _read_time(value, fields):
    if value is None or value == "":
        fields["publication_time"] = REQUIRED
        return None
    if not isinstance(value, str) or not re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", value):
        fields["publication_time"] = "Ingresá una hora válida (HH:MM)."
        return None
    return time.fromisoformat(value)


def _read_description(value, fields):
    if value is None:
        return None
    if not isinstance(value, str):
        fields["description"] = "Ingresá un texto."
        return None
    value = value.strip()
    if len(value) > MAX_DESCRIPTION:
        fields["description"] = f"Usá hasta {MAX_DESCRIPTION} caracteres."
    return value or None


def _by_key(items, key, expected, field, fields):
    """Indexa una lista por `key` y exige cada valor esperado una sola vez."""
    if not isinstance(items, list):
        fields[field] = REQUIRED if items is None else "Enviá una lista."
        return {}
    result = {}
    for item in items:
        value = item.get(key) if isinstance(item, dict) else None
        if type(value) not in (int, str) or value not in expected:
            fields[field] = f"Hay un elemento con `{key}` inválido."
        elif value in result:
            fields[f"{field}.{value}"] = "Está repetido."
        else:
            result[value] = item
    for value in expected:
        if value not in result:
            fields[f"{field}.{value}"] = REQUIRED
    return result


def _read_temperatures(item, pairs, field, fields):
    temperatures = {}
    for low, high in pairs:
        minimum = _read_number(item.get(low), f"{field}.{low}", fields)
        maximum = _read_number(item.get(high), f"{field}.{high}", fields)
        if minimum is not None:
            temperatures[low] = minimum
        if maximum is not None:
            temperatures[high] = maximum
        if minimum is not None and maximum is not None and minimum > maximum:
            fields[f"{field}.{low}"] = "La mínima no puede superar a la máxima."
    return temperatures


def _read_slots(items, day, temperatures, fields):
    field = f"days.{day}.slots"
    by_period = _by_key(items, "period", PERIODS_BY_DAY[day], field, fields)
    return [
        _read_slot(by_period[period], period, day, temperatures, f"{field}.{period}", fields)
        for period in PERIODS_BY_DAY[day] if period in by_period
    ]


def _read_slot(item, period, day, temperatures, field, fields):
    condition = _read_choice(item.get("condition"), CONDITIONS, f"{field}.condition", fields)
    probability = _read_choice(
        item.get("precipitation_probability"), PROBABILITIES,
        f"{field}.precipitation_probability", fields,
        required=condition in RAINY_CONDITIONS,
    )

    temperature = None
    if day in DAYS_WITH_SLOT_TEMPERATURE:
        temperature = _read_number(item.get("temperature"), f"{field}.temperature", fields)
        lows = [value for name, value in temperatures.items() if name.startswith("min")]
        highs = [value for name, value in temperatures.items() if name.startswith("max")]
        # Con zona urbana y suburbana, el rango abarca ambas zonas.
        if temperature is not None and lows and highs and not min(lows) <= temperature <= max(highs):
            fields[f"{field}.temperature"] = "Debe estar entre la mínima y la máxima del día."

    wind = item.get("wind")
    if not isinstance(wind, dict):
        wind = {}
    return {
        "period": period,
        "condition": condition,
        "precipitation_probability": probability,
        "temperature": temperature,
        "wind_intensity": _read_choice(
            wind.get("intensity"), WIND_INTENSITIES, f"{field}.wind.intensity", fields
        ),
        "wind_direction": _read_choice(
            wind.get("direction"), WIND_DIRECTIONS, f"{field}.wind.direction", fields
        ),
        "gusts_kmh": _read_number(
            wind.get("gusts_kmh"), f"{field}.wind.gusts_kmh", fields, required=False
        ),
    }
