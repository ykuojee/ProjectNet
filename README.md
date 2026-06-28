# 🛡️ Système Intelligent de Détection d'Activités Malveillantes

## 📋 Description
Un système de surveillance réseau en temps réel capable d'identifier et de classifier les activités malveillantes dans un réseau informatique. Le système utilise des algorithmes d'apprentissage automatique et des techniques de détection d'anomalies pour protéger votre infrastructure réseau.

## ✨ Fonctionnalités Principales

### 🔍 Surveillance Réseau
- **Capture de paquets en temps réel** avec Scapy
- **Analyse du trafic** par protocole (TCP, UDP, ICMP)
- **Statistiques réseau** détaillées (paquets/sec, bytes/sec)
- **Détection des top talkers** (adresses IP les plus actives)

### 🤖 Détection d'Anomalies
- **Algorithmes ML** : Isolation Forest, DBSCAN
- **Détection statistique** basée sur les seuils
- **Patterns suspects** : scans de ports, DDoS, exfiltration
- **Apprentissage adaptatif** des comportements normaux

### 🎯 Classification des Menaces
- **Catégorisation automatique** des menaces détectées
- **Niveaux de gravité** : Critical, High, Medium, Low
- **Scores de confiance** pour chaque classification
- **Recommandations d'action** personnalisées

### 🌐 Interface Web Temps Réel
- **Dashboard interactif** avec graphiques en temps réel
- **WebSocket** pour les mises à jour instantanées
- **Gestion des alertes** (acquittement, résolution)
- **Historique complet** des événements

### 🚨 Système d'Alertes
- **Notifications email** configurables
- **Webhooks** pour intégration externe
- **Cooldowns intelligents** pour éviter le spam
- **Templates personnalisés** par type de menace

## 🏗️ Architecture

```
ProjectNet/
├── 📁 network_monitor/          # Surveillance réseau
│   └── network_monitor.py      # Capture et analyse des paquets
├── 📁 anomaly_detection/       # Détection d'anomalies
│   └── anomaly_detector.py     # Algorithmes ML et statistiques
├── 📁 threat_classifier/       # Classification des menaces
│   └── threat_classifier.py   # Règles et catégorisation
├── 📁 web_interface/           # Interface web
│   ├── app.py                 # Application Flask
│   ├── templates/             # Templates HTML
│   └── static/                # CSS, JS, images
├── 📁 database/               # Base de données
│   └── database_manager.py    # Gestion SQLite
├── 📁 alerts/                 # Système d'alertes
│   └── alert_manager.py       # Notifications et webhooks
├── 📁 config/                 # Configuration
│   └── config.py              # Paramètres système
├── 📁 logs/                   # Fichiers de logs
├── 📁 database/               # Base de données SQLite
├── main.py                    # Point d'entrée principal
├── start.py                   # Script de démarrage
└── requirements.txt           # Dépendances Python
```

## 🚀 Installation et Démarrage

### Prérequis
- **Python 3.8+** requis
- **Permissions réseau** pour la capture de paquets
- **Système d'exploitation** : Linux, macOS, Windows

### Installation Rapide
```bash
# 1. Cloner ou télécharger le projet
cd ProjectNet

# 2. Lancer le script de démarrage (recommandé)
python start.py

# OU installation manuelle :
# pip install -r requirements.txt
# python main.py
```

### Installation Manuelle
```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Configurer les paramètres (optionnel)
# Éditer config/config.py selon vos besoins

# 3. Lancer le système
python main.py
```

### Permissions Requises

#### Linux
```bash
# Option 1: Exécuter avec sudo
sudo python start.py

# Option 2: Ajouter les capacités réseau
sudo setcap cap_net_raw+eip $(which python3)
python start.py
```

#### macOS
- Autoriser l'accès réseau dans **Préférences Système > Sécurité et confidentialité**
- Le système peut demander des permissions lors du premier lancement

#### Windows
- Exécuter en tant qu'**administrateur**
- Autoriser l'accès réseau dans le pare-feu Windows

## 🌐 Utilisation

### Interface Web
1. **Accéder au dashboard** : `http://localhost:5000`
2. **Surveiller le trafic** en temps réel
3. **Consulter les alertes** et menaces détectées
4. **Gérer les alertes** (acquitter, résoudre)

### Fonctionnalités du Dashboard
- 📊 **Graphiques temps réel** du trafic réseau
- 🔝 **Top talkers** (adresses IP les plus actives)
- 🚨 **Alertes récentes** avec niveaux de gravité
- 🛡️ **Menaces détectées** avec classifications
- 📋 **Paquets récents** avec détails complets

### Configuration des Alertes

