# Configuration d'exemple pour le système de surveillance réseau
# Copiez ce fichier vers config/config_example.py et personnalisez selon vos besoins

# Configuration des alertes email
EMAIL_CONFIG = {
    'enabled': True,
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'username': 'votre.email@gmail.com',
    'password': 'votre_mot_de_passe_app',  # Utilisez un mot de passe d'application
    'recipients': [
        'admin@votre-entreprise.com',
        'security@votre-entreprise.com'
    ]
}

# Configuration des webhooks
WEBHOOK_CONFIG = {
    'enabled': True,
    'url': 'https://votre-serveur.com/webhook/security',
    'headers': {
        'Authorization': 'Bearer votre_token',
        'Content-Type': 'application/json'
    }
}

# Seuils personnalisés pour votre réseau
CUSTOM_THRESHOLDS = {
    'packets_per_minute': {'min': 1, 'max': 500},      # Ajustez selon votre trafic
    'bytes_per_minute': {'min': 100, 'max': 500000},   # Ajustez selon votre bande passante
    'unique_destinations': {'min': 1, 'max': 30},      # Ajustez selon votre réseau
    'unique_ports': {'min': 1, 'max': 15}             # Ajustez selon vos services
}

# Ports suspects spécifiques à votre environnement
SUSPICIOUS_PORTS = {
    22,    # SSH
    23,    # Telnet
    135,   # RPC
    139,   # NetBIOS
    445,   # SMB
    1433,  # SQL Server
    3389,  # RDP
    5900,  # VNC
    8080,  # HTTP alternatif
    8443   # HTTPS alternatif
}

# IPs à surveiller particulièrement
WATCHLIST_IPS = [
    '192.168.1.100',  # Serveur critique
    '10.0.0.50',      # Point d'accès
    # Ajoutez vos IPs importantes
]

# Configuration de l'interface web
WEB_INTERFACE_CONFIG = {
    'host': '0.0.0.0',        # Écouter sur toutes les interfaces
    'port': 5000,             # Port de l'interface web
    'debug': False,           # Mode production
    'secret_key': 'changez_cette_cle_secrete_en_production'
}

# Configuration de la base de données
DATABASE_CONFIG = {
    'path': 'database/network_monitoring.db',
    'cleanup_days': 30,       # Conserver 30 jours de données
    'backup_interval': 24,    # Sauvegarde toutes les 24h
    'max_size_mb': 1000       # Taille max de la DB
}

# Configuration des logs
LOGGING_CONFIG = {
    'level': 'INFO',          # DEBUG, INFO, WARNING, ERROR
    'max_file_size_mb': 10,   # Taille max des fichiers de log
    'backup_count': 5,        # Nombre de fichiers de sauvegarde
    'log_format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
}

# Configuration de performance
PERFORMANCE_CONFIG = {
    'max_threads': 10,        # Nombre max de threads
    'memory_limit_mb': 512,   # Limite mémoire
    'cpu_threshold': 80,      # Seuil d'alerte CPU (%)
    'disk_threshold': 90      # Seuil d'alerte disque (%)
}

# Règles de détection personnalisées
CUSTOM_DETECTION_RULES = {
    'off_hours_start': 22,    # Heure de début des heures creuses (22h)
    'off_hours_end': 6,       # Heure de fin des heures creuses (6h)
    'weekend_monitoring': True, # Surveillance renforcée le weekend
    'holiday_monitoring': True  # Surveillance renforcée les jours fériés
}

# Configuration des notifications
NOTIFICATION_CONFIG = {
    'immediate_levels': ['critical', 'high'],  # Niveaux pour notification immédiate
    'cooldown_periods': {
        'critical': 300,      # 5 minutes
        'high': 600,          # 10 minutes
        'medium': 1800,       # 30 minutes
        'low': 3600           # 1 heure
    },
    'max_alerts_per_hour': 50,  # Limite d'alertes par heure
    'escalation_enabled': True   # Escalade automatique
}

# Configuration de sécurité
SECURITY_CONFIG = {
    'enable_ip_geolocation': False,  # Géolocalisation des IPs
    'enable_dns_lookup': True,        # Résolution DNS
    'enable_mac_lookup': False,       # Recherche MAC
    'encrypt_sensitive_data': True,   # Chiffrement des données sensibles
    'max_packet_size': 65535,        # Taille max des paquets
    'rate_limit_per_minute': 10000    # Limite de taux
}



