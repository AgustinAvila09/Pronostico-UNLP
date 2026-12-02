# 

# 

# 

# 

# 

# Especificación de Requisitos de Software (SRS)

# **Sistema meteorológico \- Informática UNLP**

# 

# **1\. Introducción**

## **1.1. Propósito**

El propósito de este documento es definir los requerimientos para la evolución tecnológica y migración del sistema del Grupo de Pronóstico de la Facultad de Ciencias Astronómicas y Geofísicas. El objetivo central del desarrollo es reemplazar el esquema actual de almacenamiento de datos (basado en Google Sheets, Google Apps Script y middleware JSON) por una arquitectura de base de datos relacional. Esto busca garantizarla integridad de los datos, eliminar las dependencias y limitaciones de cuotas de uso de servicios de terceros, como por ejemplo Google Docs, y permitir la conservación y consulta de los pronósticos a lo largo del tiempo. Se espera con el producto resultante, mitigar los riesgos operativos de una estructura artesanal para consolidar un centro de formación y servicio técnico de excelencia.

## **1.2. Alcance**

El MVP (Producto Mínimo Viable) abarca el desarrollo de una plataforma web para la gestión integral de pronósticos meteorológicos en las cinco ciudades actualmente disponibles en el sistema (Bahía Blanca, Junín, La Plata, Mar del Plata y Tandil). El sistema permitirá administrar usuarios, diferenciando los roles de administrador y pronosticadores, así como gestionar las ciudades en las que se realizan los pronósticos. También incluirá la carga de los datos del pronóstico, el diseño e implementación de una base de datos relacional para su almacenamiento y gestión, la generación y publicación de placas gráficas con los distintos pronósticos y la gestión de una sección de noticias. De esta manera, se cubrirá el ciclo completo del pronóstico, desde la carga de información, por parte de los pronosticadores, hasta su renderizado y consulta por el público general.

## **1.3. Definiciones, acrónimos y abreviaturas**

* **SMN:** Servicio Meteorológico Nacional.  
* **PMP:** Producto Mínimo de Pronóstico.  
* **MVP:** Producto Mínimo Viable (Minimum Viable Product).  
* **SRS:** Especificación de Requerimientos de Software (Software Requirements Specification).  
* **Target del Pronóstico:** Fecha y hora para la cual se está realizando la predicción.  
* **Timestamp de Emisión:** Fecha y hora exacta en la que se registra el pronóstico en el sistema.  
* **FCAG:** Facultad de Ciencias Astronómicas y Geofísicas

## **1.4. Referencias**

* Documentos en formato Excel con datos de pronósticos realizados.  
* Portal del Servicio Meteorológico Nacional (SMN).

## **1.5. Resumen general (Overview)**

El resto de este documento detalla la descripción general del sistema (sección 2), incluyendo la perspectiva del producto, los tipos de usuarios y las restricciones del entorno. La sección 3 desglosa los requerimientos funcionales, no funcionales y las reglas de negocio específicas.  

# **2\. Descripción general**

## **2.1. Perspectiva del producto**

El sistema representa la evolución del Sistema de Pronóstico Universitario para el proyecto de Pronóstico Universitario. Se plantea una evolución tecnológica que impacte en la operatoria y carga de datos que tiene actualmente el producto: pasando de un sistema manual a una solución sistematizada, automatizada e independiente de servicios de terceros, como cuotas de la API de Google.  

## **2.2. Funciones del producto**

El sistema permitirá al Grupo de Pronóstico de la FCAG registrar datos meteorológicos, generar y descargar placas visuales, y publicarlas en el portal web público. Además, ofrecerá herramientas para la administración de accesos y sección de noticias. 

