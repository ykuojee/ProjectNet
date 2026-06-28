#!/usr/bin/env python3
"""
Script de correction et de vérification du système
Corrige les problèmes courants et vérifie l'intégrité
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def fix_common_issues():
    """Corrige les problèmes courants"""
    print("🔧 Correction des problèmes courants...")
    
    # Créer les dossiers manquants
    directories = [
        'logs',
        'database', 
        'web_interface/static/css',
        'web_interface/static/js',
        'web_interface/templates'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"   ✅ Dossier {directory} créé/vérifié")
    
    # Vérifier les permissions sur macOS/Linux
    if platform.system() in ['Darwin', 'Linux']:
        print("\n🔐 Vérification des permissions...")
        
        # Rendre les scripts exécutables
        scripts = ['start.py', 'demo.py', 'test_system.py', 'quick_start.py', 'test_imports.py']
        for script in scripts:
            if os.path.exists(script):
                try:
                    os.chmod(script, 0o755)
                    print(f"   ✅ {script} rendu exécutable")
                except Exception as e:
                    print(f"   ⚠️ Impossible de rendre {script} exécutable: {e}")
    
    print("✅ Corrections terminées")

def check_dependencies():
    """Vérifie et installe les dépendances"""
    print("\n📦 Vérification des dépendances...")
    
    try:
        # Vérifier si pip est disponible
        subprocess.run([sys.executable, '-m', 'pip', '--version'], 
                      check=True, capture_output=True)
        print("   ✅ pip disponible")
        
        # Installer les dépendances
        print("   📥 Installation des dépendances...")
        result = subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'],
                               capture_output=True, text=True)
        
        if result.returncode == 0:
            print("   ✅ Dépendances installées avec succès")
            return True
        else:
            print(f"   ❌ Erreur lors de l'installation: {result.stderr}")
            return False
            
    except subprocess.CalledProcessError:
        print("   ❌ pip non disponible")
        return False
    except FileNotFoundError:
        print("   ❌ requirements.txt non trouvé")
        return False

def verify_file_integrity():
    """Vérifie l'intégrité des fichiers"""
    print("\n🔍 Vérification de l'intégrité des fichiers...")
    
    required_files = {
        'main.py': 'Point d\'entrée principal',
        'start.py': 'Script de démarrage',
        'requirements.txt': 'Dépendances Python',
        'README.md': 'Documentation',
        'config/config.py': 'Configuration',
        'network_monitor/network_monitor.py': 'Surveillance réseau',
        'anomaly_detection/anomaly_detector.py': 'Détection d\'anomalies',
        'threat_classifier/threat_classifier.py': 'Classification des menaces',
        'web_interface/app.py': 'Interface web',
        'web_interface/templates/dashboard.html': 'Template HTML',
        'web_interface/static/css/dashboard.css': 'Styles CSS',
        'web_interface/static/js/dashboard.js': 'JavaScript',
        'database/database_manager.py': 'Gestionnaire de base de données',
        'alerts/alert_manager.py': 'Gestionnaire d\'alertes'
    }
    
    missing_files = []
    
    for file_path, description in required_files.items():
        if os.path.exists(file_path):
            # Vérifier que le fichier n'est pas vide
            if os.path.getsize(file_path) > 0:
                print(f"   ✅ {file_path} - {description}")
            else:
                print(f"   ⚠️ {file_path} - {description} (fichier vide)")
                missing_files.append(file_path)
        else:
            print(f"   ❌ {file_path} - {description} (manquant)")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n⚠️ {len(missing_files)} fichier(s) avec des problèmes")
        return False
    else:
        print("\n✅ Tous les fichiers sont intègres")
        return True

