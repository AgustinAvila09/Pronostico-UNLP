# team-docs

Skill que usa la documentación de `Docs/` como fuente de verdad antes de escribir, revisar o planificar código.

| Archivo | Para qué |
|---|---|
| [SKILL.md](SKILL.md) | Reglas de uso: precedencia de fuentes, flujo de trabajo, reglas duras, plantillas y brechas conocidas |
| [reference/doc-map.md](reference/doc-map.md) | Índice rápido: qué documento responde cada pregunta, roles, dueños, contrato, hitos, tabla RF → ancla → carril y mapa de mockups |
| [scripts/docs_index.py](scripts/docs_index.py) | Extractor sin dependencias: índice de anclas, lectura de una sección y búsqueda en texto |

## Uso rápido

```powershell
python .github/skills/team-docs/scripts/docs_index.py list
python .github/skills/team-docs/scripts/docs_index.py toc Docs/PLAN-EQUIPO.html
python .github/skills/team-docs/scripts/docs_index.py show Docs/ESPECIFICACIONES.md#rf-2-1-cargar-pronostico
python .github/skills/team-docs/scripts/docs_index.py search "publicacion automatica"
python .github/skills/team-docs/scripts/docs_index.py check
```

Funciona desde cualquier directorio del repo y con Python 3.9+ (sólo librería estándar).

## Documentos indexados

| Documento | Contenido |
|---|---|
| `Docs/ESPECIFICACIONES.md` | SRS: RF con campos y validaciones, roles, RNF, restricciones |
| `Docs/PLAN-EQUIPO.html` | Plan de 3 semanas: alcance, stack, contrato, carriles, hitos, reglas, checklist |
| `Docs/MOCKUPS.html` | 15 pantallas navegables del portal, panel y administración |

`check` valida que las anclas citadas en `doc-map.md` sigan existiendo y avisa si aparece una sección nueva sin mapear (`-v` para el detalle). Corrélo después de tocar `Docs/`.