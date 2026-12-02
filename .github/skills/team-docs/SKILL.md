---
name: team-docs
description: Consulta la documentación del equipo en `Docs/` como fuente de verdad de las especificaciones antes de implementar, revisar o planificar código. Usala para resolver el detalle de un RF (campos, validaciones, reglas de negocio), qué roles pueden hacer algo, alcance de las 3 semanas (entra/stretch/fuera), stack y arquitectura, contrato de API entre carriles, dueño de cada carril, hitos y fechas, reglas de trabajo y DoD, trazabilidad RF/RNF, checklist de entrega, riesgos y el mockup de cada pantalla. Activala cuando haya que decidir qué construir, cómo exponer un endpoint, qué validaciones aplicar, quién es dueño de un módulo, si algo está dentro del alcance, cómo se ve una pantalla, o cómo registrar una decisión que afecta a otro carril.
---

# Documentación del equipo como fuente de verdad

`Docs/` contiene las especificaciones que el equipo acordó. Esta skill define **cómo consultarlas, cómo citarlas y qué hacer cuando el código y el documento no coinciden**.

No es una skill de planificación libre: el plan ya está acordado. Tu trabajo es ejecutar dentro de él y marcar las discrepancias en vez de resolverlas por tu cuenta.

| Documento | Qué manda |
|---|---|
| `Docs/ESPECIFICACIONES.md` | **Qué** hace el sistema: detalle de cada RF (campos, validaciones, reglas) y los RNF |
| `Docs/MOCKUPS.html` | **Cómo se ve**: 15 pantallas navegables del portal, panel y admin |
| `Docs/PLAN-EQUIPO.html` | **Cuándo y quién**: alcance, stack, contrato entre carriles, carriles, hitos, reglas, trazabilidad, checklist, riesgos |

## 1. Cuándo activarla

- Antes de implementar o modificar una funcionalidad (para saber qué RF cubre y qué validaciones aplican).
- Antes de crear o cambiar un endpoint (contrato, rol, errores, paginación).
- Cuando haya que decidir si algo entra, es *stretch* o queda fuera de alcance.
- Cuando no esté claro quién es dueño de una carpeta o módulo.
- Cuando haga falta el detalle exacto de campos, umbrales o criterios de aceptación de un RF.
- Antes de armar una pantalla: para ver el mockup correspondiente.
- Antes de abrir un PR: para verificar la Definition of Done y la trazabilidad.
- Cuando una decisión afecta a otro carril y hay que registrarla.

## 2. Precedencia de fuentes

1. **`Docs/ESPECIFICACIONES.md`** — para el *qué* funcional (campos, validaciones, reglas de negocio, roles).
2. **`Docs/PLAN-EQUIPO.html`** — para el *cuándo*, el *quién* y el alcance de las 3 semanas.
3. **`Docs/MOCKUPS.html`** — para la forma visual; no define nombres de campos de la API.
4. **`docs/api.md`** — contrato vivo. Puede precisar payloads; no puede contradecir RF, alcance ni roles.
5. **El código** — evidencia de lo implementado, no verdad. Un desvío del código respecto del documento es un hallazgo, no una enmienda.

Si 1–4 contradicen al SRS o al plan: **no edites la especificación para que coincida con lo hecho**. Reportá la diferencia, proponé la corrección y, si el equipo decide cambiar el acuerdo, actualizá el documento en el mismo cambio.

## 3. Cómo leer la documentación sin quemar contexto

`PLAN-EQUIPO.html` (50 KB) y `MOCKUPS.html` (160 KB) tienen todo el CSS inline: leerlos completos es caro e innecesario. Usá el índice y el extractor incluidos:

```powershell
# Qué documentos hay
python .github/skills/team-docs/scripts/docs_index.py list

# Índice de anclas de un documento
python .github/skills/team-docs/scripts/docs_index.py toc Docs/PLAN-EQUIPO.html

# Sólo la sección que necesitás, ya convertida a texto
python .github/skills/team-docs/scripts/docs_index.py show Docs/ESPECIFICACIONES.md#rf-2-1-cargar-pronostico

# Buscar un tema en toda la documentación y ver en qué sección está
python .github/skills/team-docs/scripts/docs_index.py search "publicacion automatica"

# Validar que las anclas citadas en el mapa sigan existiendo
python .github/skills/team-docs/scripts/docs_index.py check
```

Para saber **qué documento responde cada pregunta** y tener los hechos duros a mano (roles, dueños, endpoints, hitos, tabla RF → ancla → carril, resumen del RF 2.1 y mapa de mockups), leé [`reference/doc-map.md`](reference/doc-map.md). Es una instantánea: si difiere del documento, gana el documento y hay que corregir el mapa.

## 4. Flujo de trabajo

### Paso 1 — Ubicar el requisito

Buscá el RF en [`reference/doc-map.md`](reference/doc-map.md)§7 (te da ancla, carril y semana) y abrí su texto con `show`. Anotá: **RF, carril dueño, semana y criterio de aceptación**.

### Paso 2 — Extraer el criterio de aceptación

Traducí el RF a condiciones verificables antes de escribir código:

- ¿Qué campos pide y cuáles son obligatorios vs. opcionales?
- ¿Qué validaciones bloquean y cuáles son sólo advertencias?
- ¿Qué rol puede hacerlo?
- ¿Qué queda explícitamente afuera?

Si el criterio no está escrito en el SRS ni en el plan, **preguntá**. No completes los huecos con supuestos.

### Paso 3 — Verificar el contrato

Antes de tocar un endpoint, comprobá en `#contrato`:

- prefijo `/api/v1`, cookie de sesión `httpOnly` + CSRF;
- envelope de error uniforme;
- paginación `?page=&per_page=` con `{ items, total, page, per_page }`;
- fechas ISO 8601, horas `HH:MM`, zona `America/Argentina/Buenos_Aires`;
- baja lógica invisible en listados públicos y del panel.

**Contract-first:** si el endpoint no está en el plan, no lo inventes. Proponelo, publicalo en `docs/api.md` con el dueño del carril correspondiente y recién después implementalo.

### Paso 4 — Mirar el mockup antes de maquetar

Abrí la pantalla con `show Docs/MOCKUPS.html#s-<pantalla>` (§9 del mapa) y respetá estructura, campos visibles y estados. Si el mockup y el SRS difieren en datos, **manda el SRS**; si difieren en lo visual, manda el mockup.

### Paso 5 — Implementar dentro del carril

- Trabajá sólo en las carpetas de tu carril (§3 y §5 del plan). Leer el resto está bien; editarlo requiere aviso.
- El front no espera al back: usá el contrato con datos mockeados (`VITE_USE_MOCKS`).
- Commits chicos, rama `feat/<area>-<tema>`, PR con una aprobación de otro integrante.

### Paso 6 — Cerrar con la Definition of Done

Antes de dar una tarea por terminada, verificá (`#reglas` regla 7 y `#checklist`):

- [ ] Funciona con `docker compose up` desde cero.
- [ ] Respeta el contrato (o el contrato fue actualizado antes).
- [ ] Tiene estados de carga, vacío y error.
- [ ] Un compañero lo probó.
- [ ] El RF asociado se puede tildar en `#trazabilidad`.
- [ ] Si la decisión afecta a otro carril, quedó en `docs/decisiones.md`.

## 5. Reglas duras

- **Alcance cerrado.** Lo que está en *FUERA* (`#alcance`) no se implementa: avisá y ofrecé la alternativa dentro de *ENTRA*. Lo *stretch* se recorta primero, nunca lo comprometido.
- **No inventar requisitos**, campos, reglas de negocio ni RF nuevos. Si falta detalle, se pide.
- **No romper el contrato** entre carriles de forma silenciosa. Un cambio de contrato se avisa en el daily y se actualiza `docs/api.md`.
- **No editar el carril ajeno** sin avisar: se abre un issue o se pide en el daily.
- **Roles en backend, no sólo en la UI.** La matriz de permisos del SRS (`#2-3-caracteristicas-de-los-usuarios`) se aplica en el servidor.
- **Baja lógica** en pronósticos (RF 2.5) y en los recursos que el plan lo indica. Ojo: RF 4.3 pide baja **física** para noticias — ver brechas.
- **Sin credenciales en el código**: todo por `.env`; `.env.example` actualizado.
- **Documentación viva:** `docs/api.md` (contratos), `docs/decisiones.md` (decisiones que cruzan carriles, 5 líneas), `docs/runbook.md` (instalación y operación). Si no existen todavía, creálos cuando la tarea los necesite.
- **Idioma:** documentación y textos de usuario en español rioplatense, igual que `Docs/`.

## 6. Plantillas

**Entrada de contrato en `docs/api.md`** (contract-first, antes de implementar):

```markdown
### POST /api/v1/forecasts
- Dueño: Elian · Rol: autenticado (pronosticador/admin) · RF: 2.1
- Request: { "city_id": 1, "days": [ ... 4 días con tramos ... ] }
- 201: { "id": 12, "status": "draft", ... }
- 422: { "error": "validation_error", "message": "...", "fields": { "days": "..." } }
- Reglas: 4 días exactos; advertencias no bloquean, errores bloquean; baja lógica.
```

**Decisión en `docs/decisiones.md`** (máximo 5 líneas):

```markdown
## 2026-12-09 · Paginado público de noticias
- Contexto: el portal necesita listar noticias sin exponer borradores.
- Decisión: `GET /news` público filtra `deleted_at IS NULL` y `published_at <= now`.
- Impacto: Matita (backend noticias) y Jero (listado del panel).
- Alternativa descartada: flag `is_public` por registro.
```

**Reporte de cierre de una tarea** (para el PR o el daily):

```markdown
RF: 2.1 · Carril: Pronósticos backend · Semana 1–2
Cambios: Admin/src/core/models/forecast.py, Admin/src/web/api/forecasts.py
Contrato: docs/api.md#post-apiv1forecasts (actualizado)
Verificación: make up + alta de pronóstico de 4 días con tramos
Pendiente / fuera de alcance: export JPG (RF 2.7)
```

## 7. Brechas conocidas

- **RF 4.3 (eliminar noticia) pide baja física**, mientras que el plan aplica baja lógica a los recursos que lo indican y el RF 2.5 la exige para pronósticos. Confirmá antes de implementar; no asumas lógica por analogía.
- **`docs/api.md`, `docs/decisiones.md` y `docs/runbook.md`** están planificados en `#repo` pero todavía no existen. Se crean en la primera tarea que los requiera, con el formato de §6.
- **Estructura en transición:** el plan describe `backend/` y `frontend/`, pero hoy el código vive en `Admin/`. Verificá la estructura real antes de asumir rutas.
- **Diseño pendiente de aprobación:** la paleta y la iconografía institucional deben aprobarse; mantené los colores en variables CSS.

## 8. Mantenimiento

Cuando cambie `Docs/`:

1. Corré `python .github/skills/team-docs/scripts/docs_index.py check` para detectar anclas o rutas del mapa que ya no existen.
2. Actualizá [`reference/doc-map.md`](reference/doc-map.md) con lo que cambió (RFs, dueños, hitos, endpoints, pantallas).
3. Si cambia el proceso de trabajo del equipo, actualizá esta skill en el mismo PR.

La documentación describe el acuerdo vigente: si la skill y `Docs/` discrepan, gana `Docs/`.