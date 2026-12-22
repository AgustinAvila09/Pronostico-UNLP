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

### Pruebas de regresión

Desde `Admin/`, con las dependencias de Poetry instaladas, ejecutá `poetry run python -m unittest discover -s tests -t . -v`. La opción `-t .` carga la configuración de `tests/__init__.py` para probar las migraciones en SQLite en memoria.

Desde `Portal/`, con Node.js 20 o posterior y las dependencias de `npm ci`, ejecutá estos comandos.

```sh
npm test
npm run test:browser
npm run build
```

La prueba de navegador inicia su propio Vite con datos simulados y usa Edge en Windows o Chrome en los demás sistemas. El navegador debe estar instalado. Podés elegir otro con `BROWSER_CHANNEL=chrome` o `BROWSER_CHANNEL=msedge`. Se verifican las cinco ciudades, el mapa, el contacto, la paginación, el recorte de portada y galería, y los textos largos en anchos de 320 a 1280 px.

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

- El portal permite encuadrar, ampliar y rotar cada imagen de portada y galería antes de guardar. Si se aplica el recorte, envía un PNG de **800 × 800** en el mismo campo del formulario. En caso contrario, envía el archivo elegido y el servidor aplica un recorte centrado. El servidor valida los archivos por contenido y conserva solo la imagen normalizada. Al volver a editar una noticia, el recorte parte de esa imagen guardada.
- Las imágenes se sirven en `/media/news/`. Para usar el volumen de medios del equipo, configurá `NEWS_MEDIA_ROOT` con la ruta de su subdirectorio de noticias. El valor local por defecto es `Admin/instance/media/news`.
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

## PATCH /api/v1/auth/me

Autenticado. Requiere `X-CSRF-Token`. RF 1.4: edita nombre y apellido (el email no se edita).

```json
{ "first_name": "Ana", "last_name": "Gómez" }
```

- `200`: el usuario actualizado (mismo formato que `GET /auth/me`).
- `422 validation_error`: nombre o apellido vacíos o de más de 50 caracteres.

## PATCH /api/v1/auth/password

Autenticado. Requiere `X-CSRF-Token`. RF 1.5. Disponible también con contraseña temporal.

```json
{ "current_password": "...", "new_password": "...", "new_password_confirmation": "..." }
```

- `200`: contraseña cambiada; devuelve el usuario con `must_change_password: false`.
- `422 validation_error`: contraseña actual incorrecta, nueva de menos de 8 caracteres o igual a la actual, o la confirmación no coincide (detalle en `fields`).

## POST /api/v1/auth/password/recover

Público. RF 1.6.

```json
{ "email": "ana@fcaglp.unlp.edu.ar" }
```

- Si el email es de un usuario activo, genera una contraseña temporal que **reemplaza a la actual**, marca `must_change_password: true` y la envía por mail.
- `200` siempre, con `{ "message": "Si el correo corresponde a una cuenta, se envió una contraseña temporal." }`, exista o no el email, para no revelar qué cuentas hay.
- `422 validation_error`: falta `email`.

# API de pronósticos

Carril Pronósticos (Elian). RF 2.1 a 2.6 y 2.8. Implementado en `Admin/src/web/api/forecasts.py`; las reglas están en `Admin/src/core/forecast_validation.py`.

Las rutas privadas usan la sesión, el CSRF y los errores comunes descriptos en la API de autenticación. Pueden usarlas pronosticadores y administradores. Fechas `YYYY-MM-DD` y horas `HH:MM`, en hora de Buenos Aires. Los números viajan como números.

| Método | Ruta | Permiso |
|---|---|---|
| GET | `/api/v1/forecasts` | `forecasts_index` |
| POST | `/api/v1/forecasts` | `forecasts_create` |
| GET | `/api/v1/forecasts/{id}` | `forecasts_show` |
| PUT | `/api/v1/forecasts/{id}` | `forecasts_update` |
| DELETE | `/api/v1/forecasts/{id}` | `forecasts_destroy` |
| GET | `/api/v1/forecasts/public` | público |
| GET | `/api/v1/cities` | público |

## POST /api/v1/forecasts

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

`days` y `daily_temperatures` llevan los cuatro días. Tramos de cada día:

| Día | Valores de `period` | `temperature` del tramo |
|---|---|---|
| 1 | `manana`, `tarde`, `noche` | obligatoria |
| 2 | `madrugada`, `manana`, `tarde`, `noche` | obligatoria |
| 3 y 4 | `madrugada_manana`, `tarde_noche` | no se usa: si se envía, se ignora |

Si la ciudad tiene `splits_urban_suburban: true`, cada elemento de `daily_temperatures` lleva `min_urban`, `max_urban`, `min_suburban` y `max_suburban` en lugar de `min` y `max`.

