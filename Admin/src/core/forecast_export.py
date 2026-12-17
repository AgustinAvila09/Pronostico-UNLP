from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


HEADERS = [
    "ID Pronóstico",
    "Ciudad",
    "Fecha publicación",
    "Hora publicación",
    "Pronosticador",
    "Día #",
    "T. Mín (°C)",
    "T. Máx (°C)",
    "T. Mín Urbana (°C)",
    "T. Mín Suburbana (°C)",
    "T. Máx Urbana (°C)",
    "T. Máx Suburbana (°C)",
    "Franja",
    "Estado / Condición",
    "Prob. Precipitación",
    "Temp. Franja (°C)",
    "Intensidad Viento",
    "Dirección Viento",
    "Ráfagas (km/h)",
    "Descripción extendida",
]


def build_forecasts_workbook(forecasts) -> BytesIO:
    """Genera un archivo Excel (.xlsx) en memoria con el detalle de los pronósticos."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Pronósticos"

    # Encabezados con estilo básico legible
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    ws.append(HEADERS)
    for col_idx in range(1, len(HEADERS) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # Filas de datos (una fila por franja horaria de cada día)
    for f in forecasts:
        city_name = f.city.name if f.city else ""
        forecaster_name = (
            f"{f.forecaster.first_name} {f.forecaster.last_name}".strip()
            if f.forecaster
            else ""
        )
        pub_date = f.publication_date.strftime("%Y-%m-%d") if f.publication_date else ""
        pub_time = f.publication_time.strftime("%H:%M") if f.publication_time else ""

        if not f.days:
            ws.append([
                f.id, city_name, pub_date, pub_time, forecaster_name,
                "", "", "", "", "", "", "", "", "", "", "", "", "", "",
                f.extended_description or "",
            ])
            continue

        for day in f.days:
            if not day.slots:
                ws.append([
                    f.id, city_name, pub_date, pub_time, forecaster_name,
                    day.day_number,
                    day.min_temperature, day.max_temperature,
                    day.min_temperature_urban, day.min_temperature_suburban,
                    day.max_temperature_urban, day.max_temperature_suburban,
                    "", "", "", "", "", "", "",
                    f.extended_description or "",
                ])
                continue

            for slot in day.slots:
                ws.append([
                    f.id, city_name, pub_date, pub_time, forecaster_name,
                    day.day_number,
                    day.min_temperature, day.max_temperature,
                    day.min_temperature_urban, day.min_temperature_suburban,
                    day.max_temperature_urban, day.max_temperature_suburban,
                    slot.period, slot.condition,
                    slot.precipitation_probability or "",
                    slot.temperature,
                    slot.wind_intensity, slot.wind_direction,
                    slot.gusts_kmh,
                    f.extended_description or "",
                ])

    # Ajuste automático simple del ancho de columnas
    for column_cells in ws.columns:
        max_len = max(len(str(c.value or "")) for c in column_cells)
        col_letter = column_cells[0].column_letter
        ws.column_dimensions[col_letter].width = min(max_len + 3, 45)

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer