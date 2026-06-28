#!/usr/bin/env python3
"""
Script de démarrage simplifié avec diagnostic
"""

import sys
import os
import logging

# Ajouter le répertoire racine au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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
    logger.info("🚀 Démarrage du système de surveillance réseau")
    
    try:
        logger.info("📦 Import des modules...")
        
        # Import des modules un par un pour diagnostiquer
        logger.info("   - Configuration...")
        from config.config import Config
        config = Config()
        logger.info("   ✅ Configuration chargée")
        
        logger.info("   - Base de données...")
        from database.database_manager import DatabaseManager
        db_manager = DatabaseManager()
        logger.info("   ✅ Base de données initialisée")
        
        logger.info("   - Gestionnaire d'alertes...")
        from alerts.alert_manager import AlertManager
        alert_manager = AlertManager()
        logger.info("   ✅ Gestionnaire d'alertes initialisé")
        
        logger.info("   - Moniteur réseau...")
        from network_monitor.network_monitor import NetworkMonitor
        network_monitor = NetworkMonitor()
        logger.info("   ✅ Moniteur réseau initialisé")
        
        logger.info("   - Détecteur d'anomalies...")
        from anomaly_detection.anomaly_detector import AnomalyDetector
        anomaly_detector = AnomalyDetector()
        logger.info("   ✅ Détecteur d'anomalies initialisé")
        
        logger.info("   - Classificateur de menaces...")
        from threat_classifier.threat_classifier import ThreatClassifier
        threat_classifier = ThreatClassifier()
        logger.info("   ✅ Classificateur de menaces initialisé")
        
        logger.info("   - Interface web...")
        from web_interface.app import create_app
        logger.info("   ✅ Interface web importée")
        
        logger.info("🔧 Initialisation des composants...")
        
        # Démarrage de la surveillance réseau
        logger.info("🌐 Démarrage de la surveillance réseau...")
        network_monitor.start_monitoring()
        logger.info("   ✅ Surveillance réseau démarrée")
        
        # Création de l'application Flask avec SocketIO
        logger.info("🌐 Création de l'application web...")
        socketio, app = create_app(network_monitor, anomaly_detector, threat_classifier, alert_manager)
        logger.info("   ✅ Application web créée")
        
        logger.info("🎉 Système démarré avec succès!")
        logger.info("🌐 Interface web disponible sur http://localhost:5000")
        logger.info("📊 Dashboard: http://localhost:5000")
        
        # Lancement de l'application Flask avec SocketIO
        logger.info("🚀 Lancement du serveur web...")
        socketio.run(app, host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        logger.info("👋 Arrêt du système demandé par l'utilisateur")
    except Exception as e:
        logger.error(f"❌ Erreur critique: {e}")
        import traceback
        logger.error(f"📋 Détails de l'erreur:\n{traceback.format_exc()}")
        sys.exit(1)
    finally:
        logger.info("🛑 Arrêt du système")

if __name__ == "__main__":
    main()



