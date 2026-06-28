#!/usr/bin/env python3
"""
Script de configuration pour macOS avec environnement virtuel
Configure l'environnement Python et installe les dépendances
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def create_virtual_environment():
    """Crée un environnement virtuel Python"""
    print("🐍 Création de l'environnement virtuel Python...")
    
    venv_path = Path("venv")
    
    if venv_path.exists():
        print("   ✅ Environnement virtuel existant trouvé")
        return True
    
    try:
        # Créer l'environnement virtuel
        subprocess.run([sys.executable, '-m', 'venv', 'venv'], check=True)
        print("   ✅ Environnement virtuel créé")
        return True
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur lors de la création: {e}")
        return False

def get_python_executable():
    """Retourne le chemin vers l'exécutable Python de l'environnement virtuel"""
    if platform.system() == 'Windows':
        return Path("venv/Scripts/python.exe")
    else:
        return Path("venv/bin/python")

def get_pip_executable():
    """Retourne le chemin vers pip de l'environnement virtuel"""
    if platform.system() == 'Windows':
        return Path("venv/Scripts/pip")
    else:
        return Path("venv/bin/pip")

def install_dependencies():
    """Installe les dépendances dans l'environnement virtuel"""
    print("📦 Installation des dépendances dans l'environnement virtuel...")
    
    pip_path = get_pip_executable()
    
    if not pip_path.exists():
        print("   ❌ pip non trouvé dans l'environnement virtuel")
        return False
    
    try:
        # Mettre à jour pip
        subprocess.run([str(pip_path), 'install', '--upgrade', 'pip'], 
                      check=True, capture_output=True)
        print("   ✅ pip mis à jour")
        
        # Installer les dépendances
        subprocess.run([str(pip_path), 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True)
        print("   ✅ Dépendances installées")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur lors de l'installation: {e}")
        return False

def create_activation_script():
    """Crée un script d'activation pour l'environnement"""
    print("📝 Création des scripts d'activation...")
    
    # Script pour Unix/macOS
    activate_script = """#!/bin/bash
# Script d'activation de l'environnement virtuel

echo "🐍 Activation de l'environnement virtuel..."
source venv/bin/activate

echo "🚀 Démarrage du système de surveillance réseau..."
python main.py
"""
    
    with open('activate_and_run.sh', 'w') as f:
        f.write(activate_script)
    
    os.chmod('activate_and_run.sh', 0o755)
    print("   ✅ Script activate_and_run.sh créé")
    
    # Script pour Windows
    activate_script_win = """@echo off
REM Script d'activation de l'environnement virtuel

echo 🐍 Activation de l'environnement virtuel...
call venv\\Scripts\\activate.bat

echo 🚀 Démarrage du système de surveillance réseau...
python main.py
"""
    
    with open('activate_and_run.bat', 'w') as f:
        f.write(activate_script_win)
    
    print("   ✅ Script activate_and_run.bat créé")

def create_requirements_check():
    """Crée un script de vérification des dépendances"""
    print("🔍 Création du script de vérification...")
    
    check_script = """#!/usr/bin/env python3
\"\"\"
Vérification des dépendances dans l'environnement virtuel
\"\"\"

import sys
import os
from pathlib import Path

# Ajouter le répertoire racine au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_dependencies():
    \"\"\"Vérifie que toutes les dépendances sont installées\"\"\"
    print("🔍 Vérification des dépendances...")
    
    required_packages = [
        'flask',
        'flask_socketio', 
        'scapy',
        'pandas',
        'numpy',
        'sklearn',
        'matplotlib',
        'seaborn',
        'psutil',
        'requests'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"   ❌ {package}")
    
    if missing_packages:
        print(f"\\n❌ {len(missing_packages)} package(s) manquant(s)")
        print("💡 Exécutez: pip install -r requirements.txt")
        return False
    else:
        print("\\n✅ Toutes les dépendances sont installées")
        return True

def test_imports():
    \"\"\"Teste les imports des modules internes\"\"\"
    print("\\n🔧 Test des modules internes...")
    
    try:
        from config.config import Config
        print("   ✅ Config")
        
        from database.database_manager import DatabaseManager
        print("   ✅ DatabaseManager")
        
        from alerts.alert_manager import AlertManager
        print("   ✅ AlertManager")
        
        from network_monitor.network_monitor import NetworkMonitor
        print("   ✅ NetworkMonitor")
        
        from anomaly_detection.anomaly_detector import AnomalyDetector
        print("   ✅ AnomalyDetector")
        
        from threat_classifier.threat_classifier import ThreatClassifier
        print("   ✅ ThreatClassifier")
        
        from web_interface.app import create_app
        print("   ✅ WebInterface")
        
        print("\\n✅ Tous les modules sont importables")
        return True
        
    except ImportError as e:
        print(f"\\n❌ Erreur d'import: {e}")
        return False

if __name__ == "__main__":
    deps_ok = check_dependencies()
    imports_ok = test_imports()
    
    if deps_ok and imports_ok:
        print("\\n🎉 Système prêt à être lancé!")
        print("🚀 Utilisez: ./activate_and_run.sh (Unix/macOS) ou activate_and_run.bat (Windows)")
    else:
        print("\\n⚠️ Problèmes détectés, corrigez-les avant de continuer")
        sys.exit(1)
"""
    
    with open('check_dependencies.py', 'w') as f:
        f.write(check_script)
    
    os.chmod('check_dependencies.py', 0o755)
    print("   ✅ Script check_dependencies.py créé")

def main():
    """Fonction principale de configuration"""
    print("🔧 CONFIGURATION DE L'ENVIRONNEMENT PYTHON")
    print("=" * 60)
    
    # Vérifier le système d'exploitation
    system = platform.system()
    print(f"🖥️ Système détecté: {system}")
    
    # Créer l'environnement virtuel
    venv_ok = create_virtual_environment()
    
    if not venv_ok:
        print("❌ Impossible de créer l'environnement virtuel")
        return False
    
    # Installer les dépendances
    deps_ok = install_dependencies()
    
    if not deps_ok:
        print("❌ Impossible d'installer les dépendances")
        return False
    
    # Créer les scripts d'activation
    create_activation_script()
    
    # Créer le script de vérification
    create_requirements_check()
    
    print("\n" + "=" * 60)
    print("🎉 CONFIGURATION TERMINÉE!")
    print("=" * 60)
    
    print("\n📋 PROCHAINES ÉTAPES:")
    print("1. Vérifier les dépendances:")
    print("   python check_dependencies.py")
    print()
    print("2. Démarrer le système:")
    if system == 'Windows':
        print("   activate_and_run.bat")
    else:
        print("   ./activate_and_run.sh")
    print()
    print("3. OU activation manuelle:")
    if system == 'Windows':
        print("   venv\\Scripts\\activate.bat")
        print("   python main.py")
    else:
        print("   source venv/bin/activate")
        print("   python main.py")
    print()
    print("4. Accéder à l'interface web:")
    print("   http://localhost:5000")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



