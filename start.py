#!/usr/bin/env python3
"""
Script de démarrage du système de surveillance réseau
Vérifie les prérequis et lance le système
"""

import sys
import os
import subprocess
import platform
import logging
from pathlib import Path

def check_python_version():
    """Vérifie la version de Python"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 ou supérieur requis")
        print(f"Version actuelle: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} détecté")
    return True

def check_dependencies():
    """Vérifie les dépendances Python"""
    required_packages = [
        'flask', 'flask_socketio', 'scapy', 'pandas', 
        'numpy', 'sklearn', 'matplotlib', 'seaborn', 
        'psutil', 'requests'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} installé")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} manquant")
    
    if missing_packages:
        print(f"\n📦 Installation des packages manquants...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
            print("✅ Toutes les dépendances installées")
            return True
        except subprocess.CalledProcessError:
            print("❌ Erreur lors de l'installation des dépendances")
            return False
    
    return True

def check_permissions():
    """Vérifie les permissions pour la capture de paquets"""
    system = platform.system().lower()
    
    if system == 'linux':
        # Sur Linux, vérifier si l'utilisateur peut capturer des paquets
        try:
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            s.close()
            print("✅ Permissions de capture réseau OK")
            return True
        except PermissionError:
            print("❌ Permissions insuffisantes pour la capture de paquets")
            print("💡 Exécutez avec sudo ou ajoutez les capacités réseau")
            return False
        except Exception:
            print("⚠️ Impossible de vérifier les permissions")
            return True
    
    elif system == 'darwin':  # macOS
        print("⚠️ Sur macOS, des permissions spéciales peuvent être requises")
        print("💡 Autorisez l'accès réseau dans les Préférences Système")
        return True
    
    elif system == 'windows':
        print("⚠️ Sur Windows, des permissions administrateur peuvent être requises")
        return True
    
    return True

def create_directories():
    """Crée les dossiers nécessaires"""
    directories = ['logs', 'database', 'web_interface/static/css', 'web_interface/static/js']
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Dossier {directory} créé/vérifié")

def check_configuration():
    """Vérifie la configuration"""
    try:
        from config.config import config
        errors = config.validate_config()
        
        if errors:
            print("❌ Erreurs de configuration:")
            for error in errors:
                print(f"   - {error}")
            return False
        
        print("✅ Configuration valide")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la vérification de la configuration: {e}")
        return False

def main():
    """Fonction principale de vérification"""
    print("🔍 Vérification du système de surveillance réseau...")
    print("=" * 50)
    
    checks = [
        ("Version Python", check_python_version),
        ("Dépendances", check_dependencies),
        ("Permissions", check_permissions),
        ("Dossiers", lambda: (create_directories(), True)[1]),
        ("Configuration", check_configuration)
    ]
    
    all_passed = True
    
    for check_name, check_func in checks:
        print(f"\n🔍 Vérification: {check_name}")
        if not check_func():
            all_passed = False
    
    print("\n" + "=" * 50)
    
    if all_passed:
        print("✅ Toutes les vérifications sont passées!")
        print("\n🚀 Démarrage du système...")
        print("💡 Accédez à l'interface web sur: http://localhost:5000")
        print("💡 Appuyez sur Ctrl+C pour arrêter le système")
        
        # Lancement du système principal
        try:
            from main import main as run_main
            run_main()
        except KeyboardInterrupt:
            print("\n👋 Arrêt du système demandé par l'utilisateur")
        except Exception as e:
            print(f"\n❌ Erreur lors du démarrage: {e}")
            sys.exit(1)
    else:
        print("❌ Certaines vérifications ont échoué")
        print("💡 Corrigez les problèmes ci-dessus avant de relancer")
        sys.exit(1)

if __name__ == "__main__":
    main()
