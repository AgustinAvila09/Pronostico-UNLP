# API pública de noticias

Contrato de lectura del carril Portal público + Noticias (Matita). Cubre RF 4.4 a 4.7. Las rutas son públicas y usan el prefijo `/api/v1`.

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

La lectura inicial devuelve el cuerpo como texto, con párrafos separados por líneas en blanco. El formato enriquecido y la administración de imágenes se definirán con el editor de noticias.

El ID inexistente devuelve 404 con `{"error":"not_found","message":"La noticia no está disponible.","fields":{}}`. Los filtros o parámetros de paginación inválidos devuelven 422 con el mismo formato y el detalle por campo.

## Datos de desarrollo

Desde `Admin/`, con la base de desarrollo configurada:

```sh
flask --app src.web:create_app db upgrade
flask --app src.web:create_app seed-news
```

Para PostgreSQL con psycopg 3, configurar `DATABASE_URL` con el esquema `postgresql+psycopg://`. El comando de carga es optativo y se vuelve a ejecutar sin duplicar las noticias de muestra.

Vue usa la API con `VITE_USE_MOCKS=false` y los datos simulados con `VITE_USE_MOCKS=true` (valor por defecto para desarrollo). Reiniciar Vite después de cambiarlo.
