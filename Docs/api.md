# Contrato de API

Estado: borrador del carril de Pronósticos, pendiente de revisión con Panel y Auth/Admin.

## Convenciones

- Prefijo `/api/v1`.
- Las rutas privadas usan la cookie de sesión `httpOnly`; el autor se obtiene de la sesión y no se recibe en el cuerpo de la solicitud.
- Las rutas privadas prevén el uso de `@permiso_requerido(...)` (aún comentado) para autenticación y permisos: `forecasts_index` al listar, `forecasts_create` al crear, `forecasts_show` al consultar y `forecasts_update` al editar.
- Integración provisional de Auth: el identificador de sesión se lee de `usuario_id`; las solicitudes `POST` envían `X-CSRF-Token`, que debe coincidir con `csrf_token` en la sesión. Confirmar estas claves con Gian al integrar su carril.
- Fechas `YYYY-MM-DD`, horas `HH:MM` y zona horaria `America/Argentina/Buenos_Aires`.
- Errores de validación: `{ "error": "validation_error", "message": "...", "fields": { "campo": "detalle" } }`.
- Listados: `?page=1&per_page=15` y respuesta `{ "items": [], "total": 0, "page": 1, "per_page": 15 }`.
- Mientras dure la etapa de modelos y endpoints, los valores numéricos de las respuestas de ejemplo se serializan como strings.

## Pronósticos

### Estado temporal para desarrollo

- `GET /forecasts`, `GET /forecasts/{id}`, `POST /forecasts` y `PUT /forecasts/{id}` devuelven el JSON de ejemplo de este documento; no consultan ni modifican la base de datos.
- El `POST` y el `PUT` no procesan el cuerpo enviado.
- Todos los valores del ejemplo se serializan como string, incluidas fechas y números, para chequear el formato del JSON.
- Esta implementación provisoria no aplica autenticación ni CSRF ni validaciones. No representa el contrato final ni debe exponerse como funcionalidad de producción.

### POST `/api/v1/forecasts`

- Dueño: Elian · Rol: autenticado · RF: 2.1.
- Solicitud JSON:

```json
{
  "city_id": 1,
  "publication_date": "2026-12-09",
  "publication_time": "14:30",
  "description": "Probabilidad de lluvias hacia la tarde.",
  "daily_temperatures": [
    { "day": 1, "min": 12, "max": 24 },
    { "day": 2, "min": 10, "max": 22 },
    { "day": 3, "min": 9, "max": 23 },
    { "day": 4, "min": 11, "max": 25 }
  ],
  "days": [
    {
      "day": 1,
      "slots": [
        {
          "period": "manana",
          "condition": "algo nublado",
          "temperature": 18,
          "wind": { "intensity": "moderados", "direction": "noreste" }
        },
        {
          "period": "tarde",
          "condition": "lluvias",
          "precipitation_probability": "10-40",
          "temperature": 22,
          "wind": {
            "intensity": "regulares",
            "direction": "sudeste",
            "gusts_kmh": 70
          }
        },
        {
          "period": "noche",
          "condition": "cubierto",
          "temperature": 16,
          "wind": { "intensity": "leves", "direction": "sur" }
        }
      ]
    },
    {
      "day": 2,
      "slots": [
        {
          "period": "madrugada",
          "condition": "despejado",
          "temperature": 12,
          "wind": { "intensity": "leves", "direction": "este" }
        },
        {
          "period": "manana",
          "condition": "algo nublado",
          "temperature": 16,
          "wind": { "intensity": "moderados", "direction": "noreste" }
        },
        {
          "period": "tarde",
          "condition": "cubierto",
          "temperature": 21,
          "wind": { "intensity": "regulares", "direction": "sur" }
        },
        {
          "period": "noche",
          "condition": "despejado",
          "temperature": 15,
          "wind": { "intensity": "leves", "direction": "oeste" }
        }
      ]
    },
    {
      "day": 3,
      "slots": [
        {
          "period": "madrugada_manana",
          "condition": "neblinas",
          "wind": { "intensity": "leves", "direction": "norte" }
        },
        {
          "period": "tarde_noche",
          "condition": "parcialmente nublado",
          "wind": { "intensity": "moderados", "direction": "noroeste" }
        }
      ]
    },
    {
      "day": 4,
      "slots": [
        {
          "period": "madrugada_manana",
          "condition": "lluvias y tormentas",
          "precipitation_probability": "40-70",
          "wind": { "intensity": "fuertes", "direction": "sudeste" }
        },
        {
          "period": "tarde_noche",
          "condition": "lluvias",
          "precipitation_probability": "10-40",
          "wind": { "intensity": "regulares", "direction": "sur" }
        }
      ]
    }
  ]
}
```

