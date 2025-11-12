"""
Dashboard Web Interactif pour le Trading Bot
Suivi en temps réel des performances et positions
"""

import dash
from dash import dcc, html, Input, Output, State
import plotly.graph_objs as go
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import logging
import psutil
import subprocess
import threading
import yaml

# Dash Bootstrap Components pour interface moderne
try:
    import dash_bootstrap_components as dbc # type: ignore
    HAS_DBC = True
except ImportError:
    HAS_DBC = False
    # Fallback si dbc n'est pas installé
    dbc = None

logger = logging.getLogger(__name__)

# Variable globale pour stocker l'instance du dashboard
_dashboard_instance = None


class TradingDashboard:
    """Dashboard web pour monitoring du bot"""

    def __init__(self, config, bot_instance=None):
        """
        Initialiser le dashboard

        Args:
            config: Configuration du bot
            bot_instance: Instance du bot (pour données en temps réel)
        """
        self.config = config
        self.bot = bot_instance
        self.enabled = config.get('dashboard', {}).get('enabled', False)

        # Définir la racine du projet pour des chemins de fichiers robustes
        # Le fichier actuel est dans core/, donc on remonte d'un niveau
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # Si pas d'instance de bot, essayer de se connecter directement à MT5
        self.mt5_connector = None
        if not self.bot and self.enabled and 'mt5' in config:
            try:
                from core.mt5_connector import MT5Connector
                self.mt5_connector = MT5Connector(config['mt5'])
                if self.mt5_connector.connect():
                    logger.info("✅ Dashboard connecté directement à MT5")
                else:
                    logger.warning("⚠️ Dashboard ne peut pas se connecter à MT5")
            except Exception as e:
                import traceback
                logger.warning(f"⚠️ Impossible de charger MT5Connector: {e}")
                logger.warning(f"Type d'erreur: {type(e)}")
                logger.warning(f"Traceback: {traceback.format_exc()}")

        if not self.enabled:
            logger.info("ℹ️  Dashboard Web désactivé")
            return

        # Configuration dashboard
        self.port = config.get('dashboard', {}).get('port', 8050)
        self.host = config.get('dashboard', {}).get('host', '127.0.0.1')
        self.auto_open = config.get('dashboard', {}).get('auto_open_browser', True)

        # Créer l'application Dash
        if HAS_DBC:
            self.app = dash.Dash(__name__, external_stylesheets=[dbc.themes.LUMEN], suppress_callback_exceptions=True)
        else:
            self.app = dash.Dash(__name__, suppress_callback_exceptions=True)
        self._setup_layout()
        self._setup_callbacks()

        # Stocker l'instance globale pour les callbacks
        global _dashboard_instance
        _dashboard_instance = self

        self._setup_button_callbacks()

        logger.info(f"✅ Dashboard Web prêt sur http://{self.host}:{self.port}")

    def _setup_layout(self):
        """Configurer le layout du dashboard"""
        if not HAS_DBC:
            self.app.layout = html.Div("Dash Bootstrap Components n'est pas installé. Le dashboard ne peut pas se charger.")
            return

        def create_stat_card(title, element_id, color):
            return dbc.Card(
                dbc.CardBody([
                    html.H4(title, className="card-title text-center"),
                    html.H2(id=element_id, className=f"text-center text-{color}")
                ]),
                className="shadow-sm"
            )

        self.app.layout = dbc.Container(fluid=True, children=[
            html.H1("🤖 GOLD Trading Bot - Dashboard", className="text-center my-4"),

            dcc.Interval(id='interval-component', interval=5000, n_intervals=0),
            dcc.Interval(id='logs-interval-component', interval=2000, n_intervals=0),

            dbc.Row([
                dbc.Col(create_stat_card("💰 Balance", "balance-display", "success"), md=3),
                dbc.Col(create_stat_card("📊 Profit Jour", "daily-profit-display", "primary"), md=3),
                dbc.Col(create_stat_card("📈 Win Rate", "winrate-display", "info"), md=3),
                dbc.Col(create_stat_card("🔄 Trades Jour", "trades-display", "warning"), md=3),
            ], className="mb-4"),

            dbc.Card(dbc.CardBody(dcc.Graph(id='performance-graph')), className="mb-4 shadow"),

            dbc.Row([
                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H2("📊 Positions Ouvertes", className="text-center mb-3"),
                    html.Div(id='positions-table')
                ]), className="shadow"), md=7),
                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H2("📜 Derniers Trades", className="text-center mb-3"),
                    html.Div(id='trades-history', style={"maxHeight": "400px", "overflowY": "auto"})
                ]), className="shadow"), md=5),
            ], className="mb-4"),

            html.H2("🧠 Entraînement & IA", className="text-center my-4"),
            dbc.Row([
                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H4("📊 Métriques Modèle Batch", className="card-title text-center"),
                    html.Div(id='model-metrics')
                ]), className="shadow h-100"), md=4),
                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H4("🔥 Apprentissage LIVE", className="card-title text-center text-danger"),
                    html.Div(id='online-learning-metrics')
                ]), className="shadow h-100", color="warning", inverse=True), md=4),
                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H4("⚙️ Status Entraînement", className="card-title text-center"),
                    html.Div(id='training-status')
                ]), className="shadow h-100"), md=4),
            ], className="mb-4"),

            dbc.Row([
                dbc.Col(dbc.Card(dbc.CardBody(dcc.Graph(id='model-performance-graph')), className="shadow"), md=6),
                dbc.Col(dbc.Card(dbc.CardBody(dcc.Graph(id='online-learning-graph')), className="shadow", color="light"), md=6),
            ], className="mb-4"),

            html.H2("📰 Intelligence de Marché", className="text-center my-4"),
            dbc.Row([
                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H4("🌐 Sentiment Web", className="card-title text-center"),
                    html.Div(id='web-sentiment-metrics')
                ]), className="shadow h-100"), md=4),
                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H4("📈 Données Macro", className="card-title text-center"),
                    html.Div(id='macro-data-metrics')
                ]), className="shadow h-100"), md=4),
                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H4("🎯 Recommandation Finale", className="card-title text-center text-success"),
                    html.Div(id='market-recommendation')
                ]), className="shadow h-100", color="success", inverse=True), md=4),
            ], className="mb-4"),

            dbc.Row([
                dbc.Col(dbc.Card(dbc.CardBody(dcc.Graph(id='sentiment-trend-graph')), className="shadow"), md=6),
                dbc.Col(dbc.Card(dbc.CardBody(dcc.Graph(id='macro-impact-graph')), className="shadow"), md=6),
            ], className="mb-4"),

            html.H2("⚙️ Status Système & Contrôles", className="text-center my-4"),
            dbc.Row([
                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H4("🖥️ État du Système", className="card-title text-center"),
                    html.Div(id='system-status')
                ]), className="shadow h-100"), md=6),
                dbc.Col(dbc.Card(dbc.CardBody([
                    html.H4("🎛️ Contrôles Rapides", className="card-title text-center"),
                    dbc.Row([
                        dbc.Col(dbc.Button("▶️ Démarrer Bot", id='start-bot-btn', color="success", className="w-100"), width=6),
                        dbc.Col(dbc.Button("⏹️ Arrêter Bot", id='stop-bot-btn', color="danger", className="w-100"), width=6),
                    ], className="mb-2"),
                    dbc.Row([
                        dbc.Col(dbc.Button("🔄 Redémarrer", id='restart-bot-btn', color="warning", className="w-100"), width=6),
                        dbc.Col(dbc.Button("📋 Voir Logs", id='view-logs-btn', color="info", className="w-100"), width=6),
                    ], className="mb-2"),
                    dbc.Row([
                        dbc.Col(dbc.Button("⚙️ Configuration", id='config-btn', color="secondary", className="w-100"), width=6),
                        dbc.Col(dbc.Button("📊 Backtest", id='backtest-btn', color="primary", className="w-100"), width=6),
                    ]),
                ]), className="shadow h-100"), md=6),
            ], className="mb-4"),

            dbc.Card(dbc.CardBody([
                html.H2(" Logs Système (Fichier)", className="text-center mb-3"),
                dcc.Textarea(
                    id='logs-viewer',
                    value='Chargement des logs...',
                    className="bg-dark text-light",
                    style={
                        'width': '100%',
                        'height': '300px',
                        'fontFamily': 'monospace',
                        'fontSize': '12px',
                        'border': 'none',
                        'borderRadius': '5px',
                    },
                    readOnly=True
                )
            ]), className="mb-4 shadow"),

            # Ajouter les styles CSS pour l'animation
            dcc.Markdown(
                "<style>@keyframes blink {0%{opacity:1;}50%{opacity:0.3;}100%{opacity:1;}}</style>",
                dangerously_allow_html=True
            )
        ])

        # Modals
        self.app.layout = html.Div([
            self.app.layout,
            self._create_config_modal(),
            self._create_test_trade_modal(),
            self._create_training_report_modal()
        ])

    def _setup_callbacks(self):
        """Configurer les callbacks pour mise à jour en temps réel"""

        @self.app.callback(
            [Output('balance-display', 'children'),
             Output('daily-profit-display', 'children'),
             Output('daily-profit-display', 'style'),
             Output('winrate-display', 'children'),
             Output('trades-display', 'children'),
             Output('performance-graph', 'figure'),
             Output('positions-table', 'children'),
             Output('trades-history', 'children'),
             Output('model-metrics', 'children'),
             Output('online-learning-metrics', 'children'),
             Output('training-status', 'children'),
             Output('model-performance-graph', 'figure'),
             Output('online-learning-graph', 'figure'),
             Output('web-sentiment-metrics', 'children'),
             Output('macro-data-metrics', 'children'),
             Output('market-recommendation', 'children'),
             Output('sentiment-trend-graph', 'figure'),
             Output('macro-impact-graph', 'figure'),
             Output('system-status', 'children'),
             Output('logs-viewer', 'value')],
            [Input('interval-component', 'n_intervals')]
        )
        def update_dashboard(n):
            """Mettre à jour toutes les données du dashboard"""
            try:
                # Récupérer données du bot ou directement depuis MT5
                if self.bot and hasattr(self.bot, 'mt5') and self.bot.mt5 and self.bot.mt5.is_connected:
                    # Données réelles du bot connecté à MT5
                    balance = getattr(self.bot, 'current_balance', 0)
                    daily_profit = getattr(self.bot, 'daily_profit', 0)
                    total_trades = getattr(self.bot, 'total_trades', 0)
                    winning_trades = getattr(self.bot, 'winning_trades', 0)
                    daily_trades = getattr(self.bot, 'daily_trades', 0)
                    positions = getattr(self.bot, 'open_positions', {})

                    # Vérifier si les données sont réalistes (pas à zéro)
                    if balance <= 0:
                        # Si balance à zéro, essayer de récupérer depuis MT5 directement
                        if hasattr(self.bot, 'mt5') and self.bot.mt5:
                            balance = self.bot.mt5.get_balance() or 0
                            if balance > 0:
                                self.bot.current_balance = balance
                elif self.mt5_connector and self.mt5_connector.is_connected:
                    # Dashboard connecté directement à MT5
                    balance = self.mt5_connector.get_balance() or 0
                    daily_profit = 0  # Non disponible directement
                    total_trades = 0  # Non disponible directement
                    winning_trades = 0  # Non disponible directement
                    daily_trades = 0  # Non disponible directement
                    positions = self.mt5_connector.get_open_positions() or {}
                else:
                    # Mode test/démo - pas de connexion MT5
                    import random
                    balance = 10000 + (n * 5)  # Simulation croissance
                    daily_profit = random.uniform(-50, 100)
                    total_trades = min(n, 20)
                    winning_trades = int(total_trades * 0.65)  # 65% win rate
                    daily_trades = min(n // 2, 8)
                    positions = {}

                # Calculer win rate
                win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0

                # Style pour profit (vert si positif, rouge si négatif)
                profit_style = {
                    'color': 'var(--bs-success)' if daily_profit >= 0 else 'var(--bs-danger)',
                    'textAlign': 'center'
                }

                # Formater les affichages
                balance_text = f"${balance:,.2f}"
                profit_text = f"${daily_profit:+.2f}"
                winrate_text = f"{win_rate:.1f}%"
                trades_text = f"{daily_trades}"

                # Graphique de performance
                performance_fig = self._create_performance_graph()

                # Table des positions
                positions_table = self._create_positions_table(positions)

                # Historique des trades
                trades_history = self._create_trades_history()

                # Métriques du modèle
                model_metrics = self._create_model_metrics()

                # Métriques apprentissage online
                online_metrics = self._create_online_learning_metrics()

                # Status d'entraînement
                training_status = self._create_training_status()

                # Graphique de performance du modèle
                model_perf_fig = self._create_model_performance_graph()

                # Graphique apprentissage online
                online_learning_fig = self._create_online_learning_graph()

                # Métriques intelligence de marché
                web_sentiment_metrics = self._create_web_sentiment_metrics()
                macro_data_metrics = self._create_macro_data_metrics()
                market_recommendation = self._create_market_recommendation()

                # Graphiques intelligence de marché
                sentiment_trend_fig = self._create_sentiment_trend_graph()
                macro_impact_fig = self._create_macro_impact_graph()

                # Status système
                system_status = self._create_system_status()
                logs_content = self._get_logs_content()

                return (balance_text, profit_text, profit_style, winrate_text,
                        trades_text, performance_fig, positions_table, trades_history,
                        model_metrics, online_metrics, training_status, model_perf_fig,
                        online_learning_fig, web_sentiment_metrics, macro_data_metrics,
                        market_recommendation, sentiment_trend_fig, macro_impact_fig,
                        system_status, logs_content)

            except Exception as e:
                logger.error(f"Erreur mise à jour dashboard: {e}")
                # Retourner des valeurs par défaut en cas d'erreur
                empty_fig = go.Figure()
                empty_fig.update_layout(
                    title="En attente de données...",
                    xaxis_title="Temps",
                    yaxis_title="Balance ($)"
                )
                empty_model_fig = go.Figure()
                empty_model_fig.update_layout(
                    title="En attente de données modèle...",
                    xaxis_title="Temps",
                    yaxis_title="Score"
                )
                return ("$0.00", "$0.00", {'textAlign': 'center'}, "0%", "0",
                        empty_fig,
                        html.Div("Aucune position", style={'textAlign': 'center', 'padding': '20px'}),
                        html.Div("Aucun trade", style={'textAlign': 'center', 'padding': '20px'}),
                        html.Div("Chargement...", style={'textAlign': 'center', 'padding': '20px'}),
                        html.Div("Chargement...", style={'textAlign': 'center', 'padding': '20px'}),
                        html.Div("Chargement...", style={'textAlign': 'center', 'padding': '20px'}),
                        empty_model_fig,
                        empty_model_fig,
                        html.Div("Chargement sentiment...", style={'textAlign': 'center', 'padding': '20px'}),
                        html.Div("Chargement macro...", style={'textAlign': 'center', 'padding': '20px'}),
                        html.Div("🤔 HOLD", style={'textAlign': 'center', 'padding': '20px'}),
                        empty_fig,
                        empty_fig,
                        html.Div("Chargement...", style={'textAlign': 'center', 'padding': '20px'}),
                        "Chargement des logs...")

    def _setup_button_callbacks(self):
        """Configurer les callbacks pour les boutons"""
        # Note: Les callbacks sont définis avec self.app.callback au lieu de @_dashboard_instance

        @self.app.callback(
            Output('start-bot-btn', 'children'),
            [Input('start-bot-btn', 'n_clicks')]
        )
        def start_bot_callback(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    pid_file = os.path.join(self.project_root, 'bot.pid')
                    # Vérifier si le bot n'est pas déjà en cours
                    if os.path.exists(pid_file):
                        logger.warning("⚠️ Le bot semble déjà actif (fichier bot.pid trouvé).")
                        return "▶️ Bot déjà actif"
                    else:
                        # Lancer le bot en arrière-plan
                        # Utiliser le chemin absolu vers le projet
                        subprocess.Popen(['python', 'gold_bot.py'],
                                       cwd=self.project_root,
                                       creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)
                        logger.info("🚀 Commande de démarrage du bot envoyée.")
                        return "▶️ Démarrage..."
                except Exception as e:
                    logger.error(f"Erreur démarrage bot: {e}")
                    return "❌ Erreur démarrage"
            return "▶️ Démarrer Bot"

        @self.app.callback(
            Output('stop-bot-btn', 'children'),
            [Input('stop-bot-btn', 'n_clicks')]
        )
        def stop_bot_callback(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    pid_file = os.path.join(self.project_root, 'bot.pid')
                    if os.path.exists(pid_file):
                        with open(pid_file, 'r') as f:
                            pid = int(f.read().strip())
                        
                        logger.info(f"⏹️ Tentative d'arrêt du bot avec PID: {pid}")
                        p = psutil.Process(pid)
                        p.kill() # ou p.terminate() pour un arrêt plus propre
                        
                        # Le fichier PID sera supprimé par le bot lui-même, mais on peut forcer
                        # os.remove(pid_file)
                        
                        return "⏹️ Arrêt en cours..."
                    else:
                        logger.warning("⏹️ Aucun fichier bot.pid trouvé. Le bot n'est probablement pas en cours.")
                        return "⏹️ Aucun bot trouvé"
                except Exception as e:
                    logger.error(f"Erreur arrêt bot: {e}")
                    return "❌ Erreur arrêt"
            return "⏹️ Arrêter Bot"

        @self.app.callback(
            Output('restart-bot-btn', 'children'),
            [Input('restart-bot-btn', 'n_clicks')]
        )
        def restart_bot_callback(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    # D'abord arrêter le bot via le fichier PID
                    pid_file = os.path.join(self.project_root, 'bot.pid')
                    if os.path.exists(pid_file):
                        with open(pid_file, 'r') as f:
                            pid = int(f.read().strip())
                        logger.info(f"🔄 Redémarrage: Arrêt du processus {pid}...")
                        p = psutil.Process(pid)
                        p.kill()

                    # Attendre un peu puis redémarrer
                    def restart():
                        import time
                        time.sleep(3) # Laisser le temps au système de libérer le processus
                        logger.info("🔄 Redémarrage: Lancement du nouveau processus...")
                        subprocess.Popen(['python', 'gold_bot.py'],
                                       cwd=self.project_root,
                                       creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)

                    threading.Thread(target=restart, daemon=True).start()
                    logger.info("✅ Commande de redémarrage envoyée.")
                    return "🔄 Redémarrage..."
                except Exception as e:
                    logger.error(f"Erreur redémarrage bot: {e}")
                    return "❌ Erreur redémarrage"
            return "🔄 Redémarrer"

        @self.app.callback(
            Output('view-logs-btn', 'children'),
            [Input('view-logs-btn', 'n_clicks')]
        )
        def view_logs_callback(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    # Utiliser un chemin absolu pour le fichier de logs
                    log_file = os.path.join(self.project_root, 'logs', 'gold_bot.log')
                    if os.path.exists(log_file):
                        if os.name == 'nt':  # Windows
                            os.startfile(log_file)
                        else:  # Linux/Mac
                            import subprocess
                            subprocess.run(['xdg-open', log_file], check=False)
                        return "📋 Logs ouverts"
                    else:
                        return "📋 Aucun log trouvé"
                except Exception as e:
                    logger.error(f"Erreur ouverture logs: {e}")
                    # Fallback: afficher les logs dans la console du dashboard
                    try: # Tenter de lire le fichier de logs
                        with open(os.path.join(self.project_root, 'logs', 'gold_bot.log'), 'r', encoding='utf-8', errors='ignore') as f:
                            logs_content = f.read()[-2000:]  # Derniers 2000 caractères
                        logger.info(f"Contenu des logs:\n{logs_content}")
                        return "📋 Logs affichés (console)"
                    except:
                        return "❌ Erreur ouverture"
            return "📋 Voir Logs"

        @self.app.callback(
            Output('config-modal', 'is_open') if HAS_DBC else Output('config-modal', 'style'),
            [Input('config-btn', 'n_clicks'), Input('config-cancel-btn', 'n_clicks'), Input('config-save-btn', 'n_clicks')],
            [State('config-modal', 'is_open') if HAS_DBC else State('config-modal', 'style'),
             State('config-mt5-login', 'value'),
             State('config-mt5-password', 'value'),
             State('config-mt5-server', 'value'),
             State('config-mt5-symbol', 'value'),
             State('config-trading-mode', 'value'),
             State('config-capital-profile', 'value'),
             State('config-telegram-enabled', 'value') if HAS_DBC else State('config-telegram-enabled', 'value'),
             State('config-telegram-token', 'value'),
             State('config-telegram-chat-id', 'value'),
             State('config-dashboard-enabled', 'value'),
             State('config-dashboard-port', 'value'),
             State('config-dashboard-auto-open', 'value'),
             State('config-news-enabled', 'value'),
             State('config-news-trading', 'value'),
             State('config-news-stop-before', 'value')]
        )
        def config_modal_callback(n_clicks_config, n_clicks_cancel, n_clicks_save, is_open, 
                                mt5_login, mt5_password, mt5_server, mt5_symbol,
                                trading_mode, capital_profile, telegram_enabled, telegram_token, telegram_chat_id,
                                dashboard_enabled, dashboard_port, dashboard_auto_open,
                                news_enabled, news_trading, news_stop_before):
            ctx = dash.callback_context
            if not ctx.triggered:
                return is_open  # Préserver l'état actuel lors du rechargement de page
            
            trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
            
            # Ouvrir le modal
            if trigger_id == 'config-btn':
                return True if HAS_DBC else {'display': 'block', 'position': 'fixed', 'zIndex': 1, 'left': 0, 'top': 0, 'width': '100%', 'height': '100%', 'overflow': 'auto', 'backgroundColor': 'rgba(0,0,0,0.4)'}
            
            # Fermer le modal
            elif trigger_id == 'config-cancel-btn':
                return False if HAS_DBC else {'display': 'none'}
            
            # Sauvegarder et fermer
            elif trigger_id == 'config-save-btn':
                try:
                    # Charger la config actuelle
                    config = _dashboard_instance._load_config()
                    
                    # Mettre à jour avec les nouvelles valeurs
                    if 'mt5' not in config:
                        config['mt5'] = {}
                    config['mt5']['login'] = int(mt5_login) if mt5_login else 0
                    config['mt5']['password'] = mt5_password or ''
                    config['mt5']['server'] = mt5_server or ''
                    config['mt5']['symbol'] = mt5_symbol or 'XAUUSD'
                    
                    if 'trading' not in config:
                        config['trading'] = {}
                    config['trading']['mode'] = trading_mode or 'demo'
                    config['trading']['capital_profile'] = capital_profile or 'micro'
                    
                    if 'notifications' not in config:
                        config['notifications'] = {}
                    config['notifications']['enabled'] = bool(telegram_enabled)
                    config['notifications']['telegram_bot_token'] = telegram_token or ''
                    config['notifications']['telegram_chat_id'] = telegram_chat_id or ''
                    
                    if 'dashboard' not in config:
                        config['dashboard'] = {}
                    config['dashboard']['enabled'] = bool(dashboard_enabled)
                    config['dashboard']['port'] = int(dashboard_port) if dashboard_port else 8050
                    config['dashboard']['auto_open_browser'] = bool(dashboard_auto_open)
                    
                    if 'news' not in config:
                        config['news'] = {}
                    config['news']['enabled'] = bool(news_enabled)
                    config['news']['enable_news_trading'] = bool(news_trading)
                    config['news']['stop_before_news_min'] = int(news_stop_before) if news_stop_before else 15
                    
                    # Sauvegarder
                    if _dashboard_instance._save_config(config):
                        logger.info("✅ Configuration sauvegardée avec succès")
                        return False if HAS_DBC else {'display': 'none'}
                    else:
                        logger.error("❌ Erreur lors de la sauvegarde")
                        return True if HAS_DBC else {'display': 'block', 'position': 'fixed', 'zIndex': 1, 'left': 0, 'top': 0, 'width': '100%', 'height': '100%', 'overflow': 'auto', 'backgroundColor': 'rgba(0,0,0,0.4)'}
                        
                except Exception as e:
                    logger.error(f"Erreur sauvegarde config: {e}")
                    return True if HAS_DBC else {'display': 'block', 'position': 'fixed', 'zIndex': 1, 'left': 0, 'top': 0, 'width': '100%', 'height': '100%', 'overflow': 'auto', 'backgroundColor': 'rgba(0,0,0,0.4)'}
            
            return is_open

        @self.app.callback(
            Output('config-btn', 'children'),
            [Input('config-btn', 'n_clicks')]
        )
        def config_btn_callback(n_clicks):
            if n_clicks and n_clicks > 0:
                return "⚙️ Configuration"
            return "⚙️ Configuration"

        @self.app.callback(
            Output('backtest-btn', 'children'),
            [Input('backtest-btn', 'n_clicks')]
        )
        def backtest_callback(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    # Lancer un backtest rapide
                    def run_backtest():
                        try:
                            # Importer et lancer un backtest simple
                            from backtester_advanced import AdvancedBacktester
                            from advanced_ml_model import AdvancedTradingMLModel
                            from technical_indicators import TechnicalIndicators
                            import yaml

                            with open(os.path.join(self.project_root, 'config.yaml'), 'r', encoding='utf-8') as f:
                                config = yaml.safe_load(f)

                            indicators = TechnicalIndicators(config['indicators'])
                            ml_model = AdvancedTradingMLModel(config['model'], project_root=self.project_root)

                            # Charger le modèle
                            if ml_model.load_model():
                                # Charger des données récentes pour backtest
                                import pandas as pd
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

                    threading.Thread(target=run_backtest, daemon=True).start()
                    return "📊 Backtest lancé..."
                except Exception as e:
                    logger.error(f"Erreur lancement backtest: {e}")
                    return "❌ Erreur backtest"
            return "📊 Backtest"

        @self.app.callback(
            Output('start-training-btn', 'children'),
            [Input('start-training-btn', 'n_clicks')]
        )
        def start_training_callback(n_clicks):
            if n_clicks and n_clicks > 0:
                try:
                    logger.info("=" * 60)
                    logger.info("🎓 BOUTON ENTRAÎNEMENT CLIQUÉ")
                    logger.info("=" * 60)

                    # Vérifier si un entraînement n'est pas déjà en cours
                    training_lock = os.path.join(self.project_root, 'models', 'training.lock')
                    if os.path.exists(training_lock):
                        logger.warning("⚠️ Un entraînement est déjà en cours (lock existe)")
                        return "🔄 Entraînement en cours..."

                    # Trouver le fichier CSV le plus récent dans data/
                    import glob
                    data_path = os.path.join(self.project_root, 'data')
                    csv_files = glob.glob(os.path.join(data_path, 'gold_history_*.csv'))

                    if csv_files:
                        # Prendre le fichier le plus récent
                        latest_csv = max(csv_files, key=os.path.getctime)
                        csv_path = latest_csv
                        file_size = os.path.getsize(csv_path) / (1024 * 1024)  # MB
                        logger.info(f"📁 Fichier CSV trouvé: {csv_path}")
                        logger.info(f"📊 Taille: {file_size:.2f} MB")

                        # Compter les lignes
                        with open(csv_path, 'r') as f:
                            line_count = sum(1 for _ in f) - 1  # -1 pour header
                        logger.info(f"📈 Données disponibles: {line_count:,} lignes")
                    else:
                        logger.warning("⚠️ Aucun fichier CSV trouvé dans data/")
                        logger.info("💡 Téléchargez les données avec: python -m tools.download_mt5_data")
                        return "❌ Pas de données CSV"

                    # Créer un fichier de log spécifique pour cet entraînement
                    log_dir = os.path.join(self.project_root, 'logs')
                    log_file = os.path.join(log_dir, f"training_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
                    os.makedirs(log_dir, exist_ok=True)

                    logger.info(f"📝 Logs détaillés dans: {log_file}")
                    logger.info("🚀 Lancement de l'entraînement en arrière-plan...")

                    # Lancer l'entraînement en arrière-plan avec logs complets
                    def run_training():
                        try:
                            logger.info("=" * 60)
                            logger.info("DÉBUT ENTRAÎNEMENT")
                            logger.info("=" * 60)

                            # Créer le lock
                            with open(training_lock, 'w') as f:
                                f.write(datetime.now().isoformat())

                            logger.info(f"🔒 Lock créé: {training_lock}")

                            # Lancer l'entraînement
                            logger.info(f"📦 Module: tools.train_from_csv")
                            logger.info(f"📄 Fichier: {csv_path}")

                            # Utiliser le bon chemin
                            result = subprocess.run(
                                ['python', '-m', 'tools.train_from_csv', csv_path],
                                cwd=os.getcwd(),
                                capture_output=True,
                                text=True
                            )

                            # Logger stdout et stderr
                            if result.stdout:
                                logger.info("📤 STDOUT:")
                                for line in result.stdout.split('\n'):
                                    if line.strip():
                                        logger.info(f"   {line}")

                            if result.stderr:
                                logger.warning("📤 STDERR:")
                                for line in result.stderr.split('\n'):
                                    if line.strip():
                                        logger.warning(f"   {line}")

                            if result.returncode == 0:
                                logger.info("=" * 60)
                                logger.info("✅ ENTRAÎNEMENT TERMINÉ AVEC SUCCÈS")
                                logger.info("=" * 60)

                                # Vérifier les fichiers créés
                                models_path = os.path.join(self.project_root, 'models')
                                if os.path.exists(os.path.join(models_path, 'models_report.json')):
                                    logger.info("✅ Rapport généré: models/models_report.json")

                                pkl_files = [f for f in os.listdir(models_path) if f.endswith('.pkl')]
                                logger.info(f"✅ Modèles créés: {len(pkl_files)}")
                                for pkl in pkl_files:
                                    size = os.path.getsize(os.path.join(models_path, pkl)) / 1024
                                    logger.info(f"   • {pkl} ({size:.1f} KB)")
                            else:
                                logger.error("=" * 60)
                                logger.error(f"❌ ENTRAÎNEMENT ÉCHOUÉ (code: {result.returncode})")
                                logger.error("=" * 60)

                        except Exception as e:
                            logger.error("=" * 60)
                            logger.error(f"❌ ERREUR CRITIQUE: {e}")
                            logger.error("=" * 60)
                            import traceback
                            logger.error(traceback.format_exc())
                        finally:
                            # Supprimer le lock
                            if os.path.exists(training_lock):
                                os.remove(training_lock)
                                logger.info(f"🔓 Lock supprimé: {training_lock}")

                    threading.Thread(target=run_training, daemon=True).start()
                    logger.info("✅ Thread d'entraînement démarré")
                    logger.info("💡 Consultez les logs pour suivre la progression")
                    return "🔄 Entraînement lancé..."

                except Exception as e:
                    logger.error("=" * 60)
                    logger.error(f"❌ ERREUR LANCEMENT: {e}")
                    logger.error("=" * 60)
                    import traceback
                    logger.error(traceback.format_exc())
                    return "❌ Erreur entraînement"
            return "🔄 Lancer Entraînement"

        @self.app.callback(
            [Output('view-report-btn', 'children'),
             Output('training-report-modal', 'is_open')],
            [Input('view-report-btn', 'n_clicks'),
             Input('close-report-modal', 'n_clicks')],
            [State('training-report-modal', 'is_open')]
        )
        def view_report_callback(n_clicks_open, n_clicks_close, is_open):
            """Afficher le rapport d'entraînement dans un modal"""
            from dash import callback_context

            if not callback_context.triggered:
                return "📊 Voir Rapport Détaillé", False

            trigger_id = callback_context.triggered[0]['prop_id'].split('.')[0]

            if trigger_id == 'view-report-btn' and n_clicks_open:
                # Ouvrir le modal
                return "📊 Rapport Ouvert", True
            elif trigger_id == 'close-report-modal' and n_clicks_close:
                # Fermer le modal
                return "📊 Voir Rapport Détaillé", False

            return "📊 Voir Rapport Détaillé", is_open

        @self.app.callback(
            Output('training-report-content', 'children'),
            [Input('training-report-modal', 'is_open')]
        )
        def update_report_content(is_open):
            """Mettre à jour le contenu du rapport quand le modal s'ouvre"""
            if not is_open:
                return html.Div()

            try:
                report_file = os.path.join(self.project_root, 'models', 'models_report.json')

                if not os.path.exists(report_file):
                    return html.Div([
                        html.H4("⚠️ Aucun rapport disponible", style={'color': '#e67e22'}),
                        html.P("Entraînez d'abord le modèle avec:"),
                        html.Pre("python -m tools.train_from_csv data/gold_history_latest.csv"),
                        html.P("ou"),
                        html.Pre("TRAIN_MANUAL_FIRST.bat")
                    ], style={'padding': '20px'})

                # Charger le rapport
                with open(report_file, 'r') as f:
                    report = json.load(f)

                # Créer l'affichage du rapport
                content = []

                # En-tête
                content.append(html.H4(f"📊 Rapport généré le {report.get('generated_at', 'N/A')}"))
                content.append(html.Hr())

                # Modèles disponibles
                models = report.get('models', {})

                if not models:
                    content.append(html.P("Aucun modèle entraîné"))
                else:
                    content.append(html.H5(f"🤖 {len(models)} Modèle(s) Entraîné(s)"))
                    content.append(html.Br())

                    # Tableau des modèles
                    for model_name, model_data in models.items():
                        metrics = model_data.get('metrics', {})

                        model_card = html.Div([
                            html.H6(f"📦 {model_name}", style={'color': '#3498db', 'fontWeight': 'bold'}),
                            html.Div([
                                html.Div([
                                    html.Span("✅ Précision Test: ", style={'fontWeight': 'bold'}),
                                    html.Span(f"{metrics.get('test_accuracy', 0):.2%}", style={'color': '#27ae60', 'fontSize': '16px'})
                                ], style={'marginBottom': '5px'}),
                                html.Div([
                                    html.Span("🎯 F1-Score: ", style={'fontWeight': 'bold'}),
                                    html.Span(f"{metrics.get('f1', 0):.3f}", style={'color': '#e67e22'})
                                ], style={'marginBottom': '5px'}),
                                html.Div([
                                    html.Span("📊 Précision: ", style={'fontWeight': 'bold'}),
                                    html.Span(f"{metrics.get('precision', 0):.3f}", style={'color': '#9b59b6'})
                                ], style={'marginBottom': '5px'}),
                                html.Div([
                                    html.Span("🔍 Rappel: ", style={'fontWeight': 'bold'}),
                                    html.Span(f"{metrics.get('recall', 0):.3f}", style={'color': '#1abc9c'})
                                ], style={'marginBottom': '5px'}),
                                html.Div([
                                    html.Span("📈 ROC AUC: ", style={'fontWeight': 'bold'}),
                                    html.Span(f"{metrics.get('roc_auc', 0):.3f}", style={'color': '#34495e'})
                                ], style={'marginBottom': '5px'}),
                                html.Div([
                                    html.Span("📚 Échantillons Train: ", style={'fontWeight': 'bold'}),
                                    html.Span(f"{model_data.get('train_samples', 0):,}")
                                ], style={'marginBottom': '5px'}),
                                html.Div([
                                    html.Span("🧪 Échantillons Test: ", style={'fontWeight': 'bold'}),
                                    html.Span(f"{model_data.get('test_samples', 0):,}")
                                ], style={'marginBottom': '5px'}),
                            ], style={'padding': '15px', 'backgroundColor': '#f8f9fa', 'borderRadius': '5px', 'marginBottom': '10px'})
                        ], style={'marginBottom': '20px', 'padding': '15px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'})

                        content.append(model_card)

                # Résumé global
                if models:
                    accuracies = [m.get('metrics', {}).get('test_accuracy', 0) for m in models.values()]
                    avg_accuracy = sum(accuracies) / len(accuracies)
                    best_accuracy = max(accuracies)

                    content.append(html.Hr())
                    content.append(html.H5("📈 Résumé Global"))
                    content.append(html.Div([
                        html.Div([
                            html.Span("🎯 Précision Moyenne: ", style={'fontWeight': 'bold'}),
                            html.Span(f"{avg_accuracy:.2%}", style={'color': '#3498db', 'fontSize': '18px'})
                        ], style={'marginBottom': '10px'}),
                        html.Div([
                            html.Span("🏆 Meilleure Précision: ", style={'fontWeight': 'bold'}),
                            html.Span(f"{best_accuracy:.2%}", style={'color': '#27ae60', 'fontSize': '18px'})
                        ])
                    ], style={'padding': '15px', 'backgroundColor': '#d5f4e6', 'borderRadius': '5px'}))

                return html.Div(content)

            except Exception as e:
                logger.error(f"Erreur affichage rapport: {e}")
                return html.Div([
                    html.H4("❌ Erreur lors du chargement du rapport", style={'color': '#e74c3c'}),
                    html.P(f"Erreur: {str(e)}"),
                    html.P("Vérifiez que le fichier models/models_report.json est valide")
                ], style={'padding': '20px'})

    def _create_performance_graph(self):
        """Créer le graphique de performance"""
        try:
            # Utiliser un chemin absolu
            log_file = os.path.join(self.project_root, 'logs', 'gold_bot.log')

            if not os.path.exists(log_file):
                # Graphique vide si pas de données
                fig = go.Figure()
                fig.update_layout(
                    title="Pas encore de données",
                    xaxis_title="Temps",
                    yaxis_title="Balance ($)"
                )
                return fig

            # Créer graphique simple (sera amélioré avec vraies données)
            dates = pd.date_range(start=datetime.now() - timedelta(hours=6),
                                   end=datetime.now(), freq='5min')

            # Données simulées (à remplacer par vraies données)
            if self.bot:
                balance_values = [self.bot.current_balance] * len(dates)
            else:
                balance_values = [10000] * len(dates)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=dates,
                y=balance_values,
                mode='lines',
                name='Balance',
                line=dict(color='#27ae60', width=3)
            ))

            fig.update_layout(
                title="Évolution de la Balance",
                xaxis_title="Temps",
                yaxis_title="Balance ($)",
                hovermode='x unified',
                template='plotly_white'
            )

            return fig

        except Exception as e:
            logger.error(f"Erreur création graphique: {e}")
            return go.Figure()

    def _create_positions_table(self, positions):
        """Créer le tableau des positions ouvertes"""
        try:
            if not positions:
                return html.Div(
                    "Aucune position ouverte",
                    style={'textAlign': 'center', 'padding': '20px', 'color': '#7f8c8d'}
                )

            # Créer tableau HTML
            table_header = html.Thead(html.Tr([
                html.Th("Ticket", className="text-center"),
                html.Th("Direction", className="text-center"),
                html.Th("Lots", className="text-center"),
                html.Th("Prix Entrée", className="text-end"),
                html.Th("Prix Actuel", className="text-end"),
                html.Th("TP", className="text-end"),
                html.Th("SL", className="text-end"),
                html.Th("Profit", className="text-end")
            ]))

            rows = []
            for ticket, pos in positions.items():
                profit_color = '#27ae60' if pos.get('profit', 0) >= 0 else '#e74c3c'

                row = html.Tr([
                    html.Td(ticket, className="text-center"),
                    html.Td(pos.get('direction', 'N/A'), className="text-center"),
                    html.Td(f"{pos.get('lots', 0):.2f}", className="text-center"),
                    html.Td(f"{pos.get('entry_price', 0):.2f}", className="text-end"),
                    html.Td(f"{pos.get('current_price', 0):.2f}", className="text-end"),
                    html.Td(f"{pos.get('tp', 0):.2f}", className="text-end"),
                    html.Td(f"{pos.get('sl', 0):.2f}", className="text-end"),
                    html.Td(f"${pos.get('profit', 0):+.2f}",
                           style={'color': profit_color, 'fontWeight': 'bold'}, className="text-end")
                ])
                rows.append(row)

            table_body = html.Tbody(rows)

            return dbc.Table(
                [table_header, table_body],
                bordered=True,
                striped=True,
                hover=True,
                responsive=True,
                className="align-middle"
            )

        except Exception as e:
            logger.error(f"Erreur création tableau positions: {e}")
            return html.Div("Erreur chargement positions")

    def _create_trades_history(self):
        """Créer l'historique des derniers trades"""
        try:
            # Utiliser un chemin absolu
            history_file = os.path.join(self.project_root, 'logs', 'trades_history.json')

            if not os.path.exists(history_file):
                return html.Div(
                    "Aucun trade dans l'historique",
                    style={'textAlign': 'center', 'padding': '20px', 'color': '#7f8c8d'}
                )

            # Lire les 10 derniers trades
            with open(history_file, 'r') as f:
                trades = json.load(f)[-10:]

            if not trades:
                return html.Div("Aucun trade dans l'historique")

            # Créer liste de cards pour chaque trade
            trade_cards = []
            for trade in reversed(trades):  # Plus récent en premier
                profit = trade.get('profit', 0)
                profit_color = '#27ae60' if profit >= 0 else '#e74c3c'
                profit_emoji = "✅" if profit >= 0 else "❌"
                
                card = dbc.Card(
                    dbc.CardBody([
                        html.Div([
                            html.Span(f"{profit_emoji} {trade.get('direction', 'N/A')} ", className="fw-bold fs-6"),
                            html.Span(f"{trade.get('lots', 0):.2f} lots", className="ms-2"),
                        ]),
                        html.Div(
                            f"Prix: {trade.get('entry_price', 0):.2f} → {trade.get('exit_price', 0):.2f}",
                            className="my-1"
                        ),
                        html.Div(
                            f"Profit: ${profit:+.2f}",
                            className="fw-bold",
                            style={'color': profit_color}
                        ),
                        html.Div(
                            trade.get('timestamp', 'N/A'),
                            className="small text-muted mt-1"
                        )
                    ]),
                    className="mb-2",
                    style={'borderLeft': f'5px solid {profit_color}'}
                )
                trade_cards.append(card)

            return html.Div(trade_cards)

        except Exception as e:
            logger.error(f"Erreur création historique: {e}")
            return html.Div("Erreur chargement historique")

    def _create_model_metrics(self):
        """Créer l'affichage des métriques du modèle"""
        try:
            # Utiliser un chemin absolu
            report_file = os.path.join(self.project_root, 'models', 'models_report.json')

            if not os.path.exists(report_file):
                return html.Div("Aucun rapport de modèle disponible", style={'textAlign': 'center', 'padding': '20px'})

            with open(report_file, 'r') as f:
                report = json.load(f)

            if not report.get('models'):
                return html.Div("Aucun modèle entraîné", style={'textAlign': 'center', 'padding': '20px'})

            # Prendre le meilleur modèle
            best_model_key = report.get('best_model')
            if best_model_key and best_model_key in report['models']:
                model = report['models'][best_model_key]
                metrics = model.get('metrics', {})
            else:
                # Prendre le dernier modèle
                latest_key = list(report['models'].keys())[-1]
                model = report['models'][latest_key]
                metrics = model.get('metrics', {})

            # Créer l'affichage
            metrics_display = html.Div([
                dbc.Row([
                    dbc.Col(html.Span("Précision Test: ", className="fw-bold"), width=8),
                    dbc.Col(html.Span(f"{metrics.get('test_accuracy', 0):.1%}", className="text-primary"), width=4)
                ], className="mb-2"),

                dbc.Row([
                    dbc.Col(html.Span("F1-Score: ", className="fw-bold"), width=8),
                    dbc.Col(html.Span(f"{metrics.get('f1', 0):.3f}", className="text-warning"), width=4)
                ], className="mb-2"),

                dbc.Row([
                    dbc.Col(html.Span("ROC AUC: ", className="fw-bold"), width=8),
                    dbc.Col(html.Span(f"{metrics.get('roc_auc', 0):.3f}", className="text-success"), width=4)
                ], className="mb-2"),

                dbc.Row([
                    dbc.Col(html.Span("Échantillons: ", className="fw-bold"), width=8),
                    dbc.Col(html.Span(f"{int(metrics.get('train_samples', 0)):,}", className="text-secondary"), width=4)
                ], className="mb-2"),

                dbc.Row([
                    dbc.Col(html.Span("Taille Modèle: ", className="fw-bold"), width=8),
                    dbc.Col(html.Span(f"{model.get('size_mb', 0):.1f} MB", className="text-dark"), width=4)
                ])
            ])

            return metrics_display

        except Exception as e:
            logger.error(f"Erreur chargement métriques modèle: {e}")
            return html.Div("Erreur chargement métriques")

    def _create_training_status(self):
        """Créer l'affichage du status d'entraînement avec statistiques en temps réel"""
        try:
            models_path = os.path.join(self.project_root, 'models')
            # Vérifier si un entraînement est en cours
            training_lock = os.path.join(models_path, 'training.lock')
            is_training = os.path.exists(training_lock)

            # Lire le fichier de progression si l'entraînement est en cours
            training_progress = None
            training_logs = []

            if is_training: # Lire les fichiers de progression et de log
                # Lire progression
                if os.path.exists('models/training_progress.json'):
                    try:
                        with open('models/training_progress.json', 'r') as f:
                            training_progress = json.load(f)
                    except:
                        pass

                # Lire les derniers logs d'entraînement
                try:
                    import glob
                    log_path = os.path.join(self.project_root, 'logs')
                    log_files = glob.glob(os.path.join(log_path, 'training_*.log'))
                    if log_files:
                        latest_log = max(log_files, key=os.path.getctime)
                        with open(latest_log, 'r', encoding='utf-8', errors='ignore') as f:
                            training_logs = f.readlines()[-20:]  # Dernières 20 lignes
                except:
                    pass

            # Dernière date d'entraînement
            report_file = os.path.join(models_path, 'models_report.json')
            last_training = "Jamais"
            total_trainings = 0
            avg_accuracy = 0
            best_accuracy = 0

            # Status d'entraînement
            report = {}
            if os.path.exists(report_file):
                try:
                    with open(report_file, 'r') as f:
                        report = json.load(f)
                    if report.get('generated_at'):
                        # Convertir en datetime et formater
                        dt = datetime.fromisoformat(report['generated_at'].replace('Z', '+00:00'))
                        last_training = dt.strftime('%d/%m/%Y %H:%M')

                    # Calculer statistiques d'entraînement
                    models = report.get('models', {})
                    total_trainings = len(models)
                    if models:
                        accuracies = [m.get('metrics', {}).get('test_accuracy', 0) for m in models.values()]
                        avg_accuracy = sum(accuracies) / len(accuracies) if accuracies else 0
                        best_accuracy = max(accuracies) if accuracies else 0

                except Exception as e:
                    logger.warning(f"Erreur lecture rapport modèles: {e}")

            # Vérifier auto-retraining
            auto_retraining_config = self.config.get('auto_retraining', {})
            auto_retrain_enabled = auto_retraining_config.get('enabled', False)
            retrain_interval = auto_retraining_config.get('retrain_interval_hours', 24)

            status_text = "EN COURS..." if is_training else ("AUTO (ACTIF)" if auto_retrain_enabled else "ARRÊTÉ")
            status_color = "warning" if is_training else ("info" if auto_retrain_enabled else "danger")

            status_display = html.Div([
                dbc.Alert(f"Status: {status_text}", color=status_color, className="text-center fw-bold"),
                
                dbc.Collapse(
                    dbc.Card(dbc.CardBody([
                        html.P("Logs en temps réel:", className="fw-bold small"),
                        html.Pre([html.Code(line) for line in training_logs], style={'maxHeight': '150px', 'overflowY': 'auto', 'fontSize': '11px'})
                    ])),
                    is_open=is_training,
                    className="mb-3"
                ),

                dbc.Row([
                    dbc.Col(html.Span("Dernier:", className="fw-bold"), width=6),
                    dbc.Col(html.Span(last_training, className="text-primary"), width=6)
                ], className="mb-2"),
                dbc.Row([
                    dbc.Col(html.Span("Total:", className="fw-bold"), width=6),
                    dbc.Col(html.Span(f"{total_trainings}", className="text-warning"), width=6)
                ], className="mb-2"),
                dbc.Row([
                    dbc.Col(html.Span("Préc. Moyenne:", className="fw-bold"), width=6),
                    dbc.Col(html.Span(f"{avg_accuracy:.1%}", className="text-info"), width=6)
                ], className="mb-2"),
                dbc.Row([
                    dbc.Col(html.Span("Meilleure Préc.:", className="fw-bold"), width=6),
                    dbc.Col(html.Span(f"{best_accuracy:.1%}", className="text-success"), width=6)
                ], className="mb-3"),

                dbc.Alert(f"Auto-Retraining: {'Actif' if auto_retrain_enabled else 'Désactivé'}", 
                          color="info" if auto_retrain_enabled else "secondary", 
                          className="small p-2 text-center"),

                dbc.Row([
                    dbc.Col(dbc.Button(
                        "🔄 Lancer Entraînement Manuel",
                        id='start-training-btn',
                        disabled=is_training,
                        color="primary",
                        className="w-100"
                    ), width=6),
                    dbc.Col(dbc.Button(
                        "📊 Voir Rapport Détaillé",
                        id='view-report-btn',
                        color="success",
                        className="w-100"
                    ), width=6)
                ])
            ])

            return status_display

        except Exception as e:
            logger.error(f"Erreur création status entraînement: {e}")
            return html.Div("Erreur chargement status")

    def _create_model_performance_graph(self):
        """Créer le graphique d'évolution des performances du modèle"""
        try:
            report_file = os.path.join(self.project_root, 'models', 'models_report.json')

            if not os.path.exists(report_file):
                fig = go.Figure()
                fig.update_layout(
                    title="Aucune donnée de performance disponible",
                    xaxis_title="Temps",
                    yaxis_title="Précision"
                )
                return fig

            with open(report_file, 'r') as f:
                report = json.load(f)

            if not report.get('models'):
                fig = go.Figure()
                fig.update_layout(
                    title="Aucun modèle entraîné",
                    xaxis_title="Temps",
                    yaxis_title="Précision"
                )
                return fig

            # Extraire les données pour le graphique
            dates = []
            accuracies = []
            f1_scores = []

            for model_key, model_data in report['models'].items():
                # Convertir la clé en datetime (format YYYYMMDD_HHMMSS)
                try:
                    dt_str = model_key
                    dt = datetime.strptime(dt_str, '%Y%m%d_%H%M%S')
                    dates.append(dt)
                    accuracies.append(model_data.get('metrics', {}).get('test_accuracy', 0))
                    f1_scores.append(model_data.get('metrics', {}).get('f1', 0))
                except ValueError:
                    continue

            # Trier par date
            if dates:
                sorted_data = sorted(zip(dates, accuracies, f1_scores))
                dates, accuracies, f1_scores = zip(*sorted_data)

            fig = go.Figure()

            if dates:
                fig.add_trace(go.Scatter(
                    x=dates,
                    y=accuracies,
                    mode='lines+markers',
                    name='Précision Test',
                    line=dict(color='#3498db', width=3),
                    marker=dict(size=8)
                ))

                fig.add_trace(go.Scatter(
                    x=dates,
                    y=f1_scores,
                    mode='lines+markers',
                    name='F1-Score',
                    line=dict(color='#e67e22', width=3),
                    marker=dict(size=8)
                ))

            fig.update_layout(
                title="Évolution des Performances du Modèle",
                xaxis_title="Date d'Entraînement",
                yaxis_title="Score",
                hovermode='x unified',
                template='plotly_white',
                legend=dict(
                    yanchor="top",
                    y=0.99,
                    xanchor="left",
                    x=0.01
                )
            )

            return fig

        except Exception as e:
            logger.error(f"Erreur création graphique modèle: {e}")
            return go.Figure()

    def _create_online_learning_metrics(self):
        """Créer l'affichage des métriques d'apprentissage online"""
        try:
            # Utiliser un chemin absolu
            history_file = os.path.join(self.project_root, 'models', 'learning_history.json')

            if not os.path.exists(history_file):
                return html.Div([
                    html.Div("🔥 Apprentissage Continu", style={'fontWeight': 'bold', 'marginBottom': '10px', 'fontSize': '16px'}),
                    html.Div("En attente du premier trade...", style={'color': '#e67e22'})
                ], style={'textAlign': 'center'})

            with open(history_file, 'r') as f:
                history = json.load(f)

            if not history:
                return html.Div("Aucune donnée d'apprentissage", style={'textAlign': 'center'})

            # Prendre les dernières stats
            latest = history[-1]
            accuracy = latest.get('accuracy', 0)
            total_pred = latest.get('total_predictions', 0)
            correct_pred = latest.get('correct_predictions', 0)
            last_update = latest.get('timestamp', '')

            # Calculer le trend (amélioration/dégradation)
            trend = "→"
            trend_color = "#95a5a6"
            if len(history) > 10:
                old_accuracy = history[-10].get('accuracy', 0)
                if accuracy > old_accuracy:
                    trend = "📈"
                    trend_color = "#27ae60"
                elif accuracy < old_accuracy:
                    trend = "📉"
                    trend_color = "#e74c3c"

            metrics_display = html.Div([
                html.H3(f"{accuracy:.1%}", className=f"text-center fw-bold {trend_color}"),
                html.P(f"Tendance {trend}", className="text-center small text-muted"),
                
                html.Hr(),

                dbc.Row([
                    dbc.Col("Correctes:", className="fw-bold", width=7),
                    dbc.Col(f"{correct_pred}/{total_pred}", className="text-success", width=5)
                ], className="mb-2"),
                dbc.Row([
                    dbc.Col("Apprentissages:", className="fw-bold", width=7),
                    dbc.Col(f"{len(history)}", className="text-warning", width=5)
                ], className="mb-2"),
                dbc.Row([
                    dbc.Col("Dernière MAJ:", className="fw-bold small", width=7),
                    dbc.Col(datetime.fromisoformat(last_update).strftime('%H:%M:%S') if last_update else 'N/A', className="small text-muted", width=5)
                ]),

                dbc.Alert("Mode: LIVE & CONTINU", color="danger", className="small p-2 text-center mt-3")
            ])

            return metrics_display

        except Exception as e:
            logger.error(f"Erreur chargement métriques online: {e}")
            return html.Div("Erreur chargement")

    def _create_online_learning_graph(self):
        """Créer le graphique d'évolution de l'apprentissage online EN TEMPS RÉEL"""
        try:
            history_file = os.path.join(self.project_root, 'models', 'learning_history.json')

            if not os.path.exists(history_file):
                fig = go.Figure()
                fig.update_layout(
                    title="🔥 En attente des données d'apprentissage continu...",
                    xaxis_title="Temps",
                    yaxis_title="Précision",
                    annotations=[{
                        'text': 'Le bot apprendra après chaque trade fermé<br>Le graphique se mettra à jour en LIVE',
                        'xref': 'paper',
                        'yref': 'paper',
                        'x': 0.5,
                        'y': 0.5,
                        'showarrow': False,
                        'font': {'size': 14, 'color': '#e67e22'}
                    }]
                )
                return fig

            with open(history_file, 'r') as f:
                history = json.load(f)

            if not history:
                fig = go.Figure()
                fig.update_layout(title="Aucune donnée d'apprentissage")
                return fig

            # Extraire les données
            timestamps = []
            accuracies = []

            for point in history:
                try:
                    dt = datetime.fromisoformat(point['timestamp'])
                    timestamps.append(dt)
                    accuracies.append(point.get('accuracy', 0))
                except:
                    continue

            if not timestamps:
                fig = go.Figure()
                fig.update_layout(title="Données invalides")
                return fig

            # Créer le graphique
            fig = go.Figure()

            # Ligne principale de précision
            fig.add_trace(go.Scatter(
                x=timestamps,
                y=accuracies,
                mode='lines+markers',
                name='Précision en Temps Réel',
                line=dict(color='#e74c3c', width=3),
                marker=dict(size=6, color='#c0392b'),
                fill='tozeroy',
                fillcolor='rgba(231, 76, 60, 0.1)'
            ))

            # Ligne de référence 50%
            fig.add_hline(y=0.5, line_dash="dash", line_color="gray",
                         annotation_text="50% (Random)", annotation_position="right")

            # Ligne de référence 70%
            fig.add_hline(y=0.7, line_dash="dot", line_color="green",
                         annotation_text="70% (Bon)", annotation_position="right")

            fig.update_layout(
                title={
                    'text': "🔥 Apprentissage Continu LIVE - Précision en Temps Réel",
                    'x': 0.5,
                    'xanchor': 'center',
                    'font': {'size': 16, 'color': '#e74c3c'}
                },
                xaxis_title="Temps",
                yaxis_title="Précision (%)",
                hovermode='x unified',
                template='plotly_white',
                yaxis=dict(
                    tickformat='.0%',
                    range=[max(0, min(accuracies)-0.1), min(1, max(accuracies)+0.1)] if accuracies else [0,1]
                ),
                legend=dict(
                    yanchor="top",
                    y=0.99,
                    xanchor="left",
                    x=0.01
                ),
                paper_bgcolor='rgba(255, 243, 205, 0.2)'
            )

            return fig

        except Exception as e:
            logger.error(f"Erreur création graphique online: {e}")
            return go.Figure()

    def _create_system_status(self):
        """Créer l'affichage du status système"""
        try:
            # Vérifier si le bot est en cours d'exécution
            pid_file = os.path.join(self.project_root, 'bot.pid')
            bot_running = False
            if os.path.exists(pid_file):
                try:
                    with open(pid_file, 'r') as f:
                        pid = int(f.read().strip())
                    if psutil.pid_exists(pid):
                        bot_running = True
                except (ValueError, psutil.NoSuchProcess):
                    # Le fichier PID est invalide ou le processus n'existe plus
                    bot_running = False
                    os.remove(pid_file) # Nettoyer le fichier PID obsolète

            # Informations système
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')

            # Dernière activité du log
            last_log_time = "Inconnue"
            log_file = os.path.join(self.project_root, 'logs', 'gold_bot.log')
            if os.path.exists(log_file):
                try:
                    last_modified = os.path.getmtime(log_file)
                    dt = datetime.fromtimestamp(last_modified)
                    last_log_time = dt.strftime('%d/%m/%Y %H:%M:%S')
                except:
                    pass

            mt5_connected = (self.bot and hasattr(self.bot, 'mt5') and self.bot.mt5 and self.bot.mt5.is_connected) or (self.mt5_connector and self.mt5_connector.is_connected)
            real_data = mt5_connected and ((self.bot and getattr(self.bot, 'current_balance', 0) > 0) or self.mt5_connector)

            status_display = html.Div([
                dbc.Row([
                    dbc.Col("🤖 Bot:", className="fw-bold", width=4),
                    dbc.Col(html.Span("Actif" if bot_running else "Inactif", className=f"text-{'success' if bot_running else 'danger'}"), width=8)
                ], className="mb-2"),
                dbc.Row([
                    dbc.Col("📡 MT5:", className="fw-bold", width=4),
                    dbc.Col(html.Span("Connecté" if mt5_connected else "Déconnecté", className=f"text-{'success' if mt5_connected else 'danger'}"), width=8)
                ], className="mb-2"),
                dbc.Row([
                    dbc.Col("📊 Données:", className="fw-bold", width=4),
                    dbc.Col(html.Span("Réelles" if real_data else "Test", className=f"text-{'success' if real_data else 'warning'}"), width=8)
                ], className="mb-2"),
                html.Hr(),
                dbc.Row([
                    dbc.Col("💻 CPU:", className="fw-bold", width=4),
                    dbc.Col(f"{cpu_percent:.1f}%", className="text-info", width=8)
                ], className="mb-2"),
                dbc.Row([
                    dbc.Col("🧠 RAM:", className="fw-bold", width=4),
                    dbc.Col(f"{memory.percent:.1f}% ({memory.used//1024//1024}MB)", className="text-warning", width=8)
                ], className="mb-2"),
                dbc.Row([
                    dbc.Col("📅 Dernière Activité:", className="fw-bold small", width=6),
                    dbc.Col(last_log_time, className="small text-muted", width=6)
                ]),
            ], className="p-2")

            return status_display

        except Exception as e:
            logger.error(f"Erreur création status système: {e}")
            return html.Div("Erreur chargement status système")

    def _create_quick_controls(self):
        """Créer les contrôles rapides"""
        try:
            controls = html.Div([
                html.Div([
                    html.Button(
                        "▶️ Démarrer Bot",
                        id='start-bot-btn',
                        style={
                            'backgroundColor': '#27ae60',
                            'color': 'white',
                            'border': 'none',
                            'padding': '10px 15px',
                            'borderRadius': '5px',
                            'cursor': 'pointer',
                            'margin': '5px',
                            'width': '45%'
                        }
                    ),
                    html.Button(
                        "⏹️ Arrêter Bot",
                        id='stop-bot-btn',
                        style={
                            'backgroundColor': '#e74c3c',
                            'color': 'white',
                            'border': 'none',
                            'padding': '10px 15px',
                            'borderRadius': '5px',
                            'cursor': 'pointer',
                            'margin': '5px',
                            'width': '45%'
                        }
                    )
                ], style={'marginBottom': '15px'}),

                html.Div([
                    html.Button(
                        "🔄 Redémarrer",
                        id='restart-bot-btn',
                        style={
                            'backgroundColor': '#f39c12',
                            'color': 'white',
                            'border': 'none',
                            'padding': '10px 15px',
                            'borderRadius': '5px',
                            'cursor': 'pointer',
                            'margin': '5px',
                            'width': '45%'
                        }
                    ),
                    html.Button(
                        "📋 Voir Logs",
                        id='view-logs-btn',
                        style={
                            'backgroundColor': '#3498db',
                            'color': 'white',
                            'border': 'none',
                            'padding': '10px 15px',
                            'borderRadius': '5px',
                            'cursor': 'pointer',
                            'margin': '5px',
                            'width': '45%'
                        }
                    )
                ], style={'marginBottom': '15px'}),

                html.Div([
                    html.Button(
                        "⚙️ Configuration",
                        id='config-btn',
                        style={
                            'backgroundColor': '#9b59b6',
                            'color': 'white',
                            'border': 'none',
                            'padding': '10px 15px',
                            'borderRadius': '5px',
                            'cursor': 'pointer',
                            'margin': '5px',
                            'width': '45%'
                        }
                    ),
                    html.Button(
                        "📊 Backtest",
                        id='backtest-btn',
                        style={
                            'backgroundColor': '#1abc9c',
                            'color': 'white',
                            'border': 'none',
                            'padding': '10px 15px',
                            'borderRadius': '5px',
                            'cursor': 'pointer',
                            'margin': '5px',
                            'width': '45%'
                        }
                    )
                ])
            ])

            return controls

        except Exception as e:
            logger.error(f"Erreur création contrôles: {e}")
            return html.Div("Erreur chargement contrôles")


    def _get_logs_content(self):
        """Récupérer le contenu des logs récents"""
        all_lines = []
        
        # 1. Lire les logs du bot principal
        log_path = os.path.join(self.project_root, 'logs')
        bot_log_file = os.path.join(log_path, 'gold_bot.log')
        if os.path.exists(bot_log_file):
            try:
                with open(bot_log_file, 'r', encoding='utf-8', errors='ignore') as f:
                    all_lines.extend(f.readlines())
            except Exception as e:
                logger.warning(f"Impossible de lire {bot_log_file}: {e}")

        # 2. Lire les logs du dernier entraînement
        try:
            import glob
            training_log_files = glob.glob(os.path.join(log_path, 'training_*.log'))
            if training_log_files:
                latest_training_log = max(training_log_files, key=os.path.getctime)
                if os.path.exists(latest_training_log):
                    with open(latest_training_log, 'r', encoding='utf-8', errors='ignore') as f:
                        all_lines.extend(f.readlines())
        except Exception as e:
            logger.warning(f"Impossible de lire les logs d'entraînement: {e}")

        if not all_lines:
            return "Aucun fichier de log trouvé."

        # 3. Trier les lignes par timestamp
        # On ne peut pas trier directement car le format peut varier.
        # On va simplement prendre les dernières lignes de la liste combinée.
        # C'est une approximation, mais suffisante pour un aperçu.
        
        # Pour un tri correct, il faudrait parser chaque ligne, ce qui est coûteux.
        # On va se contenter de prendre les 100 dernières lignes de la fusion.
        
        # On prend les 100 dernières lignes de la liste combinée
        if len(all_lines) > 100:
            recent_lines = all_lines[-100:]
        else:
            recent_lines = all_lines

        # On peut essayer de trier si le format est constant
        try:
            # Exemple de tri si le format est 'YYYY-MM-DD HH:MM:SS'
            recent_lines.sort(key=lambda x: x[:19])
        except:
            # Si le tri échoue, on continue sans
            pass

        # Formater pour l'affichage
        logs_content = "".join(recent_lines)

        return logs_content if logs_content.strip() else "Logs vides."

    def _create_training_report_modal(self):
        """Créer le modal pour afficher le rapport d'entraînement détaillé"""
        if HAS_DBC:
            return dbc.Modal([
                dbc.ModalHeader(dbc.ModalTitle("📊 Rapport d'Entraînement Détaillé")),
                dbc.ModalBody([
                    html.Div(id='training-report-content')
                ], style={'maxHeight': '70vh', 'overflowY': 'auto'}),
                dbc.ModalFooter([
                    dbc.Button("Fermer", id="close-report-modal", className="ml-auto")
                ])
            ], id="training-report-modal", size="xl", is_open=False)
        else:
            # Fallback sans dbc
            return html.Div([
                html.Div(id='training-report-modal', style={'display': 'none'}, children=[
                    html.Div([
                        html.H3("📊 Rapport d'Entraînement"),
                        html.Div(id='training-report-content'),
                        html.Button("Fermer", id="close-report-modal")
                    ], style={
                        'position': 'fixed',
                        'top': '50%',
                        'left': '50%',
                        'transform': 'translate(-50%, -50%)',
                        'backgroundColor': 'white',
                        'padding': '30px',
                        'borderRadius': '10px',
                        'boxShadow': '0 4px 6px rgba(0,0,0,0.3)',
                        'zIndex': '1000',
                        'maxWidth': '80%',
                        'maxHeight': '80vh',
                        'overflow': 'auto'
                    })
                ])
            ])

    def _create_config_modal(self):
        """Créer le modal de configuration"""
        # Charger la configuration actuelle
        config = self._load_config()

        if HAS_DBC:
            modal = dbc.Modal([
                dbc.ModalHeader(dbc.ModalTitle("⚙️ Configuration du Bot")),
                dbc.ModalBody([
                    # Section MT5
                    html.H4("🔗 Connexion MetaTrader 5", style={'marginTop': '20px', 'marginBottom': '15px'}),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Login MT5"),
                            dbc.Input(
                                id='config-mt5-login',
                                type='number',
                                value=config.get('mt5', {}).get('login', 0),
                                placeholder="Numéro de compte MT5"
                            )
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Mot de passe"),
                            dbc.Input(
                                id='config-mt5-password',
                                type='password',
                                value=config.get('mt5', {}).get('password', ''),
                                placeholder="Mot de passe MT5"
                            )
                        ], width=6)
                    ]),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Serveur"),
                            dbc.Input(
                                id='config-mt5-server',
                                value=config.get('mt5', {}).get('server', ''),
                                placeholder="ex: ICMarkets-Demo"
                            )
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Symbole"),
                            dbc.Input(
                                id='config-mt5-symbol',
                                value=config.get('mt5', {}).get('symbol', 'XAUUSD'),
                                placeholder="XAUUSD"
                            )
                        ], width=6)
                    ], className="mb-4"),

                    # Section Trading
                    html.H4("📊 Mode de Trading", style={'marginTop': '30px', 'marginBottom': '15px'}),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Mode"),
                            dbc.Select(
                                id='config-trading-mode',
                                options=[
                                    {'label': 'Demo', 'value': 'demo'},
                                    {'label': 'Real', 'value': 'real'}
                                ],
                                value=config.get('trading', {}).get('mode', 'demo')
                            )
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Profil Capital"),
                            dbc.Select(
                                id='config-capital-profile',
                                options=[
                                    {'label': 'Micro (10-100 USD)', 'value': 'micro'},
                                    {'label': 'Small (100-500 USD)', 'value': 'small'},
                                    {'label': 'Medium (500-2000 USD)', 'value': 'medium'},
                                    {'label': 'Large (2000+ USD)', 'value': 'large'},
                                    {'label': 'Scalping', 'value': 'scalping'}
                                ],
                                value=config.get('trading', {}).get('capital_profile', 'micro')
                            )
                        ], width=6)
                    ], className="mb-4"),

                    # Section Telegram
                    html.H4("📱 Notifications Telegram", style={'marginTop': '30px', 'marginBottom': '15px'}),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Activé"),
                            dbc.Checkbox(
                                id='config-telegram-enabled',
                                value=config.get('notifications', {}).get('enabled', False)
                            )
                        ], width=3),
                        dbc.Col([
                            dbc.Label("Bot Token"),
                            dbc.Input(
                                id='config-telegram-token',
                                value=config.get('notifications', {}).get('telegram_bot_token', ''),
                                placeholder="Token du bot Telegram"
                            )
                        ], width=9)
                    ]),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Chat ID"),
                            dbc.Input(
                                id='config-telegram-chat-id',
                                value=config.get('notifications', {}).get('telegram_chat_id', ''),
                                placeholder="Votre Chat ID Telegram"
                            )
                        ], width=12)
                    ], className="mb-4"),

                    # Section Dashboard
                    html.H4("🖥️ Dashboard", style={'marginTop': '30px', 'marginBottom': '15px'}),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Activé"),
                            dbc.Checkbox(
                                id='config-dashboard-enabled',
                                value=config.get('dashboard', {}).get('enabled', True)
                            )
                        ], width=3),
                        dbc.Col([
                            dbc.Label("Port"),
                            dbc.Input(
                                id='config-dashboard-port',
                                type='number',
                                value=config.get('dashboard', {}).get('port', 8050)
                            )
                        ], width=3),
                        dbc.Col([
                            dbc.Label("Auto-ouvrir navigateur"),
                            dbc.Checkbox(
                                id='config-dashboard-auto-open',
                                value=config.get('dashboard', {}).get('auto_open_browser', True)
                            )
                        ], width=6)
                    ], className="mb-4"),

                    # Section News
                    html.H4("📰 Gestion des News", style={'marginTop': '30px', 'marginBottom': '15px'}),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Activé"),
                            dbc.Checkbox(
                                id='config-news-enabled',
                                value=config.get('news', {}).get('enabled', True)
                            )
                        ], width=3),
                        dbc.Col([
                            dbc.Label("Trading pendant news"),
                            dbc.Checkbox(
                                id='config-news-trading',
                                value=config.get('news', {}).get('enable_news_trading', False)
                            )
                        ], width=4),
                        dbc.Col([
                            dbc.Label("Arrêt avant news (min)"),
                            dbc.Input(
                                id='config-news-stop-before',
                                type='number',
                                value=config.get('news', {}).get('stop_before_news_min', 15)
                            )
                        ], width=5)
                    ])
                ]),
                dbc.ModalFooter([
                    dbc.Button("❌ Annuler", id="config-cancel-btn", className="ml-auto"),
                    dbc.Button("💾 Sauvegarder", id="config-save-btn", color="success")
                ])
            ], id="config-modal", size="xl", is_open=False)
        else:
            # Fallback sans dbc
            modal = html.Div([
                html.Div([
                    html.H3("⚙️ Configuration du Bot"),
                    html.Div([
                        # Champs de configuration simplifiés
                        html.Label("MT5 Login:"),
                        dcc.Input(id='config-mt5-login', type='number', value=config.get('mt5', {}).get('login', 0)),
                        html.Br(),
                        html.Label("MT5 Password:"),
                        dcc.Input(id='config-mt5-password', type='password', value=config.get('mt5', {}).get('password', '')),
                        html.Br(),
                        html.Label("MT5 Server:"),
                        dcc.Input(id='config-mt5-server', value=config.get('mt5', {}).get('server', '')),
                        html.Br(),
                        html.Label("Trading Mode:"),
                        dcc.Dropdown(
                            id='config-trading-mode',
                            options=[{'label': 'Demo', 'value': 'demo'}, {'label': 'Real', 'value': 'real'}],
                            value=config.get('trading', {}).get('mode', 'demo')
                        ),
                        html.Br(),
                        html.Label("Capital Profile:"),
                        dcc.Dropdown(
                            id='config-capital-profile',
                            options=[
                                {'label': 'Micro (10-100 USD)', 'value': 'micro'},
                                {'label': 'Small (100-500 USD)', 'value': 'small'},
                                {'label': 'Medium (500-2000 USD)', 'value': 'medium'},
                                {'label': 'Large (2000+ USD)', 'value': 'large'},
                                {'label': 'Scalping', 'value': 'scalping'}
                            ],
                            value=config.get('trading', {}).get('capital_profile', 'micro')
                        ),
                        html.Br(),
                        html.Label("Telegram Enabled:"),
                        dcc.Checklist(
                            id='config-telegram-enabled',
                            options=[{'label': 'Activé', 'value': 'enabled'}],
                            value=['enabled'] if config.get('notifications', {}).get('enabled', False) else []
                        ),
                        html.Br(),
                        html.Label("Telegram Bot Token:"),
                        dcc.Input(id='config-telegram-token', value=config.get('notifications', {}).get('telegram_bot_token', '')),
                        html.Br(),
                        html.Label("Telegram Chat ID:"),
                        dcc.Input(id='config-telegram-chat-id', value=config.get('notifications', {}).get('telegram_chat_id', '')),
                        html.Br(),
                        html.Button("💾 Sauvegarder", id="config-save-btn", style={'marginRight': '10px'}),
                        html.Button("❌ Annuler", id="config-cancel-btn")
                    ], style={'padding': '20px'})
                ], id="config-modal", style={
                    'display': 'none',
                    'position': 'fixed',
                    'zIndex': 1,
                    'left': 0,
                    'top': 0,
                    'width': '100%',
                    'height': '100%',
                    'overflow': 'auto',
                    'backgroundColor': 'rgba(0,0,0,0.4)'
                })
            ])

        return modal

    def _create_test_trade_modal(self):
        """Créer le modal pour le test trade IA"""
        if HAS_DBC:
            return dbc.Modal([
                dbc.ModalHeader(dbc.ModalTitle("🧠 Test Trade IA")),
                dbc.ModalBody([
                    html.Div(id='test-trade-content')
                ]),
                dbc.ModalFooter([
                    dbc.Button("Fermer", id="close-test-trade-modal", className="ml-auto")
                ])
            ], id="test-trade-modal", size="lg", is_open=False)
        else:
            # Fallback sans dbc
            return html.Div([
                html.Div(id='test-trade-modal', style={'display': 'none'}, children=[
                    html.Div([
                        html.H3("🧠 Test Trade IA"),
                        html.Div(id='test-trade-content'),
                        html.Button("Fermer", id="close-test-trade-modal")
                    ], style={
                        'position': 'fixed',
                        'top': '50%',
                        'left': '50%',
                        'transform': 'translate(-50%, -50%)',
                        'backgroundColor': 'white',
                        'padding': '30px',
                        'borderRadius': '10px',
                        'boxShadow': '0 4px 6px rgba(0,0,0,0.3)',
                        'zIndex': '1000',
                        'maxWidth': '80%',
                        'maxHeight': '80vh',
                        'overflow': 'auto'
                    })
                ])
            ])

    def _create_web_sentiment_metrics(self):
        """Créer l'affichage des métriques de sentiment web"""
        try:
            # Importer et utiliser le module d'intelligence de marché
            from core.market_intelligence import MarketIntelligence

            # Configuration basique pour l'intelligence de marché
            market_config = {
                'web_search': {'enabled': True, 'max_results': 5},
                'macro_data': {'enabled': True}
            }

            market_intel = MarketIntelligence(market_config)
            analysis = market_intel.get_comprehensive_market_analysis('GOLD')

            if not analysis:
                return html.Div("Aucune donnée de sentiment disponible", style={'textAlign': 'center', 'padding': '20px'})

            web_data = analysis.get('components', {}).get('web_analysis', {})
            sentiment = web_data.get('sentiment', {})

            sentiment_text = sentiment.get('sentiment', 'neutral').upper()
            confidence = sentiment.get('confidence', 0)

            # Couleur basée sur le sentiment
            if sentiment_text == 'BULLISH':
                color = '#27ae60'
                emoji = '📈'
            elif sentiment_text == 'BEARISH':
                color = '#e74c3c'
                emoji = '📉'
            else:
                color = '#f39c12'
                emoji = '➡️'

            metrics_display = html.Div([
                html.H3(f"{emoji} {sentiment_text}", className="text-center", style={'color': color, 'fontSize': '24px'}),
                html.P(f"Confiance: {confidence:.1%}", className="text-center", style={'fontSize': '16px'}),
                html.Hr(),
                dbc.Row([
                    dbc.Col("Sources:", className="fw-bold", width=6),
                    dbc.Col(f"{len(sentiment.get('sources', []))}", className="text-info", width=6)
                ], className="mb-2"),
                dbc.Row([
                    dbc.Col("Requête:", className="fw-bold small", width=6),
                    dbc.Col(sentiment.get('query', 'N/A'), className="small text-muted", width=6)
                ]),
            ], style={'textAlign': 'center'})

            return metrics_display

        except Exception as e:
            logger.error(f"Erreur chargement métriques sentiment web: {e}")
            return html.Div("Erreur chargement sentiment")

    def _create_macro_data_metrics(self):
        """Créer l'affichage des métriques de données macro"""
        try:
            from core.market_intelligence import MarketIntelligence

            market_config = {
                'web_search': {'enabled': True, 'max_results': 5},
                'macro_data': {'enabled': True}
            }

            market_intel = MarketIntelligence(market_config)
            analysis = market_intel.get_comprehensive_market_analysis('GOLD')

            if not analysis:
                return html.Div("Aucune donnée macro disponible", style={'textAlign': 'center', 'padding': '20px'})

            macro_data = analysis.get('components', {}).get('macro_analysis', {})
            composite_score = macro_data.get('composite_score', 0)

            # Contexte macro
            context = macro_data.get('context', 'neutral')
            description = macro_data.get('description', 'Données non disponibles')

            # Couleur basée sur le contexte
            if 'very_bullish' in context:
                color = '#27ae60'
                emoji = '🚀'
            elif 'bullish' in context:
                color = '#2ecc71'
                emoji = '📈'
            elif 'bearish' in context:
                color = '#e74c3c'
                emoji = '📉'
            elif 'very_bearish' in context:
                color = '#c0392b'
                emoji = '💥'
            else:
                color = '#f39c12'
                emoji = '➡️'

            metrics_display = html.Div([
                html.H3(f"{emoji} {context.replace('_', ' ').title()}", className="text-center", style={'color': color, 'fontSize': '20px'}),
                html.P(f"Score: {composite_score:+.2f}", className="text-center", style={'fontSize': '16px'}),
                html.P(description, className="text-center small text-muted", style={'fontSize': '12px'}),
                html.Hr(),
                html.H6("Principaux Drivers:", className="text-center"),
                html.Ul([
                    html.Li(driver, className="small") for driver in macro_data.get('key_drivers', [])[:3]
                ], style={'textAlign': 'left', 'paddingLeft': '20px'})
            ])

            return metrics_display

        except Exception as e:
            logger.error(f"Erreur chargement métriques macro: {e}")
            return html.Div("Erreur chargement macro")

    def _create_market_recommendation(self):
        """Créer l'affichage de la recommandation finale du marché"""
        try:
            from core.market_intelligence import MarketIntelligence

            market_config = {
                'web_search': {'enabled': True, 'max_results': 5},
                'macro_data': {'enabled': True}
            }

            market_intel = MarketIntelligence(market_config)
            analysis = market_intel.get_comprehensive_market_analysis('GOLD')

            if not analysis:
                return html.Div([
                    html.H3("🤔 HOLD", className="text-center text-warning", style={'fontSize': '28px'}),
                    html.P("Données insuffisantes", className="text-center")
                ])

            recommendation = analysis.get('final_recommendation', 'HOLD')
            confidence = analysis.get('confidence_score', 0)

            # Configuration des recommandations
            rec_config = {
                'STRONG_BUY': {'color': '#27ae60', 'emoji': '🚀', 'text': 'ACHAT FORT'},
                'BUY': {'color': '#2ecc71', 'emoji': '📈', 'text': 'ACHAT'},
                'HOLD': {'color': '#f39c12', 'emoji': '🤔', 'text': 'ATTENTE'},
                'SELL': {'color': '#e67e22', 'emoji': '📉', 'text': 'VENTE'},
                'STRONG_SELL': {'color': '#e74c3c', 'emoji': '💥', 'text': 'VENTE FORTE'}
            }

            config = rec_config.get(recommendation, rec_config['HOLD'])

            recommendation_display = html.Div([
                html.H1(f"{config['emoji']} {config['text']}", className="text-center", style={'color': config['color'], 'fontSize': '36px', 'fontWeight': 'bold'}),
                html.H4(f"Confiance: {confidence:.1%}", className="text-center", style={'color': config['color']}),
                html.Hr(),
                html.H5("Analyse Combinée:", className="text-center"),
                html.P("Intelligence Web + Données Macro", className="text-center small text-muted"),
                html.Br(),
                dbc.Progress(
                    value=confidence * 100,
                    color="success" if confidence > 0.7 else "warning" if confidence > 0.5 else "danger",
                    striped=True,
                    animated=True,
                    className="mb-3"
                ),
                html.P("Mise à jour toutes les 30 minutes", className="text-center small text-muted")
            ])

            return recommendation_display

        except Exception as e:
            logger.error(f"Erreur chargement recommandation marché: {e}")
            return html.Div([
                html.H3("❌ Erreur", className="text-center text-danger"),
                html.P("Impossible de charger la recommandation", className="text-center")
            ])

    def _create_sentiment_trend_graph(self):
        """Créer le graphique d'évolution du sentiment"""
        try:
            # Créer un graphique simulé d'évolution du sentiment
            dates = pd.date_range(start=datetime.now() - timedelta(hours=24), end=datetime.now(), freq='1H')

            # Simulation d'évolution du sentiment (en production, utiliser des données réelles)
            import random
            sentiment_values = []
            base_sentiment = 0.5

            for i in range(len(dates)):
                # Ajouter du bruit réaliste
                change = random.uniform(-0.1, 0.1)
                base_sentiment = max(0, min(1, base_sentiment + change))
                sentiment_values.append(base_sentiment)

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=dates,
                y=sentiment_values,
                mode='lines+markers',
                name='Sentiment Web',
                line=dict(color='#3498db', width=3),
                marker=dict(size=6),
                fill='tozeroy',
                fillcolor='rgba(52, 152, 219, 0.1)'
            ))

            # Lignes de référence
            fig.add_hline(y=0.7, line_dash="dot", line_color="green", annotation_text="Bullish")
            fig.add_hline(y=0.3, line_dash="dot", line_color="red", annotation_text="Bearish")

            fig.update_layout(
                title="Évolution du Sentiment Web (24h)",
                xaxis_title="Temps",
                yaxis_title="Sentiment",
                hovermode='x unified',
                template='plotly_white',
                yaxis=dict(
                    tickformat='.0%',
                    range=[0, 1]
                ),
                showlegend=False
            )

            return fig

        except Exception as e:
            logger.error(f"Erreur création graphique sentiment: {e}")
            return go.Figure()

    def _create_macro_impact_graph(self):
        """Créer le graphique d'impact macro-économique"""
        try:
            from core.market_intelligence import MarketIntelligence

            market_config = {
                'web_search': {'enabled': True, 'max_results': 5},
                'macro_data': {'enabled': True}
            }

            market_intel = MarketIntelligence(market_config)
            analysis = market_intel.get_comprehensive_market_analysis('GOLD')

            if not analysis:
                fig = go.Figure()
                fig.update_layout(
                    title="Données macro non disponibles",
                    xaxis_title="Indicateurs",
                    yaxis_title="Impact sur l'or"
                )
                return fig

            macro_data = analysis.get('components', {}).get('macro_analysis', {})
            composite_score = macro_data.get('composite_score', 0)

            # Indicateurs macro simulés
            indicators = ['Inflation US', 'Taux Fed', 'Dollar US', 'Prix Pétrole', 'Score Composite']
            impacts = [0.3, -0.4, -0.2, 0.6, composite_score]  # Valeurs simulées

            colors = ['#27ae60' if x > 0 else '#e74c3c' for x in impacts]

            fig = go.Figure()

            fig.add_trace(go.Bar(
                x=indicators,
                y=impacts,
                marker_color=colors,
                text=[f"{x:+.2f}" for x in impacts],
                textposition='auto'
            ))

            fig.add_hline(y=0, line_dash="solid", line_color="black")

            fig.update_layout(
                title="Impact Macro-Économique sur l'Or",
                xaxis_title="Indicateurs",
                yaxis_title="Impact (+ favorable à l'or)",
                template='plotly_white',
                showlegend=False
            )

            return fig

        except Exception as e:
            logger.error(f"Erreur création graphique impact macro: {e}")
            return go.Figure()

    def _load_config(self):
        """Charger la configuration depuis le fichier"""
        try:
            with open(os.path.join(self.project_root, 'config.yaml'), 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Erreur chargement config: {e}")
            return {}

    def _save_config(self, config_data):
        """Sauvegarder la configuration dans le fichier""" # Le chemin relatif est ok ici car on veut sauvegarder à la racine
        try:
            with open('config.yaml', 'w', encoding='utf-8') as f:
                yaml.dump(config_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
            return True
        except Exception as e:
            logger.error(f"Erreur sauvegarde config: {e}")
            return False

    def run(self, debug=False):
        """
        Lancer le dashboard

        Args:
            debug: Mode debug
        """
        if not self.enabled:
            logger.warning("⚠️ Dashboard désactivé dans config.yaml")
            return

        try:
            logger.info(f"🚀 Lancement dashboard sur http://{self.host}:{self.port}")

            # Ouvrir navigateur automatiquement
            if self.auto_open:
                import webbrowser
                webbrowser.open(f"http://{self.host}:{self.port}")

            # Lancer l'application (compatible Dash 3.x)
            self.app.run(
                host=self.host,
                port=self.port,
                debug=debug
            )

        except Exception as e:
            logger.error(f"Erreur lancement dashboard: {e}")

    def run_in_thread(self):
        """Lancer le dashboard dans un thread séparé"""
        if not self.enabled:
            return

        import threading

        def run_dashboard():
            self.run(debug=False)

        dashboard_thread = threading.Thread(target=run_dashboard, daemon=True)
        dashboard_thread.start()

        logger.info("✅ Dashboard lancé en arrière-plan")


# Test standalone
if __name__ == "__main__":
    # Charger la configuration complète depuis config.yaml
    try:
        # S'assurer que le chemin est correct même si lancé depuis un autre dossier
        with open('../config.yaml', 'r', encoding='utf-8') as f:
            import yaml
            test_config = yaml.safe_load(f)
    except Exception as e:
        print(f"Erreur chargement config.yaml: {e}")
        # Configuration de fallback
        test_config = {
            'dashboard': {
                'enabled': True,
                'port': 8050,
                'host': '127.0.0.1',
                'auto_open_browser': True
            },
            'mt5': {
                'login': 0,
                'password': '',
                'server': '',
                'symbol': 'XAUUSD'
            }
        }

    dashboard = TradingDashboard(test_config)
    # Désactiver l'ouverture automatique du navigateur pour éviter les erreurs
    dashboard.auto_open = False
    dashboard.run(debug=True)
