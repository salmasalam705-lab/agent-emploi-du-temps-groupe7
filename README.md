# Agent intelligent de gestion d'emploi du temps (Groupe 7)

Module : Fondamentaux de l'Intelligence Artificielle (S5)
Faculté Polydisciplinaire de Larache, année universitaire 2026-2027

## 1. Présentation

Cette application gère un emploi du temps à partir de phrases en français.
Par exemple : « Ajoute un cours de maths demain à 14h pendant 2h ».

Fonctionnement :
1. L'utilisateur écrit sa demande dans l'interface.
2. Le modèle Gemini la comprend et choisit la fonction à exécuter (Function Calling).
3. Avant toute création, l'application demande une confirmation.
4. L'événement est enregistré dans Google Agenda, ou en mémoire en mode simulation.

## 2. Membres du groupe

- **Aya TALIDI** (SMI0146/24) : Google Calendar API et authentification OAuth 2.0
- **Salma CHAKIR** (SMI0159/24) : intelligence artificielle et Function Calling
- **Zakaria KHACHANI** (SMI0071/24) : interface utilisateur

## 3. Fonctionnalités

- Ajouter un événement (titre, date, heure, durée), après confirmation
- Consulter les événements d'une date
- Voir tous les événements dans l'onglet **Événements**
- Supprimer un événement avec l'icône corbeille
- Signaler un conflit quand deux événements commencent à la même heure

## 4. Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `app.py` | Interface web Streamlit |
| `agent.py` | Modèle Gemini et déclaration des fonctions |
| `calendar_service.py` | Liaison, conflits, suppression, mode simulation |
| `calendar_api.py` | Consultation et création des événements |
| `auth.py` | Authentification OAuth 2.0 |
| `test_calendar_api.py` | 12 tests automatiques |
| `demo_agent.py` | 6 phrases de démonstration de l'agent |
| `requirements.txt` | Bibliothèques Python |
| `.streamlit/config.toml` | Couleurs et thème de l'interface |
| `Rapport_Agent_Intelligent_Groupe7.pdf` | Rapport du projet |
| `Presentation_Agent_Emploi_du_Temps.pptx` | Présentation |

## 5. Déploiement

Prérequis : Python 3.10 ou plus, Git et une connexion Internet.

### Étape 1 : récupérer le projet

```bash
git clone https://github.com/salmasalam705-lab/agent-emploi-du-temps-groupe7.git
cd agent-emploi-du-temps-groupe7
```

### Étape 2 : installer les bibliothèques

Linux :

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell) :

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Étape 3 : ajouter la clé Gemini

1. Créer une clé sur https://aistudio.google.com/apikey
2. À la racine du projet, créer un fichier nommé `.env` contenant :

```
GEMINI_API_KEY=votre_cle
```

### Étape 4 : connecter Google Agenda (facultatif)

1. Sur https://console.cloud.google.com, créer un projet.
2. Activer **Google Calendar API**.
3. Configurer l'écran de consentement (type Externe) et s'ajouter comme utilisateur test.
4. Créer un identifiant OAuth de type **Application de bureau**.
5. Télécharger le fichier JSON, le renommer `credentials.json` et le placer à la racine du projet.

À la première utilisation, le navigateur demande d'autoriser l'accès.
Le fichier `token.json` est alors créé automatiquement.

Sans `credentials.json` ni `token.json`, l'application fonctionne en **mode simulation** :
rien n'est écrit dans Google Agenda et les événements sont perdus à l'arrêt.

### Étape 5 : lancer l'application

```bash
streamlit run app.py
```

Ouvrir http://localhost:8501 dans le navigateur. Pour arrêter : `Ctrl + C`.

## 6. Utilisation

| Ce que vous écrivez | Ce qui se passe |
|---|---|
| Ajoute un cours de maths demain à 14h pendant 2h | Confirmation, puis ajout |
| Qu'est-ce que j'ai de prévu vendredi ? | Liste des événements |
| Mets un truc demain | L'agent demande des précisions |

## 7. Tests

```bash
python -m pytest -v test_calendar_api.py   # 12 tests, sans connexion
python demo_agent.py                       # nécessite la clé Gemini
```

## 8. En cas de problème

- **Commande `streamlit` introuvable** : activer l'environnement `venv` (étape 2).
- **Message d'erreur sur la clé** : vérifier le contenu du fichier `.env`.
- **La réponse n'est pas visible** : faire défiler la page vers le bas.

## 9. Sécurité

Ne jamais publier `.env`, `credentials.json` ni `token.json` : ils contiennent des secrets.
Ils sont exclus du dépôt par `.gitignore`.

## 10. Limites

- Un conflit n'est détecté que si l'heure de début est identique.
- La modification d'un événement n'est pas encore possible.
- L'agent ne garde pas la mémoire des échanges précédents.
