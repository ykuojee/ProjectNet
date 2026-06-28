#!/usr/bin/env python3
"""
Système de surveillance réseau - Version simplifiée
Interface web basique sans SocketIO pour commencer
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

def create_simple_app():
    """Crée une application Flask simple"""
    from flask import Flask, jsonify, render_template_string
    
    app = Flask(__name__)
    
    @app.route('/')
    def dashboard():
        """Page principale du dashboard"""
        return render_template_string("""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Système de Surveillance Réseau</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-dark bg-dark">
        <div class="container-fluid">
            <span class="navbar-brand mb-0 h1">
                <i class="fas fa-shield-alt"></i> Système de Surveillance Réseau
            </span>
            <span class="badge bg-success">
                <i class="fas fa-circle"></i> Actif
            </span>
        </div>
    </nav>

    <div class="container-fluid mt-3">
        <div class="row mb-4">
            <div class="col-md-3">
                <div class="card bg-primary text-white">
                    <div class="card-body">
                        <h6 class="card-title">Paquets Totaux</h6>
                        <h3 id="total-packets">0</h3>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-warning text-white">
                    <div class="card-body">
                        <h6 class="card-title">Menaces Détectées</h6>
                        <h3 id="total-threats">0</h3>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-danger text-white">
                    <div class="card-body">
                        <h6 class="card-title">Alertes Actives</h6>
                        <h3 id="active-alerts">0</h3>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-success text-white">
                    <div class="card-body">
                        <h6 class="card-title">Paquets/sec</h6>
                        <h3 id="packets-per-second">0</h3>
                    </div>
                </div>
            </div>
        </div>

        <div class="row">
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header">
                        <h5><i class="fas fa-chart-line"></i> Trafic Réseau</h5>
                    </div>
                    <div class="card-body">
                        <canvas id="trafficChart" height="300"></canvas>
                    </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="card">
                    <div class="card-header">
                        <h5><i class="fas fa-users"></i> Top Talkers</h5>
                    </div>
                    <div class="card-body" id="top-talkers">
                        <div class="text-center text-muted">
                            <i class="fas fa-spinner fa-spin"></i> Chargement...
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script>
        // Mise à jour des données
        function updateData() {
            fetch('/api/network-stats')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('total-packets').textContent = data.total_packets.toLocaleString();
                    document.getElementById('packets-per-second').textContent = data.packets_per_second[data.packets_per_second.length - 1] || 0;
                    
                    // Mise à jour des top talkers
                    const container = document.getElementById('top-talkers');
                    const sortedTalkers = Object.entries(data.top_talkers)
                        .sort(([,a], [,b]) => b - a)
                        .slice(0, 10);
                    
                    container.innerHTML = sortedTalkers.map(([ip, count]) => `
                        <div class="d-flex justify-content-between align-items-center mb-2">
                            <span class="font-monospace">${ip}</span>
                            <span class="badge bg-primary">${count}</span>
                        </div>
                    `).join('');
                })
                .catch(error => console.error('Erreur:', error));
        }
        
        // Mise à jour initiale et périodique
        updateData();
        setInterval(updateData, 5000);
    </script>
</body>
</html>
        """)
    
    @app.route('/api/network-stats')
    def get_network_stats():
        """API pour récupérer les statistiques réseau"""
        return jsonify(generate_demo_data())
    
    @app.route('/api/recent-packets')
    def get_recent_packets():
        """API pour récupérer les paquets récents"""
        packets = []
        for i in range(20):
            packets.append({
                'timestamp': datetime.now().isoformat(),
                'src_ip': f'192.168.1.{random.randint(1, 10)}',
                'dst_ip': f'192.168.1.{random.randint(1, 10)}',
                'src_port': random.randint(1000, 65535),
                'dst_port': random.choice([80, 443, 22, 53, 25]),
                'protocol': random.choice(['TCP', 'UDP', 'ICMP']),
                'size': random.randint(64, 1500)
            })
        return jsonify(packets)
    
    return app

def main():
    """Fonction principale du système"""
    logger = setup_logging()
    logger.info("🚀 Démarrage du système de surveillance réseau (VERSION SIMPLIFIÉE)")
    
    try:
        logger.info("📦 Import des modules...")
        
        # Import des modules
        from config.config import Config
        from database.database_manager import DatabaseManager
        from alerts.alert_manager import AlertManager
        from anomaly_detection.anomaly_detector import AnomalyDetector
        from threat_classifier.threat_classifier import ThreatClassifier
        
        logger.info("🔧 Initialisation des composants...")
        
        # Initialisation des composants
        config = Config()
        db_manager = DatabaseManager()
        alert_manager = AlertManager()
        anomaly_detector = AnomalyDetector()
        threat_classifier = ThreatClassifier()
        
        # Création de l'application Flask simple
        logger.info("🌐 Création de l'application web...")
        app = create_simple_app()
        
        logger.info("🎉 Système démarré avec succès!")
        logger.info("🌐 Interface web disponible sur http://localhost:5000")
        logger.info("📊 Dashboard: http://localhost:5000")
        logger.info("🎯 Mode: DÉMONSTRATION (données simulées)")
        
        # Lancement de l'application Flask
        logger.info("🚀 Lancement du serveur web...")
        app.run(host='0.0.0.0', port=5000, debug=False)
        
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



