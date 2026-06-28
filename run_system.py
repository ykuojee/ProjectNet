#!/usr/bin/env python3
"""
Script de démarrage optimisé du système de surveillance réseau
"""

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
        print("\nArrêt du système")
    except Exception as e:
        print(f"Erreur: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
