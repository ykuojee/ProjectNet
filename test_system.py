#!/usr/bin/env python3
"""
Tests unitaires pour le système de surveillance réseau
Vérifie le bon fonctionnement des composants principaux
"""

import unittest
import sys
import os
import tempfile
import shutil
from datetime import datetime
import json

# Ajouter le répertoire racine au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class TestNetworkMonitor(unittest.TestCase):
    """Tests pour le module de surveillance réseau"""
    
    def setUp(self):
        from network_monitor.network_monitor import NetworkMonitor
        self.monitor = NetworkMonitor()
    
    def test_initialization(self):
        """Test l'initialisation du moniteur réseau"""
        self.assertIsNotNone(self.monitor)
        self.assertFalse(self.monitor.is_monitoring)
        self.assertEqual(len(self.monitor.network_stats['total_packets']), 0)
    
    def test_packet_info_extraction(self):
        """Test l'extraction d'informations de paquets"""
        # Simulation d'un paquet simple
        packet_data = {
            'timestamp': datetime.now().isoformat(),
            'size': 64,
            'src_ip': '192.168.1.1',
            'dst_ip': '192.168.1.2',
            'src_port': 12345,
            'dst_port': 80,
            'protocol': 6,  # TCP
            'flags': 2,     # SYN
            'payload_size': 0
        }
        
        stats = self.monitor.get_network_statistics()
        self.assertIsInstance(stats, dict)
        self.assertIn('total_packets', stats)
        self.assertIn('total_bytes', stats)

class TestAnomalyDetector(unittest.TestCase):
    """Tests pour le détecteur d'anomalies"""
    
    def setUp(self):
        from anomaly_detection.anomaly_detector import AnomalyDetector
        self.detector = AnomalyDetector()
    
    def test_initialization(self):
        """Test l'initialisation du détecteur"""
        self.assertIsNotNone(self.detector)
        self.assertFalse(self.detector.is_trained)
        self.assertEqual(len(self.detector.historical_data), 0)
    
    def test_feature_extraction(self):
        """Test l'extraction de caractéristiques"""
        packet_data = {
            'timestamp': datetime.now(),
            'packet_size': 1500,
            'src_ip': '192.168.1.1',
            'dst_ip': '192.168.1.2',
            'src_port': 12345,
            'dst_port': 80,
            'protocol': 6,
            'flags': 2
        }
        
        features = self.detector._extract_features(packet_data)
        self.assertIsNotNone(features)
        self.assertEqual(features['packet_size'], 1500)
        self.assertEqual(features['src_ip'], '192.168.1.1')
    
    def test_threshold_anomaly_detection(self):
        """Test la détection d'anomalies par seuils"""
        # Données avec anomalie (paquet très volumineux)
        data = [{
            'src_ip': '192.168.1.1',
            'size': 2000,  # Au-dessus du seuil normal
            'dst_ip': '192.168.1.2',
            'dst_port': 80,
            'protocol': 6
        }]
        
        anomalies = self.detector._detect_threshold_anomalies(data)
        self.assertIsInstance(anomalies, list)

class TestThreatClassifier(unittest.TestCase):
    """Tests pour le classificateur de menaces"""
    
    def setUp(self):
        from threat_classifier.threat_classifier import ThreatClassifier, ThreatLevel, ThreatCategory
        self.classifier = ThreatClassifier()
    
    def test_initialization(self):
        """Test l'initialisation du classificateur"""
        self.assertIsNotNone(self.classifier)
        self.assertEqual(len(self.classifier.classification_history), 0)
    
    def test_port_scan_classification(self):
        """Test la classification d'un scan de ports"""
        anomaly_data = {
            'type': 'port_scan',
            'ip': '192.168.1.100',
            'port_count': 25,
            'timestamp': datetime.now().isoformat()
        }
        
        classification = self.classifier.classify_threat(anomaly_data)
        self.assertIsNotNone(classification)
        self.assertEqual(classification['category'], ThreatCategory.PORT_SCAN)
        self.assertIn(classification['level'], [ThreatLevel.HIGH, ThreatLevel.CRITICAL])
    
    def test_ddos_classification(self):
        """Test la classification d'une attaque DDoS"""
        anomaly_data = {
            'type': 'ddos_attack',
            'ip': '192.168.1.200',
            'packet_count': 5000,
            'timestamp': datetime.now().isoformat()
        }
        
        classification = self.classifier.classify_threat(anomaly_data)
        self.assertIsNotNone(classification)
        self.assertEqual(classification['category'], ThreatCategory.DDOS)
        self.assertEqual(classification['level'], ThreatLevel.CRITICAL)

