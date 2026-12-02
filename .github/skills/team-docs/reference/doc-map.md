# Mapa de la documentación del equipo

Índice de `Docs/` para no leer documentos completos al pedo. **Si algo acá difiere del documento, gana el documento**: corregí este archivo.

```powershell
python .github/skills/team-docs/scripts/docs_index.py toc <doc>
python .github/skills/team-docs/scripts/docs_index.py show <doc>#<ancla>
python .github/skills/team-docs/scripts/docs_index.py search "texto"
```

## 1. Qué documento responde qué

| Pregunta | Documento | Ancla |
|---|---|---|
| ¿Qué hace exactamente este RF? ¿Qué campos pide? | `Docs/ESPECIFICACIONES.md` | `#rf-<n>-<n>-<slug>` |
| ¿Cuál es el objetivo y el alcance del producto? | `Docs/ESPECIFICACIONES.md` | `#1-1-proposito`, `#1-2-alcance`, `#2-1-perspectiva-del-producto` |
| ¿Qué funciones ofrece el producto? | `Docs/ESPECIFICACIONES.md` | `#2-2-funciones-del-producto` |
| ¿Qué significan SMN, PMP, target, timestamp de emisión? | `Docs/ESPECIFICACIONES.md` | `#1-3-definiciones-acronimos-y-abreviaturas` |
| ¿De dónde salieron los requisitos? | `Docs/ESPECIFICACIONES.md` | `#1-4-referencias`, `#1-5-resumen-general-overview` |
| ¿Qué roles pueden hacer esto? | `Docs/ESPECIFICACIONES.md` | `#2-3-caracteristicas-de-los-usuarios` |
| ¿Qué queda fuera del proyecto? ¿Supuestos? | `Docs/ESPECIFICACIONES.md` | `#2-4-restricciones-generales`, `#2-5-supuestos-y-dependencias` |
| ¿Qué RNF aplican? ¿Hay integraciones externas? | `Docs/ESPECIFICACIONES.md` | `#3-2-requerimientos-no-funcionales`, `#3-3-interfaces-externas` |
| ¿Cómo se ve esta pantalla? | `Docs/MOCKUPS.html` | `#s-<pantalla>` |
| ¿Entra, es *stretch* o queda fuera en estas 3 semanas? | `Docs/PLAN-EQUIPO.html` | `#alcance` |
| ¿Cómo se usa el plan? | `Docs/PLAN-EQUIPO.html` | `#uso` |
| ¿Stack, auth, imágenes, placas? | `Docs/PLAN-EQUIPO.html` | `#stack` |
| ¿Dónde va cada carpeta? | `Docs/PLAN-EQUIPO.html` | `#repo` |
| ¿Cómo expongo el endpoint? ¿Errores, paginación, roles? | `Docs/PLAN-EQUIPO.html` | `#contrato` |
| ¿Quién es dueño de qué? | `Docs/PLAN-EQUIPO.html` | `#carriles` |
| ¿Fechas e hitos? | `Docs/PLAN-EQUIPO.html` | `#calendario` |
| ¿Cómo trabajamos? ¿Definition of Done? | `Docs/PLAN-EQUIPO.html` | `#reglas` |
| ¿Qué RF cubre mi tarea y en qué semana? | `Docs/PLAN-EQUIPO.html` | `#trazabilidad` |
| ¿Qué revisar antes de entregar? | `Docs/PLAN-EQUIPO.html` | `#checklist` |
| ¿Qué puede salir mal? | `Docs/PLAN-EQUIPO.html` | `#riesgos` |
| ¿Qué hago las primeras 48 h? | `Docs/PLAN-EQUIPO.html` | `#arranque` |

## 2. Estado de los documentos

