# Usamos una imagen oficial de Python
FROM python:3.10-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiamos e instalamos las dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el resto del código del backend
COPY . .

# Comando para ejecutar la aplicación (ejemplo usando Uvicorn para FastAPI)
# Cambia 'main:app' por el archivo y variable de tu app (ej. Flask: 'app.py')
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "10000"]