Valores permitidos:

- `condition`: `despejado`, `ligeramente nublado`, `algo nublado`, `parcialmente nublado`, `cubierto`, `neblinas`, `nieblas`, `lluvias`, `lluvias aisladas`, `lloviznas`, `lluvias y tormentas`, `lluvias y tormentas aisladas`, `tormentas aisladas`.
- `precipitation_probability`: `sin_probabilidad`, `0`, `0-10`, `10-40`, `40-70`, `70-100` (siempre texto). Obligatoria con lluvias, lloviznas o tormentas; opcional en el resto.
- `wind.intensity`: `leves`, `moderados`, `regulares`, `fuertes`.
- `wind.direction`: `norte`, `noreste`, `este`, `sudeste`, `sur`, `sudoeste`, `oeste`, `noroeste`.
- `wind.gusts_kmh`: número opcional. El ícono de viento se muestra cuando hay ráfagas.
- `description`: texto opcional de hasta 2000 caracteres, uno por pronóstico.

Responde `201` con el detalle y el encabezado `Location`.

### Errores que bloquean

`422 validation_error`. `fields` informa todos los problemas juntos; si la ciudad falta o no es válida, informa solo `city_id`. Las claves indican el lugar por número de día y tramo:

```json
{
  "error": "validation_error",
  "message": "Revisá los datos del pronóstico.",
  "fields": {
    "daily_temperatures.3.min": "La mínima no puede superar a la máxima.",
    "days.1.slots.manana.precipitation_probability": "Este campo es obligatorio.",
    "days.4": "Este campo es obligatorio."
  }
}
```

Además de los campos obligatorios y las listas, se valida que la mínima no supere a la máxima y que la temperatura del tramo esté entre ambas. En ciudades divididas, el rango va de la menor de las mínimas a la mayor de las máximas.

### Advertencias que no bloquean

El detalle trae `warnings`, vacío si no hay ninguna. El pronóstico se guarda igual.

```json
[
  {
    "code": "low_temperature",
    "field": "daily_temperatures.3.min",
    "message": "La temperatura mínima del Día 3 (-12 °C) es inferior a -10 °C."
  }
]
```

| `code` | Cuándo |
|---|---|
| `low_temperature` | Mínima inferior a -10 °C |
| `high_temperature` | Máxima superior a 45 °C |
| `negative_gusts` | Ráfagas negativas |
| `high_gusts` | Ráfagas superiores a 150 km/h |

## GET /api/v1/forecasts

Listado del panel. Acepta `page` y `per_page` (de 1 a 15, 15 por defecto). Ordena por fecha y hora de publicación, de la más reciente a la más antigua. No incluye los eliminados.

```json
{
  "items": [
    {
      "id": 1,
      "city": { "id": 3, "name": "La Plata", "province": "Buenos Aires", "splits_urban_suburban": true },
      "publication_date": "2026-12-17",
      "publication_time": "07:45",
      "created_at": "2026-12-16T18:20:00-03:00",
      "updated_at": null,
      "created_by": { "id": 2, "name": "María González" },
      "updated_by": null,
      "status": "unpublished"
    }
  ],
  "total": 1,
  "page": 1,
  "per_page": 15
}
```

`status` es `published` cuando ya llegaron la fecha y la hora de publicación, y `unpublished` en caso contrario.

## GET /api/v1/forecasts/{id}

Devuelve los campos del listado y agrega `city_id`, `description`, `daily_temperatures`, `days` y `warnings`. `days` y `daily_temperatures` tienen la misma forma que en el alta, así que sirven para precargar la edición. Cada día agrega su `date` (el día 1 es la fecha de publicación) y los opcionales sin valor vuelven como `null`. Responde `404 not_found` si no existe o fue eliminado.

## PUT /api/v1/forecasts/{id}

Recibe el mismo cuerpo que el alta, completo, y responde `200` con el detalle. Conserva el autor y registra `updated_by` y `updated_at`. Si ya fue publicado responde `409 already_published`.

## DELETE /api/v1/forecasts/{id}

Baja lógica: responde `204` y el pronóstico deja de aparecer en el panel y en el portal. También se puede eliminar un pronóstico publicado.

## GET /api/v1/forecasts/public

Devuelve `{ "items": [...] }` con el último pronóstico publicado de cada ciudad habilitada, ordenado por ciudad. Cada elemento tiene los campos del detalle, sin `created_by`, `updated_by`, `status`, `city_id` ni `warnings`.

- `city`: filtra por ID de ciudad.
- `date`: filtra por fecha de publicación. Sin este parámetro se muestran solo los pronósticos vigentes, cuyos cuatro días incluyen el actual.

