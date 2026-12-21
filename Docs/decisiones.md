# Decisiones del equipo

## 2026-12-13 · Borrado y convención de código

- Noticias usa baja física, según lo acordado en la reunión y lo indicado en el RF 4.3.
- El equipo escribe el código en inglés y los comentarios del código en español.

## 2026-12-21 · Inicio, placas e Institucional

- El inicio usa OpenStreetMap con las coordenadas de las ciudades habilitadas y ofrece un enlace a las alertas del SMN.
- El portal, la vista previa durante la carga y las dos descargas JPG comparten el diseño de las placas. Los símbolos se eligen a partir de la condición, el tramo horario y las ráfagas, sin cambiar el contrato de pronósticos.
- Institucional tiene una página propia y conserva los datos de contacto del pie del portal. El formulario abre un borrador en la aplicación de correo del visitante.

## 2026-12-21 · Autenticación y contraseñas

- Sesión de Flask en cookie `httpOnly` + token CSRF en `X-CSRF-Token`, según el plan (#stack). Se evaluó JWT y se descartó: no aporta y complica cortar la sesión al dar de baja a un usuario.
- La sesión vence tras 2 h sin actividad; logout la corta en el momento.
- Contraseñas: mínimo 8 caracteres, guardadas con hash scrypt. El SRS no define una regla; la acordó el equipo.
- Recuperar contraseña (RF 1.6) reemplaza la clave actual por una temporal y obliga a cambiarla. Alternativa descartada: conservar la clave vieja hasta usar la temporal (más tablas y lógica para 13 usuarios internos).
- `flask seed` (usuarios fijos) es para desarrollo y demo; en la instalación del cliente el admin se crea con `flask seed-admin` y la clave del `.env`.