* **Carga de pronósticos:** Interfaz estructurada para el ingreso de los pronósticos con sus datos respectivos (variables meteorológicas, ciudades y días correspondientes).  
* **Generación de placas:** Producción automatizada de las placas visuales que sintetizan el pronóstico cargado para su consulta pública.  
* **Exportación de placas:** Descarga de las placas en formato JPG para su uso y difusión externa.  
* **Publicación automática:** Publicación de las placas en el portal web público de forma automática, sincronizada con la fecha de publicación del pronóstico.  
* **Gestión de noticias:** Herramientas de administración de la sección de noticias del portal (creación, edición y eliminación).  
* **Gestión de usuarios:** Administración de las cuentas de los pronosticadores (alta, baja y modificación).

## **2.3. Características de los usuarios**

El sistema está diseñado para atender a tres perfiles principales de usuarios dentro del ámbito de la FCAG, diferenciando sus permisos y nivel de interacción con la plataforma según su rol.

| Tipo de usuario | Descripción | Funcionalidades principales |
| :---- | :---- | :---- |
| **Administrador** | Persona encargada de la dirección del Grupo de Pronóstico y de la gestión administrativa del sistema: usuarios, ciudades y configuración del portal (datos de contacto, redes sociales y banner fijo). Posee privilegios máximos e interactúa a través de un panel de administración autenticado. | **Puede:** Inicio de sesión Cierre de sesión Ver perfil Editar perfil Cambiar contraseña Recuperar contraseña  Cargar pronóstico Previsualizar pronóstico Publicar pronóstico Editar pronóstico Eliminar pronóstico Listar pronósticos Descargar JPGs del pronóstico Ver pronósticos Ver pronosticadores Crear pronosticador Eliminar pronosticador Agregar ciudad Eliminar ciudad Gestionar redes y datos de contacto Crear noticia Editar noticia Eliminar noticia Ver noticias Ver detalle de noticia Ver noticias destacadas Ver banner fijo Marcar noticia destacada Desmarcar noticia destacada Marcar noticia fija Desmarcar noticia fija **No puede:** ninguno (posee privilegios máximos). |
| **Pronosticador** | Integrante del Grupo de Pronóstico de la FCAG encargado de la carga de los datos de los pronósticos en los días y ciudades correspondientes, sin restricciones del sistema respecto de días o ciudades. También participa de la gestión de noticias. | **Puede:** Inicio de sesión Cierre de sesión Ver perfil Editar perfil Cambiar contraseña Recuperar contraseña Cargar pronóstico Previsualizar pronóstico Publicar pronóstico Editar pronóstico Eliminar pronóstico Listar pronósticos Descargar JPGs del pronóstico Ver pronósticos Crear noticia Editar noticia Eliminar noticia Ver noticias Ver detalle de noticia Ver noticias destacadas Ver banner fijo Marcar noticia destacada Desmarcar noticia destacada **No puede:** Ver pronosticadores Crear pronosticador Eliminar pronosticador Agregar ciudad Eliminar ciudad Gestionar redes y datos de contacto Marcar noticia fija Desmarcar noticia fija |
| **Público General** | Usuario visitante no autenticado que consulta los pronósticos publicados y las novedades institucionales desde el portal web público, a través de una interfaz optimizada para dispositivos web y móviles. | **Puede:** Ver pronósticos Ver noticias Ver detalle de noticia Ver noticias destacadas Ver banner fijo **No puede:** Inicio de sesión Cierre de sesión Ver perfil Editar perfil Cambiar contraseña Recuperar contraseña Cargar pronóstico Previsualizar pronóstico Publicar pronóstico Editar pronóstico Eliminar pronóstico Listar pronósticos Descargar JPGs del pronóstico Ver pronosticadores Crear pronosticador Eliminar pronosticador Agregar ciudad Eliminar ciudad Gestionar redes y datos de contacto Crear noticia Editar noticia Eliminar noticia Marcar noticia destacada Desmarcar noticia destacada Marcar noticia fija Desmarcar noticia fija |

## **2.4. Restricciones generales**

