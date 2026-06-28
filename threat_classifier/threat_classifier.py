"""
Module de classification des menaces
Classe et catégorise les menaces détectées selon leur type et leur gravité
"""

import logging
from datetime import datetime
from enum import Enum
import json
import re
from collections import defaultdict

class ThreatLevel(Enum):
    """Niveaux de menace"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ThreatCategory(Enum):
    """Catégories de menaces"""
    PORT_SCAN = "port_scan"
    DDOS = "ddos"
    MALWARE = "malware"
    DATA_EXFILTRATION = "data_exfiltration"
    BRUTE_FORCE = "brute_force"
    SUSPICIOUS_TRAFFIC = "suspicious_traffic"
    UNKNOWN = "unknown"

class ThreatClassifier:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Règles de classification
        self.classification_rules = {
            'port_scan': {
                'indicators': ['multiple_ports', 'sequential_ports', 'high_port_count'],
                'severity_mapping': {
                    'low': {'port_count': (5, 10)},
                    'medium': {'port_count': (10, 20)},
                    'high': {'port_count': (20, 50)},
                    'critical': {'port_count': (50, float('inf'))}
                }
            },
            'ddos': {
                'indicators': ['high_packet_rate', 'multiple_sources', 'large_packet_size'],
                'severity_mapping': {
                    'low': {'packet_rate': (100, 500)},
                    'medium': {'packet_rate': (500, 1000)},
                    'high': {'packet_rate': (1000, 5000)},
                    'critical': {'packet_rate': (5000, float('inf'))}
                }
            },
            'data_exfiltration': {
                'indicators': ['large_data_volume', 'unusual_timing', 'encrypted_traffic'],
                'severity_mapping': {
                    'low': {'data_volume': (1000000, 10000000)},
                    'medium': {'data_volume': (10000000, 100000000)},
                    'high': {'data_volume': (100000000, 1000000000)},
                    'critical': {'data_volume': (1000000000, float('inf'))}
                }
            },
            'brute_force': {
                'indicators': ['multiple_failed_attempts', 'common_passwords', 'rapid_attempts'],
                'severity_mapping': {
                    'low': {'attempt_count': (5, 10)},
                    'medium': {'attempt_count': (10, 20)},
                    'high': {'attempt_count': (20, 50)},
                    'critical': {'attempt_count': (50, float('inf'))}
                }
            }
        }
        
        # Base de données des menaces connues
        self.known_threats = {
            'malicious_ips': set(),
            'malicious_domains': set(),
            'malicious_ports': {22, 23, 135, 139, 445, 1433, 3389},
            'suspicious_patterns': []
        }
        
        # Historique des classifications
        self.classification_history = []
        
        # Scores de confiance
        self.confidence_thresholds = {
            'high': 0.8,
            'medium': 0.6,
            'low': 0.4
        }
    
    def classify_threat(self, anomaly_data):
        """Classe une anomalie détectée en menace"""
        try:
            classification = {
                'timestamp': datetime.now().isoformat(),
                'original_anomaly': anomaly_data,
                'category': ThreatCategory.UNKNOWN,
                'level': ThreatLevel.LOW,
                'confidence': 0.0,
                'indicators': [],
                'recommendations': [],
                'threat_id': self._generate_threat_id()
            }
            
            # Classification basée sur le type d'anomalie
            if anomaly_data.get('type') == 'port_scan':
                classification.update(self._classify_port_scan(anomaly_data))
            elif anomaly_data.get('type') == 'ddos_attack':
                classification.update(self._classify_ddos(anomaly_data))
            elif anomaly_data.get('type') == 'data_exfiltration':
                classification.update(self._classify_data_exfiltration(anomaly_data))
            elif anomaly_data.get('type') == 'threshold_anomaly':
                classification.update(self._classify_threshold_anomaly(anomaly_data))
            elif anomaly_data.get('type') == 'ml_anomaly':
                classification.update(self._classify_ml_anomaly(anomaly_data))
            else:
                classification.update(self._classify_unknown_anomaly(anomaly_data))
            
            # Amélioration de la classification avec des règles supplémentaires
            self._enhance_classification(classification)
            
            # Ajout à l'historique
            self.classification_history.append(classification)
            
            # Garder seulement les 1000 dernières classifications
            if len(self.classification_history) > 1000:
                self.classification_history = self.classification_history[-1000:]
            
            return classification
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la classification: {e}")
            return self._create_default_classification(anomaly_data)
    
    def _classify_port_scan(self, anomaly_data):
        """Classe une anomalie de scan de ports"""
        port_count = anomaly_data.get('port_count', 0)
        ip = anomaly_data.get('ip', 'unknown')
        
        # Détermination du niveau de gravité
        level = ThreatLevel.LOW
        if port_count >= 50:
            level = ThreatLevel.CRITICAL
        elif port_count >= 20:
            level = ThreatLevel.HIGH
        elif port_count >= 10:
            level = ThreatLevel.MEDIUM
        
        return {
            'category': ThreatCategory.PORT_SCAN,
            'level': level,
            'confidence': min(0.9, 0.5 + (port_count / 100)),
            'indicators': [
                f'Scanned {port_count} ports',
                f'Source IP: {ip}',
                'Sequential port access pattern'
            ],
            'recommendations': [
                'Block the source IP address',
                'Monitor for additional scanning activity',
                'Check firewall logs for related attempts'
            ]
        }
    
    def _classify_ddos(self, anomaly_data):
        """Classe une anomalie DDoS"""
        packet_count = anomaly_data.get('packet_count', 0)
        ip = anomaly_data.get('ip', 'unknown')
        
        # Détermination du niveau de gravité
        level = ThreatLevel.LOW
        if packet_count >= 5000:
            level = ThreatLevel.CRITICAL
        elif packet_count >= 1000:
            level = ThreatLevel.HIGH
        elif packet_count >= 500:
            level = ThreatLevel.MEDIUM
        
        return {
            'category': ThreatCategory.DDOS,
            'level': level,
            'confidence': min(0.95, 0.6 + (packet_count / 10000)),
            'indicators': [
                f'High packet rate: {packet_count} packets',
                f'Source IP: {ip}',
                'Potential DDoS attack pattern'
            ],
            'recommendations': [
                'Implement rate limiting',
                'Block the source IP address',
                'Activate DDoS protection mechanisms',
                'Monitor network performance'
            ]
        }
    
    def _classify_data_exfiltration(self, anomaly_data):
        """Classe une anomalie d'exfiltration de données"""
        data_volume = anomaly_data.get('data_volume', 0)
        ip = anomaly_data.get('ip', 'unknown')
        
        # Détermination du niveau de gravité
        level = ThreatLevel.LOW
        if data_volume >= 1000000000:  # 1GB
            level = ThreatLevel.CRITICAL
        elif data_volume >= 100000000:  # 100MB
            level = ThreatLevel.HIGH
        elif data_volume >= 10000000:  # 10MB
            level = ThreatLevel.MEDIUM
        
        return {
            'category': ThreatCategory.DATA_EXFILTRATION,
            'level': level,
            'confidence': min(0.9, 0.4 + (data_volume / 2000000000)),
            'indicators': [
                f'Large data volume: {data_volume} bytes',
                f'Source IP: {ip}',
                'Unusual data transfer pattern'
            ],
            'recommendations': [
                'Investigate data transfer logs',
                'Check for unauthorized access',
                'Monitor data access patterns',
                'Implement data loss prevention'
            ]
        }
    
    def _classify_threshold_anomaly(self, anomaly_data):
        """Classe une anomalie de seuil"""
        metric = anomaly_data.get('metric', 'unknown')
        value = anomaly_data.get('value', 0)
        ip = anomaly_data.get('ip', 'unknown')
        
        # Classification basée sur la métrique
        if 'packet_size' in metric:
            category = ThreatCategory.SUSPICIOUS_TRAFFIC
            level = ThreatLevel.MEDIUM if value > 1500 else ThreatLevel.LOW
        elif 'packets_per_minute' in metric:
            category = ThreatCategory.DDOS
            level = ThreatLevel.HIGH if value > 1000 else ThreatLevel.MEDIUM
        elif 'unique_destinations' in metric:
            category = ThreatCategory.PORT_SCAN
            level = ThreatLevel.HIGH if value > 20 else ThreatLevel.MEDIUM
        else:
            category = ThreatCategory.SUSPICIOUS_TRAFFIC
            level = ThreatLevel.LOW
        
        return {
            'category': category,
            'level': level,
            'confidence': 0.7,
            'indicators': [
                f'Threshold exceeded for {metric}: {value}',
                f'Source IP: {ip}',
                'Statistical anomaly detected'
            ],
            'recommendations': [
                'Investigate unusual network behavior',
                'Monitor for additional anomalies',
                'Check system logs'
            ]
        }
    
    def _classify_ml_anomaly(self, anomaly_data):
        """Classe une anomalie détectée par ML"""
        score = anomaly_data.get('anomaly_score', 0)
        
        # Détermination du niveau basé sur le score
        level = ThreatLevel.LOW
        if score < -0.8:
            level = ThreatLevel.CRITICAL
        elif score < -0.6:
            level = ThreatLevel.HIGH
        elif score < -0.4:
            level = ThreatLevel.MEDIUM
        
        return {
            'category': ThreatCategory.SUSPICIOUS_TRAFFIC,
            'level': level,
            'confidence': abs(score),
            'indicators': [
                f'ML anomaly score: {score:.3f}',
                'Machine learning detected anomaly',
                'Unusual behavioral pattern'
            ],
            'recommendations': [
                'Investigate behavioral anomaly',
                'Review recent network activity',
                'Consider additional monitoring'
            ]
        }
    
    def _classify_unknown_anomaly(self, anomaly_data):
        """Classe une anomalie inconnue"""
        return {
            'category': ThreatCategory.UNKNOWN,
            'level': ThreatLevel.LOW,
            'confidence': 0.3,
            'indicators': [
                'Unknown anomaly type',
                'Requires manual investigation'
            ],
            'recommendations': [
                'Manual review required',
                'Gather additional context',
                'Monitor for similar patterns'
            ]
        }
    
    def _enhance_classification(self, classification):
        """Améliore la classification avec des règles supplémentaires"""
        try:
            ip = classification['original_anomaly'].get('ip', '')
            
            # Vérification des IPs malveillantes connues
            if ip in self.known_threats['malicious_ips']:
                classification['level'] = ThreatLevel.CRITICAL
                classification['confidence'] = min(1.0, classification['confidence'] + 0.3)
                classification['indicators'].append('Known malicious IP address')
            
            # Vérification des ports suspects
            dst_port = classification['original_anomaly'].get('dst_port', 0)
            if dst_port in self.known_threats['malicious_ports']:
                classification['level'] = self._upgrade_threat_level(classification['level'])
                classification['indicators'].append(f'Suspicious port: {dst_port}')
            
            # Analyse des patterns temporels
            if self._is_off_hours_activity(classification):
                classification['level'] = self._upgrade_threat_level(classification['level'])
                classification['indicators'].append('Off-hours activity detected')
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'amélioration de la classification: {e}")
    
    def _is_off_hours_activity(self, classification):
        """Vérifie si l'activité se produit en dehors des heures normales"""
        try:
            timestamp = datetime.fromisoformat(classification['timestamp'])
            hour = timestamp.hour
            
            # Considérer les heures 22h-6h comme suspectes
            return hour >= 22 or hour <= 6
        except:
            return False
    
    def _upgrade_threat_level(self, current_level):
        """Améliore le niveau de menace"""
        level_order = [ThreatLevel.LOW, ThreatLevel.MEDIUM, ThreatLevel.HIGH, ThreatLevel.CRITICAL]
        current_index = level_order.index(current_level)
        
        if current_index < len(level_order) - 1:
            return level_order[current_index + 1]
        return current_level
    
    def _generate_threat_id(self):
        """Génère un ID unique pour la menace"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"THREAT_{timestamp}_{len(self.classification_history)}"
    
    def _create_default_classification(self, anomaly_data):
        """Crée une classification par défaut en cas d'erreur"""
        return {
            'timestamp': datetime.now().isoformat(),
            'original_anomaly': anomaly_data,
            'category': ThreatCategory.UNKNOWN,
            'level': ThreatLevel.LOW,
            'confidence': 0.1,
            'indicators': ['Classification error occurred'],
            'recommendations': ['Manual investigation required'],
            'threat_id': self._generate_threat_id()
        }
    
    def add_known_threat(self, threat_type, threat_data):
        """Ajoute une menace connue à la base de données"""
        try:
            if threat_type == 'malicious_ip':
                self.known_threats['malicious_ips'].add(threat_data)
            elif threat_type == 'malicious_domain':
                self.known_threats['malicious_domains'].add(threat_data)
            elif threat_type == 'malicious_port':
                self.known_threats['malicious_ports'].add(threat_data)
            
            self.logger.info(f"Menace connue ajoutée: {threat_type} - {threat_data}")
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout de menace connue: {e}")
    
    def get_threat_statistics(self):
        """Retourne les statistiques de classification des menaces"""
        try:
            # Statistiques par catégorie
            category_stats = defaultdict(int)
            level_stats = defaultdict(int)
            
            for classification in self.classification_history:
                category_stats[classification['category'].value] += 1
                level_stats[classification['level'].value] += 1
            
            return {
                'total_threats': len(self.classification_history),
                'category_distribution': dict(category_stats),
                'level_distribution': dict(level_stats),
                'known_threats_count': {
                    'malicious_ips': len(self.known_threats['malicious_ips']),
                    'malicious_domains': len(self.known_threats['malicious_domains']),
                    'malicious_ports': len(self.known_threats['malicious_ports'])
                },
                'recent_threats': self.classification_history[-10:] if self.classification_history else []
            }
            
        except Exception as e:
            self.logger.error(f"Erreur lors du calcul des statistiques: {e}")
            return {}
    
    def get_threats_by_level(self, level):
        """Retourne les menaces filtrées par niveau"""
        try:
            return [t for t in self.classification_history if t['level'].value == level.value]
        except Exception as e:
            self.logger.error(f"Erreur lors du filtrage par niveau: {e}")
            return []
    
    def get_threats_by_category(self, category):
        """Retourne les menaces filtrées par catégorie"""
        try:
            return [t for t in self.classification_history if t['category'].value == category.value]
        except Exception as e:
            self.logger.error(f"Erreur lors du filtrage par catégorie: {e}")
            return []
