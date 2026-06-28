"""
Application Flask pour l'interface web du système de surveillance
Dashboard en temps réel avec WebSocket pour les mises à jour live
"""

from flask import Flask, render_template, jsonify, request, redirect, url_for
from flask_socketio import SocketIO, emit
import json
import logging
from datetime import datetime, timedelta
import threading
import time

def create_app(network_monitor, anomaly_detector, threat_classifier, alert_manager):
    """Crée et configure l'application Flask"""
    
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'your-secret-key-here'
    
    # Initialisation de SocketIO pour les mises à jour en temps réel
    socketio = SocketIO(app, cors_allowed_origins="*")
    
    # Stockage des composants
    app.network_monitor = network_monitor
    app.anomaly_detector = anomaly_detector
    app.threat_classifier = threat_classifier
    app.alert_manager = alert_manager
    
    logger = logging.getLogger(__name__)
    
    @app.route('/')
    def dashboard():
        """Page principale du dashboard"""
        return render_template('dashboard.html')
    
    @app.route('/api/network-stats')
    def get_network_stats():
        """API pour récupérer les statistiques réseau"""
        try:
            stats = app.network_monitor.get_network_statistics()
            return jsonify(stats)
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des stats réseau: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/recent-packets')
    def get_recent_packets():
        """API pour récupérer les paquets récents"""
        try:
            limit = request.args.get('limit', 50, type=int)
            packets = app.network_monitor.get_recent_packets(limit)
            return jsonify(packets)
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des paquets: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/threats')
    def get_threats():
        """API pour récupérer les menaces"""
        try:
            level = request.args.get('level')
            category = request.args.get('category')
            
            if level:
                threats = app.threat_classifier.get_threats_by_level(level)
            elif category:
                threats = app.threat_classifier.get_threats_by_category(category)
            else:
                threats = app.threat_classifier.classification_history[-50:]
            
            return jsonify(threats)
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des menaces: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/alerts')
    def get_alerts():
        """API pour récupérer les alertes"""
        try:
            status = request.args.get('status', 'all')
            
            if status == 'active':
                alerts = app.alert_manager.get_active_alerts()
            else:
                alerts = list(app.alert_manager.alert_history)[-50:]
            
            return jsonify(alerts)
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des alertes: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/alert/<alert_id>/acknowledge', methods=['POST'])
    def acknowledge_alert(alert_id):
        """API pour acquitter une alerte"""
        try:
            data = request.get_json()
            acknowledged_by = data.get('acknowledged_by', 'system')
            
            success = app.alert_manager.acknowledge_alert(alert_id, acknowledged_by)
            
            if success:
                # Émission d'un événement WebSocket
                socketio.emit('alert_acknowledged', {
                    'alert_id': alert_id,
                    'acknowledged_by': acknowledged_by,
                    'timestamp': datetime.now().isoformat()
                })
                
                return jsonify({'success': True})
            else:
                return jsonify({'error': 'Alerte non trouvée'}), 404
                
        except Exception as e:
            logger.error(f"Erreur lors de l'acquittement: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/alert/<alert_id>/resolve', methods=['POST'])
    def resolve_alert(alert_id):
        """API pour résoudre une alerte"""
        try:
            success = app.alert_manager.resolve_alert(alert_id)
            
            if success:
                # Émission d'un événement WebSocket
                socketio.emit('alert_resolved', {
                    'alert_id': alert_id,
                    'timestamp': datetime.now().isoformat()
                })
                
                return jsonify({'success': True})
            else:
                return jsonify({'error': 'Alerte non trouvée'}), 404
                
        except Exception as e:
            logger.error(f"Erreur lors de la résolution: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/anomaly-stats')
    def get_anomaly_stats():
        """API pour récupérer les statistiques d'anomalies"""
        try:
            stats = app.anomaly_detector.get_anomaly_statistics()
            return jsonify(stats)
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des stats d'anomalies: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/threat-stats')
    def get_threat_stats():
        """API pour récupérer les statistiques de menaces"""
        try:
            stats = app.threat_classifier.get_threat_statistics()
            return jsonify(stats)
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des stats de menaces: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/alert-stats')
    def get_alert_stats():
        """API pour récupérer les statistiques d'alertes"""
        try:
            stats = app.alert_manager.get_alert_statistics()
            return jsonify(stats)
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des stats d'alertes: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/config/email', methods=['POST'])
    def configure_email():
        """API pour configurer l'envoi d'emails"""
        try:
            data = request.get_json()
            
            app.alert_manager.configure_email(
                smtp_server=data['smtp_server'],
                smtp_port=data['smtp_port'],
                username=data['username'],
                password=data['password'],
                recipients=data['recipients']
            )
            
            return jsonify({'success': True})
            
        except Exception as e:
            logger.error(f"Erreur lors de la configuration email: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/config/webhook', methods=['POST'])
    def configure_webhook():
        """API pour configurer les webhooks"""
        try:
            data = request.get_json()
            
            app.alert_manager.configure_webhook(
                url=data['url'],
                headers=data.get('headers', {})
            )
            
            return jsonify({'success': True})
            
        except Exception as e:
            logger.error(f"Erreur lors de la configuration webhook: {e}")
            return jsonify({'error': str(e)}), 500
    
    @socketio.on('connect')
    def handle_connect():
        """Gestionnaire de connexion WebSocket"""
        logger.info(f"Client connecté: {request.sid}")
        emit('connected', {'message': 'Connecté au système de surveillance'})
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """Gestionnaire de déconnexion WebSocket"""
        logger.info(f"Client déconnecté: {request.sid}")
    
    @socketio.on('subscribe_to_updates')
    def handle_subscribe():
        """Gestionnaire d'abonnement aux mises à jour"""
        logger.info(f"Client abonné aux mises à jour: {request.sid}")
        emit('subscribed', {'message': 'Abonné aux mises à jour en temps réel'})
    
    def broadcast_network_update():
        """Diffuse les mises à jour réseau via WebSocket"""
        try:
            stats = app.network_monitor.get_network_statistics()
            socketio.emit('network_update', stats)
        except Exception as e:
            logger.error(f"Erreur lors de la diffusion réseau: {e}")
    
    def broadcast_threat_update(threat_data):
        """Diffuse les nouvelles menaces via WebSocket"""
        try:
            socketio.emit('new_threat', threat_data)
        except Exception as e:
            logger.error(f"Erreur lors de la diffusion de menace: {e}")
    
    def broadcast_alert_update(alert_data):
        """Diffuse les nouvelles alertes via WebSocket"""
        try:
            socketio.emit('new_alert', alert_data)
        except Exception as e:
            logger.error(f"Erreur lors de la diffusion d'alerte: {e}")
    
    # Thread pour les mises à jour périodiques
    def update_broadcaster():
        """Thread pour diffuser les mises à jour périodiques"""
        while True:
            try:
                time.sleep(5)  # Mise à jour toutes les 5 secondes
                broadcast_network_update()
            except Exception as e:
                logger.error(f"Erreur dans le thread de diffusion: {e}")
    
    # Démarrage du thread de diffusion
    update_thread = threading.Thread(target=update_broadcaster, daemon=True)
    update_thread.start()
    
    # Stockage des fonctions de diffusion pour utilisation externe
    app.broadcast_threat_update = broadcast_threat_update
    app.broadcast_alert_update = broadcast_alert_update
    
    # Retourner l'app avec SocketIO
    return socketio, app