| Ruta | Para qué | Estado |
|---|---|---|
| `Docs/ESPECIFICACIONES.md` | SRS completo: introducción, descripción general, funciones, usuarios y roles, restricciones, supuestos, RF, RNF e interfaces externas | ✅ existe |
| `Docs/PLAN-EQUIPO.html` | plan de 3 semanas: uso, alcance, stack, repo, contrato, carriles, calendario, reglas, trazabilidad, checklist, riesgos y arranque | ✅ existe |
| `Docs/MOCKUPS.html` | mockups navegables de las 15 pantallas (portal, panel y admin) | ✅ existe |
| `docs/api.md` | contrato vivo entre carriles | ❌ a crear (`#repo`, día 1) |
| `docs/decisiones.md` | ADRs cortas, 5 líneas | ❌ a crear |
| `docs/runbook.md` | instalación y operación | ❌ a crear |

Estructura del SRS: `#1-introduccion` (propósito, alcance, definiciones, referencias, overview) · `#2-descripcion-general` (perspectiva, funciones, usuarios, restricciones, supuestos) · `#3-requerimientos-especificos` (`#3-1-requerimientos-funcionales` con `#3-1-1-backlog-de-epicas-y-funcionalidades`, `#3-2-requerimientos-no-funcionales`, `#3-3-interfaces-externas`). Las épicas del SRS son `#epica-3-gestion-administrativa` y `#epica-4-gestion-de-contenido-noticias`; las épicas 1 y 2 aparecen sólo como comentario de objetivo dentro de `#rf-1-6-recuperar-contrasena`.

## 3. Hechos duros

**Ventana:** 2 → 23 dic 2026 · 15 días hábiles · feriado 8/12 · feature freeze 16/12 · entrega 23/12 con tag `v1.0.0-mvp`.

**Stack:** Flask + Flask-SQLAlchemy + Flask-Migrate (Alembic) + Marshmallow · Vue 3 + Vite + Pinia + Vue Router · PostgreSQL 16 + pgAdmin 4 · Compose con `db`, `pgadmin`, `api`, `web` · sesión con cookie `httpOnly` + CSRF · imágenes en volumen `/media` servido por la API · placas JPG con componente Vue + `html-to-image` · MailHog en desarrollo, SMTP institucional por `.env`.

**URLs de desarrollo:** web `localhost:5173` · api `localhost:5000` · pgAdmin `localhost:5050`.

**Ciudades del sistema:** Bahía Blanca, Junín, La Plata, Mar del Plata, Tandil.

**Roles** (`#2-3-caracteristicas-de-los-usuarios`): *Administrador* (todo), *Pronosticador* (pronósticos + noticias; sin admin de usuarios/ciudades/contacto, sin noticia fija), *Público general* (sólo lectura del portal).

**Alcance comprometido (*ENTRA*):** infra con `docker compose up`; auth completo con roles aplicados en backend; pronósticos (alta con 4 días y tramos, validaciones y advertencias del RF 2.1, listado, edición, baja lógica); placas 1 y 2 con preview y JPG; publicación automática por fecha; noticias (ABM, paginado 15, detalle, destacadas, fija, carrusel, banner); admin de pronosticadores, ciudades, contacto y redes; entrega instalada con seed y runbook.

***Stretch* (se recorta primero):** recupero de clave por email real (RF 1.6), mapa Leaflet, cropper 800×800, tests automatizados de flujos críticos.

***FUERA*:** despliegue en `unlp.edu.ar` (responsabilidad de la Facultad), notificaciones, analítica, i18n, accesibilidad avanzada, auditoría histórica completa.

## 4. Carriles y dueños

| Persona | Carril | Foco |
|---|---|---|
| Agustin | Infra & Datos | compose, Postgres, pgAdmin, Alembic, CI, seeds, build prod, deploy local, runbook |
| Gian | Auth & Administración | usuarios, roles, sesión, perfil, ABM pronosticadores, ciudades, contacto y redes, mails |
| Elian | Pronósticos · backend | modelo de pronóstico, validaciones RF 2.1, publicación por fecha, endpoints públicos, export JPG |
| Jero | Panel privado · frontend | login, layout, guardas, listado, formulario de carga, perfil, pantallas admin, preview de placas |
| Matita | Portal público + Noticias | épica 4 completa (back + UI), destacadas, carrusel, home público responsive |

Rebalanceo: quien termina antes toma un ítem del carril más atrasado, decidido en el daily.

## 5. Contrato HTTP (`#contrato`)

