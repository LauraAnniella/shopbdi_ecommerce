document.addEventListener('DOMContentLoaded', function() {

            // ===== SIDEBAR TOGGLE =====
            const sidebarToggle = document.getElementById('sidebarToggle');
            const sidebar = document.getElementById('sidebar');

            sidebarToggle.addEventListener('click', function() {
                sidebar.classList.toggle('open');
            });

            document.addEventListener('click', function(e) {
                if (window.innerWidth <= 992) {
                    if (!sidebar.contains(e.target) && !sidebarToggle.contains(e.target)) {
                        sidebar.classList.remove('open');
                    }
                }
            });

            // ===== NOTIFICATIONS TOGGLE =====
            const notifToggle = document.getElementById('notifToggle');
            const notifDropdown = document.getElementById('notifDropdown');

            notifToggle.addEventListener('click', function(e) {
                e.stopPropagation();
                notifDropdown.classList.toggle('show');
            });

            document.addEventListener('click', function(e) {
                if (!notifToggle.contains(e.target) && !notifDropdown.contains(e.target)) {
                    notifDropdown.classList.remove('show');
                }
            });

            // ===== THEME TOGGLE =====
            const themeToggle = document.getElementById('themeToggle');
            const themeIcon = document.getElementById('themeIcon');
            let isDark = true;

            themeToggle.addEventListener('click', function() {
                isDark = !isDark;
                document.body.classList.toggle('light-mode', !isDark);
                themeIcon.className = isDark ? 'fas fa-moon' : 'fas fa-sun';
                
                // Mettre à jour les couleurs des graphiques
                updateChartColors();
            });

            // ===== CHART.JS - VENTES MENSUELLES =====
            const ctx1 = document.getElementById('salesChart').getContext('2d');
            let salesChart = new Chart(ctx1, {
                type: 'bar',
                data: {
                    labels: ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Juin', 'Juil', 'Août', 'Sep', 'Oct', 'Nov', 'Déc'],
                    datasets: [{
                        label: 'Ventes (€)',
                        data: [3200, 4100, 3800, 5200, 4800, 6100, 5600, 7000, 6500, 7800, 7200, 8295],
                        backgroundColor: 'rgba(102, 126, 234, 0.5)',
                        borderColor: '#667eea',
                        borderWidth: 2,
                        borderRadius: 6
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    return '€' + context.parsed.y.toLocaleString();
                                }
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(255,255,255,0.03)' },
                            ticks: {
                                color: 'rgba(255,255,255,0.15)',
                                callback: function(value) { return '€' + value; }
                            }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { color: 'rgba(255,255,255,0.15)' }
                        }
                    }
                }
            });

            // ===== CHART.JS - CATÉGORIES =====
            const ctx2 = document.getElementById('categoryChart').getContext('2d');
            let categoryChart = new Chart(ctx2, {
                type: 'doughnut',
                data: {
                    labels: ['Électronique', 'Vêtements', 'Maison', 'Livres', 'Accessoires'],
                    datasets: [{
                        data: [42, 25, 18, 9, 6],
                        backgroundColor: ['#667eea', '#34d399', '#a78bfa', '#fbbf24', '#f87171'],
                        borderColor: '#0b0b1e',
                        borderWidth: 3
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                color: 'rgba(255,255,255,0.3)',
                                font: { size: 10, family: 'Inter' },
                                padding: 10,
                                usePointStyle: true,
                                pointStyle: 'circle'
                            }
                        }
                    },
                    cutout: '70%'
                }
            });

            // ===== CHART.JS - STOCK =====
            const ctx3 = document.getElementById('stockChart').getContext('2d');
            let stockChart = new Chart(ctx3, {
                type: 'line',
                data: {
                    labels: ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Juin'],
                    datasets: [
                        {
                            label: 'iPhone 15 Pro',
                            data: [52, 50, 48, 46, 45, 45],
                            borderColor: '#667eea',
                            backgroundColor: 'rgba(102, 126, 234, 0.1)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3
                        },
                        {
                            label: 'MacBook Air M3',
                            data: [20, 18, 16, 15, 13, 12],
                            borderColor: '#34d399',
                            backgroundColor: 'rgba(16, 185, 129, 0.1)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3
                        },
                        {
                            label: 'Casque Sony',
                            data: [15, 14, 12, 10, 9, 8],
                            borderColor: '#f87171',
                            backgroundColor: 'rgba(239, 68, 68, 0.1)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                color: 'rgba(255,255,255,0.3)',
                                font: { size: 9, family: 'Inter' },
                                padding: 8,
                                usePointStyle: true,
                                pointStyle: 'circle'
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(255,255,255,0.03)' },
                            ticks: { color: 'rgba(255,255,255,0.15)' }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { color: 'rgba(255,255,255,0.15)' }
                        }
                    }
                }
            });

            // ===== MISE À JOUR DES COULEURS DES GRAPHIQUES =====
            function updateChartColors() {
                const isLight = document.body.classList.contains('light-mode');
                const gridColor = isLight ? 'rgba(0,0,0,0.04)' : 'rgba(255,255,255,0.03)';
                const textColor = isLight ? 'rgba(0,0,0,0.15)' : 'rgba(255,255,255,0.15)';
                const labelColor = isLight ? 'rgba(0,0,0,0.3)' : 'rgba(255,255,255,0.3)';

                // Mettre à jour salesChart
                salesChart.options.scales.y.grid.color = gridColor;
                salesChart.options.scales.y.ticks.color = textColor;
                salesChart.options.scales.x.ticks.color = textColor;
                salesChart.update();

                // Mettre à jour categoryChart
                categoryChart.options.plugins.legend.labels.color = labelColor;
                categoryChart.update();

                // Mettre à jour stockChart
                stockChart.options.scales.y.grid.color = gridColor;
                stockChart.options.scales.y.ticks.color = textColor;
                stockChart.options.scales.x.ticks.color = textColor;
                stockChart.options.plugins.legend.labels.color = labelColor;
                stockChart.update();
            }

            // ===== ANIMATIONS =====
            const observerOptions = {
                threshold: 0.1,
                rootMargin: '0px 0px -50px 0px'
            };

            const observer = new IntersectionObserver(function(entries) {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        entry.target.style.opacity = '1';
                        entry.target.style.transform = 'translateY(0)';
                    }
                });
            }, observerOptions);

            document.querySelectorAll('.stat-card, .chart-card, .table-card').forEach(el => {
                el.style.opacity = '0';
                el.style.transform = 'translateY(20px)';
                el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
                observer.observe(el);
            });

            setTimeout(() => {
                document.querySelectorAll('.stat-card, .chart-card, .table-card').forEach(el => {
                    const rect = el.getBoundingClientRect();
                    if (rect.top < window.innerHeight) {
                        el.style.opacity = '1';
                        el.style.transform = 'translateY(0)';
                    }
                });
            }, 200);

            // ===== NAVIGATION =====
            document.querySelectorAll('.nav-menu a').forEach(link => {
                link.addEventListener('click', function(e) {
                    e.preventDefault();
                    const target = this.getAttribute('href');
                    if (target && target.startsWith('#')) {
                        const element = document.querySelector(target);
                        if (element) {
                            element.scrollIntoView({ behavior: 'smooth', block: 'start' });
                        }
                    }
                    document.querySelectorAll('.nav-menu a').forEach(l => l.classList.remove('active'));
                    this.classList.add('active');
                    if (window.innerWidth <= 992) {
                        sidebar.classList.remove('open');
                    }
                });
            });

            // ===== ACTIONS DES BOUTONS =====
            document.querySelectorAll('.btn-action.add, .btn-action.edit').forEach(btn => {
                btn.addEventListener('click', function(e) {
                    e.stopPropagation();
                    const action = this.classList.contains('add') ? 'Ajouter' : 'Modifier';
                    const table = this.closest('.table-card').querySelector('h6').textContent.trim();
                    alert(`Action: ${action} - ${table}`);
                });
            });

            // ===== DÉCONNEXION =====
            document.getElementById('logoutBtn').addEventListener('click', function(e) {
                e.preventDefault();
                if (confirm('Êtes-vous sûr de vouloir vous déconnecter ?')) {
                    alert('Déconnexion en cours...');
                    // Redirection vers la page de connexion
                    window.location.href = '#';
                }
            });

            // ===== NOTIFICATION DE BIENVENUE =====
            setTimeout(() => {
                const notif = document.querySelector('.notification-item');
                if (notif) {
                    notif.style.background = 'rgba(102,126,234,0.05)';
                    setTimeout(() => {
                        notif.style.background = 'transparent';
                    }, 3000);
                }
            }, 500);

        });