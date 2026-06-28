"""
Gestionnaire d'alertes et notifications
Gère la génération, l'envoi et le suivi des alertes de sécurité
"""

import logging
import smtplib
import json
from datetime import datetime, timedelta
try:
    from email.mime.text import MIMEText as MimeText
    from email.mime.multipart import MIMEMultipart as MimeMultipart
except ImportError:
    # Fallback pour les versions Python plus récentes
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    MimeText = MIMEText
    MimeMultipart = MIMEMultipart
from typing import List, Dict, Any, Optional
import threading
import requests
from collections import defaultdict, deque

class AlertManager:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Configuration des alertes
        self.alert_config = {
            'email': {
                'enabled': False,
                'smtp_server': 'smtp.gmail.com',
                'smtp_port': 587,
                'username': '',
                'password': '',
                'recipients': []
            },
            'webhook': {
                'enabled': False,
                'url': '',
                'headers': {}
            },
            'thresholds': {
                'critical': {'immediate': True, 'cooldown': 300},  # 5 minutes
                'high': {'immediate': True, 'cooldown': 600},     # 10 minutes
                'medium': {'immediate': False, 'cooldown': 1800},  # 30 minutes
                'low': {'immediate': False, 'cooldown': 3600}     # 1 hour
            }
        }
        
        # Historique des alertes
        self.alert_history = deque(maxlen=1000)
        self.alert_cooldowns = defaultdict(lambda: defaultdict(datetime))
        
        # Templates d'alertes
        self.alert_templates = {
            'port_scan': {
                'subject': '🚨 ALERTE SÉCURITÉ - Scan de ports détecté',
                'template': '''
                <h2>Alerte de Sécurité - Scan de Ports</h2>
                <p><strong>Niveau:</strong> {level}</p>
                <p><strong>Source IP:</strong> {source_ip}</p>
                <p><strong>Ports scannés:</strong> {port_count}</p>
                <p><strong>Heure:</strong> {timestamp}</p>
                <p><strong>Confiance:</strong> {confidence:.2%}</p>
                <h3>Recommandations:</h3>
                <ul>
                {recommendations}
                </ul>
                '''
            },
            'ddos': {
                'subject': '🚨 ALERTE CRITIQUE - Attaque DDoS détectée',
                'template': '''
                <h2>Alerte Critique - Attaque DDoS</h2>
                <p><strong>Niveau:</strong> {level}</p>
                <p><strong>Source IP:</strong> {source_ip}</p>
                <p><strong>Paquets:</strong> {packet_count}</p>
                <p><strong>Heure:</strong> {timestamp}</p>
                <p><strong>Confiance:</strong> {confidence:.2%}</p>
                <h3>Actions Immédiates Requises:</h3>
                <ul>
                {recommendations}
                </ul>
                '''
            },
            'data_exfiltration': {
                'subject': '🚨 ALERTE HAUTE - Exfiltration de données suspectée',
                'template': '''
                <h2>Alerte Haute - Exfiltration de Données</h2>
                <p><strong>Niveau:</strong> {level}</p>
                <p><strong>Source IP:</strong> {source_ip}</p>
                <p><strong>Volume de données:</strong> {data_volume} bytes</p>
                <p><strong>Heure:</strong> {timestamp}</p>
                <p><strong>Confiance:</strong> {confidence:.2%}</p>
                <h3>Investigation Requise:</h3>
                <ul>
                {recommendations}
                </ul>
                '''
            },
            'default': {
                'subject': '🚨 ALERTE SÉCURITÉ - Activité suspecte détectée',
                'template': '''
                <h2>Alerte de Sécurité</h2>
                <p><strong>Type:</strong> {category}</p>
                <p><strong>Niveau:</strong> {level}</p>
                <p><strong>Source IP:</strong> {source_ip}</p>
                <p><strong>Heure:</strong> {timestamp}</p>
                <p><strong>Confiance:</strong> {confidence:.2%}</p>
                <h3>Détails:</h3>
                <ul>
                {indicators}
                </ul>
                <h3>Recommandations:</h3>
                <ul>
                {recommendations}
                </ul>
                '''
            }
        }
    
    def process_threat(self, threat_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Traite une menace et génère une alerte si nécessaire"""
        try:
            threat_level = threat_data.get('level', 'low')
            threat_category = threat_data.get('category', 'unknown')
            source_ip = threat_data.get('original_anomaly', {}).get('ip', 'unknown')
            
            # Vérification du cooldown
            if self._is_in_cooldown(threat_level, source_ip):
                self.logger.info(f"Alerte en cooldown pour {source_ip} - niveau {threat_level}")
                return None
            
            # Génération de l'alerte
            alert = self._generate_alert(threat_data)
            
            if alert:
                # Stockage de l'alerte
                self.alert_history.append(alert)
                
                # Envoi immédiat si configuré
                if self._should_send_immediately(threat_level):
                    self._send_alert(alert)
                
                # Mise à jour du cooldown
                self._update_cooldown(threat_level, source_ip)
                
                self.logger.info(f"Alerte générée: {alert['alert_id']} - {threat_level}")
                return alert
            
        except Exception as e:
            self.logger.error(f"Erreur lors du traitement de la menace: {e}")
        
        return None
    
    def _generate_alert(self, threat_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Génère une alerte basée sur les données de menace"""
        try:
            alert_id = f"ALERT_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.alert_history)}"
            
            threat_level = threat_data.get('level', 'low')
            threat_category = threat_data.get('category', 'unknown')
            source_ip = threat_data.get('original_anomaly', {}).get('ip', 'unknown')
            
            # Détermination du type d'alerte
            alert_type = self._determine_alert_type(threat_category, threat_data)
            
            # Génération du message
            message = self._generate_alert_message(threat_data, alert_type)
            
            alert = {
                'alert_id': alert_id,
                'threat_id': threat_data.get('threat_id'),
                'timestamp': datetime.now().isoformat(),
                'alert_type': alert_type,
                'severity': threat_level,
                'message': message,
                'source_ip': source_ip,
                'destination_ip': threat_data.get('original_anomaly', {}).get('dst_ip'),
                'status': 'new',
                'threat_data': threat_data
            }
            
            return alert
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la génération de l'alerte: {e}")
            return None
    
    def _determine_alert_type(self, category: str, threat_data: Dict[str, Any]) -> str:
        """Détermine le type d'alerte basé sur la catégorie de menace"""
        category_mapping = {
            'port_scan': 'port_scan',
            'ddos': 'ddos',
            'data_exfiltration': 'data_exfiltration',
            'brute_force': 'brute_force',
            'suspicious_traffic': 'suspicious_traffic',
            'unknown': 'general'
        }
        
        return category_mapping.get(category, 'general')
    
    def _generate_alert_message(self, threat_data: Dict[str, Any], alert_type: str) -> str:
        """Génère le message d'alerte"""
        try:
            template = self.alert_templates.get(alert_type, self.alert_templates['default'])
            
            # Données pour le template
            template_data = {
                'level': threat_data.get('level', 'unknown'),
                'category': threat_data.get('category', 'unknown'),
                'source_ip': threat_data.get('original_anomaly', {}).get('ip', 'unknown'),
                'timestamp': threat_data.get('timestamp', datetime.now().isoformat()),
                'confidence': threat_data.get('confidence', 0.0),
                'indicators': '\n'.join([f'<li>{ind}</li>' for ind in threat_data.get('indicators', [])]),
                'recommendations': '\n'.join([f'<li>{rec}</li>' for rec in threat_data.get('recommendations', [])])
            }
            
            # Données spécifiques selon le type
            if alert_type == 'port_scan':
                template_data['port_count'] = threat_data.get('original_anomaly', {}).get('port_count', 0)
            elif alert_type == 'ddos':
                template_data['packet_count'] = threat_data.get('original_anomaly', {}).get('packet_count', 0)
            elif alert_type == 'data_exfiltration':
                template_data['data_volume'] = threat_data.get('original_anomaly', {}).get('data_volume', 0)
            
            # Formatage du message
            message = template['template'].format(**template_data)
            
            return message
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la génération du message: {e}")
            return f"Alerte de sécurité détectée: {threat_data.get('category', 'unknown')}"
    
    def _should_send_immediately(self, threat_level: str) -> bool:
        """Détermine si l'alerte doit être envoyée immédiatement"""
        return self.alert_config['thresholds'].get(threat_level, {}).get('immediate', False)
    
    def _is_in_cooldown(self, threat_level: str, source_ip: str) -> bool:
        """Vérifie si une alerte est en période de cooldown"""
        try:
            cooldown_duration = self.alert_config['thresholds'].get(threat_level, {}).get('cooldown', 3600)
            last_alert_time = self.alert_cooldowns[source_ip].get(threat_level)
            
            if last_alert_time:
                time_since_last = datetime.now() - last_alert_time
                return time_since_last.total_seconds() < cooldown_duration
            
            return False
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la vérification du cooldown: {e}")
            return False
    
    def _update_cooldown(self, threat_level: str, source_ip: str):
        """Met à jour le cooldown pour une IP et un niveau de menace"""
        self.alert_cooldowns[source_ip][threat_level] = datetime.now()
    
    def _send_alert(self, alert: Dict[str, Any]):
        """Envoie une alerte via les canaux configurés"""
        try:
            # Envoi par email
            if self.alert_config['email']['enabled']:
                self._send_email_alert(alert)
            
            # Envoi par webhook
            if self.alert_config['webhook']['enabled']:
                self._send_webhook_alert(alert)
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'envoi de l'alerte: {e}")
    
    def _send_email_alert(self, alert: Dict[str, Any]):
        """Envoie une alerte par email"""
        try:
            if not self.alert_config['email']['recipients']:
                return
            
            # Configuration SMTP
            smtp_server = self.alert_config['email']['smtp_server']
            smtp_port = self.alert_config['email']['smtp_port']
            username = self.alert_config['email']['username']
            password = self.alert_config['email']['password']
            
            # Création du message
            msg = MimeMultipart()
            msg['From'] = username
            msg['To'] = ', '.join(self.alert_config['email']['recipients'])
            msg['Subject'] = f"🚨 ALERTE SÉCURITÉ - {alert['severity'].upper()}"
            
            # Corps du message
            msg.attach(MimeText(alert['message'], 'html'))
            
            # Envoi
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(username, password)
            server.send_message(msg)
            server.quit()
            
            self.logger.info(f"Alerte email envoyée: {alert['alert_id']}")
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'envoi de l'email: {e}")
    
    def _send_webhook_alert(self, alert: Dict[str, Any]):
        """Envoie une alerte via webhook"""
        try:
            webhook_url = self.alert_config['webhook']['url']
            headers = self.alert_config['webhook']['headers']
            
            # Préparation des données
            webhook_data = {
                'alert_id': alert['alert_id'],
                'timestamp': alert['timestamp'],
                'severity': alert['severity'],
                'alert_type': alert['alert_type'],
                'message': alert['message'],
                'source_ip': alert['source_ip'],
                'threat_data': alert['threat_data']
            }
            
            # Envoi
            response = requests.post(
                webhook_url,
                json=webhook_data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                self.logger.info(f"Alerte webhook envoyée: {alert['alert_id']}")
            else:
                self.logger.error(f"Erreur webhook: {response.status_code}")
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'envoi du webhook: {e}")
    
    def configure_email(self, smtp_server: str, smtp_port: int, username: str, password: str, recipients: List[str]):
        """Configure l'envoi d'alertes par email"""
        self.alert_config['email'].update({
            'enabled': True,
            'smtp_server': smtp_server,
            'smtp_port': smtp_port,
            'username': username,
            'password': password,
            'recipients': recipients
        })
        
        self.logger.info("Configuration email mise à jour")
    
    def configure_webhook(self, url: str, headers: Dict[str, str] = None):
        """Configure l'envoi d'alertes par webhook"""
        self.alert_config['webhook'].update({
            'enabled': True,
            'url': url,
            'headers': headers or {}
        })
        
        self.logger.info("Configuration webhook mise à jour")
    
    def get_alert_statistics(self) -> Dict[str, Any]:
        """Retourne les statistiques des alertes"""
        try:
            # Statistiques par niveau
            level_stats = defaultdict(int)
            type_stats = defaultdict(int)
            
            for alert in self.alert_history:
                level_stats[alert['severity']] += 1
                type_stats[alert['alert_type']] += 1
            
            # Alertes récentes
            recent_alerts = list(self.alert_history)[-10:] if self.alert_history else []
            
            return {
                'total_alerts': len(self.alert_history),
                'level_distribution': dict(level_stats),
                'type_distribution': dict(type_stats),
                'recent_alerts': recent_alerts,
                'email_enabled': self.alert_config['email']['enabled'],
                'webhook_enabled': self.alert_config['webhook']['enabled']
            }
            
        except Exception as e:
            self.logger.error(f"Erreur lors du calcul des statistiques: {e}")
            return {}
    
    def acknowledge_alert(self, alert_id: str, acknowledged_by: str) -> bool:
        """Marque une alerte comme acquittée"""
        try:
            for alert in self.alert_history:
                if alert['alert_id'] == alert_id:
                    alert['status'] = 'acknowledged'
                    alert['acknowledged_by'] = acknowledged_by
                    alert['acknowledged_at'] = datetime.now().isoformat()
                    return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'acquittement: {e}")
            return False
    
    def resolve_alert(self, alert_id: str) -> bool:
        """Marque une alerte comme résolue"""
        try:
            for alert in self.alert_history:
                if alert['alert_id'] == alert_id:
                    alert['status'] = 'resolved'
                    alert['resolved_at'] = datetime.now().isoformat()
                    return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la résolution: {e}")
            return False
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Retourne les alertes actives"""
        return [alert for alert in self.alert_history if alert['status'] == 'new']
    
    def cleanup_old_alerts(self, days: int = 30):
        """Nettoie les anciennes alertes"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            # Filtrer les alertes récentes
            recent_alerts = [
                alert for alert in self.alert_history
                if datetime.fromisoformat(alert['timestamp']) > cutoff_date
            ]
            
            # Mettre à jour l'historique
            self.alert_history.clear()
            self.alert_history.extend(recent_alerts)
            
            self.logger.info(f"Nettoyage des alertes: {len(recent_alerts)} alertes conservées")
            
        except Exception as e:
            self.logger.error(f"Erreur lors du nettoyage: {e}")
