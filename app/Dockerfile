# Wir nutzen Python 3.11 (Slim Version ist kleiner und schneller)
FROM python:3.11-slim

# Arbeitsverzeichnis im Container festlegen
WORKDIR /app

# 1. System-Abhängigkeiten für OpenCV installieren
# (OpenCV braucht libgl1 und libglib, sonst stürzt es im Container ab)
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# 2. Requirements kopieren und installieren
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3. Den Rest des Codes kopieren
COPY . .

# Port 5000 freigeben (für Flask)
EXPOSE 5000

# Umgebungsvariablen setzen (damit Python Ausgaben sofort anzeigt)
ENV PYTHONUNBUFFERED=1

# Startbefehl
CMD ["python", "app.py"]