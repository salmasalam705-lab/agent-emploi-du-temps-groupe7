# Agent intelligent de gestion d'emploi du temps

**Module :** Fondamentaux de l'Intelligence Artificielle
**Établissement :** Faculté polydisciplinaire de Larache
**Filière :** Licence Cyber Sécurité Appliquée (semestre 5)
**Groupe :** 7 · **Année universitaire :** 2026-2027

## 1. Présentation

Ce projet propose un assistant capable de gérer un agenda à partir d'instructions rédigées en français. Un grand modèle de langage (Gemini) interprète la demande, puis sélectionne, par le mécanisme de *Function Calling*, l'opération à exécuter sur Google Agenda.

## 2. Objectifs

- Interpréter une instruction en langage naturel et en extraire le titre, la date, l'heure et la durée.
- Consulter et créer des événements dans Google Agenda au moyen d'une authentification OAuth 2.0.
- Soumettre toute création à la confirmation de l'utilisateur.

## 3. Architecture

```
Utilisateur → Interface (app.py) → Agent LLM (agent.py)
                    │
                    └→ Liaison (calendar_service.py) → API Google Calendar (calendar_api.py)
```

| Fichier | Rôle |
|---|---|
| `app.py` | Interface web Streamlit |
| `agent.py` | Modèle de langage et déclaration des fonctions |
| `calendar_service.py` | Liaison, détection des conflits, suppression, mode simulation |
| `calendar_api.py` | Consultation et création des événements |
| `auth.py` | Authentification OAuth 2.0 |
| `test_calendar_api.py` | Tests automatiques de l'API |
| `demo_agent.py` | Scénarios de démonstration de l'agent |

## 4. Répartition des tâches

| Membre | Contribution |
|---|---|
| Aya Talidi | Google Calendar API et authentification |
| Salma Chakir | Intelligence artificielle et Function Calling |
| Zakariae Khachani | Interface utilisateur |

## 5. Déploiement

Prérequis : Python 3.10 ou version ultérieure.

```bash
git clone https://github.com/salmasalam705-lab/agent-emploi-du-temps-groupe7.git
cd agent-emploi-du-temps-groupe7
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

### 5.1. Clé Gemini

Générer une clé sur [Google AI Studio](https://aistudio.google.com/apikey), puis créer un fichier `.env` :

```
GEMINI_API_KEY=votre_cle
```

### 5.2. Accès à Google Agenda

1. Dans [Google Cloud Console](https://console.cloud.google.com), créer un projet et activer **Google Calendar API**.
2. Configurer l'écran de consentement (type « Externe ») et s'ajouter comme utilisateur test.
3. Créer un client OAuth de type « Application de bureau ».
4. Télécharger le fichier JSON, le renommer `credentials.json` et le placer à la racine du projet.

En l'absence de ce fichier, l'application fonctionne en **mode simulation**.

### 5.3. Lancement

```bash
streamlit run app.py
```

## 6. Exemples d'utilisation

| Instruction | Comportement attendu |
|---|---|
| Ajoute un cours de maths demain à 14h pendant 2h | Proposition de création, à confirmer |
| Qu'est-ce que j'ai de prévu vendredi ? | Affichage des événements |
| Mets un truc demain | Demande de précisions |

## 7. Tests

```bash
python -m pytest -v test_calendar_api.py   # 12 tests, sans connexion
python demo_agent.py                       # nécessite la clé Gemini
```

## 8. Sécurité

Les fichiers `.env`, `credentials.json` et `token.json` contiennent des secrets. Ils sont exclus du dépôt par `.gitignore` et ne doivent jamais être publiés.

## 9. Limites et perspectives

- Un conflit n'est détecté que si deux événements débutent à la même heure.
- La modification d'un événement n'est pas encore prise en charge.
- L'agent ne conserve pas la mémoire des échanges précédents.
