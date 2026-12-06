# Real-Time Urban Mobility Intelligence

**EFREI – Master 2 DE2 | Intégration et déploiement continu | Projet individuel**

Plateforme de collecte, de traitement, de stockage, de visualisation et de supervision de données de mobilité urbaine à Paris, centrée sur les véhicules en libre-service Dott.

## 1. Présentation du projet

L’application collecte périodiquement les données des véhicules Dott via le flux GBFS de Paris, les enrichit avec la météo Open-Meteo, les stocke dans PostgreSQL et Cassandra, puis les expose via une API FastAPI et un tableau de bord interactif.

La chaîne CI/CD est pilotée par Jenkins : tests automatisés, analyse SonarQube, construction et publication des images Docker sur Docker Hub.

## 2. Architecture technique

```text
Dott GBFS + Open-Meteo
          |
          v
   Pipeline ETL Python
          |
   +------+------+
   |             |
PostgreSQL   Cassandra
(données     (snapshots
 courantes)   historiques)
   |             |
   +------+------+
          |
      FastAPI
          |
       Frontend
          |
   Prometheus / Grafana
          |
   Jenkins + SonarQube
          |
   Docker Hub
```

- **Collecte / ETL** : Python, Pandas, API Dott GBFS et Open-Meteo.
- **Stockage** : PostgreSQL pour les données courantes, Cassandra pour les snapshots historiques.
- **Backend** : FastAPI, API REST documentée.
- **Frontend** : tableau de bord interactif (React ou Streamlit, selon votre choix réel).
- **CI/CD** : Jenkins, tests, SonarQube, Docker Hub.
- **Supervision** : Prometheus et Grafana.

## 3. Choix technologiques

- **Backend** : Python 3.12, FastAPI, pytest, coverage.
- **Frontend** : [React / Streamlit — à adapter selon votre choix réel].
- **Base relationnelle** : PostgreSQL 15.
- **Base NoSQL** : Cassandra 4.1 (un nœud local pour ce TP).
- **Conteneurisation** : Docker, Docker Compose.
- **CI/CD** : Jenkins 2.580.3, SonarQube Community 26.12.0.
- **Monitoring** : Prometheus, Grafana, prometheus-fastapi-instrumentator.

## 4. Installation et lancement

### Prérequis

- Docker et Docker Compose
- Git
- Python 3.12 (pour le développement local)
- Accès Internet

### Lancement de la stack

```bash
docker compose up -d
```

### Services exposés

| Service | URL |
|---|---|
| Backend FastAPI | http://localhost:8000 |
| Frontend | http://localhost:3000 (ou port configuré) |
| Grafana | http://localhost:3001 (à adapter) |
| Prometheus | http://localhost:9090 |
| Jenkins | http://localhost:8081 |
| SonarQube | http://localhost:9000 |

### Variables d’environnement

Les variables sensibles ne doivent jamais être commitées. Utiliser un fichier `.env` local non versionné.

| Variable | Rôle |
|---|---|
| `DATABASE_URL` | Connexion PostgreSQL |
| `CASSANDRA_HOST` | Hôte Cassandra |
| `SONAR_TOKEN` | Token SonarQube (Jenkins credential) |
| `DOCKERHUB_USER` | Utilisateur Docker Hub |
| `DOCKERHUB_TOKEN` | Token Docker Hub (Jenkins credential) |

## 5. Tests et couverture

Les tests couvrent le pipeline ETL, les règles métier, les endpoints API et les comportements critiques.

```bash
python -m pytest tests -q --cov=data_pipeline --cov=backend --cov-report=xml:coverage.xml --cov-report=term-missing
```

- **34 tests passés**
- **Couverture totale : 90 %**
- Rapport SonarQube : Quality Gate **Passed**

## 6. Pipeline Jenkins

Le pipeline `urban-mobility-pipeline` exécute les étapes suivantes :

1. Checkout depuis GitHub (branche `dev`)
2. Installation des dépendances
3. Exécution des tests et génération de `coverage.xml`
4. Analyse SonarQube et vérification du Quality Gate
5. Construction des images Docker
6. Publication sur Docker Hub
7. Déconnexion Docker Hub

Credentials Jenkins requis : `sonar-token`, `dockerhub-credentials`.

## 7. Images Docker Hub

- Backend : https://hub.docker.com/r/wmoume237/urban-mobility-backend
- Frontend : https://hub.docker.com/r/wmoume237/urban-mobility-frontend

Tags publiés : `latest` et tag de commit.

## 8. Cassandra

Pour ce TP, Cassandra est déployé en local avec un seul nœud.

- Keyspace : [à compléter]
- Stratégie de réplication : [à compléter]
- Facteur de réplication : [à compléter]

**Limitation** : un seul nœud Cassandra ne permet pas de démontrer une réplication réelle sur trois réplicas ni les tests ONE/QUORUM/ALL dans des conditions de panne.

## 9. Monitoring

- Prometheus collecte les métriques du backend via `/metrics`.
- Grafana est configuré avec la datasource Prometheus.
- La datasource a été validée avec succès ("Successfully queried the Prometheus API").

## 10. Limitations et choix

- Déploiement local Docker Compose (pas de Kubernetes/VPS distant).
- Cassandra mono-nœud (pas de RF=3 réel).
- SonarQube utilise une base H2 embarquée (adapté au TP, pas à la production).

## 11. Documentation complémentaire

- Dott / GBFS : https://gbfs.org/
- Open-Meteo : https://api.open-meteo.com/
- FastAPI : https://fastapi.tiangolo.com/
- Prometheus : https://prometheus.io/docs/
- Grafana : https://grafana.com/docs/
- Jenkins : https://www.jenkins.io/doc/
- SonarQube : https://docs.sonarsource.com/

## 11. Captures
![alt text](<Screenshot 2026-12-06 135024.png>)
![alt text](<Screenshot 2026-12-06 134958.png>)
![alt text](<Screenshot 2026-12-06 134848.png>)