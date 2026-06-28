#!/usr/bin/env python3
"""
Système Intelligent de Détection d'Activités Malveillantes
Point d'entrée principal du système
"""

import sys
import os
import logging
from datetime import datetime

# Ajouter les modules au path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from network_monitor.network_monitor import NetworkMonitor
from anomaly_detection.anomaly_detector import AnomalyDetector
from threat_classifier.threat_classifier import ThreatClassifier
from web_interface.app import create_app
from database.database_manager import DatabaseManager
from alerts.alert_manager import AlertManager
from config.config import Config

def setup_logging():
    """Configuration du système de logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/system.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def main():
    """Fonction principale du système"""
    logger = setup_logging()
    logger.info("Démarrage du système de détection d'activités malveillantes")
    
    try:
        # Initialisation des composants
        config = Config()
        db_manager = DatabaseManager()
        alert_manager = AlertManager()
        
        # Initialisation des modules de détection
        network_monitor = NetworkMonitor()
        anomaly_detector = AnomalyDetector()
        threat_classifier = ThreatClassifier()
        
        # Démarrage de la surveillance réseau
        network_monitor.start_monitoring()
        
        # Création de l'application Flask avec SocketIO
        socketio, app = create_app(network_monitor, anomaly_detector, threat_classifier, alert_manager)
        
        logger.info("Système démarré avec succès")
        logger.info("Interface web disponible sur http://localhost:5000")
        
        # Lancement de l'application Flask avec SocketIO
        socketio.run(app, host='0.0.0.0', port=5000, debug=True)
        
    except KeyboardInterrupt:
        logger.info("Arrêt du système demandé par l'utilisateur")
    except Exception as e:
        logger.error(f"Erreur critique: {e}")
        sys.exit(1)
    finally:
        logger.info("Arrêt du système")

if __name__ == "__main__":
    main()
