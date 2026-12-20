FROM python:3.12-slim

WORKDIR /app

# Dependencias del sistema (curl para descargar los modelos de HF)
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Descarga los modelos spaCy dentro de la imagen
RUN bash setup_models.sh

ENV DEEPSEEK_API_KEY=""

EXPOSE 8001
CMD ["uvicorn", "servidor:app", "--host", "0.0.0.0", "--port", "8001"]
