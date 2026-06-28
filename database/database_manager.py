"""
Gestionnaire de base de données
Gère le stockage et la récupération des données de surveillance
"""

import sqlite3
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any
import threading

class DatabaseManager:
    def __init__(self, db_path="database/network_monitoring.db"):
        self.logger = logging.getLogger(__name__)
        self.db_path = db_path
        self.lock = threading.Lock()
        
        # Initialisation de la base de données
        self._init_database()
    
    def _init_database(self):
        """Initialise la base de données et crée les tables"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Table des paquets réseau
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS network_packets (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        src_ip TEXT,
                        dst_ip TEXT,
                        src_port INTEGER,
                        dst_port INTEGER,
                        protocol TEXT,
                        packet_size INTEGER,
                        flags INTEGER,
                        payload_size INTEGER,
                        interface TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Table des anomalies détectées
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS anomalies (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        anomaly_type TEXT NOT NULL,
                        source_ip TEXT,
                        destination_ip TEXT,
                        anomaly_data TEXT,
                        severity TEXT,
                        confidence REAL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Table des menaces classifiées
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS threats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        threat_id TEXT UNIQUE NOT NULL,
                        timestamp TEXT NOT NULL,
                        category TEXT NOT NULL,
                        level TEXT NOT NULL,
                        confidence REAL NOT NULL,
                        source_ip TEXT,
                        indicators TEXT,
                        recommendations TEXT,
                        threat_data TEXT,
                        status TEXT DEFAULT 'active',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Table des alertes
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS alerts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        alert_id TEXT UNIQUE NOT NULL,
                        threat_id TEXT,
                        timestamp TEXT NOT NULL,
                        alert_type TEXT NOT NULL,
                        severity TEXT NOT NULL,
                        message TEXT NOT NULL,
                        source_ip TEXT,
                        destination_ip TEXT,
                        status TEXT DEFAULT 'new',
                        acknowledged_by TEXT,
                        acknowledged_at TIMESTAMP,
                        resolved_at TIMESTAMP,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (threat_id) REFERENCES threats (threat_id)
                    )
                ''')
                
                # Table des statistiques réseau
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS network_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        total_packets INTEGER,
                        total_bytes INTEGER,
                        packets_per_second REAL,
                        bytes_per_second REAL,
                        protocol_counts TEXT,
                        top_talkers TEXT,
                        suspicious_activities TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Table des configurations
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS configurations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        config_key TEXT UNIQUE NOT NULL,
                        config_value TEXT NOT NULL,
                        description TEXT,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Index pour améliorer les performances
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_packets_timestamp ON network_packets(timestamp)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_packets_src_ip ON network_packets(src_ip)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_packets_dst_ip ON network_packets(dst_ip)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_anomalies_timestamp ON anomalies(timestamp)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_threats_timestamp ON threats(timestamp)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_threats_level ON threats(level)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alerts(timestamp)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_status ON alerts(status)')
                
                conn.commit()
                conn.close()
                
                self.logger.info("Base de données initialisée avec succès")
                
        except Exception as e:
            self.logger.error(f"Erreur lors de l'initialisation de la base de données: {e}")
    
    def store_packet(self, packet_data: Dict[str, Any]) -> bool:
        """Stocke un paquet réseau dans la base de données"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO network_packets 
                    (timestamp, src_ip, dst_ip, src_port, dst_port, protocol, 
                     packet_size, flags, payload_size, interface)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    packet_data.get('timestamp'),
                    packet_data.get('src_ip'),
                    packet_data.get('dst_ip'),
                    packet_data.get('src_port'),
                    packet_data.get('dst_port'),
                    packet_data.get('protocol'),
                    packet_data.get('size'),
                    packet_data.get('flags'),
                    packet_data.get('payload_size'),
                    packet_data.get('interface', 'unknown')
                ))
                
                conn.commit()
                conn.close()
                return True
                
        except Exception as e:
            self.logger.error(f"Erreur lors du stockage du paquet: {e}")
            return False
    
    def store_anomaly(self, anomaly_data: Dict[str, Any]) -> bool:
        """Stocke une anomalie détectée"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO anomalies 
                    (timestamp, anomaly_type, source_ip, destination_ip, 
                     anomaly_data, severity, confidence)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    anomaly_data.get('timestamp'),
                    anomaly_data.get('type'),
                    anomaly_data.get('ip'),
                    anomaly_data.get('dst_ip'),
                    json.dumps(anomaly_data),
                    anomaly_data.get('severity', 'unknown'),
                    anomaly_data.get('confidence', 0.0)
                ))
                
                conn.commit()
                conn.close()
                return True
                
        except Exception as e:
            self.logger.error(f"Erreur lors du stockage de l'anomalie: {e}")
            return False
    
    def store_threat(self, threat_data: Dict[str, Any]) -> bool:
        """Stocke une menace classifiée"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT OR REPLACE INTO threats 
                    (threat_id, timestamp, category, level, confidence, source_ip, 
                     indicators, recommendations, threat_data)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    threat_data.get('threat_id'),
                    threat_data.get('timestamp'),
                    threat_data.get('category').value if hasattr(threat_data.get('category'), 'value') else threat_data.get('category'),
                    threat_data.get('level').value if hasattr(threat_data.get('level'), 'value') else threat_data.get('level'),
                    threat_data.get('confidence'),
                    threat_data.get('original_anomaly', {}).get('ip'),
                    json.dumps(threat_data.get('indicators', [])),
                    json.dumps(threat_data.get('recommendations', [])),
                    json.dumps(threat_data)
                ))
                
                conn.commit()
                conn.close()
                return True
                
        except Exception as e:
            self.logger.error(f"Erreur lors du stockage de la menace: {e}")
            return False
    
    def store_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Stocke une alerte générée"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO alerts 
                    (alert_id, threat_id, timestamp, alert_type, severity, 
                     message, source_ip, destination_ip)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    alert_data.get('alert_id'),
                    alert_data.get('threat_id'),
                    alert_data.get('timestamp'),
                    alert_data.get('alert_type'),
                    alert_data.get('severity'),
                    alert_data.get('message'),
                    alert_data.get('source_ip'),
                    alert_data.get('destination_ip')
                ))
                
                conn.commit()
                conn.close()
                return True
                
        except Exception as e:
            self.logger.error(f"Erreur lors du stockage de l'alerte: {e}")
            return False
    
    def store_network_stats(self, stats_data: Dict[str, Any]) -> bool:
        """Stocke les statistiques réseau"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO network_stats 
                    (timestamp, total_packets, total_bytes, packets_per_second, 
                     bytes_per_second, protocol_counts, top_talkers, suspicious_activities)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    datetime.now().isoformat(),
                    stats_data.get('total_packets'),
                    stats_data.get('total_bytes'),
                    stats_data.get('packets_per_second', [0])[-1] if stats_data.get('packets_per_second') else 0,
                    stats_data.get('bytes_per_second', [0])[-1] if stats_data.get('bytes_per_second') else 0,
                    json.dumps(stats_data.get('protocol_counts', {})),
                    json.dumps(stats_data.get('top_talkers', {})),
                    json.dumps(stats_data.get('suspicious_activities', []))
                ))
                
                conn.commit()
                conn.close()
                return True
                
        except Exception as e:
            self.logger.error(f"Erreur lors du stockage des statistiques: {e}")
            return False
    
    def get_recent_packets(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Récupère les paquets récents"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM network_packets 
                    ORDER BY created_at DESC 
                    LIMIT ?
                ''', (limit,))
                
                columns = [description[0] for description in cursor.description]
                packets = [dict(zip(columns, row)) for row in cursor.fetchall()]
                
                conn.close()
                return packets
                
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération des paquets: {e}")
            return []
    
    def get_recent_threats(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Récupère les menaces récentes"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM threats 
                    ORDER BY created_at DESC 
                    LIMIT ?
                ''', (limit,))
                
                columns = [description[0] for description in cursor.description]
                threats = []
                
                for row in cursor.fetchall():
                    threat = dict(zip(columns, row))
                    # Décoder les données JSON
                    threat['indicators'] = json.loads(threat['indicators']) if threat['indicators'] else []
                    threat['recommendations'] = json.loads(threat['recommendations']) if threat['recommendations'] else []
                    threat['threat_data'] = json.loads(threat['threat_data']) if threat['threat_data'] else {}
                    threats.append(threat)
                
                conn.close()
                return threats
                
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération des menaces: {e}")
            return []
    
    def get_recent_alerts(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Récupère les alertes récentes"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM alerts 
                    ORDER BY created_at DESC 
                    LIMIT ?
                ''', (limit,))
                
                columns = [description[0] for description in cursor.description]
                alerts = [dict(zip(columns, row)) for row in cursor.fetchall()]
                
                conn.close()
                return alerts
                
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération des alertes: {e}")
            return []
    
    def get_threats_by_level(self, level: str) -> List[Dict[str, Any]]:
        """Récupère les menaces filtrées par niveau"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM threats 
                    WHERE level = ? 
                    ORDER BY created_at DESC
                ''', (level,))
                
                columns = [description[0] for description in cursor.description]
                threats = []
                
                for row in cursor.fetchall():
                    threat = dict(zip(columns, row))
                    threat['indicators'] = json.loads(threat['indicators']) if threat['indicators'] else []
                    threat['recommendations'] = json.loads(threat['recommendations']) if threat['recommendations'] else []
                    threat['threat_data'] = json.loads(threat['threat_data']) if threat['threat_data'] else {}
                    threats.append(threat)
                
                conn.close()
                return threats
                
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération des menaces par niveau: {e}")
            return []
    
    def get_statistics(self, hours: int = 24) -> Dict[str, Any]:
        """Récupère les statistiques pour une période donnée"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Calcul de la date de début
                start_time = (datetime.now() - timedelta(hours=hours)).isoformat()
                
                # Statistiques des paquets
                cursor.execute('''
                    SELECT COUNT(*) as total_packets, 
                           SUM(packet_size) as total_bytes,
                           AVG(packet_size) as avg_packet_size
                    FROM network_packets 
                    WHERE timestamp >= ?
                ''', (start_time,))
                
                packet_stats = cursor.fetchone()
                
                # Statistiques des menaces
                cursor.execute('''
                    SELECT level, COUNT(*) as count
                    FROM threats 
                    WHERE timestamp >= ?
                    GROUP BY level
                ''', (start_time,))
                
                threat_stats = dict(cursor.fetchall())
                
                # Statistiques des alertes
                cursor.execute('''
                    SELECT status, COUNT(*) as count
                    FROM alerts 
                    WHERE timestamp >= ?
                    GROUP BY status
                ''', (start_time,))
                
                alert_stats = dict(cursor.fetchall())
                
                conn.close()
                
                return {
                    'packet_stats': {
                        'total_packets': packet_stats[0] or 0,
                        'total_bytes': packet_stats[1] or 0,
                        'avg_packet_size': packet_stats[2] or 0
                    },
                    'threat_stats': threat_stats,
                    'alert_stats': alert_stats,
                    'period_hours': hours
                }
                
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération des statistiques: {e}")
            return {}
    
    def cleanup_old_data(self, days: int = 30):
        """Nettoie les anciennes données"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
                
                # Suppression des anciens paquets
                cursor.execute('DELETE FROM network_packets WHERE timestamp < ?', (cutoff_date,))
                packets_deleted = cursor.rowcount
                
                # Suppression des anciennes anomalies
                cursor.execute('DELETE FROM anomalies WHERE timestamp < ?', (cutoff_date,))
                anomalies_deleted = cursor.rowcount
                
                # Suppression des anciennes statistiques
                cursor.execute('DELETE FROM network_stats WHERE timestamp < ?', (cutoff_date,))
                stats_deleted = cursor.rowcount
                
                conn.commit()
                conn.close()
                
                self.logger.info(f"Nettoyage effectué: {packets_deleted} paquets, {anomalies_deleted} anomalies, {stats_deleted} statistiques supprimés")
                
        except Exception as e:
            self.logger.error(f"Erreur lors du nettoyage: {e}")
    
    def get_database_info(self) -> Dict[str, Any]:
        """Retourne les informations sur la base de données"""
        try:
            with self.lock:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # Compter les enregistrements par table
                tables = ['network_packets', 'anomalies', 'threats', 'alerts', 'network_stats']
                counts = {}
                
                for table in tables:
                    cursor.execute(f'SELECT COUNT(*) FROM {table}')
                    counts[table] = cursor.fetchone()[0]
                
                # Taille de la base de données
                cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
                db_size = cursor.fetchone()[0]
                
                conn.close()
                
                return {
                    'record_counts': counts,
                    'database_size_bytes': db_size,
                    'database_path': self.db_path
                }
                
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération des informations: {e}")
            return {}
