"""
Configuration du système de surveillance réseau
Paramètres et constantes pour le système
"""

import os
import logging
from datetime import timedelta

class Config:
    def __init__(self):
        # Configuration de logging
        self.LOG_LEVEL = logging.INFO
        self.LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        self.LOG_FILE = 'logs/system.log'
        
        # Configuration réseau
        self.NETWORK_INTERFACE = self._get_default_interface()
        self.PACKET_BUFFER_SIZE = 1000
        self.STATS_UPDATE_INTERVAL = 5  # secondes
        
        # Configuration de détection d'anomalies
        self.ANOMALY_DETECTION = {
            'isolation_forest_contamination': 0.1,
            'min_samples_for_training': 100,
            'feature_window_size': 60,  # secondes
            'anomaly_thresholds': {
                'packet_size': {'min': 64, 'max': 1500},
                'packets_per_minute': {'min': 1, 'max': 1000},
                'bytes_per_minute': {'min': 100, 'max': 1000000},
                'unique_destinations': {'min': 1, 'max': 50},
                'unique_ports': {'min': 1, 'max': 20}
            },
            'suspicious_patterns': {
                'port_scan': {'threshold': 10, 'time_window': 60},
                'ddos_attack': {'threshold': 1000, 'time_window': 60},
                'data_exfiltration': {'threshold': 1000000, 'time_window': 300}
            }
        }
        
        # Configuration de classification des menaces
        self.THREAT_CLASSIFICATION = {
            'confidence_thresholds': {
                'high': 0.8,
                'medium': 0.6,
                'low': 0.4
            },
            'cooldown_periods': {
                'critical': 300,   # 5 minutes
                'high': 600,       # 10 minutes
                'medium': 1800,    # 30 minutes
                'low': 3600        # 1 hour
            },
            'known_malicious_ports': {22, 23, 135, 139, 445, 1433, 3389},
            'off_hours_start': 22,  # 22h
            'off_hours_end': 6      # 6h
        }
        
        # Configuration des alertes
        self.ALERT_CONFIG = {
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
            'immediate_notification_levels': ['critical', 'high'],
            'max_alerts_history': 1000
        }
        
        # Configuration de la base de données
        self.DATABASE_CONFIG = {
            'path': 'database/network_monitoring.db',
            'cleanup_days': 30,
            'backup_interval': 24,  # heures
            'max_connections': 10
        }
        
        # Configuration de l'interface web
        self.WEB_CONFIG = {
            'host': '0.0.0.0',
            'port': 5000,
            'debug': True,
            'secret_key': 'your-secret-key-change-in-production',
            'socketio_cors': '*'
        }
        
        # Configuration de sécurité
        self.SECURITY_CONFIG = {
            'max_packet_size': 65535,
            'rate_limit_per_minute': 10000,
            'blacklisted_ips': set(),
            'whitelisted_ips': set(),
            'enable_ip_geolocation': False
        }
        
        # Configuration des performances
        self.PERFORMANCE_CONFIG = {
            'max_threads': 10,
            'memory_limit_mb': 512,
            'cpu_threshold': 80,  # pourcentage
            'disk_threshold': 90   # pourcentage
        }
    
    def _get_default_interface(self):
        """Détermine l'interface réseau par défaut"""
        try:
            import psutil
            interfaces = psutil.net_io_counters(pernic=True)
            if interfaces:
                # Retourner l'interface avec le plus de trafic
                default_interface = max(interfaces.keys(), 
                                      key=lambda x: interfaces[x].bytes_sent + interfaces[x].bytes_recv)
                return default_interface
        except ImportError:
            pass
        
        # Interfaces par défaut selon l'OS
        import platform
        system = platform.system().lower()
        if system == 'linux':
            return 'eth0'
        elif system == 'darwin':  # macOS
            return 'en0'
        elif system == 'windows':
            return 'Ethernet'
        else:
            return 'eth0'
    
    def get_database_url(self):
        """Retourne l'URL de la base de données"""
        return f"sqlite:///{self.DATABASE_CONFIG['path']}"
    
    def is_development(self):
        """Vérifie si le système est en mode développement"""
        return self.WEB_CONFIG['debug']
    
    def is_production(self):
        """Vérifie si le système est en mode production"""
        return not self.WEB_CONFIG['debug']
    
    def get_logging_config(self):
        """Retourne la configuration de logging"""
        return {
            'level': self.LOG_LEVEL,
            'format': self.LOG_FORMAT,
            'filename': self.LOG_FILE,
            'filemode': 'a',
            'maxBytes': 10 * 1024 * 1024,  # 10MB
            'backupCount': 5
        }
    
    def validate_config(self):
        """Valide la configuration"""
        errors = []
        
        # Vérification des chemins
        if not os.path.exists('logs'):
            try:
                os.makedirs('logs')
            except OSError:
                errors.append("Impossible de créer le dossier logs")
        
        if not os.path.exists('database'):
            try:
                os.makedirs('database')
            except OSError:
                errors.append("Impossible de créer le dossier database")
        
        # Vérification des ports
        if not (1 <= self.WEB_CONFIG['port'] <= 65535):
            errors.append("Port web invalide")
        
        # Vérification des seuils
        for threshold_name, threshold_config in self.ANOMALY_DETECTION['anomaly_thresholds'].items():
            if threshold_config['min'] >= threshold_config['max']:
                errors.append(f"Seuil invalide pour {threshold_name}")
        
        return errors
    
    def update_config(self, section, key, value):
        """Met à jour une valeur de configuration"""
        if hasattr(self, section.upper() + '_CONFIG'):
            config_dict = getattr(self, section.upper() + '_CONFIG')
            config_dict[key] = value
            return True
        return False
    
    def get_config_summary(self):
        """Retourne un résumé de la configuration"""
        return {
            'network_interface': self.NETWORK_INTERFACE,
            'web_port': self.WEB_CONFIG['port'],
            'debug_mode': self.WEB_CONFIG['debug'],
            'email_alerts': self.ALERT_CONFIG['email']['enabled'],
            'webhook_alerts': self.ALERT_CONFIG['webhook']['enabled'],
            'database_path': self.DATABASE_CONFIG['path'],
            'log_level': self.LOG_LEVEL,
            'anomaly_detection_enabled': True,
            'threat_classification_enabled': True
        }

# Instance globale de configuration
config = Config()
