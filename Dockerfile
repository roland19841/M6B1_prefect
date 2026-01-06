# Image de base Python
FROM python:3.11-slim

# Dossier de travail dans le conteneur
WORKDIR /app

# 1️⃣ Copier requirements.txt en premier
# (important pour le cache Docker)
COPY requirements.txt /app/requirements.txt

# 2️⃣ Installer les dépendances Python
# --no-cache-dir : image plus légère
RUN pip install --no-cache-dir -r requirements.txt

# 3️⃣ Copier le code Python
COPY flow.py /app/flow.py

# 4️⃣ Lancer le flow
CMD ["python", "flow.py"]