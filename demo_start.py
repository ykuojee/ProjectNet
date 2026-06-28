#!/usr/bin/env python3
"""
Système de surveillance réseau - Version de démonstration
Fonctionne sans capture de paquets pour la démonstration
"""

import sys
import os
import logging
import time
import random
from datetime import datetime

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

def generate_demo_data():
    """Génère des données de démonstration"""
    return {
        'total_packets': random.randint(1000, 5000),
        'total_bytes': random.randint(1000000, 10000000),
        'packets_per_second': [random.randint(10, 100) for _ in range(60)],
        'bytes_per_second': [random.randint(1000, 10000) for _ in range(60)],
        'protocol_counts': {
            'TCP': random.randint(500, 2000),
            'UDP': random.randint(200, 800),
            'ICMP': random.randint(50, 200)
        },
        'top_talkers': {
            '192.168.1.1': random.randint(100, 500),
            '192.168.1.2': random.randint(80, 400),
            '10.0.0.1': random.randint(60, 300)
        },
        'suspicious_activities': [],
        'interface': 'en0',
        'is_monitoring': True
    }

class DemoNetworkMonitor:
    """Moniteur réseau de démonstration"""
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.is_monitoring = True
    
    def start_monitoring(self):
        """Démarre la surveillance (simulation)"""
        self.logger.info("🌐 Surveillance réseau démarrée (mode démonstration)")
    
    def get_network_statistics(self):
        """Retourne des statistiques simulées"""
        return generate_demo_data()
    
    def get_recent_packets(self, limit=50):
        """Retourne des paquets simulés"""
        packets = []
        for i in range(min(limit, 20)):
            packets.append({
                'timestamp': datetime.now().isoformat(),
                'src_ip': f'192.168.1.{random.randint(1, 10)}',
                'dst_ip': f'192.168.1.{random.randint(1, 10)}',
                'src_port': random.randint(1000, 65535),
                'dst_port': random.choice([80, 443, 22, 53, 25]),
                'protocol': random.choice(['TCP', 'UDP', 'ICMP']),
                'size': random.randint(64, 1500),
                'flags': random.randint(0, 15)
            })
        return packets

def main():
    """Fonction principale du système"""
    logger = setup_logging()
    logger.info("🚀 Démarrage du système de surveillance réseau (DÉMONSTRATION)")
    
    try:
        logger.info("📦 Import des modules...")
        
        # Import des modules
        from config.config import Config
        from database.database_manager import DatabaseManager
        from alerts.alert_manager import AlertManager
        from anomaly_detection.anomaly_detector import AnomalyDetector
        from threat_classifier.threat_classifier import ThreatClassifier
        from web_interface.app import create_app
        
        logger.info("🔧 Initialisation des composants...")
        
        # Initialisation des composants
        config = Config()
        db_manager = DatabaseManager()
        alert_manager = AlertManager()
        
        # Utilisation du moniteur de démonstration
        network_monitor = DemoNetworkMonitor()
        anomaly_detector = AnomalyDetector()
        threat_classifier = ThreatClassifier()
        
        # Démarrage de la surveillance (simulation)
        network_monitor.start_monitoring()
        
        # Création de l'application Flask avec SocketIO
        logger.info("🌐 Création de l'application web...")
        socketio, app = create_app(network_monitor, anomaly_detector, threat_classifier, alert_manager)
        
        logger.info("🎉 Système démarré avec succès!")
        logger.info("🌐 Interface web disponible sur http://localhost:5000")
        logger.info("📊 Dashboard: http://localhost:5000")
        logger.info("🎯 Mode: DÉMONSTRATION (données simulées)")
        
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



