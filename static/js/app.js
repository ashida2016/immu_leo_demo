/**
 * ImmunoFit – Client-Side JavaScript
 * Handles navigation, charts, and interactivity.
 */

// ── Mobile Nav Toggle ────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    const toggle = document.getElementById('navbar-toggle');
    const nav = document.getElementById('navbar-nav');

    if (toggle && nav) {
        toggle.addEventListener('click', () => {
            nav.classList.toggle('show');
        });
    }

    // Mobile dropdown toggle
    document.querySelectorAll('.nav-item.has-dropdown > .nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            if (window.innerWidth <= 768) {
                e.preventDefault();
                const item = link.parentElement;
                item.classList.toggle('open');
            }
        });
    });

    // Patient selector auto-submit
    const patientSelect = document.getElementById('patient-select');
    if (patientSelect) {
        patientSelect.addEventListener('change', () => {
            const form = patientSelect.closest('form');
            if (form) form.submit();
        });
    }

    // Demo account click-to-fill
    document.querySelectorAll('.demo-row').forEach(row => {
        row.addEventListener('click', () => {
            const user = row.dataset.user;
            const pass = row.dataset.pass;
            const uInput = document.getElementById('username');
            const pInput = document.getElementById('password');
            if (uInput && pInput) {
                uInput.value = user;
                pInput.value = pass;
            }
        });
    });

    // Flash message auto-dismiss
    document.querySelectorAll('.flash-msg').forEach(msg => {
        setTimeout(() => {
            msg.style.opacity = '0';
            msg.style.transform = 'translateX(100%)';
            setTimeout(() => msg.remove(), 300);
        }, 4000);
    });

    // Animate stat values on scroll
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('.stat-card, .card').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
        observer.observe(el);
    });

    // Make elements visible when observed
    const style = document.createElement('style');
    style.textContent = '.visible { opacity: 1 !important; transform: translateY(0) !important; }';
    document.head.appendChild(style);
});


// ── Chart Initialization ─────────────────────────────────

// Common Chart.js defaults
function setChartDefaults() {
    if (typeof Chart === 'undefined') return;

    Chart.defaults.color = '#94a3b8';
    Chart.defaults.borderColor = 'rgba(255,255,255,0.06)';
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.font.size = 12;
    Chart.defaults.plugins.legend.labels.usePointStyle = true;
    Chart.defaults.plugins.legend.labels.padding = 16;
    Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(17,24,39,0.95)';
    Chart.defaults.plugins.tooltip.borderColor = 'rgba(255,255,255,0.1)';
    Chart.defaults.plugins.tooltip.borderWidth = 1;
    Chart.defaults.plugins.tooltip.cornerRadius = 8;
    Chart.defaults.plugins.tooltip.padding = 12;
}

/**
 * Build a clinical trends chart (lymphocytes, NLR, CRP over time)
 */
function initClinicalChart(canvasId, apiUrl) {
    setChartDefaults();
    fetch(apiUrl)
        .then(r => r.json())
        .then(data => {
            const ctx = document.getElementById(canvasId);
            if (!ctx) return;

            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.dates,
                    datasets: [
                        {
                            label: 'Lymphocytes (×10⁹/L)',
                            data: data.lymphocytes,
                            borderColor: '#6366f1',
                            backgroundColor: 'rgba(99,102,241,0.1)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 4,
                            pointHoverRadius: 6,
                        },
                        {
                            label: 'NLR',
                            data: data.nlr,
                            borderColor: '#f59e0b',
                            backgroundColor: 'rgba(245,158,11,0.1)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 4,
                            pointHoverRadius: 6,
                        },
                        {
                            label: 'CRP (mg/L)',
                            data: data.crp,
                            borderColor: '#ef4444',
                            backgroundColor: 'rgba(239,68,68,0.1)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 4,
                            pointHoverRadius: 6,
                        },
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: { intersect: false, mode: 'index' },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(255,255,255,0.04)' },
                        },
                        x: {
                            grid: { display: false },
                        }
                    }
                }
            });
        });
}

