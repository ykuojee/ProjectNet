#!/usr/bin/env python3
"""
Système de surveillance réseau - Version finale fonctionnelle
Utilise le port 8080 pour éviter les conflits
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
            '10.0.0.1': random.randint(60, 300),
            '172.16.0.1': random.randint(40, 200),
            '8.8.8.8': random.randint(20, 100)
        },
        'suspicious_activities': [],
        'interface': 'en0',
        'is_monitoring': True
    }

def create_app():
    """Crée une application Flask fonctionnelle"""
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
    <title>🛡️ Système de Surveillance Réseau</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        body { background-color: #f8f9fa; }
        .card { border: none; box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075); }
        .card:hover { box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15); }
        .status-indicator { animation: pulse 2s infinite; }
        @keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.5; } 100% { opacity: 1; } }
    </style>
</head>
<body>
    <nav class="navbar navbar-dark bg-dark">
        <div class="container-fluid">
            <span class="navbar-brand mb-0 h1">
                <i class="fas fa-shield-alt"></i> Système de Surveillance Réseau
            </span>
            <span class="badge bg-success status-indicator">
                <i class="fas fa-circle"></i> Actif
            </span>
        </div>
    </nav>

    <div class="container-fluid mt-3">
        <!-- Statistiques générales -->
        <div class="row mb-4">
            <div class="col-md-3">
                <div class="card bg-primary text-white">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h6 class="card-title">Paquets Totaux</h6>
                                <h3 id="total-packets">0</h3>
                            </div>
                            <div class="align-self-center">
                                <i class="fas fa-network-wired fa-2x"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-warning text-white">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h6 class="card-title">Menaces Détectées</h6>
                                <h3 id="total-threats">0</h3>
                            </div>
                            <div class="align-self-center">
                                <i class="fas fa-exclamation-triangle fa-2x"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-danger text-white">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h6 class="card-title">Alertes Actives</h6>
                                <h3 id="active-alerts">0</h3>
                            </div>
                            <div class="align-self-center">
                                <i class="fas fa-bell fa-2x"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-success text-white">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h6 class="card-title">Paquets/sec</h6>
                                <h3 id="packets-per-second">0</h3>
                            </div>
                            <div class="align-self-center">
                                <i class="fas fa-tachometer-alt fa-2x"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="row">
            <!-- Graphique du trafic -->
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header">
                        <h5><i class="fas fa-chart-line"></i> Trafic Réseau en Temps Réel</h5>
                    </div>
                    <div class="card-body">
                        <canvas id="trafficChart" height="300"></canvas>
                    </div>
                </div>
            </div>

            <!-- Top Talkers -->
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

        <div class="row mt-4">
            <!-- Paquets récents -->
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5><i class="fas fa-list"></i> Paquets Récents</h5>
                    </div>
                    <div class="card-body">
                        <div class="table-responsive">
                            <table class="table table-striped table-hover">
                                <thead>
                                    <tr>
                                        <th>Timestamp</th>
                                        <th>Source IP</th>
                                        <th>Destination IP</th>
                                        <th>Port</th>
                                        <th>Protocole</th>
                                        <th>Taille</th>
                                    </tr>
                                </thead>
                                <tbody id="packets-table">
                                    <tr>
                                        <td colspan="6" class="text-center text-muted">
                                            <i class="fas fa-spinner fa-spin"></i> Chargement...
                                        </td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script>
        let chart = null;
        
        // Initialisation du graphique
        function initChart() {
            const ctx = document.getElementById('trafficChart').getContext('2d');
            chart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: [],
                    datasets: [{
                        label: 'Paquets/sec',
                        data: [],
                        borderColor: '#007bff',
                        backgroundColor: 'rgba(0, 123, 255, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        }
        
        // Mise à jour des données
        function updateData() {
            fetch('/api/network-stats')
                .then(response => response.json())
                .then(data => {
                    // Mise à jour des statistiques
                    document.getElementById('total-packets').textContent = data.total_packets.toLocaleString();
                    document.getElementById('packets-per-second').textContent = data.packets_per_second[data.packets_per_second.length - 1] || 0;
                    
                    // Mise à jour du graphique
                    const now = new Date().toLocaleTimeString();
                    chart.data.labels.push(now);
                    chart.data.datasets[0].data.push(data.packets_per_second[data.packets_per_second.length - 1] || 0);
                    
                    if (chart.data.labels.length > 20) {
                        chart.data.labels.shift();
                        chart.data.datasets[0].data.shift();
                    }
                    chart.update('none');
                    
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
        
        // Mise à jour des paquets
        function updatePackets() {
            fetch('/api/recent-packets')
                .then(response => response.json())
                .then(packets => {
                    const tbody = document.getElementById('packets-table');
                    tbody.innerHTML = packets.map(packet => `
                        <tr>
                            <td>${new Date(packet.timestamp).toLocaleTimeString()}</td>
                            <td><code>${packet.src_ip}</code></td>
                            <td><code>${packet.dst_ip}</code></td>
                            <td>${packet.dst_port}</td>
                            <td><span class="badge bg-secondary">${packet.protocol}</span></td>
                            <td>${packet.size}</td>
                        </tr>
                    `).join('');
                })
                .catch(error => console.error('Erreur:', error));
        }
        
        // Initialisation
        initChart();
        updateData();
        updatePackets();
        
        // Mise à jour périodique
        setInterval(updateData, 5000);
        setInterval(updatePackets, 10000);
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
    logger.info("🚀 Démarrage du système de surveillance réseau")
    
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
        
        # Création de l'application Flask
        logger.info("🌐 Création de l'application web...")
        app = create_app()
        
        logger.info("🎉 Système démarré avec succès!")
        logger.info("🌐 Interface web disponible sur http://localhost:8080")
        logger.info("📊 Dashboard: http://localhost:8080")
        logger.info("🎯 Mode: DÉMONSTRATION (données simulées)")
        
        # Lancement de l'application Flask sur le port 8080
        logger.info("🚀 Lancement du serveur web...")
        app.run(host='0.0.0.0', port=8080, debug=False)
        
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



