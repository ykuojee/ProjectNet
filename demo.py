#!/usr/bin/env python3
"""
Script de démonstration du système de surveillance réseau
Génère du trafic de test pour démontrer les capacités de détection
"""

import time
import random
import threading
import socket
import requests
from datetime import datetime
import logging

class TrafficGenerator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.is_running = False
        self.threads = []
        
    def start_demo(self):
        """Démarre la démonstration avec différents types de trafic"""
        self.logger.info("🚀 Démarrage de la démonstration du système de surveillance")
        
        # Trafic normal
        self.start_normal_traffic()
        time.sleep(10)
        
        # Scan de ports (simulation)
        self.start_port_scan()
        time.sleep(15)
        
        # Trafic DDoS (simulation)
        self.start_ddos_simulation()
        time.sleep(20)
        
        # Exfiltration de données (simulation)
        self.start_data_exfiltration()
        time.sleep(15)
        
        self.logger.info("✅ Démonstration terminée")
    
    def start_normal_traffic(self):
        """Génère du trafic réseau normal"""
        self.logger.info("📡 Génération de trafic normal...")
        
        def generate_normal():
            for _ in range(50):
                try:
                    # Requêtes HTTP normales
                    requests.get('http://httpbin.org/get', timeout=1)
                    time.sleep(random.uniform(0.1, 0.5))
                except:
                    pass
        
        thread = threading.Thread(target=generate_normal, daemon=True)
        thread.start()
        self.threads.append(thread)
    
    def start_port_scan(self):
        """Simule un scan de ports"""
        self.logger.info("🔍 Simulation d'un scan de ports...")
        
        def scan_ports():
            target_ip = "127.0.0.1"  # Localhost pour la démo
            ports_to_scan = list(range(20, 50))  # Scan de 30 ports
            
            for port in ports_to_scan:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(0.1)
                    result = sock.connect_ex((target_ip, port))
                    sock.close()
                    time.sleep(0.1)  # Délai entre les tentatives
                except:
                    pass
        
        thread = threading.Thread(target=scan_ports, daemon=True)
        thread.start()
        self.threads.append(thread)
    
    def start_ddos_simulation(self):
        """Simule une attaque DDoS"""
        self.logger.info("⚡ Simulation d'une attaque DDoS...")
        
        def ddos_attack():
            target_url = "http://httpbin.org/get"
            
            for _ in range(200):  # Beaucoup de requêtes rapides
                try:
                    requests.get(target_url, timeout=0.5)
                    time.sleep(0.01)  # Très court délai
                except:
                    pass
        
        # Lancer plusieurs threads pour simuler plusieurs sources
        for _ in range(5):
            thread = threading.Thread(target=ddos_attack, daemon=True)
            thread.start()
            self.threads.append(thread)
    
    def start_data_exfiltration(self):
        """Simule une exfiltration de données"""
        self.logger.info("📤 Simulation d'une exfiltration de données...")
        
        def exfiltrate_data():
            # Simuler l'envoi de gros volumes de données
            large_data = "X" * 10000  # 10KB de données
            
            for _ in range(100):
                try:
                    # Simuler l'envoi vers un serveur externe
                    requests.post('http://httpbin.org/post', 
                                data={'data': large_data}, 
                                timeout=2)
                    time.sleep(0.2)
                except:
                    pass
        
        thread = threading.Thread(target=exfiltrate_data, daemon=True)
        thread.start()
        self.threads.append(thread)

def main():
    """Fonction principale de démonstration"""
    print("🎯 Démonstration du Système de Surveillance Réseau")
    print("=" * 60)
    print("Ce script va générer différents types de trafic pour")
    print("démontrer les capacités de détection du système.")
    print("=" * 60)
    
    # Configuration du logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Vérifier que le système principal est en cours d'exécution
    try:
        response = requests.get('http://localhost:5000/api/network-stats', timeout=5)
        if response.status_code == 200:
            print("✅ Système de surveillance détecté et actif")
        else:
            print("⚠️ Système de surveillance détecté mais peut-être pas complètement actif")
    except requests.exceptions.RequestException:
        print("❌ Système de surveillance non détecté")
        print("💡 Assurez-vous que le système principal est en cours d'exécution:")
        print("   python start.py")
        return
    
    print("\n🚀 Démarrage de la démonstration dans 5 secondes...")
    print("💡 Surveillez l'interface web sur http://localhost:5000")
    print("💡 Appuyez sur Ctrl+C pour arrêter la démonstration")
    
    time.sleep(5)
    
    try:
        generator = TrafficGenerator()
        generator.start_demo()
        
        # Attendre que tous les threads se terminent
        for thread in generator.threads:
            thread.join(timeout=30)
            
    except KeyboardInterrupt:
        print("\n👋 Démonstration arrêtée par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur lors de la démonstration: {e}")
    
    print("\n📊 Consultez l'interface web pour voir les résultats de détection")
    print("🔍 Vérifiez les alertes et menaces détectées dans le dashboard")

if __name__ == "__main__":
    main()
