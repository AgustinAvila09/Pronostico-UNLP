# API de noticias

Carril Portal público + Noticias (Matita). Las operaciones de lectura de los RF 4.4 a 4.7 son públicas y usan el prefijo `/api/v1`. El alta y la edición requieren sesión de pronosticador o administrador.

## GET /api/v1/news

Parámetros:

- `page`: entero positivo, 1 por defecto.
- `per_page`: entero entre 1 y 15, 15 por defecto. El listado público usa 15.
- `featured=true` o `pinned=true`: filtran las destacadas o la fija antes de paginar. Si se combinan, se aplican ambos filtros. El inicio recorre las páginas de destacadas y consulta la fija con `per_page=1`.

Orden de más reciente a más antigua por fecha de creación, con ID descendente para desempatar. Una página fuera del rango devuelve `items: []`.

```json
{
  "items": [
    {
      "id": 1,
      "title": "Observaciones meteorológicas",
      "summary": "El equipo registró las condiciones del tiempo de la región.",
      "cover_url": "/demo/estacion-meteorologica.jpg",
      "author": "Grupo de Pronóstico",
      "created_at": "2026-12-08T09:00:00-03:00",
      "featured": true,
      "pinned": false
    }
  ],
  "total": 1,
  "page": 1,
  "per_page": 15
}
```

El resumen tiene hasta 150 caracteres, incluida la elipsis si se trunca. El inicio muestra hasta 70. Las fechas se devuelven en ISO 8601 con la zona de Buenos Aires.

## GET /api/v1/news/{id}

Devuelve los campos de la tarjeta y agrega:

```json
{
  "body": "El equipo registró las condiciones del tiempo de la región.",
  "gallery": [
    { "url": "/demo/estacion-meteorologica.jpg", "alt": "Estación en un campo" }
  ],
  "updated_by": null,
  "updated_at": null
}
```

El detalle devuelve `body` como texto plano y `body_html` con el contenido enriquecido saneado. Las noticias anteriores al alta enriquecida tienen `body_html: null`.

El ID inexistente devuelve 404 con `{"error":"not_found","message":"La noticia no está disponible.","fields":{}}`. Los filtros o parámetros de paginación inválidos devuelven 422 con el mismo formato y el detalle por campo.

## Datos de desarrollo

Desde `Admin/`, con la base de desarrollo configurada:

```sh
flask --app src.web:create_app db upgrade
flask --app src.web:create_app seed-news
```

Para PostgreSQL con psycopg 3, configurar `DATABASE_URL` con el esquema `postgresql+psycopg://`. El comando de carga es optativo y se vuelve a ejecutar sin duplicar las noticias de muestra.

Vue usa la API con `VITE_USE_MOCKS=false` y los datos simulados con `VITE_USE_MOCKS=true` (valor por defecto para desarrollo). Reiniciar Vite después de cambiarlo.

## Prueba de gestión

En desarrollo con mocks, `/dev/panel-noticias` permite probar los roles de pronosticador y administrador. Los cambios de alta, edición, destacada y fija se reflejan de inmediato en el portal simulado de la misma pestaña. Al recargar se recuperan los datos originales.

Con `VITE_USE_MOCKS=false`, el listado privado y el formulario en `/panel/noticias` usan la API de Flask. Para abrirlos hace falta una sesión activa. El formulario envía el token CSRF cargado por el almacén de sesión y vuelve al listado al guardar.

El panel permite destacar, fijar y eliminar con una sesión real. Según el SRS, los pronosticadores y administradores pueden destacar o eliminar. Solo administración puede fijar o desfijar.

## Escritura

Toda escritura requiere la sesión del panel por cookie y el encabezado `X-CSRF-Token`. El servidor verifica el rol y obtiene el autor o editor de la sesión.

### POST /api/v1/news y PUT /api/v1/news/{id}

Disponibles para pronosticadores y administradores. Enviar `multipart/form-data` con una parte de texto `data` que contiene JSON y los archivos en partes separadas. Ejemplo de alta:

```json
{
  "title": "Nueva estación meteorológica",
  "body_html": "<p>Empezamos a registrar <strong>precipitaciones</strong>.</p>",
  "gallery": [
    { "file": "gallery_0", "alt": "Pluviómetro en la estación" }
  ]
}
```

Adjuntar la portada como `cover` y el archivo de la galería como `gallery_0`. La lista `gallery` admite hasta cinco elementos y define su orden. En edición, omitir `cover` conserva la portada actual. Una imagen existente puede conservarse con `{"existing_index":0,"alt":"Pluviómetro en la estación"}`. El índice corresponde a la galería de la noticia que se edita. Una lista vacía elimina todas las imágenes adicionales de la noticia.

