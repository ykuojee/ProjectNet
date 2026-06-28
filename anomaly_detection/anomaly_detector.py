"""
Module de détection d'anomalies
Utilise des algorithmes d'apprentissage automatique pour détecter les comportements anormaux
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from collections import defaultdict, deque
import logging
from datetime import datetime, timedelta
import json

class AnomalyDetector:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Modèles de détection d'anomalies
        self.isolation_forest = IsolationForest(contamination=0.1, random_state=42)
        self.scaler = StandardScaler()
        
        # Données historiques pour l'entraînement
        self.historical_data = deque(maxlen=10000)
        self.feature_names = [
            'packet_size', 'packets_per_minute', 'bytes_per_minute',
            'unique_destinations', 'unique_ports', 'tcp_ratio',
            'udp_ratio', 'icmp_ratio', 'connection_frequency'
        ]
        
        # Seuils d'anomalie
        self.anomaly_thresholds = {
            'packet_size': {'min': 64, 'max': 1500},
            'packets_per_minute': {'min': 1, 'max': 1000},
            'bytes_per_minute': {'min': 100, 'max': 1000000},
            'unique_destinations': {'min': 1, 'max': 50},
            'unique_ports': {'min': 1, 'max': 20}
        }
        
        # Détection de patterns suspects
        self.suspicious_patterns = {
            'port_scan': {'threshold': 10, 'time_window': 60},
            'ddos_attack': {'threshold': 1000, 'time_window': 60},
            'data_exfiltration': {'threshold': 1000000, 'time_window': 300}
        }
        
        self.is_trained = False
    
    def add_network_data(self, packet_data):
        """Ajoute des données réseau pour l'analyse"""
        try:
            # Extraction des caractéristiques du paquet
            features = self._extract_features(packet_data)
            if features:
                self.historical_data.append(features)
                
                # Entraînement périodique du modèle
                if len(self.historical_data) % 100 == 0 and len(self.historical_data) >= 100:
                    self._train_model()
                    
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout des données: {e}")
    
    def _extract_features(self, packet_data):
        """Extrait les caractéristiques pertinentes d'un paquet"""
        try:
            features = {
                'timestamp': datetime.now(),
                'packet_size': packet_data.get('size', 0),
                'src_ip': packet_data.get('src_ip', ''),
                'dst_ip': packet_data.get('dst_ip', ''),
                'src_port': packet_data.get('src_port', 0),
                'dst_port': packet_data.get('dst_port', 0),
                'protocol': packet_data.get('protocol', 0),
                'flags': packet_data.get('flags', 0)
            }
            return features
        except Exception as e:
            self.logger.error(f"Erreur lors de l'extraction des caractéristiques: {e}")
            return None
    
    def _train_model(self):
        """Entraîne le modèle de détection d'anomalies"""
        try:
            if len(self.historical_data) < 100:
                return
            
            # Conversion en DataFrame
            df = pd.DataFrame(list(self.historical_data))
            
            # Calcul des caractéristiques agrégées
            aggregated_features = self._calculate_aggregated_features(df)
            
            if len(aggregated_features) < 10:
                return
            
            # Normalisation des caractéristiques
            feature_matrix = self.scaler.fit_transform(aggregated_features)
            
            # Entraînement du modèle Isolation Forest
            self.isolation_forest.fit(feature_matrix)
            self.is_trained = True
            
            self.logger.info("Modèle de détection d'anomalies entraîné avec succès")
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'entraînement du modèle: {e}")
    
    def _calculate_aggregated_features(self, df):
        """Calcule les caractéristiques agrégées pour l'entraînement"""
        try:
            # Agrégation par minute
            df['minute'] = df['timestamp'].dt.floor('min')
            
            aggregated = df.groupby(['src_ip', 'minute']).agg({
                'packet_size': ['mean', 'std', 'count'],
                'dst_ip': 'nunique',
                'dst_port': 'nunique',
                'protocol': lambda x: (x == 6).sum() / len(x)  # Ratio TCP
            }).fillna(0)
            
            # Aplatissement des colonnes multi-niveaux
            aggregated.columns = ['_'.join(col).strip() for col in aggregated.columns]
            
            # Calcul de caractéristiques supplémentaires
            aggregated['packets_per_minute'] = aggregated['packet_size_count']
            aggregated['bytes_per_minute'] = aggregated['packet_size_mean'] * aggregated['packet_size_count']
            aggregated['unique_destinations'] = aggregated['dst_ip_nunique']
            aggregated['unique_ports'] = aggregated['dst_port_nunique']
            aggregated['tcp_ratio'] = aggregated['protocol_<lambda>']
            
            # Sélection des caractéristiques pour l'entraînement
            feature_columns = [
                'packet_size_mean', 'packet_size_std', 'packets_per_minute',
                'bytes_per_minute', 'unique_destinations', 'unique_ports', 'tcp_ratio'
            ]
            
            return aggregated[feature_columns].values
            
        except Exception as e:
            self.logger.error(f"Erreur lors du calcul des caractéristiques agrégées: {e}")
            return np.array([])
    
    def detect_anomalies(self, recent_data):
        """Détecte les anomalies dans les données récentes"""
        anomalies = []
        
        try:
            # Détection basée sur les seuils
            threshold_anomalies = self._detect_threshold_anomalies(recent_data)
            anomalies.extend(threshold_anomalies)
            
            # Détection basée sur les patterns
            pattern_anomalies = self._detect_pattern_anomalies(recent_data)
            anomalies.extend(pattern_anomalies)
            
            # Détection basée sur le modèle ML
            if self.is_trained:
                ml_anomalies = self._detect_ml_anomalies(recent_data)
                anomalies.extend(ml_anomalies)
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la détection d'anomalies: {e}")
        
        return anomalies
    
    def _detect_threshold_anomalies(self, data):
        """Détecte les anomalies basées sur les seuils"""
        anomalies = []
        
        try:
            df = pd.DataFrame(data)
            if df.empty:
                return anomalies
            
            # Agrégation par IP source
            aggregated = df.groupby('src_ip').agg({
                'size': ['mean', 'count'],
                'dst_ip': 'nunique',
                'dst_port': 'nunique'
            }).fillna(0)
            
            aggregated.columns = ['packet_size_mean', 'packets_count', 'unique_destinations', 'unique_ports']
            
            for ip, row in aggregated.iterrows():
                # Vérification des seuils
                if row['packet_size_mean'] > self.anomaly_thresholds['packet_size']['max']:
                    anomalies.append({
                        'type': 'threshold_anomaly',
                        'ip': ip,
                        'metric': 'packet_size',
                        'value': row['packet_size_mean'],
                        'threshold': self.anomaly_thresholds['packet_size']['max'],
                        'severity': 'high'
                    })
                
                if row['packets_count'] > self.anomaly_thresholds['packets_per_minute']['max']:
                    anomalies.append({
                        'type': 'threshold_anomaly',
                        'ip': ip,
                        'metric': 'packets_per_minute',
                        'value': row['packets_count'],
                        'threshold': self.anomaly_thresholds['packets_per_minute']['max'],
                        'severity': 'medium'
                    })
                
                if row['unique_destinations'] > self.anomaly_thresholds['unique_destinations']['max']:
                    anomalies.append({
                        'type': 'threshold_anomaly',
                        'ip': ip,
                        'metric': 'unique_destinations',
                        'value': row['unique_destinations'],
                        'threshold': self.anomaly_thresholds['unique_destinations']['max'],
                        'severity': 'high'
                    })
                
        except Exception as e:
            self.logger.error(f"Erreur lors de la détection par seuils: {e}")
        
        return anomalies
    
    def _detect_pattern_anomalies(self, data):
        """Détecte les anomalies basées sur les patterns"""
        anomalies = []
        
        try:
            df = pd.DataFrame(data)
            if df.empty:
                return anomalies
            
            # Détection de scans de ports
            port_scan_anomalies = self._detect_port_scan(df)
            anomalies.extend(port_scan_anomalies)
            
            # Détection d'attaques DDoS
            ddos_anomalies = self._detect_ddos(df)
            anomalies.extend(ddos_anomalies)
            
            # Détection d'exfiltration de données
            exfiltration_anomalies = self._detect_data_exfiltration(df)
            anomalies.extend(exfiltration_anomalies)
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la détection de patterns: {e}")
        
        return anomalies
    
    def _detect_port_scan(self, df):
        """Détecte les scans de ports"""
        anomalies = []
        
        try:
            # Grouper par IP source et compter les ports uniques
            port_counts = df.groupby('src_ip')['dst_port'].nunique()
            
            for ip, port_count in port_counts.items():
                if port_count > self.suspicious_patterns['port_scan']['threshold']:
                    anomalies.append({
                        'type': 'port_scan',
                        'ip': ip,
                        'port_count': port_count,
                        'threshold': self.suspicious_patterns['port_scan']['threshold'],
                        'severity': 'high',
                        'description': f'Port scan detected from {ip}'
                    })
                    
        except Exception as e:
            self.logger.error(f"Erreur lors de la détection de scans de ports: {e}")
        
        return anomalies
    
    def _detect_ddos(self, df):
        """Détecte les attaques DDoS"""
        anomalies = []
        
        try:
            # Compter les paquets par IP source
            packet_counts = df['src_ip'].value_counts()
            
            for ip, count in packet_counts.items():
                if count > self.suspicious_patterns['ddos_attack']['threshold']:
                    anomalies.append({
                        'type': 'ddos_attack',
                        'ip': ip,
                        'packet_count': count,
                        'threshold': self.suspicious_patterns['ddos_attack']['threshold'],
                        'severity': 'critical',
                        'description': f'Potential DDoS attack from {ip}'
                    })
                    
        except Exception as e:
            self.logger.error(f"Erreur lors de la détection DDoS: {e}")
        
        return anomalies
    
    def _detect_data_exfiltration(self, df):
        """Détecte l'exfiltration de données"""
        anomalies = []
        
        try:
            # Calculer le volume de données par IP
            data_volumes = df.groupby('src_ip')['size'].sum()
            
            for ip, volume in data_volumes.items():
                if volume > self.suspicious_patterns['data_exfiltration']['threshold']:
                    anomalies.append({
                        'type': 'data_exfiltration',
                        'ip': ip,
                        'data_volume': volume,
                        'threshold': self.suspicious_patterns['data_exfiltration']['threshold'],
                        'severity': 'high',
                        'description': f'Potential data exfiltration from {ip}'
                    })
                    
        except Exception as e:
            self.logger.error(f"Erreur lors de la détection d'exfiltration: {e}")
        
        return anomalies
    
    def _detect_ml_anomalies(self, data):
        """Détecte les anomalies avec le modèle ML"""
        anomalies = []
        
        try:
            if not self.is_trained:
                return anomalies
            
            df = pd.DataFrame(data)
            if df.empty:
                return anomalies
            
            # Calcul des caractéristiques pour les données récentes
            aggregated_features = self._calculate_aggregated_features(df)
            
            if len(aggregated_features) == 0:
                return anomalies
            
            # Normalisation
            feature_matrix = self.scaler.transform(aggregated_features)
            
            # Prédiction des anomalies
            anomaly_scores = self.isolation_forest.decision_function(feature_matrix)
            anomaly_predictions = self.isolation_forest.predict(feature_matrix)
            
            # Identification des anomalies
            for i, (score, prediction) in enumerate(zip(anomaly_scores, anomaly_predictions)):
                if prediction == -1:  # Anomalie détectée
                    anomalies.append({
                        'type': 'ml_anomaly',
                        'anomaly_score': score,
                        'severity': 'medium' if score > -0.5 else 'high',
                        'description': f'ML-based anomaly detected (score: {score:.3f})'
                    })
                    
        except Exception as e:
            self.logger.error(f"Erreur lors de la détection ML: {e}")
        
        return anomalies
    
    def get_anomaly_statistics(self):
        """Retourne les statistiques de détection d'anomalies"""
        return {
            'is_trained': self.is_trained,
            'historical_data_count': len(self.historical_data),
            'anomaly_thresholds': self.anomaly_thresholds,
            'suspicious_patterns': self.suspicious_patterns
        }
