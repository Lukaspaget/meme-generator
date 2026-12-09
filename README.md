# Meme Generator 🐳

Preprosta spletna aplikacija za izdelavo memov. Uporabnik naloži sliko, vpiše zgornji in spodnji tekst, aplikacija pa vrne novo sliko v klasičnem meme formatu.

## Tehnologije

- **Python 3.12**
- **Flask** – spletni strežnik in HTML obrazec
- **Pillow** – risanje teksta na sliko
- **Docker** – zagon aplikacije v kontejnerju

## Kako deluje

1. **Prejem datoteke** – Flask prejme sliko in tekst iz HTML obrazca (POST zahteva).
2. **Obdelava** – Pillow odpre sliko, jo po potrebi zmanjša in nanjo nariše bel tekst s črno obrobo (zgoraj in spodaj).
3. **Vrnitev slike** – slika se shrani v pomnilnik kot JPEG in se prikaže v brskalniku.

## Zagon z Dockerjem

```bash
docker build -t meme-generator .
docker run -p 5000:5000 meme-generator
```

Nato odpri http://localhost:5000

### Z docker compose

```bash
docker compose up --build
```

## Struktura

```
app.py              # Flask aplikacija in obdelava slike
templates/index.html
requirements.txt
Dockerfile
docker-compose.yml
.github/workflows/docker-build.yml   # preveri gradnjo ob vsakem pushu
```