* **Restricciones de Diseño:** Antes de poner en marcha el portal público, su diseño debe ser aprobado por el Departamento de Diseño de la Facultad, respetando la paleta de colores institucional e iconografía oficial.  
* **Entorno de Despliegue:** La aplicación se entregará instalada y funcional en un entorno local, sobre una computadora a definir por el cliente. La puesta en producción sobre los servidores de la Facultad de Ciencias Astronómicas y Geofísicas, bajo el dominio oficial unlp.edu.ar, quedará fuera del alcance del proyecto y será responsabilidad de la Facultad (o del área que esta designe) una vez finalizado el desarrollo.    
* **Concurrencia:** El nivel de acceso concurrente que el sistema podrá soportar depende directamente de la infraestructura en la que se realice ese despliegue. Por ello, este aspecto se define como un requerimiento no funcional del sistema (ver sección 3.2)

## **2.5. Supuestos y dependencias**

* Se asume que la Facultad de Ciencias Astronómicas y Geofísicas proveerá un servicio de correo electrónico (servidor SMTP institucional o cuenta de envío) para el envío automático de correos electrónicos a los usuarios, requerido por la recuperación de contraseñas (RF 1.6) y la entrega de credenciales iniciales (RF 3.2). El sistema utilizará dicho servicio como canal de salida de emails, sin requerir la implementación ni administración de un servidor de correo propio.

# **3\. Requerimientos específicos**

## **3.1. Requerimientos funcionales**

### **3.1.1. Backlog de épicas y funcionalidades**

#### **Épica 1: Gestión de Usuarios**

**Objetivo:** Garantizar el acceso seguro y gestionar la información de su propia cuenta.

# **RF 1.1. Inicio de sesión**

Los administradores y pronosticadores deben poder iniciar sesión utilizando el correo electrónico y contraseña. El correo electrónico es único por usuario.

El sistema debe validar que las credenciales correspondan a un usuario registrado y activo en el sistema  antes de permitir el acceso.

El sistema debe utilizar como mecanismo de autenticación:

● Correo electrónico (email) del usuario

● Contraseña

# **RF 1.2. Cierre de sesión**

El sistema debe permitir, a los usuarios con una sesión activa finalizarla en cualquier momento.

# **RF 1.3. Ver perfil**

El sistema debe permitir al usuario autenticado visualizar los datos de su perfil:

  ● Nombre

  ● Apellido

  ● Correo electrónico (email)

  ● Sección de cambiar contraseña

# **RF 1.4. Editar perfil**

El sistema debe permitir al usuario autenticado modificar los siguientes datos de su perfil:

● Nombre

● Apellido

# **RF 1.5. Cambiar contraseña**

El sistema debe permitir al usuario autenticado cambiar su contraseña, solicitando:

● Contraseña actual

● Contraseña nueva

El sistema debe validar que la contraseña actual sea correcta antes de registrar la nueva.

# **RF 1.6. Recuperar contraseña**

El sistema debe permitir al usuario recuperar su contraseña indicando su correo electrónico.

El sistema debe validar que el correo electrónico corresponda a un usuario existente y enviar a esa dirección una contraseña temporal. Al iniciar sesión con esta clave temporal, el sistema obligará al usuario a establecer una nueva contraseña antes de permitirle navegar.

#### **Épica 2: Gestión de Pronósticos**

**Objetivo:**  El sistema debe permitir a los usuarios autenticados (administradores y pronosticadores) crear, editar, publicar, eliminar, visualizar los pronósticos, y generar a partir de ellos las placas visuales que se publican en el portal web público. La publicación de las placas debe ser automática en función de la fecha de publicación del pronóstico. 

# **RF 2.1. Cargar pronóstico**

El sistema debe permitir al usuario autenticado cargar un pronóstico mediante un formulario estructurado por días (Día 1 a Día 4\) y tramos horarios (mañana, tarde, noche, madrugada/mañana y tarde/noche) , con validación de campos obligatorios y condicionales. 

**a) Información general del pronóstico**

