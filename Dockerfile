FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    FLET_WEB=1 \
    PORT=8550

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Carpeta pública con solo las imágenes que sirve la app web
RUN mkdir -p public && cp -r assets images public/

EXPOSE 8550

CMD ["python", "main.py"]