- Prefijo `/api/v1`; cookie de sesión `httpOnly`; rol al arrancar con `GET /api/v1/auth/me`.
- Error uniforme:
  ```json
  { "error": "validation_error", "message": "Texto para el usuario", "fields": { "campo": "detalle" } }
  ```
- Fechas ISO 8601, horas `HH:MM`, zona `America/Argentina/Buenos_Aires`.
- Listados: `?page=1&per_page=15` → `{ items, total, page, per_page }`.
- Baja lógica: lo eliminado no aparece en listados públicos ni en el panel.

| Método | Ruta | Rol | Dueño |
|---|---|---|---|
| POST | `/auth/login`, `/auth/logout` | público / autenticado | Gian |
| GET·PATCH | `/auth/me`, `/auth/password` | autenticado | Gian |
| POST | `/auth/password/recover` | público | Gian |
| GET·POST·DEL | `/users` (sólo pronosticadores) | admin | Gian |
| GET·POST·DEL | `/cities` | admin (GET público) | Gian |
| GET·PUT | `/settings/contact` | admin (GET público) | Gian |
| GET·POST·DEL | `/forecasts`, `/forecasts/{id}` | autenticado | Elian |
| GET | `/forecasts/public?city=&date=` | público | Elian |
| GET·POST·PUT·DEL | `/news`, `/news/{id}` | autenticado (GET público) | Matita |
| PATCH | `/news/{id}/featured`, `/news/{id}/pinned` | pronosticador / admin | Matita |

Payloads exactos: los define el dueño y los publica en `docs/api.md` **antes** de implementar.

## 6. Hitos

| Hito | Fecha | Qué tiene que funcionar |
|---|---|---|
| H1 | Vie 4/12 | `make up` levanta los 4 servicios; login E2E contra Postgres |
| H2 | Mié 9/12 | Contrato de pronósticos congelado en `docs/api.md`; front maqueta con mocks |
| H3 | Vie 11/12 | Alta de pronóstico completo desde la UI y visible en el listado |
| H4 | Mié 16/12 | **Feature freeze**: sólo bugs, textos y estilos |
| H5 | Vie 18/12 | Demo interna recorriendo el checklist de `#checklist` |
| H6 | Mié 23/12 | **Entrega**: demo final y tag `v1.0.0-mvp` |

Semanas: 1 (2–6/12) fundaciones · 2 (7–13/12) núcleo · 3 (14–20/12) portal público e integración · cierre 21–23/12.

## 7. Requisitos funcionales

Detalle completo en `Docs/ESPECIFICACIONES.md`. Esta tabla sirve para ubicar el RF y saber a quién preguntarle.