class TestDatabaseManager(unittest.TestCase):
    """Tests pour le gestionnaire de base de données"""
    
    def setUp(self):
        # Créer une base de données temporaire pour les tests
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        
        from database.database_manager import DatabaseManager
        self.db_manager = DatabaseManager(self.db_path)
    
    def tearDown(self):
        # Nettoyer la base de données temporaire
        shutil.rmtree(self.temp_dir)
    
    def test_database_initialization(self):
        """Test l'initialisation de la base de données"""
        self.assertIsNotNone(self.db_manager)
        self.assertTrue(os.path.exists(self.db_path))
    
    def test_packet_storage(self):
        """Test le stockage de paquets"""
        packet_data = {
            'timestamp': datetime.now().isoformat(),
            'src_ip': '192.168.1.1',
            'dst_ip': '192.168.1.2',
            'src_port': 12345,
            'dst_port': 80,
            'protocol': 'TCP',
            'size': 64,
            'flags': 2,
            'payload_size': 0,
            'interface': 'eth0'
        }
        
        result = self.db_manager.store_packet(packet_data)
        self.assertTrue(result)
    
    def test_threat_storage(self):
        """Test le stockage de menaces"""
        threat_data = {
            'threat_id': 'TEST_THREAT_001',
            'timestamp': datetime.now().isoformat(),
            'category': 'port_scan',
            'level': 'high',
            'confidence': 0.85,
            'source_ip': '192.168.1.100',
            'indicators': ['Multiple port access'],
            'recommendations': ['Block IP address'],
            'threat_data': {}
        }
        
        result = self.db_manager.store_threat(threat_data)
        self.assertTrue(result)

class TestAlertManager(unittest.TestCase):
    """Tests pour le gestionnaire d'alertes"""
    
    def setUp(self):
        from alerts.alert_manager import AlertManager
        self.alert_manager = AlertManager()
    
    def test_initialization(self):
        """Test l'initialisation du gestionnaire d'alertes"""
        self.assertIsNotNone(self.alert_manager)
        self.assertEqual(len(self.alert_manager.alert_history), 0)
    
    def test_threat_processing(self):
        """Test le traitement d'une menace"""
        threat_data = {
            'threat_id': 'TEST_THREAT_001',
            'timestamp': datetime.now().isoformat(),
            'category': 'port_scan',
            'level': 'high',
            'confidence': 0.85,
            'original_anomaly': {
                'ip': '192.168.1.100',
                'port_count': 25
            },
            'indicators': ['Multiple port access'],
            'recommendations': ['Block IP address']
        }
        
        alert = self.alert_manager.process_threat(threat_data)
        self.assertIsNotNone(alert)
        self.assertEqual(alert['severity'], 'high')
        self.assertEqual(alert['alert_type'], 'port_scan')

class TestConfiguration(unittest.TestCase):
    """Tests pour la configuration"""
    
    def test_config_initialization(self):
        """Test l'initialisation de la configuration"""
        from config.config import config
        self.assertIsNotNone(config)
        self.assertIsNotNone(config.NETWORK_INTERFACE)
        self.assertIsNotNone(config.WEB_CONFIG)
    
    def test_config_validation(self):
        """Test la validation de la configuration"""
        from config.config import config
        errors = config.validate_config()
        self.assertIsInstance(errors, list)

def run_tests():
    """Lance tous les tests"""
    print("🧪 Lancement des tests unitaires...")
    print("=" * 50)
    
    # Créer la suite de tests
    test_suite = unittest.TestSuite()
    
    # Ajouter les tests
    test_classes = [
        TestNetworkMonitor,
        TestAnomalyDetector,
        TestThreatClassifier,
        TestDatabaseManager,
        TestAlertManager,
        TestConfiguration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Exécuter les tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Afficher le résumé
    print("\n" + "=" * 50)
    if result.wasSuccessful():
        print("✅ Tous les tests sont passés!")
        return True
    else:
        print(f"❌ {len(result.failures)} test(s) ont échoué")
        print(f"❌ {len(result.errors)} erreur(s) détectée(s)")
        return False

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
