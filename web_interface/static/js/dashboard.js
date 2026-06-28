// JavaScript pour le dashboard de surveillance réseau

class NetworkDashboard {
    constructor() {
        this.socket = io();
        this.trafficChart = null;
        this.updateInterval = null;
        this.currentAlertId = null;
        
        this.init();
    }
    
    init() {
        this.setupSocketListeners();
        this.setupChart();
        this.startPeriodicUpdates();
        this.updateCurrentTime();
        
        // Mise à jour de l'heure toutes les secondes
        setInterval(() => this.updateCurrentTime(), 1000);
    }
    
    setupSocketListeners() {
        this.socket.on('connect', () => {
            console.log('Connecté au serveur');
            this.socket.emit('subscribe_to_updates');
            this.updateStatusIndicator(true);
        });
        
        this.socket.on('disconnect', () => {
            console.log('Déconnecté du serveur');
            this.updateStatusIndicator(false);
        });
        
        this.socket.on('network_update', (data) => {
            this.updateNetworkStats(data);
            this.updateTrafficChart(data);
            this.updateTopTalkers(data.top_talkers);
        });
        
        this.socket.on('new_threat', (data) => {
            this.showThreatNotification(data);
            this.refreshThreats();
        });
        
        this.socket.on('new_alert', (data) => {
            this.showAlertNotification(data);
            this.refreshAlerts();
        });
        
        this.socket.on('alert_acknowledged', (data) => {
            this.showToast('Alerte acquittée', 'success');
            this.refreshAlerts();
        });
        
        this.socket.on('alert_resolved', (data) => {
            this.showToast('Alerte résolue', 'success');
            this.refreshAlerts();
        });
    }
    