● Pronosticador (publicado por): campo de asignación automática que registra el pronosticador que emite el pronóstico.    
●  Ciudad: localidad a la que corresponde el pronóstico, seleccionada entre las ciudades habilitadas en el sistema.  
● Hora de publicación (formato HH:MM).  
● Fecha de publicación (formato DD/MMM/AA, por ejemplo 18/MAY/26).

**b) Estructura por día y tramo**

El sistema debe organizar la carga del pronóstico en cuatro días, cada uno dividido en tramos horarios:

● Día 1 (hoy): mañana, tarde y noche.  
● Día 2 (mañana): madrugada, mañana, tarde y noche.  
● Día 3: madrugada/mañana y tarde/noche.  
● Día 4: madrugada/mañana y tarde/noche.

**c) Temperaturas por día**

Para cada uno de los cuatro días, el sistema debe solicitar:

* Si la ciudad distingue entre temperatura urbana y suburbana:

● Temperatura mínima urbana.  
	● Temperatura mínima suburbana.  
	● Temperatura máxima urbana.  
	● Temperatura máxima suburbana.

* Para el resto de las ciudades se pronostica una única temperatura mínima y una  única temperatura máxima, sin desglose urbano/suburbano. 

El sistema debe advertir cuando la temperatura mínima sea inferior a \-10 °C o la temperatura máxima supere los 45 °C. 

**d) Datos por tramo del día**

Para cada tramo del día, el sistema debe solicitar:

● Cielo / fenómeno: selección de un valor de la lista de condiciones (despejado, ligeramente nublado, algo nublado, parcialmente nublado, cubierto, neblinas, nieblas, lluvias, lluvias aisladas, lloviznas, lluvias y tormentas, lluvias y tormentas aisladas, tormentas aisladas). La selección define el ícono y el texto de "Tiempo" que se mostrarán en la placa del pronóstico.  
● Probabilidad de precipitación: obligatoria únicamente cuando el cielo/nubosidad pronostica lluvias, lloviznas y/o tormentas. Se selecciona un rango: sin probabilidad, 0 %, 0 a 10 % (muy baja), 10 a 40 % (baja), 40 a 70 % (media) o 70 a 100 % (alta).  
● Temperatura del tramo: exigida únicamente para los tramos de los Días 1 y 2\. Corresponde a un valor intermedio entre la mínima y la máxima del día (generalmente el de la mañana y el de la noche), y no debe superar la máxima ni ser inferior a la mínima.  
● Viento medio:

* Intensidad: selección de un valor de la lista (leves, moderados, regulares, fuertes).  
  * Dirección: campo obligatorio; selección de un valor de la lista (norte, noreste, este, sudeste, sur, sudoeste, oeste, noroeste).  
  * Ráfagas: campo opcional; valor o rango de intensidad en km/h (por ejemplo, 70 km/h).

● Ícono con viento: indicador para mostrar el ícono de viento en la placa; se utiliza cuando se pronostican ráfagas

**e) Validaciones y reglas de negocio**

● El sistema no debe permitir guardar el pronóstico mientras falte completar algún campo obligatorio.  
● La hora de emisión debe corresponder a un horario válido en formato HH:MM.  
● Campos obligatorios: información general, temperaturas de cada día y datos de cada tramo. Son opcionales la descripción extendida, las ráfagas y la probabilidad de precipitación cuando el cielo pronosticado no incluye lluvias, lloviznas ni tormentas.  
● El sistema debe advertir, sin bloquear la carga, cuando: la temperatura mínima sea inferior a \-10 °C; la temperatura máxima supere los 45 °C; se carguen valores negativos de viento o de ráfagas; las ráfagas superen los 150 km/h (posible error de tipeo); o el ícono de cielo seleccionado no coincide con el texto de tiempo.  
● Pronosticador (Creador): registra automáticamente al usuario autenticado que realiza la carga inicial del pronóstico (este dato no se modifica nunca).   
● Última modificación por (Opcional): en la creación no se completa, sólo se actualizará en la edición.

