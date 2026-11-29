# Usamos una imagen oficial de Python
FROM python:3.10-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiamos e instalamos las dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el resto del código del backend
COPY . .

# CAMBIO AQUÍ: Como main está dentro de la carpeta app, ponemos app.main:app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "10000"]