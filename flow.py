import os
import random
# Import des décorateurs principaux de Prefect
# - flow : définit un pipeline
# - task : définit une tâche orchestrée
from prefect import flow, task

# Outil Prefect pour récupérer un logger lié à l’exécution courante
# Les logs apparaîtront dans l’UI Prefect
from prefect.logging import get_run_logger

# Définit l'encodage par défaut (important sous Windows pour éviter les erreurs Unicode dans les logs)
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

# Indique au SDK Prefect où se trouve l’API du serveur Prefect, Ici : serveur local lancé sur le port 4200
# Cette ligne est surtout utile en exécution locale
os.environ.setdefault("PREFECT_API_URL", "http://127.0.0.1:4200/api")

# Définition d’une tâche Prefect
# - retries=2 : en cas d’échec, Prefect relance la tâche 2 fois
# - retry_delay_seconds=1 : attente de 1 seconde entre chaque tentative
@task(retries=2, retry_delay_seconds=1)
def check_random():
    # Récupère le logger spécifique à CE run de tâche
    # Chaque log sera visible dans l’UI Prefect
    logger = get_run_logger()
    # Génère un nombre aléatoire entre 0 et 1
    # random.random() ∈ [0.0 ; 1.0[
    value = random.random()
    # Log informatif affichant la valeur tirée
    logger.info(f"Nombre tiré : {value}")
    
    # Condition métier simulant une dérive de modèle
    # Si le score est trop faible → retrain nécessaire
    if value < 0.5:
        # Log de niveau WARNING (visible en orange dans l’UI)
        logger.warning("Dérive détectée : retrain nécessaire ❌")
        # On lève volontairement une exception
        # → la tâche passe en échec (ValueError = échec)
        # → Prefect déclenche automatiquement les retries
        # Si une tâche lève une exception, Prefect marque la tâche comme FAILED
        # Ici l'exception est levée par "ValueError" de python mais pourrait l'être par "RuntimeError" ou "ZeroDivisionError" etc...
        raise ValueError("Random value too low → retrain")
    else:
        logger.info("Tout est OK ✅")

# Définition du flow Prefect
# Un flow orchestre l’exécution de plusieurs tâches
@flow
def periodic_check():
    # Logger associé au run du flow (et non à une tâche)
    logger = get_run_logger()
    # Log indiquant le démarrage du pipeline
    logger.info("Démarrage du flow random-check")
    # Appel de la tâche check_random
    # Prefect gère automatiquement :
    # - l’orchestration
    # - les retries
    # - les états (Success / Failed / Retrying)
    check_random()

# Ce bloc n’est exécuté QUE si le fichier est lancé directement
# Il ne s’exécute pas si le module est importé ailleurs
if __name__ == "__main__":
        # Création d’un deployment + scheduler intégré
        # serve() :
        # - démarre un worker local
        # - planifie l’exécution automatique
        periodic_check.serve(
        # Nom du deployment visible dans l’UI Prefect
        name="every-10s",
        # Intervalle d’exécution en secondes
        # Ici : le flow s’exécute toutes les 10 secondes
        interval=10
    )