La publicación es automática: cada consulta compara la fecha y hora de publicación con la actual. No hay tareas programadas.

## GET /api/v1/cities

Ciudades habilitadas, por orden alfabético. `flask seed` carga las cinco iniciales y pronósticos de muestra: uno publicado hoy por ciudad y, para La Plata y Tandil, otro para mañana sin publicar. Se puede volver a correr otro día para tener pronósticos vigentes. El alta y la baja (RF 3.4 y 3.5) corresponden al carril Auth & Administración.

```json
{
  "items": [
    {
      "id": 3,
      "name": "La Plata",
      "province": "Buenos Aires",
      "latitude": -34.92135,
      "longitude": -57.9545,
      "splits_urban_suburban": true
    }
  ]
}
```

## POST /api/v1/cities

Sólo administradores (`cities_create`). Requiere `X-CSRF-Token`. RF 3.4. Implementado en `Admin/src/web/api/cities_admin.py`.

```json
{ "name": "Tandil", "province": "Buenos Aires", "latitude": -37.32, "longitude": -59.13, "splits_urban_suburban": true }
```

- `201`: la ciudad creada (mismo formato que los ítems de `GET /cities`).
- Nombre + provincia son únicos, sin distinguir mayúsculas. Si esa ciudad existía dada de baja, se vuelve a habilitar con los datos nuevos.
- `422 validation_error`: nombre o provincia vacíos (máx. 120), latitud fuera de [-90, 90], longitud fuera de [-180, 180], `splits_urban_suburban` no booleano, o ciudad repetida.

## DELETE /api/v1/cities/{id}

Sólo administradores (`cities_destroy`). Requiere `X-CSRF-Token`. RF 3.5: baja lógica (`enabled = false`). Deja de aparecer en `GET /cities`; los pronósticos existentes se conservan. `204` OK · `404` si no existe o ya está dada de baja.

## Pendiente de confirmar

- El SRS pide advertir si el ícono no coincide con el texto del tiempo. Como ambos salen de `condition`, no pueden diferir y esa advertencia no existe.
- El SRS admite un rango para las ráfagas. La API acepta un único valor.
- El mockup no muestra la acción de eliminar en los pronósticos publicados. El RF 2.5 no lo restringe y la API lo permite.

# API de pronosticadores

Carril Auth & Administración (Gian). RF 3.1 a 3.3. Sólo administradores (`users_index`, `users_create`, `users_destroy`). Implementado en `Admin/src/web/api/users.py`.

Regla de contraseñas del sistema: mínimo 8 caracteres (`Admin/src/core/passwords.py`).

## GET /api/v1/users

Pronosticadores activos, ordenados por apellido. `?page=1&per_page=15` → `{ items, total, page, per_page }`. Cada ítem: `id`, `first_name`, `last_name`, `email`, `role`, `must_change_password`, `created_at`.

## POST /api/v1/users

```json
{ "first_name": "Ana", "last_name": "Gómez", "email": "ana@fcaglp.unlp.edu.ar" }
```

- Crea un `PRONOSTICADOR` con contraseña temporal aleatoria y `must_change_password: true`, y se la envía por mail (MailHog en desarrollo: `http://localhost:8025`).
- `201`: el usuario creado.
- `422 validation_error`: nombre o apellido vacíos o de más de 50 caracteres, email inválido o ya registrado (incluso dado de baja).
- `502 mail_error`: no se pudo enviar el mail; el usuario no se crea.

## DELETE /api/v1/users/{id}

Baja lógica de un pronosticador. Requiere `X-CSRF-Token`. `204` OK · `404` si no existe, ya fue dado de baja o es un administrador. Sus sesiones dejan de valer en la próxima request; sus pronósticos y noticias se conservan.

# API de contacto y redes

Carril Auth & Administración (Gian). RF 3.6. Implementado en `Admin/src/web/api/settings.py`.

## GET /api/v1/settings/contact

Público. Lo usa el portal (pie e Institucional).

```json
{ "email": "contacto@fcaglp.unlp.edu.ar", "instagram_url": "https://www.instagram.com/grupopronostico.unlp", "youtube_url": "https://www.youtube.com/@grupopronosticounlp" }
```

Los valores iniciales los carga la migración y son los que usaba `Portal/src/portalContact.js`. Una red vacía (`""`) no se muestra.

## PUT /api/v1/settings/contact

Sólo administradores (`settings_update`). Requiere `X-CSRF-Token`. Mismo cuerpo que la respuesta del GET.

- `200`: los datos guardados.
- `422 validation_error`: email vacío o inválido; `instagram_url` que no sea un enlace http(s) de instagram.com; `youtube_url` que no sea de youtube.com o youtu.be. Las redes pueden quedar vacías.