| RF | Título | Ancla | Carril | Sem. |
|---|---|---|---|---|
| 1.1 | Inicio de sesión (email único + contraseña, usuario activo) | `#rf-1-1-inicio-de-sesion` | Gian + Jero | 1 |
| 1.2 | Cierre de sesión | `#rf-1-2-cierre-de-sesion` | Gian + Jero | 1 |
| 1.3 | Ver perfil | `#rf-1-3-ver-perfil` | Gian + Jero | 2 |
| 1.4 | Editar perfil | `#rf-1-4-editar-perfil` | Gian + Jero | 2 |
| 1.5 | Cambiar contraseña (valida la actual) | `#rf-1-5-cambiar-contrasena` | Gian + Jero | 2 |
| 1.6 | Recuperar contraseña (clave temporal por mail) | `#rf-1-6-recuperar-contrasena` | Gian | 2 · *stretch* SMTP |
| 2.1 | Cargar pronóstico (4 días × tramos, validaciones y advertencias) | `#rf-2-1-cargar-pronostico` | Elian + Jero | 1–2 |
| 2.2 | Previsualizar pronóstico (Placa 1 = días 1–2, Placa 2 = días 3–4) | `#rf-2-2-previsualizar-pronostico` | Elian + Jero | 3 |
| 2.3 | Publicar (automático al llegar la fecha) | `#rf-2-3-publicar-pronostico` | Elian | 3 |
| 2.4 | Editar (sólo si no fue publicado; registra quién) | `#rf-2-4-editar-pronostico` | Elian + Jero | 2–3 |
| 2.5 | Eliminar (baja lógica) | `#rf-2-5-eliminar-pronostico` | Elian + Jero | 2–3 |
| 2.6 | Listar pronósticos (fecha pub., creación, autor, estado) | `#rf-2-6-listar-pronosticos` | Jero | 2 |
| 2.7 | Descargar JPGs (ambas placas) | `#rf-2-7-descargar-jpgs-del-pronostico` | Elian + Jero | 3 |
| 2.8 | Ver pronósticos (público, sin auth) | `#rf-2-8-ver-pronosticos` | Matita + Elian | 3 |
| 3.1 | Ver pronosticadores | `#rf-3-1-ver-pronosticadores` | Gian + Jero | 2 |
| 3.2 | Crear pronosticador (clave temporal por mail) | `#rf-3-2-crear-pronosticador` | Gian + Jero | 2 |
| 3.3 | Eliminar pronosticador | `#rf-3-3-eliminar-pronosticador` | Gian + Jero | 2 |
| 3.4 | Agregar ciudad (lat/long, flag urbana/suburbana, mapa) | `#rf-3-4-agregar-ciudad` | Gian + Jero | 3 |
| 3.5 | Eliminar ciudad | `#rf-3-5-eliminar-ciudad` | Gian + Jero | 3 |
| 3.6 | Gestionar redes y contacto (mail, Instagram, YouTube) | `#rf-3-6-gestionar-redes-y-datos-de-contacto` | Gian + Matita | 3 |
| 4.1 | Crear noticia (portada 800×800, hasta 5 imágenes) | `#rf-4-1-crear-noticia` | Matita | 2 |
| 4.2 | Editar noticia | `#rf-4-2-editar-noticia` | Matita | 2 |
| 4.3 | Eliminar noticia (baja **física**) | `#rf-4-3-eliminar-noticia` | Matita | 2 |
| 4.4 | Ver noticias (orden inverso, paginado 15, resumen 150 chars) | `#rf-4-4-ver-noticias` | Matita | 2–3 |
| 4.5 | Ver detalle de noticia | `#rf-4-5-ver-detalle-de-noticia` | Matita | 2–3 |
| 4.6 | Ver destacadas (carrusel bajo las placas, cuerpo 70 chars) | `#rf-4-6-ver-noticias-destacadas` | Matita | 3 |
| 4.7 | Ver banner fijo (una sola noticia) | `#rf-4-7-ver-banner-fijo` | Matita | 3 |
| 4.8 | Marcar destacada (pronosticador + admin) | `#rf-4-8-marcar-noticia-destacada` | Matita | 2–3 |
| 4.9 | Desmarcar destacada | `#rf-4-9-desmarcar-noticia-destacada` | Matita | 2–3 |
| 4.10 | Marcar fija (sólo admin; confirma reemplazo) | `#rf-4-10-marcar-noticia-fija` | Matita | 2–3 |
| 4.11 | Desmarcar fija (sólo admin) | `#rf-4-11-desmarcar-noticia-fija` | Matita | 2–3 |
| RNF 1.1 | Auth individual, sin tokens estáticos ni credenciales compartidas | `#3-2-requerimientos-no-funcionales` | Gian | 1–3 |
| RNF 1.2 | Base relacional con integridad referencial | `#3-2-requerimientos-no-funcionales` | Agustin + Elian | 1 |
| RNF 1.3 | Responsive del portal público | `#3-2-requerimientos-no-funcionales` | Matita | 3 |
| RNF 1.4 | Concurrencia de múltiples usuarios | `#3-2-requerimientos-no-funcionales` | Agustin | 3 |

## 8. RF 2.1 — el requisito más denso

El formulario de pronóstico es el punto de mayor riesgo; resumen de `#rf-2-1-cargar-pronostico`:

**Estructura por día:**

| Día | Tramos |
|---|---|
| 1 (hoy) | mañana, tarde, noche |
| 2 (mañana) | madrugada, mañana, tarde, noche |
| 3 | madrugada/mañana, tarde/noche |
| 4 | madrugada/mañana, tarde/noche |

