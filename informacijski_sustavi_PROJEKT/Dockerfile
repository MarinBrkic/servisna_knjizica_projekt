# Koristimo laganu verziju Pythona
FROM python:3.9-slim

# Postavljamo mapu unutar kontejnera gdje će biti kod
WORKDIR /app

# Kopiramo popis paketa i instaliramo ih
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kopiramo cijeli projekt u kontejner
COPY . .

# Flask će raditi na portu 5000
EXPOSE 5000

# Pokrećemo aplikaciju
CMD ["python", "app.py"]