/**
 * Build inflammation chart (CRP, IL-6, TNF-α)
 */
function initInflammationChart(canvasId, apiUrl) {
    setChartDefaults();
    fetch(apiUrl)
        .then(r => r.json())
        .then(data => {
            const ctx = document.getElementById(canvasId);
            if (!ctx) return;

            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.dates,
                    datasets: [
                        {
                            label: 'CRP (mg/L)',
                            data: data.crp,
                            borderColor: '#ef4444',
                            backgroundColor: 'rgba(239,68,68,0.08)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                        },
                        {
                            label: 'IL-6 (pg/mL)',
                            data: data.il6,
                            borderColor: '#f59e0b',
                            backgroundColor: 'rgba(245,158,11,0.08)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                        },
                        {
                            label: 'TNF-α (pg/mL)',
                            data: data.tnf_alpha,
                            borderColor: '#ec4899',
                            backgroundColor: 'rgba(236,72,153,0.08)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                        },
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: { intersect: false, mode: 'index' },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(255,255,255,0.04)' },
                        },
                        x: { grid: { display: false } }
                    }
                }
            });
        });
}


/**
 * Build Gene Expression grouped bar chart
 */
function initGeneChart(canvasId, apiUrl) {
    setChartDefaults();
    fetch(apiUrl)
        .then(r => r.json())
        .then(data => {
            const ctx = document.getElementById(canvasId);
            if (!ctx) return;

            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: data.genes,
                    datasets: [
                        {
                            label: 'Pre-Exercise',
                            data: data.pre_exercise,
                            backgroundColor: 'rgba(6,182,212,0.7)',
                            borderColor: '#06b6d4',
                            borderWidth: 1,
                            borderRadius: 4,
                        },
                        {
                            label: 'Post-Exercise',
                            data: data.post_exercise,
                            backgroundColor: 'rgba(99,102,241,0.7)',
                            borderColor: '#6366f1',
                            borderWidth: 1,
                            borderRadius: 4,
                        },
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'top' },
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            title: { display: true, text: 'Expression Level' },
                            grid: { color: 'rgba(255,255,255,0.04)' },
                        },
                        x: { grid: { display: false } }
                    }
                }
            });
        });
}


/**
 * Build IRS trend chart
 */
function initIrsChart(canvasId, apiUrl) {
    setChartDefaults();
    fetch(apiUrl)
        .then(r => r.json())
        .then(data => {
            const ctx = document.getElementById(canvasId);
            if (!ctx) return;

            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.dates,
                    datasets: [
                        {
                            label: 'IRS Score',
                            data: data.irs,
                            borderColor: '#6366f1',
                            backgroundColor: 'rgba(99,102,241,0.15)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 5,
                            pointHoverRadius: 7,
                            borderWidth: 2.5,
                        },
                        {
                            label: 'ΔIRS',
                            data: data.delta_irs,
                            borderColor: '#10b981',
                            backgroundColor: 'rgba(16,185,129,0.1)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 4,
                            pointHoverRadius: 6,
                            borderWidth: 2,
                            borderDash: [6, 3],
                        },
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: { intersect: false, mode: 'index' },
                    scales: {
                        y: {
                            grid: { color: 'rgba(255,255,255,0.04)' },
                            title: { display: true, text: 'Score' },
                        },
                        x: { grid: { display: false } }
                    },
                    plugins: {
                        annotation: {
                            annotations: {
                                line1: {
                                    type: 'line',
                                    yMin: 50,
                                    yMax: 50,
                                    borderColor: 'rgba(245,158,11,0.5)',
                                    borderWidth: 1,
                                    borderDash: [8, 4],
                                    label: {
                                        display: true,
                                        content: 'Threshold',
                                        position: 'end'
                                    }
                                }
                            }
                        }
                    }
                }
            });
        });
}
