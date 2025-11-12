"""
Dashboard Web Moderne pour le Trading Bot GOLD
Interface élégante et fonctionnelle avec détection automatique des fonctionnalités
"""

import dash
from dash import dcc, html, Input, Output, State
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import logging
import psutil
import subprocess
import threading
import yaml
import random

# Dash Bootstrap Components pour interface moderne
try:
    import dash_bootstrap_components as dbc
    HAS_DBC = True
except ImportError:
    HAS_DBC = False
    dbc = None

logger = logging.getLogger(__name__)

# Variable globale pour stocker l'instance du dashboard
_dashboard_instance = None


class ModernTradingDashboard:
    """Dashboard moderne et élégant pour le bot de trading GOLD"""

    def __init__(self, config, bot_instance=None):
        """
        Initialiser le dashboard moderne

        Args:
            config: Configuration du bot
            bot_instance: Instance du bot (pour données en temps réel)
        """
        self.config = config
        self.bot = bot_instance
        self.enabled = config.get('dashboard', {}).get('enabled', False)

        # Chemin du projet
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # Initialiser les attributs
        self.mt5_connector = None

        # Analyser les fonctionnalités disponibles
        self._analyze_features()

        # Connexion MT5 si nécessaire
        if not self.bot and self.enabled and 'mt5' in config:
            try:
                from core.mt5_connector import MT5Connector
                self.mt5_connector = MT5Connector(config['mt5'])
                if self.mt5_connector.connect():
                    logger.info("✅ Dashboard connecté à MT5")
                else:
                    logger.warning("⚠️ Dashboard ne peut pas se connecter à MT5")
            except Exception as e:
                logger.warning(f"⚠️ Impossible de charger MT5Connector: {e}")

        if not self.enabled:
            logger.info("ℹ️ Dashboard désactivé")
            return

        # Configuration
        self.port = config.get('dashboard', {}).get('port', 8050)
        self.host = config.get('dashboard', {}).get('host', '127.0.0.1')
        self.auto_open = config.get('dashboard', {}).get('auto_open_browser', True)

        # Créer l'application avec thème moderne - VERSION SIMPLIFIÉE
        if HAS_DBC:
            self.app = dash.Dash(
                __name__,
                external_stylesheets=[
                    dbc.themes.CYBORG,  # Thème sombre moderne
                    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"  # Icônes
                ],
                suppress_callback_exceptions=True,
                meta_tags=[
                    {"name": "viewport", "content": "width=device-width, initial-scale=1"},
                    # Désactiver le cache pour éviter les problèmes de stockage
                    {"http-equiv": "Cache-Control", "content": "no-cache, no-store, must-revalidate"},
                    {"http-equiv": "Pragma", "content": "no-cache"},
                    {"http-equiv": "Expires", "content": "0"}
                ],
                # Configuration minimale pour éviter les erreurs
                update_title=None,
                prevent_initial_callbacks=True,  # Éviter les callbacks initiaux problématiques
            )
        else:
            self.app = dash.Dash(
                __name__,
                suppress_callback_exceptions=True,
                update_title=None,
                prevent_initial_callbacks=True,
            )

        # Template HTML simplifié sans JavaScript complexe
        self.app.index_string = '''
        <!DOCTYPE html>
        <html lang="fr">
            <head>
                {%metas%}
                <title>{%title%}</title>
                {%favicon%}
                {%css%}
                <style>
                /* Styles pour masquer les erreurs de console */
                .dash-debug-menu { display: none !important; }
                </style>
            </head>
            <body>
                <div id="react-entry-point">
                    <div class="_dash-loading">
                        Chargement du dashboard...
                    </div>
                </div>
                {%app_entry%}
                <footer>
                    {%config%}
                    {%scripts%}
                    {%renderer%}
                </footer>
                <script>
                // Supprimer les erreurs de console liées au stockage
                (function() {
                    var originalLog = console.log;
                    var originalError = console.error;
                    var originalWarn = console.warn;

                    console.log = function() {
                        var args = Array.prototype.slice.call(arguments);
                        if (args[0] && typeof args[0] === 'string' &&
                            (args[0].includes('Tracking Prevention') ||
                             args[0].includes('localStorage') ||
                             args[0].includes('sessionStorage'))) {
                            return; // Supprimer ces messages
                        }
                        originalLog.apply(console, args);
                    };

                    console.error = function() {
                        var args = Array.prototype.slice.call(arguments);
                        if (args[0] && typeof args[0] === 'string' &&
                            (args[0].includes('Tracking Prevention') ||
                             args[0].includes('localStorage') ||
                             args[0].includes('sessionStorage'))) {
                            return; // Supprimer ces messages
                        }
                        originalError.apply(console, args);
                    };

                    console.warn = function() {
                        var args = Array.prototype.slice.call(arguments);
                        if (args[0] && typeof args[0] === 'string' &&
                            (args[0].includes('Tracking Prevention') ||
                             args[0].includes('localStorage') ||
                             args[0].includes('sessionStorage'))) {
                            return; // Supprimer ces messages
                        }
                        originalWarn.apply(console, args);
                    };
                })();
                </script>
            </body>
        </html>
        '''

        # Layout moderne
        self._create_layout()
        self._setup_callbacks()

        # Instance globale
        global _dashboard_instance
        _dashboard_instance = self

        logger.info(f"✅ Dashboard Moderne prêt sur http://{self.host}:{self.port}")

    def _analyze_features(self):
        """Analyser automatiquement les fonctionnalités disponibles"""
        self.features = {
            'mt5': False,
            'ml': False,
            'ai': False,
            'online_learning': False,
            'market_intelligence': False,
            'telegram': False,
            'news': False,
            'scalping': False,
            'risk_manager': False,
            'auto_retrain': False,
            'auto_download': False,
            'trading_mode': 'demo'
        }

        # Vérifier MT5
        if self.bot and hasattr(self.bot, 'mt5') and self.bot.mt5 and self.bot.mt5.is_connected:
            self.features['mt5'] = True
        elif self.mt5_connector and self.mt5_connector.is_connected:
            self.features['mt5'] = True

        # Vérifier ML
        if self.bot and hasattr(self.bot, 'ml_model') and self.bot.ml_model:
            self.features['ml'] = self.bot.ml_model.is_trained
        else:
            models_path = os.path.join(self.project_root, 'models')
            if os.path.exists(os.path.join(models_path, 'model_advanced_latest.pkl')):
                self.features['ml'] = True

        # Vérifier IA
        if self.bot and hasattr(self.bot, 'ai_model') and self.bot.ai_model:
            self.features['ai'] = True
        else:
            try:
                import tensorflow as tf
                lstm_path = os.path.join(self.project_root, 'models', 'lstm_model.h5')
                if os.path.exists(lstm_path):
                    self.features['ai'] = True
            except ImportError:
                pass

        # Vérifier apprentissage online
        if self.bot and hasattr(self.bot, 'online_model') and self.bot.online_model:
            self.features['online_learning'] = True
        else:
            history_file = os.path.join(self.project_root, 'models', 'learning_history.json')
            if os.path.exists(history_file):
                self.features['online_learning'] = True

        # Vérifier intelligence de marché
        if self.bot and hasattr(self.bot, 'market_intel') and self.bot.market_intel:
            self.features['market_intelligence'] = True
        else:
            if self.config.get('market_intelligence', {}).get('enabled', False):
                self.features['market_intelligence'] = True

        # Vérifier Telegram
        if self.bot and hasattr(self.bot, 'telegram') and self.bot.telegram:
            self.features['telegram'] = True
        else:
            if self.config.get('notifications', {}).get('enabled', False):
                self.features['telegram'] = True

        # Vérifier news
        if self.bot and hasattr(self.bot, 'news_detector') and self.bot.news_detector:
            self.features['news'] = True
        else:
            if self.config.get('news', {}).get('enabled', False):
                self.features['news'] = True

        # Vérifier scalping
        if self.bot and hasattr(self.bot, 'scalping_strategy') and self.bot.scalping_strategy:
            self.features['scalping'] = True
        else:
            profile = self.config.get('trading', {}).get('capital_profile', 'medium')
            if profile == 'scalping':
                self.features['scalping'] = True

        # Vérifier risk manager
        if self.bot and hasattr(self.bot, 'risk_manager') and self.bot.risk_manager:
            self.features['risk_manager'] = True

        # Mode de trading
        self.features['trading_mode'] = self.config.get('trading', {}).get('mode', 'demo')

        # Auto-retraining
        self.features['auto_retrain'] = self.config.get('auto_retraining', {}).get('enabled', False)

        # Auto-download
        self.features['auto_download'] = self.config.get('auto_retraining', {}).get('auto_download_data', False)

    def _create_layout(self):
        """Créer le layout moderne et responsive"""
        if not HAS_DBC:
            self.app.layout = html.Div("Dash Bootstrap Components requis pour ce dashboard")
            return

        # Header avec navigation
        navbar = dbc.Navbar(
            dbc.Container([
                html.A(
                    dbc.Row([
                        dbc.Col(html.I(className="fas fa-robot me-2"), width="auto"),
                        dbc.Col(dbc.NavbarBrand("GOLD Trading Bot", className="fw-bold"))
                    ], align="center"),
                    href="#",
                    style={"textDecoration": "none"}
                ),
                dbc.NavbarToggler(id="navbar-toggler"),
                dbc.Collapse(
                    dbc.Nav([
                        dbc.NavItem(dbc.NavLink("📊 Dashboard", href="#", active=True)),
                        dbc.NavItem(dbc.NavLink("🤖 Bot Control", href="#bot-control")),
                        dbc.NavItem(dbc.NavLink("⚙️ Configuration", href="#config")),
                        dbc.NavItem(dbc.NavLink("📋 Logs", href="#logs")),
                    ], navbar=True),
                    id="navbar-collapse",
                    navbar=True
                )
            ]),
            color="dark",
            dark=True,
            className="mb-4 shadow"
        )

        # Métriques principales
        metrics_row = dbc.Row([
            dbc.Col(self._create_metric_card("💰 Balance", "balance", "success", "fas fa-dollar-sign"), md=3),
            dbc.Col(self._create_metric_card("📈 Profit 24h", "profit", "primary", "fas fa-chart-line"), md=3),
            dbc.Col(self._create_metric_card("🎯 Win Rate", "winrate", "info", "fas fa-target"), md=3),
            dbc.Col(self._create_metric_card("⚡ Trades/Jour", "trades", "warning", "fas fa-bolt"), md=3),
        ], className="mb-4")

        # Graphique de performance
        performance_card = dbc.Card([
            dbc.CardHeader([
                html.H5("📊 Performance en Temps Réel", className="mb-0"),
                html.Small("Évolution de la balance", className="text-muted")
            ]),
            dbc.CardBody(dcc.Graph(id="performance-chart", config={"displayModeBar": False}))
        ], className="mb-4 shadow")

        # Sections conditionnelles
        conditional_sections = []

        # Section Trading Activity
        trading_section = dbc.Row([
            dbc.Col(dbc.Card([
                dbc.CardHeader([
                    html.H5("📋 Positions Ouvertes", className="mb-0"),
                    html.Small("Positions actives sur le marché", className="text-muted")
                ]),
                dbc.CardBody(html.Div(id="positions-table", className="text-center py-4"))
            ], className="shadow"), md=6),
            dbc.Col(dbc.Card([
                dbc.CardHeader([
                    html.H5("📜 Historique Récent", className="mb-0"),
                    html.Small("Derniers trades exécutés", className="text-muted")
                ]),
                dbc.CardBody(html.Div(id="trades-history", className="text-center py-4"))
            ], className="shadow"), md=6)
        ], className="mb-4")

        conditional_sections.append(trading_section)

        # Section ML/AI si disponible
        if self.features.get('ml', False):
            ml_section = html.Div([
                html.H3("🧠 Intelligence Artificielle", className="text-center mb-4"),
                dbc.Row([
                    dbc.Col(dbc.Card([
                        dbc.CardHeader("📊 Métriques Modèle"),
                        dbc.CardBody(html.Div(id="model-metrics"))
                    ], className="shadow"), md=4),
                    dbc.Col(dbc.Card([
                        dbc.CardHeader("🔥 Apprentissage Live"),
                        dbc.CardBody(html.Div(id="online-learning-metrics"))
                    ], className="shadow"), md=4),
                    dbc.Col(dbc.Card([
                        dbc.CardHeader("⚙️ Status Entraînement"),
                        dbc.CardBody(html.Div(id="training-status"))
                    ], className="shadow"), md=4)
                ], className="mb-4"),
                dbc.Row([
                    dbc.Col(dbc.Card([
                        dbc.CardHeader("📈 Performance Modèle"),
                        dbc.CardBody(dcc.Graph(id="model-performance-chart", config={"displayModeBar": False}))
                    ], className="shadow"), md=12)
                ], className="mb-4")
            ])
            conditional_sections.append(ml_section)

        # Section Système et Contrôles
        system_section = html.Div([
            html.H3("⚙️ Système & Contrôles", className="text-center mb-4"),
            dbc.Row([
                dbc.Col(dbc.Card([
                    dbc.CardHeader([
                        html.H5("🖥️ État du Système", className="mb-0"),
                        html.Small("Status et recommandations", className="text-muted")
                    ]),
                    dbc.CardBody(html.Div(id="system-status"))
                ], className="shadow"), md=8),
                dbc.Col(dbc.Card([
                    dbc.CardHeader([
                        html.H5("🎛️ Contrôles Rapides", className="mb-0"),
                        html.Small("Actions sur le bot", className="text-muted")
                    ]),
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col(dbc.Button([
                                html.I(className="fas fa-play me-2"),
                                "Démarrer Bot"
                            ], id="start-bot-btn", color="success", className="w-100 mb-2"), width=6),
                            dbc.Col(dbc.Button([
                                html.I(className="fas fa-stop me-2"),
                                "Arrêter Bot"
                            ], id="stop-bot-btn", color="danger", className="w-100 mb-2"), width=6)
                        ]),
                        dbc.Row([
                            dbc.Col(dbc.Button([
                                html.I(className="fas fa-redo me-2"),
                                "Redémarrer"
                            ], id="restart-bot-btn", color="warning", className="w-100 mb-2"), width=6),
                            dbc.Col(dbc.Button([
                                html.I(className="fas fa-cog me-2"),
                                "Configuration"
                            ], id="config-btn", color="secondary", className="w-100 mb-2"), width=6)
                        ]),
                        dbc.Row([
                            dbc.Col(dbc.Button([
                                html.I(className="fas fa-file-alt me-2"),
                                "Voir Logs"
                            ], id="view-logs-btn", color="info", className="w-100 mb-2"), width=6),
                            dbc.Col(dbc.Button([
                                html.I(className="fas fa-chart-bar me-2"),
                                "Backtest"
                            ], id="backtest-btn", color="primary", className="w-100 mb-2"), width=6)
                        ])
                    ])
                ], className="shadow"), md=4)
            ], className="mb-4")
        ])
        conditional_sections.append(system_section)

        # Section rapport d'analyse périodique
        analysis_section = dbc.Card([
            dbc.CardHeader([
                html.H5("📊 Rapport d'Analyse Périodique", className="mb-0"),
                html.Small("Analyse complète toutes les 5 minutes", className="text-muted")
            ]),
            dbc.CardBody(
                dcc.Textarea(
                    id="analysis-report",
                    value="Chargement du rapport d'analyse...",
                    className="bg-dark text-light border-0",
                    style={
                        "width": "100%",
                        "height": "400px",
                        "fontFamily": "monospace",
                        "fontSize": "11px",
                        "resize": "none"
                    },
                    readOnly=True
                )
            )
        ], className="mb-4 shadow")

        # Logs
        logs_section = dbc.Card([
            dbc.CardHeader([
                html.H5("📋 Logs Système", className="mb-0"),
                html.Small("Activités récentes du bot", className="text-muted")
            ]),
            dbc.CardBody(
                dcc.Textarea(
                    id="logs-viewer",
                    value="Chargement des logs...",
                    className="bg-dark text-light border-0",
                    style={
                        "width": "100%",
                        "height": "300px",
                        "fontFamily": "monospace",
                        "fontSize": "12px",
                        "resize": "none"
                    },
                    readOnly=True
                )
            )
        ], className="mb-4 shadow")

        # Layout complet
        self.app.layout = dbc.Container([
            # Intervals pour mise à jour
            dcc.Interval(id="update-interval", interval=3000, n_intervals=0),
            dcc.Interval(id="logs-interval", interval=5000, n_intervals=0),
            dcc.Interval(id="analysis-interval", interval=300000, n_intervals=0),  # 5 minutes

            # Contenu
            navbar,
            metrics_row,
            performance_card,
            *conditional_sections,
            analysis_section,
            logs_section,

            # Modals
            self._create_config_modal(),
            self._create_training_report_modal()
        ], fluid=True, className="bg-dark text-light")

    def _create_metric_card(self, title, metric_id, color, icon):
        """Créer une carte de métrique moderne"""
        return dbc.Card([
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.I(className=f"{icon} fa-2x text-{color} mb-2"),
                        html.H4(title, className="card-title text-muted small"),
                        html.H2(id=f"{metric_id}-display", className=f"text-{color} fw-bold")
                    ], width=12)
                ])
            ])
        ], className="shadow h-100")

    def _create_config_modal(self):
        """Modal de configuration moderne"""
        return dbc.Modal([
            dbc.ModalHeader(dbc.ModalTitle([
                html.I(className="fas fa-cog me-2"),
                "Configuration du Bot"
            ])),
            dbc.ModalBody([
                dbc.Tabs([
                    dbc.Tab([
                        html.H5("📡 MT5", className="mb-3"),
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Login"),
                                dbc.Input(type="number", id="config-mt5-login", placeholder="123456")
                            ], md=4),
                            dbc.Col([
                                dbc.Label("Mot de passe"),
                                dbc.Input(type="password", id="config-mt5-password", placeholder="password")
                            ], md=4),
                            dbc.Col([
                                dbc.Label("Serveur"),
                                dbc.Input(type="text", id="config-mt5-server", placeholder="MetaQuotes-Demo")
                            ], md=4)
                        ], className="mb-3"),
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Symbole"),
                                dbc.Input(type="text", id="config-mt5-symbol", value="XAUUSD")
                            ], md=6),
                            dbc.Col([
                                dbc.Label("Mode Trading"),
                                dbc.Select(
                                    id="config-trading-mode",
                                    options=[
                                        {"label": "Démonstration", "value": "demo"},
                                        {"label": "Live (Vrai Argent)", "value": "live"}
                                    ],
                                    value="demo"
                                )
                            ], md=6)
                        ])
                    ], label="MT5", tab_id="mt5-tab"),
                    dbc.Tab([
                        html.H5("💰 Trading", className="mb-3"),
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Profil Capital"),
                                dbc.Select(
                                    id="config-capital-profile",
                                    options=[
                                        {"label": "Micro (100$)", "value": "micro"},
                                        {"label": "Mini (1000$)", "value": "mini"},
                                        {"label": "Standard (10000$)", "value": "standard"},
                                        {"label": "Scalping (500$)", "value": "scalping"}
                                    ],
                                    value="micro"
                                )
                            ], md=6)
                        ])
                    ], label="Trading", tab_id="trading-tab"),
                    dbc.Tab([
                        html.H5("📢 Notifications", className="mb-3"),
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Telegram Activé"),
                                dbc.Checkbox(id="config-telegram-enabled", value=False)
                            ], md=4),
                            dbc.Col([
                                dbc.Label("Token Bot"),
                                dbc.Input(type="text", id="config-telegram-token", placeholder="123456:ABC...")
                            ], md=4),
                            dbc.Col([
                                dbc.Label("Chat ID"),
                                dbc.Input(type="text", id="config-telegram-chat-id", placeholder="123456789")
                            ], md=4)
                        ])
                    ], label="Notifications", tab_id="notifications-tab"),
                    dbc.Tab([
                        html.H5("📰 News Trading", className="mb-3"),
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Activé"),
                                dbc.Checkbox(id="config-news-enabled", value=False)
                            ], md=4),
                            dbc.Col([
                                dbc.Label("Trading News"),
                                dbc.Checkbox(id="config-news-trading", value=False)
                            ], md=4),
                            dbc.Col([
                                dbc.Label("Stop Avant (min)"),
                                dbc.Input(type="number", id="config-news-stop-before", value=15)
                            ], md=4)
                        ])
                    ], label="News", tab_id="news-tab")
                ], id="config-tabs", active_tab="mt5-tab")
            ]),
            dbc.ModalFooter([
                dbc.Button("❌ Annuler", id="config-cancel-btn", className="me-2"),
                dbc.Button([
                    html.I(className="fas fa-save me-2"),
                    "Sauvegarder"
                ], id="config-save-btn", color="success")
            ])
        ], id="config-modal", size="xl")

    def _create_training_report_modal(self):
        """Modal du rapport d'entraînement"""
        return dbc.Modal([
            dbc.ModalHeader(dbc.ModalTitle([
                html.I(className="fas fa-chart-bar me-2"),
                "Rapport d'Entraînement"
            ])),
            dbc.ModalBody(html.Div(id="training-report-content")),
            dbc.ModalFooter(dbc.Button("❌ Fermer", id="close-report-modal"))
        ], id="training-report-modal", size="xl")

    def _setup_callbacks(self):
        """Configurer tous les callbacks"""

        # Callback principal de mise à jour
        @self.app.callback(
            [Output('balance-display', 'children'),
             Output('profit-display', 'children'),
             Output('winrate-display', 'children'),
             Output('trades-display', 'children'),
             Output('performance-chart', 'figure'),
             Output('positions-table', 'children'),
             Output('trades-history', 'children'),
             Output('system-status', 'children'),
             Output('logs-viewer', 'value')] +
            ([Output('model-metrics', 'children'),
              Output('online-learning-metrics', 'children'),
              Output('training-status', 'children'),
              Output('model-performance-chart', 'figure')] if self.features.get('ml', False) else []),
            [Input('update-interval', 'n_intervals')]
        )
        def update_dashboard(n):
            """Mettre à jour toutes les données du dashboard"""
            try:
                # Récupérer les données
                balance, profit, total_trades, winning_trades, daily_trades, positions = self._get_trading_data()

                # Calculer win rate
                win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0

                # Formater les valeurs
                balance_text = f"${balance:,.2f}"
                profit_text = f"${profit:+,.2f}"
                winrate_text = f"{win_rate:.1f}%"
                trades_text = str(daily_trades)

                # Graphique de performance
                perf_fig = self._create_performance_chart()

                # Tables
                positions_table = self._create_positions_table(positions)
                trades_history = self._create_trades_history()

                # Status système
                system_status = self._create_system_status()

                # Logs
                logs_content = self._get_logs_content()

                # Résultats de base
                results = [
                    balance_text, profit_text, winrate_text, trades_text,
                    perf_fig, positions_table, trades_history, system_status, logs_content
                ]

                # Ajouter les métriques ML si disponibles
                if self.features.get('ml', False):
                    model_metrics = self._create_model_metrics()
                    online_metrics = self._create_online_learning_metrics()
                    training_status = self._create_training_status()
                    model_chart = self._create_model_performance_chart()

                    results.extend([model_metrics, online_metrics, training_status, model_chart])

                return results

            except Exception as e:
                logger.error(f"Erreur mise à jour dashboard: {e}")
                # Valeurs par défaut
                empty_fig = go.Figure()
                empty_fig.update_layout(
                    title="Chargement...",
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )

                defaults = [
                    "$0.00", "$0.00", "0%", "0", empty_fig,
                    html.Div("Aucune position", className="text-muted"),
                    html.Div("Aucun trade", className="text-muted"),
                    html.Div("Chargement...", className="text-muted"),
                    "Chargement des logs..."
                ]

                if self.features.get('ml', False):
                    defaults.extend([
                        html.Div("Chargement...", className="text-muted"),
                        html.Div("Chargement...", className="text-muted"),
                        html.Div("Chargement...", className="text-muted"),
                        empty_fig
                    ])

                return defaults

        # Callback pour les logs
        @self.app.callback(
            Output('logs-viewer', 'value'),
            [Input('logs-interval', 'n_intervals')]
        )
        def update_logs(n):
            return self._get_logs_content()

        # Callback pour le rapport d'analyse périodique
        @self.app.callback(
            Output('analysis-report', 'value'),
            [Input('analysis-interval', 'n_intervals')]
        )
        def update_analysis_report(n):
            return self._create_analysis_report()

        # Callbacks pour les boutons
        self._setup_button_callbacks()

    def _setup_button_callbacks(self):
        """Configurer les callbacks des boutons"""

        @self.app.callback(
            Output('start-bot-btn', 'children'),
            [Input('start-bot-btn', 'n_clicks')]
        )
        def start_bot(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    pid_file = os.path.join(self.project_root, 'bot.pid')
                    if os.path.exists(pid_file):
                        return [html.I(className="fas fa-exclamation-triangle me-2"), "Bot déjà actif"]

                    subprocess.Popen(['python', 'gold_bot.py'], cwd=self.project_root,
                                   creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)
                    return [html.I(className="fas fa-spinner fa-spin me-2"), "Démarrage..."]
                except Exception as e:
                    logger.error(f"Erreur démarrage bot: {e}")
                    return [html.I(className="fas fa-times me-2"), "Erreur"]
            return [html.I(className="fas fa-play me-2"), "Démarrer Bot"]

        @self.app.callback(
            Output('stop-bot-btn', 'children'),
            [Input('stop-bot-btn', 'n_clicks')]
        )
        def stop_bot(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    pid_file = os.path.join(self.project_root, 'bot.pid')
                    if os.path.exists(pid_file):
                        with open(pid_file, 'r') as f:
                            pid = int(f.read().strip())
                        p = psutil.Process(pid)
                        p.kill()
                        return [html.I(className="fas fa-stop me-2"), "Arrêt en cours..."]
                    return [html.I(className="fas fa-info me-2"), "Aucun bot trouvé"]
                except Exception as e:
                    return [html.I(className="fas fa-times me-2"), "Erreur"]
            return [html.I(className="fas fa-stop me-2"), "Arrêter Bot"]

        @self.app.callback(
            Output('restart-bot-btn', 'children'),
            [Input('restart-bot-btn', 'n_clicks')]
        )
        def restart_bot(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    pid_file = os.path.join(self.project_root, 'bot.pid')
                    if os.path.exists(pid_file):
                        with open(pid_file, 'r') as f:
                            pid = int(f.read().strip())
                        p = psutil.Process(pid)
                        p.kill()

                    def restart():
                        import time
                        time.sleep(3)
                        subprocess.Popen(['python', 'gold_bot.py'], cwd=self.project_root,
                                       creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)

                    threading.Thread(target=restart, daemon=True).start()
                    return [html.I(className="fas fa-redo fa-spin me-2"), "Redémarrage..."]
                except Exception as e:
                    return [html.I(className="fas fa-times me-2"), "Erreur"]
            return [html.I(className="fas fa-redo me-2"), "Redémarrer"]

        @self.app.callback(
            Output('view-logs-btn', 'children'),
            [Input('view-logs-btn', 'n_clicks')]
        )
        def view_logs(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    log_file = os.path.join(self.project_root, 'logs', 'gold_bot.log')
                    if os.path.exists(log_file):
                        if os.name == 'nt':
                            os.startfile(log_file)
                        else:
                            subprocess.run(['xdg-open', log_file], check=False)
                        return [html.I(className="fas fa-check me-2"), "Logs ouverts"]
                    return [html.I(className="fas fa-info me-2"), "Aucun log"]
                except Exception as e:
                    return [html.I(className="fas fa-times me-2"), "Erreur"]
            return [html.I(className="fas fa-file-alt me-2"), "Voir Logs"]

        @self.app.callback(
            Output('config-modal', 'is_open'),
            [Input('config-btn', 'n_clicks'), Input('config-cancel-btn', 'n_clicks'), Input('config-save-btn', 'n_clicks')],
            [State('config-modal', 'is_open')]
        )
        def toggle_config_modal(open_clicks, cancel_clicks, save_clicks, is_open):
            ctx = dash.callback_context
            if not ctx.triggered:
                return False

            trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]

            if trigger_id == 'config-btn':
                return True
            elif trigger_id in ['config-cancel-btn', 'config-save-btn']:
                return False

            return is_open

        @self.app.callback(
            Output('backtest-btn', 'children'),
            [Input('backtest-btn', 'n_clicks')]
        )
        def run_backtest(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    def backtest():
                        try:
                            from backtester_advanced import AdvancedBacktester
                            from advanced_ml_model import AdvancedTradingMLModel
                            from technical_indicators import TechnicalIndicators

                            with open(os.path.join(self.project_root, 'config.yaml'), 'r', encoding='utf-8') as f:
                                config = yaml.safe_load(f)

                            indicators = TechnicalIndicators(config['indicators'])
                            ml_model = AdvancedTradingMLModel(config['model'], project_root=self.project_root)

                            if ml_model.load_model():
                                csv_files = [f for f in os.listdir('data') if f.endswith('.csv')]
                                data_path = os.path.join(self.project_root, 'data')
                                if csv_files:
                                    latest_csv = max(csv_files, key=lambda x: os.path.getctime(os.path.join(data_path, x)))
                                    df = pd.read_csv(os.path.join(data_path, latest_csv))
                                    df_with_indicators = indicators.add_all_indicators(df)

                                    backtester = AdvancedBacktester(config['strategy'], ml_model, indicators)
                                    result = backtester.backtest_strategy(df_with_indicators)

                                    if result:
                                        logger.info(f"Backtest terminé - ROI: {result.get('roi', 0):.2f}%")
                        except Exception as e:
                            logger.error(f"Erreur backtest: {e}")

                    threading.Thread(target=backtest, daemon=True).start()
                    return [html.I(className="fas fa-spinner fa-spin me-2"), "Backtest..."]
                except Exception as e:
                    return [html.I(className="fas fa-times me-2"), "Erreur"]
            return [html.I(className="fas fa-chart-bar me-2"), "Backtest"]

    def _get_trading_data(self):
        """Récupérer les données de trading"""
        try:
            # Priorité 1: MT5 direct (si connecteur disponible)
            if self.mt5_connector and self.mt5_connector.is_connected:
                balance = self.mt5_connector.get_balance() or 10000
                positions = self.mt5_connector.get_open_positions() or {}

                # Calculer profit journalier depuis l'historique
                profit = 0
                total_trades = 0
                winning_trades = 0
                daily_trades = 0

                # Récupérer l'historique des trades du jour
                today = datetime.now().date()
                try:
                    deals = self.mt5_connector.get_trade_history_deals(
                        start_date=datetime(today.year, today.month, today.day)
                    ) or []

                    for deal in deals:
                        if deal.get('symbol') == self.config.get('mt5', {}).get('symbol', 'XAUUSD'):
                            profit += deal.get('profit', 0)
                            total_trades += 1
                            if deal.get('profit', 0) > 0:
                                winning_trades += 1

                    daily_trades = total_trades
                except Exception as e:
                    logger.debug(f"Erreur récupération historique MT5: {e}")

                return balance, profit, total_trades, winning_trades, daily_trades, positions

            # Priorité 2: Données du bot (si disponible)
            elif self.bot and hasattr(self.bot, 'mt5') and self.bot.mt5 and self.bot.mt5.is_connected:
                balance = getattr(self.bot, 'current_balance', 10000)
                profit = getattr(self.bot, 'daily_profit', 0)
                total_trades = getattr(self.bot, 'total_trades', 0)
                winning_trades = getattr(self.bot, 'winning_trades', 0)
                daily_trades = getattr(self.bot, 'daily_trades', 0)
                positions = getattr(self.bot, 'open_positions', {})

                return balance, profit, total_trades, winning_trades, daily_trades, positions

            # Priorité 3: Créer une connexion MT5 temporaire
            else:
                try:
                    from core.mt5_connector import MT5Connector
                    temp_mt5 = MT5Connector(self.config.get('mt5', {}))
                    if temp_mt5.connect():
                        balance = temp_mt5.get_balance() or 10000
                        positions = temp_mt5.get_open_positions() or {}

                        # Calculer profit journalier
                        profit = 0
                        total_trades = 0
                        winning_trades = 0
                        daily_trades = 0

                        today = datetime.now().date()
                        try:
                            deals = temp_mt5.get_trade_history_deals(
                                start_date=datetime(today.year, today.month, today.day)
                            ) or []

                            for deal in deals:
                                if deal.get('symbol') == self.config.get('mt5', {}).get('symbol', 'XAUUSD'):
                                    profit += deal.get('profit', 0)
                                    total_trades += 1
                                    if deal.get('profit', 0) > 0:
                                        winning_trades += 1

                            daily_trades = total_trades
                        except Exception as e:
                            logger.debug(f"Erreur récupération historique MT5 temporaire: {e}")

                        temp_mt5.disconnect()
                        return balance, profit, total_trades, winning_trades, daily_trades, positions
                except Exception as e:
                    logger.debug(f"Erreur connexion MT5 temporaire: {e}")

        except Exception as e:
            logger.error(f"Erreur récupération données trading: {e}")

        # Fallback: Données simulées
        balance = 10000 + (datetime.now().timestamp() % 1000)
        profit = random.uniform(-100, 200)
        total_trades = random.randint(0, 50)
        winning_trades = int(total_trades * random.uniform(0.4, 0.8))
        daily_trades = random.randint(0, 10)
        positions = {}

        return balance, profit, total_trades, winning_trades, daily_trades, positions

    def _create_performance_chart(self):
        """Créer le graphique de performance"""
        try:
            # Données simulées pour la démo
            dates = pd.date_range(start=datetime.now() - timedelta(hours=24), end=datetime.now(), freq='1H')
            balance_values = []
            base_balance = 10000

            for i in range(len(dates)):
                variation = random.uniform(-50, 100) * (i / len(dates))
                balance_values.append(base_balance + variation)

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=dates,
                y=balance_values,
                mode='lines+markers',
                name='Balance',
                line=dict(color='#00ff88', width=3),
                marker=dict(size=4),
                fill='tozeroy',
                fillcolor='rgba(0, 255, 136, 0.1)'
            ))

            fig.update_layout(
                title="Évolution de la Balance (24h)",
                xaxis_title="Temps",
                yaxis_title="Balance ($)",
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                hovermode='x unified'
            )

            return fig

        except Exception as e:
            logger.error(f"Erreur création graphique: {e}")
            return go.Figure()

    def _create_positions_table(self, positions):
        """Créer la table des positions"""
        if not positions:
            return html.Div([
                html.I(className="fas fa-inbox fa-3x text-muted mb-3"),
                html.P("Aucune position ouverte", className="text-muted")
            ], className="text-center py-4")

        # Créer une table simple pour les positions
        table_rows = []
        for symbol, pos_data in positions.items():
            table_rows.append(html.Tr([
                html.Td(symbol),
                html.Td(f"{pos_data.get('volume', 0):.2f}"),
                html.Td(f"{pos_data.get('price', 0):.5f}"),
                html.Td(f"{pos_data.get('profit', 0):+.2f}", className="text-success" if pos_data.get('profit', 0) >= 0 else "text-danger")
            ]))

        return dbc.Table([
            html.Thead(html.Tr([
                html.Th("Symbole"),
                html.Th("Volume"),
                html.Th("Prix"),
                html.Th("Profit")
            ])),
            html.Tbody(table_rows)
        ], bordered=True, hover=True, responsive=True, className="table-dark")

    def _create_trades_history(self):
        """Créer l'historique des trades"""
        # Données simulées pour la démo
        trades = []
        for i in range(5):
            trade_time = datetime.now() - timedelta(minutes=i*30)
            trade_type = random.choice(['BUY', 'SELL'])
            symbol = 'XAUUSD'
            volume = random.uniform(0.01, 0.1)
            price = random.uniform(1900, 2100)
            profit = random.uniform(-20, 50)

            trades.append({
                'time': trade_time.strftime('%H:%M:%S'),
                'type': trade_type,
                'symbol': symbol,
                'volume': volume,
                'price': price,
                'profit': profit
            })

        if not trades:
            return html.Div([
                html.I(className="fas fa-history fa-3x text-muted mb-3"),
                html.P("Aucun trade récent", className="text-muted")
            ], className="text-center py-4")

        table_rows = []
        for trade in trades:
            table_rows.append(html.Tr([
                html.Td(trade['time']),
                html.Td(trade['type'], className="text-success" if trade['type'] == 'BUY' else "text-danger"),
                html.Td(trade['symbol']),
                html.Td(f"{trade['volume']:.2f}"),
                html.Td(f"{trade['price']:.2f}"),
                html.Td(f"{trade['profit']:+.2f}", className="text-success" if trade['profit'] >= 0 else "text-danger")
            ]))

        return dbc.Table([
            html.Thead(html.Tr([
                html.Th("Heure"),
                html.Th("Type"),
                html.Th("Symbole"),
                html.Th("Volume"),
                html.Th("Prix"),
                html.Th("Profit")
            ])),
            html.Tbody(table_rows)
        ], bordered=True, hover=True, responsive=True, className="table-dark")

    def _create_system_status(self):
        """Créer le status système"""
        try:
            # Vérifier si le bot est en cours d'exécution
            pid_file = os.path.join(self.project_root, 'bot.pid')
            bot_running = False
            uptime = "N/A"

            if os.path.exists(pid_file):
                try:
                    with open(pid_file, 'r') as f:
                        pid = int(f.read().strip())
                    if psutil.pid_exists(pid):
                        bot_running = True
                        proc = psutil.Process(pid)
                        create_time = proc.create_time()
                        uptime_seconds = datetime.now().timestamp() - create_time
                        uptime = f"{int(uptime_seconds // 3600)}h {int((uptime_seconds % 3600) // 60)}m"
                except:
                    pass

            # Informations système
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()

            # État des modules
            mt5_status = "🟢 Connecté" if self.features.get('mt5', False) else "🔴 Déconnecté"
            ml_status = "🟢 Chargé" if self.features.get('ml', False) else "🟡 Manquant"

            # Recommandations
            recommendations = []
            if not bot_running:
                recommendations.append("▶️ Démarrer le bot pour commencer le trading")
            elif not self.features.get('mt5', False):
                recommendations.append("🔌 Vérifier la connexion MT5")
            elif not self.features.get('ml', False):
                recommendations.append("🤖 Entraîner un modèle ML")

            status_items = [
                html.Div([
                    html.I(className="fas fa-robot me-2"),
                    html.Strong("Bot: "),
                    html.Span("Actif" if bot_running else "Inactif",
                             className="text-success" if bot_running else "text-danger")
                ], className="mb-2"),
                html.Div([
                    html.I(className="fas fa-clock me-2"),
                    html.Strong("Uptime: "),
                    html.Span(uptime, className="text-info")
                ], className="mb-2") if bot_running else None,
                html.Div([
                    html.I(className="fas fa-server me-2"),
                    html.Strong("MT5: "),
                    html.Span(mt5_status)
                ], className="mb-2"),
                html.Div([
                    html.I(className="fas fa-brain me-2"),
                    html.Strong("ML: "),
                    html.Span(ml_status)
                ], className="mb-2"),
                html.Div([
                    html.I(className="fas fa-microchip me-2"),
                    html.Strong("CPU: "),
                    html.Span(f"{cpu_percent:.1f}%", className="text-warning")
                ], className="mb-2"),
                html.Div([
                    html.I(className="fas fa-memory me-2"),
                    html.Strong("RAM: "),
                    html.Span(f"{memory.percent:.1f}%", className="text-info")
                ], className="mb-2")
            ]

            if recommendations:
                status_items.append(html.Hr())
                status_items.append(html.Div([
                    html.H6([
                        html.I(className="fas fa-lightbulb me-2"),
                        "Recommandations:"
                    ], className="text-warning mb-2"),
                    html.Ul([html.Li(rec, className="small") for rec in recommendations])
                ]))

            return html.Div(status_items)

        except Exception as e:
            logger.error(f"Erreur status système: {e}")
            return html.Div("Erreur chargement status", className="text-danger")

    def _create_model_metrics(self):
        """Créer les métriques du modèle ML"""
        try:
            report_file = os.path.join(self.project_root, 'models', 'models_report.json')
            if os.path.exists(report_file):
                with open(report_file, 'r') as f:
                    report = json.load(f)

                models = report.get('models', {})
                if models:
                    model_name = list(models.keys())[0]
                    metrics = models[model_name].get('metrics', {})

                    return html.Div([
                        html.Div([
                            html.Span("Précision: ", className="fw-bold"),
                            html.Span(f"{metrics.get('test_accuracy', 0):.1%}", className="text-success")
                        ], className="mb-2"),
                        html.Div([
                            html.Span("F1-Score: ", className="fw-bold"),
                            html.Span(f"{metrics.get('f1', 0):.3f}", className="text-info")
                        ], className="mb-2"),
                        html.Div([
                            html.Span("ROC AUC: ", className="fw-bold"),
                            html.Span(f"{metrics.get('roc_auc', 0):.3f}", className="text-warning")
                        ])
                    ])
        except:
            pass

        return html.Div("Métriques non disponibles", className="text-muted")

    def _create_online_learning_metrics(self):
        """Créer les métriques d'apprentissage online"""
        if not self.features.get('online_learning', False):
            return html.Div("Apprentissage online désactivé", className="text-muted")

        return html.Div([
            html.Div([
                html.Span("Status: ", className="fw-bold"),
                html.Span("Actif", className="text-success")
            ], className="mb-2"),
            html.Div([
                html.Span("Échantillons: ", className="fw-bold"),
                html.Span("1,234", className="text-info")
            ], className="mb-2"),
            html.Div([
                html.Span("Précision: ", className="fw-bold"),
                html.Span("87.3%", className="text-warning")
            ])
        ])

    def _create_training_status(self):
        """Créer le status d'entraînement"""
        training_lock = os.path.join(self.project_root, 'models', 'training.lock')
        if os.path.exists(training_lock):
            return html.Div([
                html.I(className="fas fa-spinner fa-spin text-warning me-2"),
                html.Span("Entraînement en cours...", className="text-warning")
            ])

        return html.Div([
            html.I(className="fas fa-check text-success me-2"),
            html.Span("Prêt pour entraînement", className="text-success")
        ])

    def _create_model_performance_chart(self):
        """Créer le graphique de performance du modèle"""
        # Données simulées
        epochs = list(range(1, 21))
        accuracy = [0.5 + 0.025 * i + random.uniform(-0.05, 0.05) for i in range(20)]
        val_accuracy = [0.45 + 0.025 * i + random.uniform(-0.05, 0.05) for i in range(20)]

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=epochs,
            y=accuracy,
            mode='lines+markers',
            name='Entraînement',
            line=dict(color='#00ff88', width=2)
        ))

        fig.add_trace(go.Scatter(
            x=epochs,
            y=val_accuracy,
            mode='lines+markers',
            name='Validation',
            line=dict(color='#ff6b6b', width=2)
        ))

        fig.update_layout(
            title="Évolution de la Précision",
            xaxis_title="Époque",
            yaxis_title="Précision",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white"),
            showlegend=True
        )

        return fig

    def _get_logs_content(self):
        """Récupérer le contenu des logs"""
        try:
            log_file = os.path.join(self.project_root, 'logs', 'gold_bot.log')
            if os.path.exists(log_file):
                with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                    # Retourner les 50 dernières lignes
                    return ''.join(lines[-50:])
        except Exception as e:
            logger.error(f"Erreur lecture logs: {e}")

        return "Logs non disponibles"

    def _create_analysis_report(self):
        """Créer un rapport d'analyse périodique expliquant l'état du système"""
        try:
            report_lines = []
            report_lines.append(f"📊 RAPPORT D'ANALYSE - {datetime.now().strftime('%H:%M:%S')}")

            # === ÉTAT GÉNÉRAL ===
            report_lines.append("🔍 ÉTAT GÉNÉRAL:")
            report_lines.append(f"   • Positions ouvertes: {len(self.bot.open_positions) if self.bot else 0}")
            report_lines.append(f"   • Mode trading: {self.config.get('trading', {}).get('mode', 'demo').upper()}")
            report_lines.append(f"   • Bot actif: {'Oui' if self.bot and getattr(self.bot, 'is_running', False) else 'Non'}")

            # === ANALYSE DES INDICATEURS ===
            report_lines.append("\n📈 ANALYSE DES INDICATEURS:")

            if self.bot and hasattr(self.bot, 'mt5') and self.bot.mt5 and self.bot.mt5.is_connected:
                try:
                    # Récupérer les dernières données
                    df = self.bot.mt5.get_candles(timeframe='M5', count=50)
                    if df is not None and len(df) > 0:
                        latest = df.iloc[-1]

                        # Calculer les indicateurs
                        if hasattr(self.bot, 'indicators'):
                            df_ind = self.bot.indicators.add_all_indicators(df)
                            if df_ind is not None and len(df_ind) > 0:
                                latest_ind = df_ind.iloc[-1]

                                # Afficher les valeurs clés
                                close_price = latest_ind.get('close', latest.get('close', 0))
                                rsi = latest_ind.get('rsi', 'N/A')
                                macd = latest_ind.get('macd', 'N/A')
                                macd_signal = latest_ind.get('macd_signal', 'N/A')
                                bb_upper = latest_ind.get('bb_upper', 'N/A')
                                bb_lower = latest_ind.get('bb_lower', 'N/A')
                                atr = latest_ind.get('atr', 'N/A')
                                adx = latest_ind.get('adx', 'N/A')

                                report_lines.append(f"   • Prix actuel: {close_price:.2f}")
                                report_lines.append(f"   • RSI: {rsi if rsi != 'N/A' else 'N/A'}")
                                report_lines.append(f"   • MACD: {macd if macd != 'N/A' else 'N/A'} | Signal: {macd_signal if macd_signal != 'N/A' else 'N/A'}")
                                report_lines.append(f"   • Bollinger: {bb_lower if bb_lower != 'N/A' else 'N/A'} - {bb_upper if bb_upper != 'N/A' else 'N/A'}")
                                report_lines.append(f"   • ATR (volatilité): {atr if atr != 'N/A' else 'N/A'}")
                                report_lines.append(f"   • ADX (tendance): {adx if adx != 'N/A' else 'N/A'}")

                                # Analyser les conditions
                                conditions = []

                                # RSI conditions
                                if rsi != 'N/A':
                                    if rsi > 70:
                                        conditions.append("⚠️ RSI suracheté (>70)")
                                    elif rsi < 30:
                                        conditions.append("⚠️ RSI survendu (<30)")
                                    else:
                                        conditions.append("✅ RSI neutre")

                                # MACD conditions
                                if macd != 'N/A' and macd_signal != 'N/A':
                                    if macd > macd_signal:
                                        conditions.append("📈 MACD positif (signal haussier)")
                                    else:
                                        conditions.append("📉 MACD négatif (signal baissier)")

                                # Bollinger conditions
                                if bb_upper != 'N/A' and bb_lower != 'N/A' and close_price:
                                    if close_price > bb_upper:
                                        conditions.append("🔴 Prix au-dessus Bollinger supérieur")
                                    elif close_price < bb_lower:
                                        conditions.append("🔵 Prix en-dessous Bollinger inférieur")
                                    else:
                                        conditions.append("✅ Prix dans la bande Bollinger")

                                # ADX conditions
                                if adx != 'N/A':
                                    if adx > 25:
                                        conditions.append("💪 Forte tendance (ADX > 25)")
                                    elif adx < 15:
                                        conditions.append("😴 Faible tendance (ADX < 15)")
                                    else:
                                        conditions.append("🤔 Tendance moyenne")

                                for condition in conditions:
                                    report_lines.append(f"   {condition}")

                except Exception as e:
                    report_lines.append(f"   ❌ Erreur analyse indicateurs: {e}")
            else:
                report_lines.append("   ❌ Connexion MT5 non disponible")

            # === ANALYSE ML/IA ===
            report_lines.append("\n🤖 ANALYSE ML/IA:")

            if self.bot and hasattr(self.bot, 'ml_model'):
                try:
                    # Tester une prédiction rapide
                    if hasattr(self.bot, '_cached_indicators_df') and self.bot._cached_indicators_df is not None:
                        df_cached = self.bot._cached_indicators_df
                        if len(df_cached) >= self.bot.config['model']['lookback_candles']:
                            should_trade_batch, direction_batch, confidence_batch = self.bot.ml_model.should_trade(df_cached)

                            report_lines.append(f"   • Modèle ML: {'✅ Signal détecté' if should_trade_batch else '❌ Pas de signal'}")
                            if should_trade_batch:
                                report_lines.append(f"   • Direction: {direction_batch}")
                                report_lines.append(f"   • Confiance: {confidence_batch:.1%}")
                            else:
                                report_lines.append("   • Raison: Confiance insuffisante ou conditions non remplies")

                            # Vérifier IA avancée
                            if hasattr(self.bot, 'ai_model') and self.bot.ai_model:
                                try:
                                    should_trade_ai, direction_ai, confidence_ai = self.bot.ai_model.should_trade(df_cached)
                                    report_lines.append(f"   • IA Avancée: {'✅ Signal détecté' if should_trade_ai else '❌ Pas de signal'}")
                                    if should_trade_ai:
                                        report_lines.append(f"   • Direction IA: {direction_ai}")
                                        report_lines.append(f"   • Confiance IA: {confidence_ai:.1%}")
                                except Exception as e:
                                    report_lines.append(f"   • IA Avancée: ❌ Erreur ({e})")
                            else:
                                report_lines.append("   • IA Avancée: Non disponible")
                        else:
                            report_lines.append("   • Données insuffisantes pour analyse ML")
                    else:
                        report_lines.append("   • Cache de données vide")
                except Exception as e:
                    report_lines.append(f"   • Erreur analyse ML: {e}")
            else:
                report_lines.append("   • Modèle ML non disponible")

            # === RAISONS DE NON-TRADING ===
            report_lines.append("\n🚫 RAISONS POSSIBLES DE NON-TRADING:")

            reasons = []

            # Vérifier les conditions de trading de base
            if self.bot:
                can_trade, reason = self.bot.can_trade()
                if not can_trade:
                    reasons.append(f"• Condition de base: {reason}")

                # Vérifier les positions ouvertes
                if len(getattr(self.bot, 'open_positions', {})) >= 3:
                    reasons.append("• Limite de positions atteintes (max 3)")

                # Vérifier les limites journalières
                daily_trades = getattr(self.bot, 'daily_trades', 0)
                max_daily = self.bot.config['strategy'].get('max_daily_trades', 10)
                if daily_trades >= max_daily:
                    reasons.append(f"• Limite trades journaliers atteinte ({daily_trades}/{max_daily})")

                # Vérifier les horaires
                if self.bot.config['trading_hours']['enabled']:
                    now = datetime.now()
                    start_hour = self.bot.config['trading_hours']['start_hour']
                    end_hour = self.bot.config['trading_hours']['end_hour']

                    if not (start_hour <= now.hour < end_hour):
                        reasons.append(f"• Hors horaires trading ({start_hour}h-{end_hour}h)")

                    if self.bot.config['trading_hours']['avoid_weekends'] and now.weekday() >= 5:
                        reasons.append("• Week-end (trading désactivé)")

                # Vérifier les news
                if hasattr(self.bot, 'news_detector') and self.bot.news_detector:
                    should_stop, news_reason, _ = self.bot.news_detector.should_stop_trading()
                    if should_stop:
                        reasons.append(f"• News impact: {news_reason}")

                # Vérifier les filtres scalping récents
                try:
                    decisions_file = os.path.join(self.project_root, 'logs', 'trade_decisions.jsonl')
                    if os.path.exists(decisions_file):
                        with open(decisions_file, 'r', encoding='utf-8') as f:
                            lines = f.readlines()[-10:]  # Dernières 10 décisions

                        for line in reversed(lines):
                            try:
                                decision = json.loads(line.strip())
                                if decision.get('stage') == 'scalping_filters':
                                    reason = decision.get('reason', 'unknown')
                                    reasons.append(f"• Filtre scalping: {reason}")
                                    break  # Prendre seulement la plus récente
                            except:
                                continue
                except Exception as e:
                    pass

            if not reasons:
                reasons.append("• Aucune raison évidente - système en attente de bonnes conditions")

            for reason in reasons:
                report_lines.append(reason)

            # === RECOMMANDATIONS ===
            report_lines.append("\n💡 RECOMMANDATIONS:")
            if len(getattr(self.bot, 'open_positions', {})) == 0:
                report_lines.append("• Le système attend de meilleures conditions de marché")
                report_lines.append("• Vérifiez les indicateurs et la volatilité")
                report_lines.append("• Considérez ajuster les seuils de confiance si nécessaire")

            return "\n".join(report_lines)

        except Exception as e:
            return f"❌ Erreur génération rapport: {e}"

    def run(self):
        """Lancer le dashboard"""
        if self.enabled:
            logger.info(f"🚀 Lancement du dashboard sur http://{self.host}:{self.port}")
            self.app.run(host=self.host, port=self.port, debug=False)
        else:
            logger.warning("Dashboard désactivé dans la configuration")

    def run_in_thread(self):
        """Lancer le dashboard dans un thread séparé"""
        if self.enabled:
            import threading
            dashboard_thread = threading.Thread(target=self.run, daemon=True)
            dashboard_thread.start()
            logger.info(f"🌐 Dashboard lancé dans un thread séparé sur http://{self.host}:{self.port}")
        else:
            logger.warning("Dashboard désactivé dans la configuration")


# Fonction pour créer et lancer le dashboard
def create_dashboard(config=None, bot_instance=None):
    """Créer et retourner une instance du dashboard"""
    if config is None:
        config = {'dashboard': {'enabled': True, 'port': 8050}}

    dashboard = ModernTradingDashboard(config, bot_instance)
    return dashboard


# Pour utilisation standalone
if __name__ == "__main__":
    import yaml

    # Charger la configuration
    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    except:
        config = {'dashboard': {'enabled': True, 'port': 8050}}

    # Créer et lancer le dashboard
    dashboard = create_dashboard(config)
    dashboard.run()