# **RF 2.2. Previsualizar pronóstico**

El sistema debe permitir visualizar una vista previa de las placas generadas a partir de los datos cargados (Placa 1: Días 1 y 2; Placa 2: Días 3 y 4), antes de su publicación.

# **RF 2.3. Publicar pronóstico**

El sistema debe permitir publicar la placa del pronóstico en la página pública. La página debe reconstruirse a partir de la consulta de los datos del pronóstico para su visualización.

La publicación debe ser automática según la fecha de publicación del pronóstico: al llegar esa fecha, la placa debe quedar disponible en el portal público sin intervención manual.

# **RF 2.4. Editar pronóstico**

El sistema debe permitir modificar todos los campos de un pronóstico existente, sujeto a restricciones de su fecha de publicación: la edición debe estar disponible únicamente mientras el pronóstico no haya sido publicado.

Una vez modificado, el sistema debe registrar cuál fue el usuario que realizó los cambios.

# **RF 2.5. Eliminar pronóstico**

El sistema debe permitir eliminar un pronóstico mediante eliminación lógica del registro en la base de datos: el registro debe permanecer almacenado, marcado como eliminado, sin ser visible ni publicado en el sistema.

# **RF 2.6. Listar pronósticos**

El sistema debe mostrar, en la página principal del panel, el listado de los pronósticos con la siguiente información:

* Fecha de publicación  
* Fecha de creación  
* Nombre y apellido del pronosticador  
* Estado (publicado/no publicado)

Sobre cada pronóstico del listado, el sistema debe ofrecer las acciones de previsualizar, editar y eliminar.

# **RF 2.7. Descargar JPGs del pronóstico**

El sistema debe permitir descargar las placas del pronóstico (Placa 1: Días 1 y 2; Placa 2: Días 3 y 4).

# **RF 2.8. Ver pronósticos**

Pantalla de inicio del portal web donde se visualizarán las placas de los pronósticos publicados, sin necesidad de autenticación. 

### **Épica 3: Gestión Administrativa**

**Objetivo:** Proveer herramientas para la dirección del grupo, permitiendo escalar el sistema (agregar ciudades/usuarios) sin tocar el código fuente como administrador.

# **RF 3.1. Ver pronosticadores**

El sistema debe permitir al administrador visualizar el listado completo de los usuarios pronosticadores registrados y gestionar sus cuentas.

Para cada pronosticador, el sistema debe mostrar los siguientes datos:

* Nombre.  
* Apellido.   
* Correo.

El sistema debe permitir en esta sección las siguientes acciones: 

* Dar de alta un nuevo pronosticador: redirigiendo a la creación del pronosticador (RF 3.2).  
* Eliminar pronosticador: permitiendo realizar esta acción sobre cada usuario del listado (RF 3.3).

# **RF 3.2. Crear pronosticador**

El sistema debe permitir al administrador dar de alta nuevos usuarios pronosticadores.

Para registrar un nuevo pronosticador, el sistema debe solicitar los siguientes datos:

* Nombre  
* Apellido  
* Correo electrónico (el correo electrónico debe ser único para cada usuario).

Una vez registrado, el sistema generará automáticamente una contraseña temporal y la enviará por correo electrónico al nuevo usuario, obligándolo a definir una nueva contraseña en su primer inicio de sesión. 

# **RF 3.3. Eliminar pronosticador**

El sistema debe permitir al administrador realizar la baja lógica de un usuario pronosticador para revocar su acceso al sistema.

# **RF 3.4. Agregar ciudad**

El sistema debe permitir al administrador incorporar nuevas localidades al sistema de pronósticos.

Para registrar una nueva ciudad, el sistema debe solicitar los siguientes datos:

* Nombre Ciudad  
* Nombre Provincia  
* Latitud  
* Longitud  
* Divide en zona urbana y suburbana  (Check para saber si se divide en estas dos secciones o no)