    setupChart() {
        const ctx = document.getElementById('trafficChart').getContext('2d');
        
        this.trafficChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Paquets/sec',
                    data: [],
                    borderColor: '#007bff',
                    backgroundColor: 'rgba(0, 123, 255, 0.1)',
                    tension: 0.4,
                    fill: true
                }, {
                    label: 'Bytes/sec',
                    data: [],
                    borderColor: '#28a745',
                    backgroundColor: 'rgba(40, 167, 69, 0.1)',
                    tension: 0.4,
                    fill: true,
                    yAxisID: 'y1'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                scales: {
                    x: {
                        display: true,
                        title: {
                            display: true,
                            text: 'Temps'
                        }
                    },
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        title: {
                            display: true,
                            text: 'Paquets/sec'
                        }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        title: {
                            display: true,
                            text: 'Bytes/sec'
                        },
                        grid: {
                            drawOnChartArea: false,
                        },
                    }
                },
                plugins: {
                    legend: {
                        display: true,
                        position: 'top'
                    }
                }
            }
        });
    }
    
    startPeriodicUpdates() {
        // Mise à jour initiale
        this.refreshAll();
        
        // Mise à jour périodique toutes les 10 secondes
        this.updateInterval = setInterval(() => {
            this.refreshAll();
        }, 10000);
    }
    
    async refreshAll() {
        await Promise.all([
            this.refreshNetworkStats(),
            this.refreshAlerts(),
            this.refreshThreats(),
            this.refreshPackets()
        ]);
    }
    
    async refreshNetworkStats() {
        try {
            const response = await fetch('/api/network-stats');
            const data = await response.json();
            this.updateNetworkStats(data);
        } catch (error) {
            console.error('Erreur lors de la récupération des stats réseau:', error);
        }
    }
    
    async refreshAlerts() {
        try {
            const response = await fetch('/api/alerts');
            const alerts = await response.json();
            this.updateAlertsDisplay(alerts);
        } catch (error) {
            console.error('Erreur lors de la récupération des alertes:', error);
        }
    }
    
    async refreshThreats() {
        try {
            const response = await fetch('/api/threats');
            const threats = await response.json();
            this.updateThreatsDisplay(threats);
        } catch (error) {
            console.error('Erreur lors de la récupération des menaces:', error);
        }
    }
    
    async refreshPackets() {
        try {
            const response = await fetch('/api/recent-packets?limit=50');
            const packets = await response.json();
            this.updatePacketsDisplay(packets);
        } catch (error) {
            console.error('Erreur lors de la récupération des paquets:', error);
        }
    }
    
    updateNetworkStats(data) {
        document.getElementById('total-packets').textContent = data.total_packets.toLocaleString();
        document.getElementById('packets-per-second').textContent = 
            data.packets_per_second[data.packets_per_second.length - 1] || 0;
    }
    
    updateTrafficChart(data) {
        const now = new Date().toLocaleTimeString();
        
        // Ajouter les nouvelles données
        this.trafficChart.data.labels.push(now);
        this.trafficChart.data.datasets[0].data.push(
            data.packets_per_second[data.packets_per_second.length - 1] || 0
        );
        this.trafficChart.data.datasets[1].data.push(
            data.bytes_per_second[data.bytes_per_second.length - 1] || 0
        );
        
        // Garder seulement les 20 derniers points
        if (this.trafficChart.data.labels.length > 20) {
            this.trafficChart.data.labels.shift();
            this.trafficChart.data.datasets[0].data.shift();
            this.trafficChart.data.datasets[1].data.shift();
        }
        
        this.trafficChart.update('none');
    }
    
    updateTopTalkers(topTalkers) {
        const container = document.getElementById('top-talkers');
        
        if (!topTalkers || Object.keys(topTalkers).length === 0) {
            container.innerHTML = '<div class="text-center text-muted">Aucune donnée</div>';
            return;
        }
        
        const sortedTalkers = Object.entries(topTalkers)
            .sort(([,a], [,b]) => b - a)
            .slice(0, 10);
        
        container.innerHTML = sortedTalkers.map(([ip, count]) => `
            <div class="talker-item">
                <span class="talker-ip">${ip}</span>
                <span class="talker-count">${count}</span>
            </div>
        `).join('');
    }
    
    updateAlertsDisplay(alerts) {
        const container = document.getElementById('recent-alerts');
        
        if (!alerts || alerts.length === 0) {
            container.innerHTML = '<div class="text-center text-muted">Aucune alerte</div>';
            return;
        }
        
        // Compter les alertes actives
        const activeAlerts = alerts.filter(alert => alert.status === 'new').length;
        document.getElementById('active-alerts').textContent = activeAlerts;
        
        container.innerHTML = alerts.slice(0, 10).map(alert => `
            <div class="alert-item alert-${alert.severity}" onclick="showAlertDetails('${alert.alert_id}')">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <strong>${this.getSeverityIcon(alert.severity)} ${alert.alert_type}</strong>
                        <br>
                        <small class="text-muted">${alert.source_ip}</small>
                    </div>
                    <div class="text-end">
                        <span class="badge status-badge status-${alert.status}">${alert.status}</span>
                        <br>
                        <small class="text-muted">${this.formatTime(alert.timestamp)}</small>
                    </div>
                </div>
            </div>
        `).join('');
    }
    
    updateThreatsDisplay(threats) {
        const container = document.getElementById('recent-threats');
        
        if (!threats || threats.length === 0) {
            container.innerHTML = '<div class="text-center text-muted">Aucune menace</div>';
            return;
        }
        
        // Compter le total des menaces
        document.getElementById('total-threats').textContent = threats.length;
        
        container.innerHTML = threats.slice(0, 10).map(threat => `
            <div class="threat-item threat-${threat.level}">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <strong>${this.getThreatIcon(threat.category)} ${threat.category}</strong>
                        <br>
                        <small class="text-muted">${threat.original_anomaly?.ip || 'N/A'}</small>
                    </div>
                    <div class="text-end">
                        <span class="badge bg-${this.getSeverityColor(threat.level)}">${threat.level}</span>
                        <br>
                        <small class="text-muted">${this.formatTime(threat.timestamp)}</small>
                    </div>
                </div>
            </div>
        `).join('');
    }
    
    updatePacketsDisplay(packets) {
        const tbody = document.getElementById('packets-table');
        
        if (!packets || packets.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="text-center text-muted">Aucun paquet</td></tr>';
            return;
        }
        
        tbody.innerHTML = packets.map(packet => `
            <tr class="${this.getPacketRowClass(packet)}">
                <td>${this.formatTime(packet.timestamp)}</td>
                <td><code>${packet.src_ip || 'N/A'}</code></td>
                <td><code>${packet.dst_ip || 'N/A'}</code></td>
                <td>${packet.dst_port || 'N/A'}</td>
                <td><span class="badge protocol-badge protocol-${this.getProtocolClass(packet.protocol)}">${this.getProtocolName(packet.protocol)}</span></td>
                <td>${packet.packet_size || 0}</td>
                <td><span class="badge bg-secondary">Normal</span></td>
            </tr>
        `).join('');
    }
    
    updateStatusIndicator(isConnected) {
        const indicator = document.getElementById('status-indicator');
        if (isConnected) {
            indicator.className = 'badge bg-success me-2';
            indicator.innerHTML = '<i class="fas fa-circle"></i> Actif';
        } else {
            indicator.className = 'badge bg-danger me-2';
            indicator.innerHTML = '<i class="fas fa-circle"></i> Inactif';
        }
    }
    
    updateCurrentTime() {
        const now = new Date();
        document.getElementById('current-time').textContent = now.toLocaleString('fr-FR');
    }
    
    showAlertNotification(alert) {
        this.showToast(`Nouvelle alerte: ${alert.alert_type}`, 'warning');
    }
    
    showThreatNotification(threat) {
        this.showToast(`Nouvelle menace: ${threat.category}`, 'danger');
    }
    
    showToast(message, type = 'info') {
        // Créer un toast Bootstrap
        const toastContainer = document.getElementById('toast-container') || this.createToastContainer();
        
        const toastId = 'toast-' + Date.now();
        const toastHtml = `
            <div id="${toastId}" class="toast align-items-center text-white bg-${type} border-0" role="alert">
                <div class="d-flex">
                    <div class="toast-body">${message}</div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;
        
        toastContainer.insertAdjacentHTML('beforeend', toastHtml);
        
        const toastElement = document.getElementById(toastId);
        const toast = new bootstrap.Toast(toastElement);
        toast.show();
        
        // Supprimer l'élément après fermeture
        toastElement.addEventListener('hidden.bs.toast', () => {
            toastElement.remove();
        });
    }
    
    createToastContainer() {
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        container.style.zIndex = '9999';
        document.body.appendChild(container);
        return container;
    }
    
    // Fonctions utilitaires
    getSeverityIcon(severity) {
        const icons = {
            'critical': '🔴',
            'high': '🟠',
            'medium': '🟡',
            'low': '🔵'
        };
        return icons[severity] || '⚪';
    }
    
    getThreatIcon(category) {
        const icons = {
            'port_scan': '🔍',
            'ddos': '⚡',
            'data_exfiltration': '📤',
            'brute_force': '🔨',
            'suspicious_traffic': '⚠️',
            'unknown': '❓'
        };
        return icons[category] || '❓';
    }
    
    getSeverityColor(level) {
        const colors = {
            'critical': 'danger',
            'high': 'warning',
            'medium': 'info',
            'low': 'secondary'
        };
        return colors[level] || 'secondary';
    }
    
    getProtocolName(protocol) {
        const names = {
            1: 'ICMP',
            6: 'TCP',
            17: 'UDP',
            47: 'GRE',
            50: 'ESP',
            51: 'AH'
        };
        return names[protocol] || `Protocol-${protocol}`;
    }
    
    getProtocolClass(protocol) {
        const classes = {
            1: 'icmp',
            6: 'tcp',
            17: 'udp'
        };
        return classes[protocol] || 'other';
    }
    
    getPacketRowClass(packet) {
        // Logique pour déterminer la classe CSS basée sur les caractéristiques du paquet
        if (packet.size > 1500) return 'packet-suspicious';
        if (packet.dst_port && [22, 23, 135, 139, 445, 1433, 3389].includes(packet.dst_port)) {
            return 'packet-suspicious';
        }
        return '';
    }
    
    formatTime(timestamp) {
        const date = new Date(timestamp);
        return date.toLocaleString('fr-FR', {
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        });
    }
}

// Fonctions globales pour les boutons
function refreshAlerts() {
    dashboard.refreshAlerts();
}

function refreshThreats() {
    dashboard.refreshThreats();
}

function refreshPackets() {
    dashboard.refreshPackets();
}

function showAlertDetails(alertId) {
    dashboard.currentAlertId = alertId;
    // Récupérer les détails de l'alerte et afficher dans le modal
    fetch(`/api/alerts`)
        .then(response => response.json())
        .then(alerts => {
            const alert = alerts.find(a => a.alert_id === alertId);
            if (alert) {
                document.getElementById('alert-details').innerHTML = `
                    <div class="alert alert-${alert.severity}">
                        <h6><strong>Type:</strong> ${alert.alert_type}</h6>
                        <h6><strong>Niveau:</strong> ${alert.severity}</h6>
                        <h6><strong>Source IP:</strong> ${alert.source_ip}</h6>
                        <h6><strong>Timestamp:</strong> ${dashboard.formatTime(alert.timestamp)}</h6>
                        <hr>
                        <h6><strong>Message:</strong></h6>
                        <div>${alert.message}</div>
                    </div>
                `;
                new bootstrap.Modal(document.getElementById('alertModal')).show();
            }
        });
}

function acknowledgeAlert() {
    if (dashboard.currentAlertId) {
        fetch(`/api/alert/${dashboard.currentAlertId}/acknowledge`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                acknowledged_by: 'user'
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                bootstrap.Modal.getInstance(document.getElementById('alertModal')).hide();
                dashboard.showToast('Alerte acquittée', 'success');
            }
        });
    }
}

function resolveAlert() {
    if (dashboard.currentAlertId) {
        fetch(`/api/alert/${dashboard.currentAlertId}/resolve`, {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                bootstrap.Modal.getInstance(document.getElementById('alertModal')).hide();
                dashboard.showToast('Alerte résolue', 'success');
            }
        });
    }
}

function togglePacketFilter() {
    // Fonctionnalité de filtrage des paquets (à implémenter)
    dashboard.showToast('Fonctionnalité de filtrage à venir', 'info');
}

// Initialisation du dashboard
let dashboard;
document.addEventListener('DOMContentLoaded', () => {
    dashboard = new NetworkDashboard();
});