- El servidor valida los archivos por contenido y publica la portada en **800 × 800**. El alta aplica recorte centrado. Las imágenes se sirven en `/media/news/`. Para usar el volumen de medios del equipo, configurá `NEWS_MEDIA_ROOT` con la ruta de su subdirectorio de noticias. El valor local por defecto es `Admin/instance/media/news`.
- El validador de escritura admite JPG, PNG y WebP estáticos de hasta 10 MiB y 25 megapíxeles por archivo. Normaliza las imágenes a JPEG de 800 × 800. El título admite hasta 200 caracteres y el cuerpo enriquecido hasta 50.000 caracteres de HTML.
- `body_html` representa el cuerpo enriquecido. El servidor conserva únicamente el formato admitido por el editor y devuelve también `body` como texto plano para los resúmenes.
- El alta responde `201` con el detalle y `Location`, y publica de inmediato. Registra autor y fecha de creación, con los campos de última edición vacíos. La edición responde `200` con el detalle, conserva autor y fecha de creación y registra el editor y la fecha de edición. Los archivos de la API que ya no están asociados a la noticia se retiran después de guardar la edición.
- Ambas operaciones pueden devolver `413` si el formulario supera 61 MiB y `415` si el formato es incorrecto. La edición devuelve `404` si la noticia no existe.

### PATCH /api/v1/news/{id}/featured y /pinned

- `/featured` acepta `{"featured":true}` o `{"featured":false}` para pronosticadores y administradores.
- `/pinned` acepta `{"pinned":true}` o `{"pinned":false}` solo para administradores. Si hay otra fija, fijar devuelve `409 pinned_conflict` con `fields.pinned_id` y `fields.pinned_title`. Después de confirmar, el cliente reenvía `{"pinned":true,"replace_pinned_id":2}`. Si la fija cambió, el servidor devuelve otro `409` con los datos actualizados. Si ya no hay fija, ambos campos vuelven como `null`. El servidor cambia ambas marcas en una sola transacción.
- Ambas rutas responden `200` con el detalle actualizado. Los errores conservan el formato `{error, message, fields}`: `401` sin sesión, `403` sin permiso, `404` para noticia inexistente y `422` para datos inválidos.

### DELETE /api/v1/news/{id}

Disponible para pronosticadores y administradores. El panel pide confirmación. El servidor aplica baja física según el RF 4.3 y responde `204` sin cuerpo. Después de confirmar el borrado en la base, retira los archivos de la noticia que fueron subidos mediante la API. El detalle público devuelve `404` desde ese momento.

# API de autenticación

Carril Auth & Administración (Gian). RF 1.1 y 1.2. Implementado en `Admin/src/web/api/auth.py`.

## Convenciones de sesión

- Sesión de Flask en la cookie `pronostico_session` (`HttpOnly`, `SameSite=Lax`, `Secure` sólo en producción). El navegador la envía sola; el front no la lee ni la guarda.
- La sesión vence tras **2 h sin actividad**. Al vencer, cualquier ruta privada responde `401` y el front debe volver al login.
- **CSRF:** el login y `GET /auth/me` devuelven `csrf_token`. El front lo guarda en memoria (Pinia, nunca en `localStorage`) y lo envía en el header `X-CSRF-Token` en todo `POST`, `PUT`, `PATCH` y `DELETE` de rutas privadas. Si falta o no coincide: `403 csrf_failed`. Tras recargar la página, se recupera con `GET /auth/me`.
- En el backend, la sesión guarda `usuario_id` y `csrf_token` (claves acordadas con el carril de Pronósticos).
- Rutas privadas: decorador `@login_required` (sólo sesión) o `@permiso_requerido("modulo_accion")` (sesión + permiso del rol), definidos en `Admin/src/web/auth.py`. Permisos por rol en `Admin/src/core/permissions.py` (SRS §2.3).
- Usuario con contraseña temporal (`must_change_password: true`): sólo puede usar `/auth/me`, `/auth/logout` y el cambio de contraseña; el resto responde `403 password_change_required`.
- Usuario dado de baja: su sesión deja de valer en la siguiente request (`401`).

Errores comunes de rutas privadas: `401 unauthorized` (sin sesión), `403 csrf_failed`, `403 forbidden` (rol sin permiso), `403 password_change_required`.

## POST /api/v1/auth/login

Público.

```json
{ "email": "admin@fcaglp.unlp.edu.ar", "password": "..." }
```

- El email se compara sin distinguir mayúsculas ni espacios al inicio o al final.
- `200`: datos del usuario y `csrf_token` (ver `GET /auth/me`). Setea la cookie de sesión.
- `422 validation_error`: falta `email` o `password`, con detalle en `fields`.
- `401 invalid_credentials`: email inexistente, contraseña incorrecta o usuario dado de baja. El mensaje es siempre el mismo para no revelar qué emails existen.

## POST /api/v1/auth/logout

Autenticado. Requiere `X-CSRF-Token`.

- `204`: sesión cerrada (la cookie se borra).
- `401` sin sesión · `403 csrf_failed`.

## GET /api/v1/auth/me

Autenticado. El front lo llama al arrancar para saber si hay sesión y qué rol tiene.

```json
{
  "id": 1,
  "first_name": "Administrador",
  "last_name": "FCAG",
  "email": "admin@fcaglp.unlp.edu.ar",
  "role": "ADMIN",
  "must_change_password": false,
  "csrf_token": "agUJip2HNNH74_z3cTDpnivAmMoLyjZEMgaUFFjlQdU"
}
```

- `role`: `ADMIN` o `PRONOSTICADOR`.
- `401` sin sesión.

# API de pronósticos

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