El nombre de la ciudad y provincia juntas deben ser únicas.

Se mostrará un mapa interactivo para el ingreso de las ciudades junto con su latitud y longitud. 

# **RF 3.5. Eliminar ciudad**

El sistema debe permitir al administrador realizar la baja lógica o inhabilitación de una localidad para dejar de incluirla en la cobertura del servicio de pronósticos.

# **RF 3.6. Gestionar redes y datos de contacto**

El sistema debe permitir al administrador gestionar los datos de contacto y las redes sociales que se muestran en el portal público.

Los datos que se deben poder configurar son:

* Correo electrónico (mail)  
* Instagram (link)  
* Youtube (link)

### **Épica 4: Gestión de contenido (Noticias)**

**Objetivo:** Proveer al sistema una plataforma de comunicación para difundir novedades institucionales, publicaciones y avisos, con la posibilidad de utilizar banners.

# **RF 4.1. Crear noticia**

El sistema debe permitir a los usuarios pronosticadores crear noticias para su publicación inmediata en el portal.

Datos ingresados por el usuario:

* Título.  
* Cuerpo (texto enriquecido).  
* Imagen de portada (obligatorio, 800x800)  
* Imágenes (opcionales). Máximo 5

Datos generados automáticamente por el sistema:

* Autor: asigna automáticamente el usuario autenticado que crea la noticia.  
* Fecha y hora de creación: asigna automáticamente la fecha y hora actual del sistema.  
* Última modificación por: campo nulo al momento de la creación (se actualizará únicamente si la noticia es editada posteriormente). 

El sistema debe incluir un editor o herramienta integrada que permita recortar y ajustar la imagen al formato requerido de 800x800 píxeles.

# **RF 4.2. Editar noticia**

El sistema debe permitir al administrador y a los pronosticadores actualizar la información de las noticias existentes.

Datos modificables por el usuario:

* Título.  
* Cuerpo (texto enriquecido).  
* Imagen de portada (obligatorio, 800x800)  
* Imágenes (opcionales).

El sistema registra automáticamente el campo última modificación por con el usuario autenticado que realiza la edición.

Autor y fecha de creación: permanecen inalterables para mantener la trazabilidad de la noticia.

El sistema debe incluir la herramienta integrada para recortar y ajustar la nueva imagen al formato de 800x800 píxeles. 

**RF 4.3. Eliminar noticia**

El sistema debe permitir a los pronosticadores realizar la baja física de una noticia para su eliminación completa en el sistema.

# **RF 4.4. Ver noticias**

El sistema debe permitir a los usuarios autenticados y no autenticados visualizar todas las noticias disponibles.

Información mostrada por cada noticia (tarjeta/resumen):

* Título  
* Resumen del cuerpo (cuerpo de la noticia truncado a 150 caracteres)  
* Imagen de portada  
* Autor   
* Fecha y hora de creación  
* Acción marcar como destacada (pronosticadores y administrador)  
* Acción marcar como fija (administrador)

Criterios de visualización y paginación: 

* Ordenamientos: las noticias se mostrarán ordenadas de forma cronológica inversa (desde la más reciente a la más antigua según su fecha de creación)  
* Paginación: el listado estará paginado por una cantidad de 15 registros por página

# **RF 4.5. Ver detalle de noticia**

El sistema debe permitir a los usuarios autenticados y no autenticados visualizar el detalle de la noticia seleccionada.

Para cada noticia, el sistema debe mostrar los siguientes datos:

* Título  
* Cuerpo completo (texto enriquecido)  
* Imágenes  
* Autor  
* Fecha y hora de creación  
* Acción marcar como destacada (pronosticadores y administrador)  
* Acción marcar como fija (administrador)

# **RF 4.6. Ver noticias destacadas**  

El sistema debe permitir a los usuarios autenticados y no autenticados visualizar el carrusel de noticias destacadas en la pantalla de inicio (Home) del portal, ubicado por debajo de las placas de pronósticos meteorológicos. 