#### Email
```python
# Dans l'interface web ou via API
POST /api/config/email
{
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "username": "votre@email.com",
    "password": "votre_mot_de_passe",
    "recipients": ["admin@entreprise.com"]
}
```

#### Webhook
```python
# Configuration webhook
POST /api/config/webhook
{
    "url": "https://votre-serveur.com/webhook",
    "headers": {"Authorization": "Bearer token"}
}
```

## 🔧 Configuration Avancée

### Paramètres de Détection
Éditer `config/config.py` pour ajuster :
- **Seuils d'anomalies** par métrique
- **Patterns suspects** et leurs seuils
- **Cooldowns** pour les alertes
- **Ports malveillants** connus

### Exemple de Configuration
```python
# Seuils personnalisés
ANOMALY_DETECTION = {
    'anomaly_thresholds': {
        'packets_per_minute': {'min': 1, 'max': 500},  # Ajusté pour votre réseau
        'unique_destinations': {'min': 1, 'max': 30}
    }
}
```

## 📊 Types de Menaces Détectées

### 🔍 Scan de Ports
- **Détection** : Accès séquentiel à de nombreux ports
- **Seuil** : 10+ ports scannés par minute
- **Gravité** : Medium à Critical selon l'ampleur

### ⚡ Attaques DDoS
- **Détection** : Volume élevé de paquets depuis une source
- **Seuil** : 1000+ paquets par minute
- **Gravité** : High à Critical

### 📤 Exfiltration de Données
- **Détection** : Transferts de données volumineux
- **Seuil** : 1MB+ de données par session
- **Gravité** : High à Critical

### 🔨 Tentatives de Brute Force
- **Détection** : Multiples tentatives de connexion échouées
- **Seuil** : 5+ tentatives par minute
- **Gravité** : Medium à High

## 🛠️ Développement et Personnalisation

### Ajout de Nouveaux Détecteurs
```python
# Dans anomaly_detector.py
def _detect_custom_threat(self, df):
    # Votre logique de détection
    return anomalies
```

### Nouveaux Types de Menaces
```python
# Dans threat_classifier.py
class ThreatCategory(Enum):
    CUSTOM_THREAT = "custom_threat"
```

### API Endpoints Personnalisés
```python
# Dans web_interface/app.py
@app.route('/api/custom-endpoint')
def custom_endpoint():
    return jsonify({'data': 'custom'})
```

## 🔍 Monitoring et Logs

### Fichiers de Logs
- `logs/system.log` : Logs généraux du système
- Logs de chaque module avec niveaux configurables

### Métriques Disponibles
- **Performance** : CPU, mémoire, disque
- **Réseau** : paquets/sec, bytes/sec, erreurs
- **Détection** : anomalies détectées, faux positifs
- **Alertes** : envoyées, acquittées, résolues

## 🚨 Dépannage

### Problèmes Courants

#### Erreur de Permissions
```bash
# Linux
sudo python start.py

# macOS - Autoriser dans Préférences Système
# Windows - Exécuter en tant qu'administrateur
```

#### Port Déjà Utilisé
```python
# Changer le port dans config/config.py
WEB_CONFIG = {'port': 5001}  # Au lieu de 5000
```

#### Dépendances Manquantes
```bash
pip install --upgrade -r requirements.txt
```

### Logs de Debug
```python
# Activer les logs détaillés
config.LOG_LEVEL = logging.DEBUG
```

## 📈 Performance et Évolutivité

### Optimisations
- **Buffer circulaire** pour les paquets récents
- **Threading** pour les opérations non-bloquantes
- **Base de données** optimisée avec index
- **Nettoyage automatique** des anciennes données

### Limites Recommandées
- **Réseau** : Jusqu'à 10,000 paquets/sec
- **Stockage** : 30 jours de données par défaut
- **Mémoire** : 512MB minimum recommandé

## 🤝 Contribution

### Structure du Code
- **Modularité** : Chaque composant est indépendant
- **Documentation** : Docstrings complètes
- **Tests** : Couverture des fonctions critiques
- **Logging** : Traçabilité complète des opérations

## 📄 Licence

Ce projet est fourni à des fins éducatives et de recherche. Utilisez-le de manière responsable et conformément aux lois locales.

## 🆘 Support

Pour toute question ou problème :
1. Vérifiez les logs dans `logs/system.log`
2. Consultez la section dépannage ci-dessus
3. Vérifiez les permissions réseau
4. Testez avec un réseau simple d'abord

---

**⚠️ Avertissement** : Ce système est conçu pour la surveillance de réseaux légitimes. Respectez les lois locales et les politiques de votre organisation concernant la surveillance réseau.