**Información general:** pronosticador (automático, inmutable), ciudad (habilitada), hora de publicación `HH:MM`, fecha de publicación `DD/MMM/AA`.

**Temperaturas por día:** si la ciudad divide urbana/suburbana → mín. urbana, mín. suburbana, máx. urbana, máx. suburbana; si no → una mínima y una máxima.

**Por tramo:** cielo/fenómeno (lista cerrada que define ícono y texto de la placa), probabilidad de precipitación (obligatoria sólo si el cielo indica lluvias/lloviznas/tormentas; rangos: sin probabilidad, 0 %, 0–10, 10–40, 40–70, 70–100), temperatura del tramo (sólo días 1 y 2, entre la mínima y la máxima), viento (intensidad: leves/moderados/regulares/fuertes; dirección obligatoria N, NE, E, SE, S, SO, O, NO; ráfagas opcionales en km/h), ícono con viento cuando hay ráfagas.

**Bloqueante:** no se guarda si falta un campo obligatorio; hora inválida.

**Advertencias que NO bloquean:** mínima < −10 °C; máxima > 45 °C; viento o ráfagas negativas; ráfagas > 150 km/h; ícono de cielo que no coincide con el texto de tiempo.

**Opcionales:** descripción extendida, ráfagas, probabilidad cuando el cielo no es lluvioso.

## 9. Mockups (`Docs/MOCKUPS.html`)

| Ancla | Pantalla | RF relacionados |
|---|---|---|
| `#s-portal` | Portal público — Home (placas + carrusel + banner fijo) | 2.8, 4.6, 4.7 |
| `#s-noticias-pub` | Portal público — Ver noticias (paginado) | 4.4 |
| `#s-detalle-noticia` | Portal público — Detalle de noticia | 4.5 |
| `#s-login` | Autenticación — Iniciar sesión | 1.1 |
| `#s-recuperar` | Autenticación — Recuperar contraseña | 1.6 |
| `#s-perfil` | Cuenta — Perfil, contraseña y logout | 1.2 – 1.5 |
| `#s-panel` | Panel — Listar pronósticos | 2.6 |
| `#s-cargar` | Panel — Cargar / editar pronóstico | 2.1, 2.4 |
| `#s-preview` | Panel — Previsualizar y descargar JPGs | 2.2, 2.7 |
| `#s-noticias-admin` | Panel — Gestión de noticias | 4.2 – 4.4 |
| `#s-crear-noticia` | Panel — Crear / editar noticia (cropper 800×800) | 4.1, 4.2 |
| `#s-destacadas` | Panel — Fijas y eliminación de noticias | 4.3, 4.8 – 4.11 |
| `#s-pronosticadores` | Administración — Pronosticadores | 3.1 – 3.3 |
| `#s-ciudades` | Administración — Ciudades (mapa) | 3.4, 3.5 |
| `#s-institucional` | Institucional — Datos de contacto y redes | 3.6 |

Los mockups son referencia visual y de interacción: **no** fijan nombres de campos de la API. Para eso manda el SRS y `docs/api.md`.

## 10. Brechas y contradicciones conocidas

- **Eliminar noticia (RF 4.3)** pide *baja física*, mientras que el plan aplica *baja lógica* a los recursos que lo indican y el RF 2.5 la exige para pronósticos. Confirmá con Matita/Gian antes de implementar; no asumas lógica por analogía.
- **`docs/api.md`, `docs/decisiones.md` y `docs/runbook.md`** todavía no existen, aunque el plan los exige. Se crean en la primera tarea que los necesite.
- **Estructura de código en transición:** el plan describe `backend/` + `frontend/`, pero hoy lo implementado vive en `Admin/` (Flask, `src/core`, `src/web`, Poetry, `docker-compose.yml`). Verificá antes de asumir rutas.
- **Aprobación de diseño pendiente:** la paleta institucional y la iconografía oficial deben ser aprobadas por el Departamento de Diseño. Mantené los colores en variables CSS para que el cambio sea de un archivo.
- **RF sin ancla propia detectado:** el SRS no numera "Editar noticia" con el mismo formato que el resto en un punto (`RF 4.3` aparece sin `#` en el original); el extractor igual lo indexa.