Información del banner: 

* Título de la noticia  
* Cuerpo (truncado a 70 caracteres)  
* Imagen de portada

Comportamiento:

* Las noticias se mostrarán en forma de carrusel automático (con opción de navegación manual mediante controles/flechas).  
* Al clickear en una noticia se redirecciona al detalle de la misma.

# **RF 4.7. Ver banner fijo**

El sistema debe permitir a los usuarios autenticados y no autenticados visualizar el banner fijo del portal.

Información del banner fijo: 

* Título de la noticia  
* Cuerpo (truncado a 70 caracteres)  
* Imagen de portada

Comportamiento:

* A diferencia del banner de noticias destacadas este solo tendrá la posibilidad de mostrar una sola noticia.  
* Al clickear en la noticia se redirecciona al detalle de la misma.

# **RF 4.8. Marcar noticia destacada**

El sistema debe permitir marcar una noticia como destacada para que se visualice en el banner de noticias destacadas del portal.

Dicha acción será posible tanto desde el listado como desde su detalle y podrán realizarla los pronosticadores y el administrador.

# **RF 4.9. Desmarcar noticia destacada**

El sistema debe permitir desmarcar una noticia como destacada para que deje de visualizarse en el banner de noticias destacadas del portal.

Dicha acción será posible tanto desde el listado como desde su detalle y podrán realizarla los pronosticadores y el administrador.

# **RF 4.10. Marcar noticia fija**

El sistema debe permitir marcar una noticia como fija para que se visualice en el banner de noticia fija del portal.

Al marcar una nueva noticia como fija, el sistema debe validar que no exista previamente otra noticia fija. En caso de que exista, pedirá la confirmación para reemplazar la anterior.

Dicha acción será posible tanto desde el listado como desde su detalle y podrá realizarla solo el administrador.

**RF 4.11. Desmarcar noticia fija**

El sistema debe permitir desmarcar una noticia como fija para que deje de visualizarse en el banner de noticia fija del portal.

Dicha acción será posible tanto desde el listado como desde su detalle y podrá realizarla solo el administrador.

## **3.2. Requerimientos no funcionales**

* **1.1 Seguridad y autenticación:** Queda prohibido el uso de credenciales compartidas o tokens estáticos en el código. El sistema debe implementar autenticación individual.  
* **1.2  Arquitectura:** El sistema debe estar soportado por una Base de Datos Relacional centralizada que garantice la integridad referencial.  
* **1.3 Responsividad:** La interfaz pública de lectura debe estar optimizada para dispositivos móviles y escritorio.  
* **1.4 Concurrencia :** El sistema debe permitir el acceso concurrente de múltiples usuarios al portal, tanto de usuarios no autenticados que consulten pronósticos y noticias como de pronosticadores autenticados que carguen pronósticos y noticias simultáneamente.

## **3.3. Interfaces externas**

El sistema no requiere integración con APIs de servicios de terceros para su lógica de negocio principal. La única interfaz externa del sistema es el servicio de correo electrónico provisto por la Facultad.

* **Servicio de correo electrónico (SMTP / cuenta de envío institucional):** El sistema se comunicará con el servicio de correo de la Facultad para el envío automático de mensajes a los usuarios. Sus usos previstos son:  
  * Envío de las instrucciones de recuperación de contraseña (RF 1.6).  
  * Entrega de las credenciales iniciales al crear un pronosticador (RF 3.2).  
* **Responsabilidades:** El sistema únicamente utiliza el servicio como canal de salida de mensajes; la administración del servidor de correo, las credenciales de envío y la disponibilidad del servicio son responsabilidad de la Facultad.

Firma entrevistador 1                    Firma entrevistador 2                        Firma entrevistador 1

Firma entrevistador 2                    Firma entrevistador 3

Firma entrevistado 4                     Firma entrevistado 5