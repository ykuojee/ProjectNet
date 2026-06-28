"""
Module de surveillance réseau
Capture et analyse des paquets réseau en temps réel
"""

import threading
import time
import logging
from collections import defaultdict, deque
from datetime import datetime
import json
import psutil
import socket
from scapy.all import *
from scapy.layers.inet import IP, TCP, UDP, ICMP
from scapy.layers.l2 import Ether

class NetworkMonitor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.is_monitoring = False
        self.monitor_thread = None
        
        # Statistiques réseau
        self.network_stats = {
            'total_packets': 0,
            'total_bytes': 0,
            'packets_per_second': deque(maxlen=60),
            'bytes_per_second': deque(maxlen=60),
            'protocol_counts': defaultdict(int),
            'top_talkers': defaultdict(int),
            'connection_attempts': defaultdict(int),
            'suspicious_activities': []
        }
        
        # Configuration
        self.interface = self._get_default_interface()
        self.packet_buffer = deque(maxlen=1000)
        
    def _get_default_interface(self):
        """Détermine l'interface réseau par défaut"""
        try:
            # Obtenir l'interface avec le plus de trafic
            interfaces = psutil.net_io_counters(pernic=True)
            default_interface = max(interfaces.keys(), key=lambda x: interfaces[x].bytes_sent + interfaces[x].bytes_recv)
            return default_interface
        except Exception as e:
            self.logger.error(f"Erreur lors de la détection de l'interface: {e}")
            return "eth0"  # Interface par défaut
    
    def start_monitoring(self):
        """Démarre la surveillance réseau"""
        if not self.is_monitoring:
            self.is_monitoring = True
            self.monitor_thread = threading.Thread(target=self._monitor_network)
            self.monitor_thread.daemon = True
            self.monitor_thread.start()
            self.logger.info(f"Surveillance réseau démarrée sur l'interface {self.interface}")
    
    def stop_monitoring(self):
        """Arrête la surveillance réseau"""
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
        self.logger.info("Surveillance réseau arrêtée")
    
    def _monitor_network(self):
        """Thread principal de surveillance réseau"""
        try:
            # Utilisation de sniff pour capturer les paquets
            sniff(iface=self.interface, prn=self._process_packet, store=0)
        except Exception as e:
            self.logger.error(f"Erreur lors de la capture de paquets: {e}")
    
    def _process_packet(self, packet):
        """Traite chaque paquet capturé"""
        if not self.is_monitoring:
            return
            
        try:
            # Extraction des informations de base
            packet_info = self._extract_packet_info(packet)
            
            # Mise à jour des statistiques
            self._update_statistics(packet_info)
            
            # Ajout au buffer pour analyse
            self.packet_buffer.append(packet_info)
            
            # Détection d'activités suspectes
            self._detect_suspicious_activity(packet_info)
            
        except Exception as e:
            self.logger.error(f"Erreur lors du traitement du paquet: {e}")
    
    def _extract_packet_info(self, packet):
        """Extrait les informations importantes d'un paquet"""
        packet_info = {
            'timestamp': datetime.now().isoformat(),
            'size': len(packet),
            'protocol': 'Unknown',
            'src_ip': None,
            'dst_ip': None,
            'src_port': None,
            'dst_port': None,
            'flags': None,
            'payload_size': 0
        }
        
        try:
            # Couche IP
            if packet.haslayer(IP):
                ip_layer = packet[IP]
                packet_info['src_ip'] = ip_layer.src
                packet_info['dst_ip'] = ip_layer.dst
                packet_info['protocol'] = ip_layer.proto
                
                # Couche TCP
                if packet.haslayer(TCP):
                    tcp_layer = packet[TCP]
                    packet_info['src_port'] = tcp_layer.sport
                    packet_info['dst_port'] = tcp_layer.dport
                    packet_info['flags'] = tcp_layer.flags
                    packet_info['payload_size'] = len(tcp_layer.payload)
                
                # Couche UDP
                elif packet.haslayer(UDP):
                    udp_layer = packet[UDP]
                    packet_info['src_port'] = udp_layer.sport
                    packet_info['dst_port'] = udp_layer.dport
                    packet_info['payload_size'] = len(udp_layer.payload)
                
                # Couche ICMP
                elif packet.haslayer(ICMP):
                    packet_info['payload_size'] = len(packet[ICMP].payload)
                    
        except Exception as e:
            self.logger.error(f"Erreur lors de l'extraction des informations: {e}")
        
        return packet_info
    
    def _update_statistics(self, packet_info):
        """Met à jour les statistiques réseau"""
        self.network_stats['total_packets'] += 1
        self.network_stats['total_bytes'] += packet_info['size']
        
        # Comptage des protocoles
        protocol_name = self._get_protocol_name(packet_info['protocol'])
        self.network_stats['protocol_counts'][protocol_name] += 1
        
        # Top talkers (adresses IP les plus actives)
        if packet_info['src_ip']:
            self.network_stats['top_talkers'][packet_info['src_ip']] += 1
        if packet_info['dst_ip']:
            self.network_stats['top_talkers'][packet_info['dst_ip']] += 1
    
    def _get_protocol_name(self, protocol_num):
        """Convertit le numéro de protocole en nom"""
        protocol_map = {
            1: 'ICMP',
            6: 'TCP',
            17: 'UDP',
            47: 'GRE',
            50: 'ESP',
            51: 'AH'
        }
        return protocol_map.get(protocol_num, f'Protocol-{protocol_num}')
    
    def _detect_suspicious_activity(self, packet_info):
        """Détecte les activités suspectes basiques"""
        suspicious_indicators = []
        
        # Détection de scans de ports
        if packet_info['flags'] and packet_info['flags'] & 0x02:  # SYN flag
            self.network_stats['connection_attempts'][f"{packet_info['src_ip']}:{packet_info['dst_port']}"] += 1
        
        # Détection de trafic anormalement élevé
        if packet_info['size'] > 1500:  # Paquets très volumineux
            suspicious_indicators.append("Large packet size")
        
        # Détection de ports suspects
        suspicious_ports = [22, 23, 135, 139, 445, 1433, 3389]
        if packet_info['dst_port'] in suspicious_ports:
            suspicious_indicators.append(f"Suspicious port: {packet_info['dst_port']}")
        
        # Détection d'adresses IP privées dans le trafic externe
        if packet_info['src_ip'] and self._is_private_ip(packet_info['src_ip']):
            if packet_info['dst_ip'] and not self._is_private_ip(packet_info['dst_ip']):
                suspicious_indicators.append("Private IP accessing external network")
        
        # Enregistrement des activités suspectes
        if suspicious_indicators:
            suspicious_activity = {
                'timestamp': packet_info['timestamp'],
                'src_ip': packet_info['src_ip'],
                'dst_ip': packet_info['dst_ip'],
                'indicators': suspicious_indicators,
                'packet_size': packet_info['size']
            }
            self.network_stats['suspicious_activities'].append(suspicious_activity)
            
            # Garder seulement les 100 dernières activités suspectes
            if len(self.network_stats['suspicious_activities']) > 100:
                self.network_stats['suspicious_activities'] = self.network_stats['suspicious_activities'][-100:]
    
    def _is_private_ip(self, ip):
        """Vérifie si une IP est privée"""
        try:
            ip_obj = socket.inet_aton(ip)
            # Plages d'adresses privées
            private_ranges = [
                (socket.inet_aton('10.0.0.0'), socket.inet_aton('10.255.255.255')),
                (socket.inet_aton('172.16.0.0'), socket.inet_aton('172.31.255.255')),
                (socket.inet_aton('192.168.0.0'), socket.inet_aton('192.168.255.255'))
            ]
            
            for start, end in private_ranges:
                if start <= ip_obj <= end:
                    return True
            return False
        except:
            return False
    
    def get_network_statistics(self):
        """Retourne les statistiques réseau actuelles"""
        # Calcul des statistiques par seconde
        current_time = time.time()
        packets_per_second = len(self.packet_buffer) if self.packet_buffer else 0
        bytes_per_second = sum(p['size'] for p in self.packet_buffer) if self.packet_buffer else 0
        
        self.network_stats['packets_per_second'].append(packets_per_second)
        self.network_stats['bytes_per_second'].append(bytes_per_second)
        
        return {
            'total_packets': self.network_stats['total_packets'],
            'total_bytes': self.network_stats['total_bytes'],
            'packets_per_second': list(self.network_stats['packets_per_second']),
            'bytes_per_second': list(self.network_stats['bytes_per_second']),
            'protocol_counts': dict(self.network_stats['protocol_counts']),
            'top_talkers': dict(sorted(self.network_stats['top_talkers'].items(), 
                                     key=lambda x: x[1], reverse=True)[:10]),
            'suspicious_activities': self.network_stats['suspicious_activities'][-10:],
            'interface': self.interface,
            'is_monitoring': self.is_monitoring
        }
    
    def get_recent_packets(self, limit=50):
        """Retourne les paquets récents"""
        return list(self.packet_buffer)[-limit:]
