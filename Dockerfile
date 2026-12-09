# Uradna osnovna slika s Pythonom
FROM python:3.12-slim

# Delovna mapa v kontejnerju
WORKDIR /app

# Pisavi za tekst in emojije na memih
RUN apt-get update && apt-get install -y --no-install-recommends \
    fonts-dejavu-core fonts-noto-color-emoji \
    && rm -rf /var/lib/apt/lists/*

# Kopiranje datotek v kontejner
COPY . .

# Namestitev Python odvisnosti
RUN pip install --no-cache-dir -r requirements.txt

# Okoljska spremenljivka in port
ENV PORT=5000
EXPOSE 5000

# Zagon aplikacije
CMD ["python", "app.py"]
