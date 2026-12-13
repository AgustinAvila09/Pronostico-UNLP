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
