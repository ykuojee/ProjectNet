#!/usr/bin/env python3
"""
Guide de démarrage rapide pour le système de surveillance réseau
Affiche les informations essentielles pour commencer
"""

import os
import sys
import platform
from pathlib import Path

def print_banner():
    """Affiche la bannière du système"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║    🛡️  SYSTÈME DE SURVEILLANCE RÉSEAU INTELLIGENT  🛡️      ║
    ║                                                              ║
    ║    Détection d'activités malveillantes en temps réel        ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_system_info():
    """Affiche les informations système"""
    print("📋 INFORMATIONS SYSTÈME")
    print("=" * 50)
    print(f"🖥️  Système d'exploitation: {platform.system()} {platform.release()}")
    print(f"🐍 Version Python: {sys.version.split()[0]}")
    print(f"📁 Répertoire de travail: {os.getcwd()}")
    print(f"👤 Utilisateur: {os.getenv('USER', 'Inconnu')}")
    print()

def check_project_structure():
    """Vérifie la structure du projet"""
    print("📁 STRUCTURE DU PROJET")
    print("=" * 50)
    
    required_dirs = [
        'network_monitor',
        'anomaly_detection', 
        'threat_classifier',
        'web_interface',
        'database',
        'alerts',
        'config',
        'logs'
    ]
    
    required_files = [
        'main.py',
        'start.py',
        'requirements.txt',
        'README.md',
        'web_interface/app.py',
        'web_interface/templates/dashboard.html',
        'web_interface/static/css/dashboard.css',
        'web_interface/static/js/dashboard.js'
    ]
    
    print("📂 Dossiers:")
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"   ✅ {directory}/")
        else:
            print(f"   ❌ {directory}/ (manquant)")
    
    print("\n📄 Fichiers principaux:")
    for file in required_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file} (manquant)")
    print()

def show_quick_start():
    """Affiche le guide de démarrage rapide"""
    print("🚀 DÉMARRAGE RAPIDE")
    print("=" * 50)
    print("1️⃣  Installation des dépendances:")
    print("   pip install -r requirements.txt")
    print()
    print("2️⃣  Démarrage du système (recommandé):")
    print("   python start.py")
    print()
    print("3️⃣  OU démarrage manuel:")
    print("   python main.py")
    print()
    print("4️⃣  Accès à l'interface web:")
    print("   🌐 http://localhost:5000")
    print()
    print("5️⃣  Test du système:")
    print("   python test_system.py")
    print()
    print("6️⃣  Démonstration:")
    print("   python demo.py")
    print()

def show_permissions_info():
    """Affiche les informations sur les permissions"""
    print("🔐 PERMISSIONS REQUISES")
    print("=" * 50)
    
    system = platform.system().lower()
    
    if system == 'linux':
        print("🐧 Linux:")
        print("   • Exécuter avec sudo: sudo python start.py")
        print("   • OU ajouter les capacités: sudo setcap cap_net_raw+eip $(which python3)")
        print("   • Puis: python start.py")
    elif system == 'darwin':
        print("🍎 macOS:")
        print("   • Autoriser l'accès réseau dans Préférences Système")
        print("   • Sécurité et confidentialité > Confidentialité")
        print("   • Autoriser l'accès réseau pour Terminal/Python")
    elif system == 'windows':
        print("🪟 Windows:")
        print("   • Exécuter en tant qu'administrateur")
        print("   • Autoriser l'accès réseau dans le pare-feu")
    else:
        print("❓ Système non reconnu")
        print("   • Des permissions spéciales peuvent être requises")
    
    print()

def show_features():
    """Affiche les fonctionnalités principales"""
    print("✨ FONCTIONNALITÉS PRINCIPALES")
    print("=" * 50)
    print("🔍 Surveillance réseau en temps réel")
    print("🤖 Détection d'anomalies par IA/ML")
    print("🎯 Classification automatique des menaces")
    print("🌐 Interface web interactive")
    print("🚨 Système d'alertes (email/webhook)")
    print("📊 Dashboard avec graphiques temps réel")
    print("💾 Base de données SQLite intégrée")
    print("📝 Logs détaillés et traçabilité")
    print()

def show_threat_types():
    """Affiche les types de menaces détectées"""
    print("🛡️ TYPES DE MENACES DÉTECTÉES")
    print("=" * 50)
    print("🔍 Scans de ports (10+ ports/minute)")
    print("⚡ Attaques DDoS (1000+ paquets/minute)")
    print("📤 Exfiltration de données (1MB+ par session)")
    print("🔨 Tentatives de brute force (5+ tentatives/minute)")
    print("⚠️ Trafic suspect (patterns anormaux)")
    print("🤖 Anomalies détectées par ML")
    print()

def show_api_endpoints():
    """Affiche les endpoints API disponibles"""
    print("🔌 ENDPOINTS API DISPONIBLES")
    print("=" * 50)
    print("📊 GET  /api/network-stats     - Statistiques réseau")
    print("📦 GET  /api/recent-packets    - Paquets récents")
    print("🛡️ GET  /api/threats           - Menaces détectées")
    print("🚨 GET  /api/alerts            - Alertes actives")
    print("📈 GET  /api/anomaly-stats     - Stats d'anomalies")
    print("📊 GET  /api/threat-stats      - Stats de menaces")
    print("📊 GET  /api/alert-stats       - Stats d'alertes")
    print("✉️  POST /api/config/email      - Config email")
    print("🔗 POST /api/config/webhook     - Config webhook")
    print("✅ POST /api/alert/{id}/acknowledge - Acquitter alerte")
    print("✅ POST /api/alert/{id}/resolve     - Résoudre alerte")
    print()

def show_troubleshooting():
    """Affiche les solutions de dépannage"""
    print("🔧 DÉPANNAGE RAPIDE")
    print("=" * 50)
    print("❌ Erreur de permissions:")
    print("   • Linux: sudo python start.py")
    print("   • macOS: Autoriser dans Préférences Système")
    print("   • Windows: Exécuter en tant qu'administrateur")
    print()
    print("❌ Port déjà utilisé:")
    print("   • Modifier le port dans config/config.py")
    print("   • WEB_CONFIG = {'port': 5001}")
    print()
    print("❌ Dépendances manquantes:")
    print("   • pip install --upgrade -r requirements.txt")
    print()
    print("❌ Interface web inaccessible:")
    print("   • Vérifier que le système est démarré")
    print("   • Vérifier les logs dans logs/system.log")
    print()

def main():
    """Fonction principale"""
    print_banner()
    check_system_info()
    check_project_structure()
    show_quick_start()
    show_permissions_info()
    show_features()
    show_threat_types()
    show_api_endpoints()
    show_troubleshooting()
    
    print("🎯 PROCHAINES ÉTAPES")
    print("=" * 50)
    print("1. Installer les dépendances: pip install -r requirements.txt")
    print("2. Démarrer le système: python start.py")
    print("3. Ouvrir l'interface: http://localhost:5000")
    print("4. Tester avec: python demo.py")
    print()
    print("📚 Documentation complète: README.md")
    print("🧪 Tests unitaires: python test_system.py")
    print()
    print("⚠️  IMPORTANT: Respectez les lois locales sur la surveillance réseau")
    print("🔒 Utilisez ce système uniquement sur vos propres réseaux")

if __name__ == "__main__":
    main()