`days` debe contener los cuatro días, cada uno con sus tramos en el orden establecido en RF 2.1:

| Día | Valores válidos de `period` |
|---|---|
| 1 | `manana`, `tarde`, `noche` |
| 2 | `madrugada`, `manana`, `tarde`, `noche` |
| 3 | `madrugada_manana`, `tarde_noche` |
| 4 | `madrugada_manana`, `tarde_noche` |

Para una ciudad con división urbana/suburbana, cada elemento de `daily_temperatures` usa `min_urban`, `min_suburban`, `max_urban` y `max_suburban` en lugar de `min` y `max`.

Valores permitidos:

- `condition`: `despejado`, `ligeramente nublado`, `algo nublado`, `parcialmente nublado`, `cubierto`, `neblinas`, `nieblas`, `lluvias`, `lluvias aisladas`, `lloviznas`, `lluvias y tormentas`, `lluvias y tormentas aisladas`, `tormentas aisladas`.
- `precipitation_probability`: `sin_probabilidad`, `0`, `0-10`, `10-40`, `40-70`, `70-100`.
- `wind.intensity`: `leves`, `moderados`, `regulares`, `fuertes`.
- `wind.direction`: `norte`, `noreste`, `este`, `sudeste`, `sur`, `sudoeste`, `oeste`, `noroeste`.

La probabilidad es obligatoria para condiciones con lluvia, llovizna o tormenta. `temperature` es obligatoria sólo en los tramos de los días 1 y 2; `gusts_kmh` es opcional. El ícono de viento se deriva de la presencia de ráfagas.
`city_id` debe identificar una ciudad habilitada. El servidor obtiene el creador de la sesión autenticada.

- `201`: devuelve el pronóstico creado.
- `422`: error de validación con la estructura uniforme definida arriba. Las advertencias del RF 2.1 no bloquean la creación y se incluirán en `warnings` con `code`, `field` y `message`.
- `401`: falta una sesión autenticada.
- `403`: falta el token CSRF o no coincide con el de la sesión.
- La respuesta `201` contiene `id`, los datos enviados normalizados, `created_by` obtenido de la sesión y `warnings`.

### GET `/api/v1/forecasts`

- Dueño: Elian · Rol: autenticado · RF: 2.6 (integración con Panel).
- Respuesta paginada según las convenciones del contrato.
- Los pronósticos eliminados lógicamente no aparecen.
- Cada elemento devuelve los datos del pronóstico, incluidos `created_by` y `created_at`.

### GET `/api/v1/forecasts/{id}`

- Dueño: Elian · Rol: autenticado.
- Devuelve el pronóstico solicitado; un pronóstico inexistente o eliminado no se expone.

### DELETE `/api/v1/forecasts/{id}`

- Dueño: Elian · Rol: autenticado · RF: 2.5.
- Realiza baja lógica; no elimina físicamente el registro.

### GET `/api/v1/forecasts/public?city={city_id}&date={YYYY-MM-DD}`

- Dueño: Elian · Rol: público · RF: 2.3 y 2.8.
- Sólo expone pronósticos no eliminados cuya fecha de publicación ya llegó.

## Pendiente de confirmar antes de congelar

- RF 2.4 requiere edición, pero la tabla de endpoints del plan no indica el método HTTP para esa operación. Confirmar con el equipo si será `PUT /api/v1/forecasts/{id}` antes de incorporarlo.
- El mockup muestra validación mínima ≤ máxima, mientras que el SRS no la especifica. No se bloquea por esa regla hasta confirmarla.
- El SRS menciona advertir si el ícono no coincide con el texto, pero el formulario deriva ambos de `condition` y no define campos separados. Confirmar el comportamiento con Panel.
- El SRS menciona advertencias para valores negativos de viento, pero el formulario sólo captura intensidad categórica y ráfagas numéricas. Confirmar si falta un campo acordado; por ahora sólo se puede revisar el valor de ráfagas.
- El SRS menciona una descripción extendida opcional, pero no especifica si pertenece al pronóstico o a cada tramo.
- Acordar con Panel los campos de salida que necesita para autor y estado del listado; el SRS pide mostrar fecha de publicación, fecha de creación, autor y estado, pero no define el formato del autor ni los valores de estado.
- El listado implementado aún no incluye `status`; acordar sus valores antes de completar la integración con Panel.