def test_basic_functionality():
    """Teste les fonctionnalités de base"""
    print("\n🧪 Test des fonctionnalités de base...")
    
    try:
        # Test des imports
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        from config.config import Config
        config = Config()
        print("   ✅ Configuration chargée")
        
        from database.database_manager import DatabaseManager
        db_manager = DatabaseManager()
        print("   ✅ Base de données initialisée")
        
        from alerts.alert_manager import AlertManager
        alert_manager = AlertManager()
        print("   ✅ Gestionnaire d'alertes initialisé")
        
        from network_monitor.network_monitor import NetworkMonitor
        network_monitor = NetworkMonitor()
        print("   ✅ Moniteur réseau initialisé")
        
        from anomaly_detection.anomaly_detector import AnomalyDetector
        anomaly_detector = AnomalyDetector()
        print("   ✅ Détecteur d'anomalies initialisé")
        
        from threat_classifier.threat_classifier import ThreatClassifier
        threat_classifier = ThreatClassifier()
        print("   ✅ Classificateur de menaces initialisé")
        
        print("✅ Toutes les fonctionnalités de base fonctionnent")
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur lors du test: {e}")
        return False

def create_startup_script():
    """Crée un script de démarrage optimisé"""
    print("\n📝 Création du script de démarrage optimisé...")
    
    startup_script = """#!/usr/bin/env python3
\"\"\"
Script de démarrage optimisé du système de surveillance réseau
\"\"\"

import sys
import os
import logging
from pathlib import Path

# Ajouter le répertoire racine au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    try:
        # Configuration du logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/system.log'),
                logging.StreamHandler()
            ]
        )
        
        logger = logging.getLogger(__name__)
        logger.info("Démarrage du système de surveillance réseau")
        
        # Import et initialisation des composants
        from config.config import Config
        from database.database_manager import DatabaseManager
        from alerts.alert_manager import AlertManager
        from network_monitor.network_monitor import NetworkMonitor
        from anomaly_detection.anomaly_detector import AnomalyDetector
        from threat_classifier.threat_classifier import ThreatClassifier
        from web_interface.app import create_app
        
        # Initialisation
        config = Config()
        db_manager = DatabaseManager()
        alert_manager = AlertManager()
        network_monitor = NetworkMonitor()
        anomaly_detector = AnomalyDetector()
        threat_classifier = ThreatClassifier()
        
        # Démarrage de la surveillance
        network_monitor.start_monitoring()
        
        # Création de l'application web
        socketio, app = create_app(network_monitor, anomaly_detector, threat_classifier, alert_manager)
        
        logger.info("Système démarré avec succès")
        logger.info("Interface web: http://localhost:5000")
        
        # Lancement
        socketio.run(app, host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print("\\nArrêt du système")
    except Exception as e:
        print(f"Erreur: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
"""
    
    with open('run_system.py', 'w', encoding='utf-8') as f:
        f.write(startup_script)
    
    # Rendre exécutable
    if platform.system() in ['Darwin', 'Linux']:
        os.chmod('run_system.py', 0o755)
    
    print("   ✅ Script run_system.py créé")

def main():
    """Fonction principale de correction"""
    print("🔧 CORRECTION ET VÉRIFICATION DU SYSTÈME")
    print("=" * 60)
    
    # Correction des problèmes courants
    fix_common_issues()
    
    # Vérification des dépendances
    deps_ok = check_dependencies()
    
    # Vérification de l'intégrité des fichiers
    files_ok = verify_file_integrity()
    
    # Test des fonctionnalités de base
    if deps_ok and files_ok:
        func_ok = test_basic_functionality()
    else:
        func_ok = False
    
    # Création du script de démarrage optimisé
    create_startup_script()
    
    print("\n" + "=" * 60)
    print("📊 RÉSUMÉ DE LA VÉRIFICATION")
    print("=" * 60)
    print(f"📦 Dépendances: {'✅ OK' if deps_ok else '❌ Problèmes'}")
    print(f"📄 Fichiers: {'✅ OK' if files_ok else '❌ Problèmes'}")
    print(f"🔧 Fonctionnalités: {'✅ OK' if func_ok else '❌ Problèmes'}")
    
    if deps_ok and files_ok and func_ok:
        print("\n🎉 SYSTÈME PRÊT!")
        print("🚀 Démarrage avec: python run_system.py")
        print("🌐 Interface web: http://localhost:5000")
        return True
    else:
        print("\n⚠️ PROBLÈMES DÉTECTÉS")
        print("💡 Corrigez les problèmes ci-dessus avant de continuer")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



