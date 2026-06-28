#!/usr/bin/env python3
"""
Test des imports pour vérifier que tous les modules sont correctement configurés
"""

import sys
import os

# Ajouter le répertoire racine au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Teste tous les imports nécessaires"""
    print("🧪 Test des imports...")
    
    try:
        print("📦 Test des dépendances externes...")
        import flask
        print("   ✅ Flask")
        
        import flask_socketio
        print("   ✅ Flask-SocketIO")
        
        import scapy
        print("   ✅ Scapy")
        
        import pandas
        print("   ✅ Pandas")
        
        import numpy
        print("   ✅ NumPy")
        
        import sklearn
        print("   ✅ Scikit-learn")
        
        import psutil
        print("   ✅ Psutil")
        
        import requests
        print("   ✅ Requests")
        
    except ImportError as e:
        print(f"   ❌ Dépendance manquante: {e}")
        return False
    
    try:
        print("\n🔧 Test des modules internes...")
        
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
        
    except ImportError as e:
        print(f"   ❌ Module interne manquant: {e}")
        return False
    
    print("\n✅ Tous les imports sont réussis!")
    return True

def test_initialization():
    """Teste l'initialisation des composants principaux"""
    print("\n🔧 Test d'initialisation des composants...")
    
    try:
        from config.config import Config
        config = Config()
        print("   ✅ Config initialisé")
        
        from database.database_manager import DatabaseManager
        db_manager = DatabaseManager()
        print("   ✅ DatabaseManager initialisé")
        
        from alerts.alert_manager import AlertManager
        alert_manager = AlertManager()
        print("   ✅ AlertManager initialisé")
        
        from network_monitor.network_monitor import NetworkMonitor
        network_monitor = NetworkMonitor()
        print("   ✅ NetworkMonitor initialisé")
        
        from anomaly_detection.anomaly_detector import AnomalyDetector
        anomaly_detector = AnomalyDetector()
        print("   ✅ AnomalyDetector initialisé")
        
        from threat_classifier.threat_classifier import ThreatClassifier
        threat_classifier = ThreatClassifier()
        print("   ✅ ThreatClassifier initialisé")
        
    except Exception as e:
        print(f"   ❌ Erreur d'initialisation: {e}")
        return False
    
    print("\n✅ Tous les composants sont initialisés avec succès!")
    return True

def main():
    """Fonction principale de test"""
    print("🔍 Vérification de l'intégrité du système...")
    print("=" * 50)
    
    # Test des imports
    imports_ok = test_imports()
    
    if not imports_ok:
        print("\n❌ Problèmes d'imports détectés")
        print("💡 Exécutez: pip install -r requirements.txt")
        return False
    
    # Test d'initialisation
    init_ok = test_initialization()
    
    if not init_ok:
        print("\n❌ Problèmes d'initialisation détectés")
        return False
    
    print("\n🎉 Tous les tests sont réussis!")
    print("🚀 Le système est prêt à être lancé avec: python start.py")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



