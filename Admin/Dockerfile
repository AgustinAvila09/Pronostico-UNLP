# 1. Usar la imagen oficial ligera de Python 3.11
FROM python:3.11-slim

# 2. Evitar que Python genere archivos .pyc y asegurar logs en tiempo real
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=false

# 3. Definir la carpeta de trabajo dentro del contenedor
WORKDIR /app

# 4. Instalar Poetry
RUN pip install --no-cache-dir poetry

# 5. Copiar primero solo los archivos de dependencias (aprovecha la caché de Docker)
COPY pyproject.toml poetry.lock ./

# 6. Instalar las dependencias del proyecto directo en el Python del contenedor
RUN poetry install --no-root

# 7. Copiar el resto del código del proyecto
COPY . .

# 8. Exponer el puerto de la API
EXPOSE 5001

# 9. Comando para arrancar la aplicación
CMD ["python", "main.py"]