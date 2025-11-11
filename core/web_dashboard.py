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
    import dash_bootstrap_components as dbc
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
            self.app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)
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
        self.app.layout = html.Div([
            html.H1("🤖 GOLD Trading Bot - Dashboard", style={'textAlign': 'center', 'color': '#2c3e50'}),

            # Intervalle de rafraîchissement (toutes les 5 secondes)
            dcc.Interval(id='interval-component', interval=5000, n_intervals=0),

            # Statistiques en temps réel
            html.Div([
                html.Div([
                    html.H3("💰 Balance", style={'textAlign': 'center'}),
                    html.H2(id='balance-display', style={'textAlign': 'center', 'color': '#27ae60'})
                ], className='stat-box', style={'width': '23%', 'display': 'inline-block', 'margin': '1%', 'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'}),

                html.Div([
                    html.H3("📊 Profit Jour", style={'textAlign': 'center'}),
                    html.H2(id='daily-profit-display', style={'textAlign': 'center'})
                ], className='stat-box', style={'width': '23%', 'display': 'inline-block', 'margin': '1%', 'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'}),

                html.Div([
                    html.H3("📈 Win Rate", style={'textAlign': 'center'}),
                    html.H2(id='winrate-display', style={'textAlign': 'center', 'color': '#3498db'})
                ], className='stat-box', style={'width': '23%', 'display': 'inline-block', 'margin': '1%', 'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'}),

                html.Div([
                    html.H3("🔄 Trades Jour", style={'textAlign': 'center'}),
                    html.H2(id='trades-display', style={'textAlign': 'center', 'color': '#e67e22'})
                ], className='stat-box', style={'width': '23%', 'display': 'inline-block', 'margin': '1%', 'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'}),
            ], style={'marginBottom': '30px'}),

            # Graphique de performance
            html.Div([
                html.H2("📈 Performance en Temps Réel", style={'textAlign': 'center'}),
                dcc.Graph(id='performance-graph')
            ], style={'marginBottom': '30px'}),

            # Positions ouvertes
            html.Div([
                html.H2("📊 Positions Ouvertes", style={'textAlign': 'center'}),
                html.Div(id='positions-table')
            ], style={'marginBottom': '30px'}),

            # Historique des trades
            html.Div([
                html.H2("📜 Derniers Trades", style={'textAlign': 'center'}),
                html.Div(id='trades-history')
            ], style={'marginBottom': '30px'}),

            # Section Entraînement et IA
            html.Div([
                html.H2("🧠 Entraînement & IA", style={'textAlign': 'center'}),
                html.Div([
                    html.Div([
                        html.H3("📊 Métriques du Modèle", style={'textAlign': 'center'}),
                        html.Div(id='model-metrics', style={'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'})
                    ], className='stat-box', style={'width': '31%', 'display': 'inline-block', 'margin': '1%', 'verticalAlign': 'top'}),

                    html.Div([
                        html.H3("🔥 Apprentissage LIVE", style={'textAlign': 'center', 'color': '#e74c3c'}),
                        html.Div(id='online-learning-metrics', style={'padding': '20px', 'backgroundColor': '#fff3cd', 'borderRadius': '10px'})
                    ], className='stat-box', style={'width': '31%', 'display': 'inline-block', 'margin': '1%', 'verticalAlign': 'top'}),

                    html.Div([
                        html.H3("⚙️ Status Entraînement", style={'textAlign': 'center'}),
                        html.Div(id='training-status', style={'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'})
                    ], className='stat-box', style={'width': '31%', 'display': 'inline-block', 'margin': '1%', 'verticalAlign': 'top'}),
                ], style={'marginBottom': '20px'}),

                # Graphique de performance du modèle
                html.Div([
                    html.H3("📈 Évolution des Métriques (Batch Training)", style={'textAlign': 'center'}),
                    dcc.Graph(id='model-performance-graph')
                ], style={'marginBottom': '20px'}),

                # Graphique d'apprentissage continu EN TEMPS RÉEL
                html.Div([
                    html.H3("🔥 Apprentissage Continu LIVE (Après chaque trade)", style={'textAlign': 'center', 'color': '#e74c3c'}),
                    dcc.Graph(id='online-learning-graph')
                ], style={'marginBottom': '20px', 'padding': '15px', 'backgroundColor': '#fff3cd', 'borderRadius': '10px'})
            ], style={'marginBottom': '30px'}),

            # Section Status Système et Contrôles
            html.Div([
                html.H2("⚙️ Status Système & Contrôles", style={'textAlign': 'center'}),
                html.Div([
                    html.Div([
                        html.H3("🖥️ État du Système", style={'textAlign': 'center'}),
                        html.Div(id='system-status', style={'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'})
                    ], className='stat-box', style={'width': '48%', 'display': 'inline-block', 'margin': '1%', 'verticalAlign': 'top'}),

                    html.Div([
                        html.H3("🎛️ Contrôles Rapides", style={'textAlign': 'center'}),
                        html.Div([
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
                        ], style={'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'})
                    ], className='stat-box', style={'width': '48%', 'display': 'inline-block', 'margin': '1%', 'verticalAlign': 'top'}),
                ], style={'marginBottom': '20px'})
            ], style={'marginBottom': '30px'}),

            # Section Logs (collapsible)
            html.Div([
                html.H2("📋 Logs Système", style={'textAlign': 'center'}),
                html.Div([
                    dcc.Textarea(
                        id='logs-viewer',
                        value='Chargement des logs...',
                        style={
                            'width': '100%',
                            'height': '300px',
                            'fontFamily': 'monospace',
                            'fontSize': '12px',
                            'backgroundColor': '#2c3e50',
                            'color': '#ecf0f1',
                            'border': 'none',
                            'borderRadius': '5px',
                            'padding': '10px'
                        },
                        readOnly=True
                    )
                ], style={'padding': '20px', 'backgroundColor': '#34495e', 'borderRadius': '10px'})
            ])
        ], style={'fontFamily': 'Arial, sans-serif', 'padding': '20px'})

        # Modals
        self.app.layout = html.Div([
            self.app.layout,
            self._create_config_modal(),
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
                    'textAlign': 'center',
                    'color': '#27ae60' if daily_profit >= 0 else '#e74c3c'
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

                # Status système
                system_status = self._create_system_status()

                # Contenu des logs
                logs_content = self._get_logs_content()

                return (balance_text, profit_text, profit_style, winrate_text,
                        trades_text, performance_fig, positions_table, trades_history,
                        model_metrics, online_metrics, training_status, model_perf_fig,
                        online_learning_fig, system_status, logs_content)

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
                    # Vérifier si le bot n'est pas déjà en cours
                    bot_already_running = False
                    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                        try:
                            if proc.info['name'] == 'python.exe' or proc.info['name'] == 'python':
                                cmdline = proc.info['cmdline']
                                if cmdline and any('gold_bot.py' in str(arg) for arg in cmdline):
                                    bot_already_running = True
                                    break
                        except:
                            continue

                    if not bot_already_running:
                        # Lancer le bot en arrière-plan
                        subprocess.Popen(['python', 'gold_bot.py'], 
                                       cwd=os.getcwd(),
                                       creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)
                        return "▶️ Démarrage..."
                    else:
                        return "▶️ Bot déjà actif"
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
                    # Trouver et tuer les processus du bot
                    killed = False
                    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                        try:
                            if proc.info['name'] == 'python.exe' or proc.info['name'] == 'python':
                                cmdline = proc.info['cmdline']
                                if cmdline and any('gold_bot.py' in str(arg) for arg in cmdline):
                                    proc.kill()
                                    killed = True
                        except:
                            continue

                    if killed:
                        return "⏹️ Arrêt en cours..."
                    else:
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
                    # D'abord arrêter le bot
                    killed = False
                    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                        try:
                            if proc.info['name'] == 'python.exe' or proc.info['name'] == 'python':
                                cmdline = proc.info['cmdline']
                                if cmdline and any('gold_bot.py' in str(arg) for arg in cmdline):
                                    proc.kill()
                                    killed = True
                        except:
                            continue

                    # Attendre un peu puis redémarrer
                    def restart():
                        import time
                        time.sleep(2)
                        subprocess.Popen(['python', 'gold_bot.py'], 
                                       cwd=os.getcwd(),
                                       creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)

                    threading.Thread(target=restart, daemon=True).start()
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
                    # Ouvrir le fichier de logs avec l'éditeur par défaut
                    log_file = 'logs/gold_bot.log'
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
                    try:
                        with open('logs/gold_bot.log', 'r', encoding='utf-8', errors='ignore') as f:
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

                            with open('config.yaml', 'r', encoding='utf-8') as f:
                                config = yaml.safe_load(f)

                            indicators = TechnicalIndicators(config['indicators'])
                            ml_model = AdvancedTradingMLModel(config['model'])

                            # Charger le modèle
                            if ml_model.load_model():
                                # Charger des données récentes pour backtest
                                import pandas as pd
                                csv_files = [f for f in os.listdir('data') if f.endswith('.csv')]
                                if csv_files:
                                    latest_csv = max(csv_files, key=lambda x: os.path.getctime(os.path.join('data', x)))
                                    df = pd.read_csv(os.path.join('data', latest_csv))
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
                    training_lock = 'models/training.lock'
                    if os.path.exists(training_lock):
                        logger.warning("⚠️ Un entraînement est déjà en cours (lock existe)")
                        return "🔄 Entraînement en cours..."

                    # Trouver le fichier CSV le plus récent dans data/
                    import glob
                    csv_files = glob.glob('data/gold_history_*.csv')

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
                    log_file = f"logs/training_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
                    os.makedirs('logs', exist_ok=True)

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
                                if os.path.exists('models/models_report.json'):
                                    logger.info("✅ Rapport généré: models/models_report.json")

                                pkl_files = [f for f in os.listdir('models') if f.endswith('.pkl')]
                                logger.info(f"✅ Modèles créés: {len(pkl_files)}")
                                for pkl in pkl_files:
                                    size = os.path.getsize(os.path.join('models', pkl)) / 1024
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
                report_file = 'models/models_report.json'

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
            # Charger historique depuis logs
            log_file = 'logs/gold_bot.log'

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
                html.Th("Ticket"),
                html.Th("Direction"),
                html.Th("Lots"),
                html.Th("Prix Entrée"),
                html.Th("Prix Actuel"),
                html.Th("TP"),
                html.Th("SL"),
                html.Th("Profit")
            ]))

            rows = []
            for ticket, pos in positions.items():
                profit_color = '#27ae60' if pos.get('profit', 0) >= 0 else '#e74c3c'

                row = html.Tr([
                    html.Td(ticket),
                    html.Td(pos.get('direction', 'N/A')),
                    html.Td(f"{pos.get('lots', 0):.2f}"),
                    html.Td(f"{pos.get('entry_price', 0):.2f}"),
                    html.Td(f"{pos.get('current_price', 0):.2f}"),
                    html.Td(f"{pos.get('tp', 0):.2f}"),
                    html.Td(f"{pos.get('sl', 0):.2f}"),
                    html.Td(f"${pos.get('profit', 0):+.2f}",
                           style={'color': profit_color, 'fontWeight': 'bold'})
                ])
                rows.append(row)

            table_body = html.Tbody(rows)

            table = html.Table(
                [table_header, table_body],
                style={
                    'width': '100%',
                    'borderCollapse': 'collapse',
                    'backgroundColor': 'white'
                },
                className='positions-table'
            )

            return table

        except Exception as e:
            logger.error(f"Erreur création tableau positions: {e}")
            return html.Div("Erreur chargement positions")

    def _create_trades_history(self):
        """Créer l'historique des derniers trades"""
        try:
            # Charger historique depuis fichier (si existe)
            history_file = 'logs/trades_history.json'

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

                card = html.Div([
                    html.Div([
                        html.Span(f"{profit_emoji} {trade.get('direction', 'N/A')} ",
                                 style={'fontWeight': 'bold', 'fontSize': '16px'}),
                        html.Span(f"{trade.get('lots', 0):.2f} lots"),
                    ]),
                    html.Div([
                        html.Span(f"Prix: {trade.get('entry_price', 0):.2f} → {trade.get('exit_price', 0):.2f}"),
                    ], style={'margin': '5px 0'}),
                    html.Div([
                        html.Span(f"Profit: ${profit:+.2f}",
                                 style={'color': profit_color, 'fontWeight': 'bold'})
                    ]),
                    html.Div([
                        html.Span(trade.get('timestamp', 'N/A'),
                                 style={'fontSize': '12px', 'color': '#7f8c8d'})
                    ])
                ], style={
                    'backgroundColor': '#ecf0f1',
                    'padding': '15px',
                    'marginBottom': '10px',
                    'borderRadius': '5px',
                    'borderLeft': f'5px solid {profit_color}'
                })

                trade_cards.append(card)

            return html.Div(trade_cards)

        except Exception as e:
            logger.error(f"Erreur création historique: {e}")
            return html.Div("Erreur chargement historique")

    def _create_model_metrics(self):
        """Créer l'affichage des métriques du modèle"""
        try:
            # Charger le rapport des modèles
            report_file = 'models/models_report.json'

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
                html.Div([
                    html.Span("Précision Test: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{metrics.get('test_accuracy', 0):.1%}", style={'color': '#3498db'})
                ], style={'marginBottom': '10px'}),

                html.Div([
                    html.Span("F1-Score: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{metrics.get('f1', 0):.3f}", style={'color': '#e67e22'})
                ], style={'marginBottom': '10px'}),

                html.Div([
                    html.Span("ROC AUC: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{metrics.get('roc_auc', 0):.3f}", style={'color': '#27ae60'})
                ], style={'marginBottom': '10px'}),

                html.Div([
                    html.Span("Échantillons Entraînement: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{int(metrics.get('train_samples', 0)):,}", style={'color': '#9b59b6'})
                ], style={'marginBottom': '10px'}),

                html.Div([
                    html.Span("Taille Modèle: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{model.get('size_mb', 0):.1f} MB", style={'color': '#34495e'})
                ])
            ])

            return metrics_display

        except Exception as e:
            logger.error(f"Erreur chargement métriques modèle: {e}")
            return html.Div("Erreur chargement métriques")

    def _create_training_status(self):
        """Créer l'affichage du status d'entraînement avec statistiques en temps réel"""
        try:
            # Vérifier si un entraînement est en cours
            training_lock = 'models/training.lock'
            is_training = os.path.exists(training_lock)

            # Lire le fichier de progression si l'entraînement est en cours
            training_progress = None
            if is_training and os.path.exists('models/training_progress.json'):
                try:
                    with open('models/training_progress.json', 'r') as f:
                        training_progress = json.load(f)
                except:
                    pass

            # Dernière date d'entraînement
            report_file = 'models/models_report.json'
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
            auto_retrain_enabled = self.config.get('auto_retraining', {}).get('enabled', False)
            retrain_interval = self.config.get('auto_retraining', {}).get('retrain_interval_hours', 24)

            status_display = html.Div([
                # Status principal
                html.Div([
                    html.Span("🤖 Status Entraînement: ", style={'fontWeight': 'bold', 'fontSize': '14px'}),
                    html.Span(
                        "🟢 EN COURS" if is_training else ("🔵 AUTO (actif)" if auto_retrain_enabled else "🔴 Arrêté"),
                        style={'color': '#27ae60' if is_training else ('#3498db' if auto_retrain_enabled else '#e74c3c'), 'fontWeight': 'bold'}
                    )
                ], style={'marginBottom': '15px', 'padding': '10px', 'backgroundColor': '#f8f9fa', 'borderRadius': '5px'}),

                # Progression en temps réel si entraînement en cours
                html.Div([
                    html.Div([
                        html.Span("📊 Progression: ", style={'fontWeight': 'bold'}),
                        html.Span(f"Epoch {training_progress.get('current_epoch', 0)}/{training_progress.get('total_epochs', 0)}",
                                 style={'color': '#e67e22'})
                    ], style={'marginBottom': '5px'}),
                    html.Div([
                        html.Span("📈 Précision actuelle: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{training_progress.get('current_accuracy', 0):.2%}", style={'color': '#27ae60'})
                    ], style={'marginBottom': '5px'}),
                    html.Div([
                        html.Span("⏱️ Temps écoulé: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{training_progress.get('elapsed_time', '0s')}", style={'color': '#9b59b6'})
                    ])
                ], style={'marginBottom': '15px', 'padding': '10px', 'backgroundColor': '#fff3cd', 'borderRadius': '5px'}) if training_progress else html.Div(),

                # Statistiques globales
                html.Div([
                    html.Span("📅 Dernier Entraînement: ", style={'fontWeight': 'bold'}),
                    html.Span(last_training, style={'color': '#3498db'})
                ], style={'marginBottom': '8px'}),

                html.Div([
                    html.Span("🔢 Total Entraînements: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{total_trainings}", style={'color': '#e67e22'})
                ], style={'marginBottom': '8px'}),

                html.Div([
                    html.Span("📊 Précision Moyenne: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{avg_accuracy:.1%}", style={'color': '#3498db'})
                ], style={'marginBottom': '8px'}),

                html.Div([
                    html.Span("🏆 Meilleure Précision: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{best_accuracy:.1%}", style={'color': '#27ae60'})
                ], style={'marginBottom': '15px'}),

                # Info auto-retraining
                html.Div([
                    html.Span("♻️ Auto-Retraining: ", style={'fontWeight': 'bold'}),
                    html.Span(
                        f"Actif (toutes les {retrain_interval}h)" if auto_retrain_enabled else "Désactivé",
                        style={'color': '#3498db' if auto_retrain_enabled else '#95a5a6'}
                    )
                ], style={'marginBottom': '20px', 'padding': '8px', 'backgroundColor': '#d1ecf1' if auto_retrain_enabled else '#f8d7da', 'borderRadius': '5px'}),

                # Boutons d'action
                html.Div([
                    html.Button(
                        "🔄 Lancer Entraînement Manuel",
                        id='start-training-btn',
                        disabled=is_training,
                        style={
                            'backgroundColor': '#3498db' if not is_training else '#95a5a6',
                            'color': 'white',
                            'border': 'none',
                            'padding': '10px 15px',
                            'borderRadius': '5px',
                            'cursor': 'pointer' if not is_training else 'not-allowed',
                            'marginRight': '10px',
                            'marginBottom': '10px'
                        }
                    ),
                    html.Button(
                        "📊 Voir Rapport Détaillé",
                        id='view-report-btn',
                        style={
                            'backgroundColor': '#27ae60',
                            'color': 'white',
                            'border': 'none',
                            'padding': '10px 15px',
                            'borderRadius': '5px',
                            'cursor': 'pointer',
                            'marginBottom': '10px'
                        }
                    )
                ])
            ])

            return status_display

        except Exception as e:
            logger.error(f"Erreur création status entraînement: {e}")
            return html.Div("Erreur chargement status")

    def _create_model_performance_graph(self):
        """Créer le graphique d'évolution des performances du modèle"""
        try:
            report_file = 'models/models_report.json'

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
            # Charger l'historique d'apprentissage online
            history_file = 'models/learning_history.json'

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
                html.Div([
                    html.Span(f"{trend} ", style={'fontSize': '24px'}),
                    html.Span(f"Précision: {accuracy:.1%}", style={'fontWeight': 'bold', 'fontSize': '18px', 'color': trend_color})
                ], style={'marginBottom': '12px', 'textAlign': 'center'}),

                html.Div([
                    html.Span("✅ Prédictions Correctes: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{correct_pred}/{total_pred}", style={'color': '#27ae60'})
                ], style={'marginBottom': '8px'}),

                html.Div([
                    html.Span("🎯 Taux de Réussite: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{accuracy:.2%}", style={'color': '#3498db', 'fontSize': '16px', 'fontWeight': 'bold'})
                ], style={'marginBottom': '8px'}),

                html.Div([
                    html.Span("📊 Total Apprentissages: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{len(history)}", style={'color': '#e67e22'})
                ], style={'marginBottom': '8px'}),

                html.Div([
                    html.Span("🕐 Dernière MAJ: ", style={'fontWeight': 'bold', 'fontSize': '11px'}),
                    html.Span(datetime.fromisoformat(last_update).strftime('%H:%M:%S') if last_update else 'N/A',
                             style={'fontSize': '11px', 'color': '#95a5a6'})
                ], style={'marginTop': '12px', 'paddingTop': '10px', 'borderTop': '1px solid #ddd'}),

                html.Div([
                    html.Span("🔥 Mode: LIVE & CONTINU", style={'color': '#e74c3c', 'fontWeight': 'bold', 'fontSize': '12px'})
                ], style={'marginTop': '8px', 'textAlign': 'center'})
            ])

            return metrics_display

        except Exception as e:
            logger.error(f"Erreur chargement métriques online: {e}")
            return html.Div("Erreur chargement métriques online")

    def _create_online_learning_graph(self):
        """Créer le graphique d'évolution de l'apprentissage online EN TEMPS RÉEL"""
        try:
            history_file = 'models/learning_history.json'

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
                    range=[0, 1]
                ),
                legend=dict(
                    yanchor="top",
                    y=0.99,
                    xanchor="left",
                    x=0.01
                ),
                plot_bgcolor='rgba(255, 243, 205, 0.3)'
            )

            return fig

        except Exception as e:
            logger.error(f"Erreur création graphique online: {e}")
            return go.Figure()

    def _create_system_status(self):
        """Créer l'affichage du status système"""
        try:
            # Vérifier si le bot est en cours d'exécution
            import psutil
            import platform

            # Vérifier d'abord si on a une instance de bot connectée
            bot_running = False
            if self.bot and hasattr(self.bot, 'is_running'):
                bot_running = self.bot.is_running
            else:
                # Fallback: vérifier les processus Python
                for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                    try:
                        if proc.info['name'] == 'python.exe' or proc.info['name'] == 'python':
                            cmdline = proc.info['cmdline']
                            if cmdline and any('gold_bot.py' in str(arg) for arg in cmdline):
                                bot_running = True
                                break
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue

            # Informations système
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')

            # Dernière activité du log
            last_log_time = "Inconnue"
            log_file = 'logs/gold_bot.log'
            if os.path.exists(log_file):
                try:
                    last_modified = os.path.getmtime(log_file)
                    dt = datetime.fromtimestamp(last_modified)
                    last_log_time = dt.strftime('%d/%m/%Y %H:%M:%S')
                except:
                    pass

            status_display = html.Div([
                html.Div([
                    html.Span("🤖 Bot: ", style={'fontWeight': 'bold'}),
                    html.Span(
                        "🟢 Actif" if bot_running else "🔴 Inactif",
                        style={'color': '#27ae60' if bot_running else '#e74c3c'}
                    )
                ], style={'marginBottom': '10px'}),

                html.Div([
                    html.Span("📡 MT5: ", style={'fontWeight': 'bold'}),
                    html.Span(
                        "🟢 Connecté" if (self.bot and hasattr(self.bot, 'mt5') and self.bot.mt5 and self.bot.mt5.is_connected) or (self.mt5_connector and self.mt5_connector.is_connected) else "🔴 Déconnecté",
                        style={'color': '#27ae60' if (self.bot and hasattr(self.bot, 'mt5') and self.bot.mt5 and self.bot.mt5.is_connected) or (self.mt5_connector and self.mt5_connector.is_connected) else '#e74c3c'}
                    )
                ], style={'marginBottom': '10px'}),

                html.Div([
                    html.Span("📊 Données: ", style={'fontWeight': 'bold'}),
                    html.Span(
                        "MT5 Réelles" if ((self.bot and hasattr(self.bot, 'mt5') and self.bot.mt5 and self.bot.mt5.is_connected and getattr(self.bot, 'current_balance', 0) > 0) or (self.mt5_connector and self.mt5_connector.is_connected)) else "Mode Test",
                        style={'color': '#27ae60' if ((self.bot and hasattr(self.bot, 'mt5') and self.bot.mt5 and self.bot.mt5.is_connected and getattr(self.bot, 'current_balance', 0) > 0) or (self.mt5_connector and self.mt5_connector.is_connected)) else '#f39c12'}
                    )
                ], style={'marginBottom': '10px'}),

                html.Div([
                    html.Span("💻 CPU: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{cpu_percent:.1f}%", style={'color': '#3498db'})
                ], style={'marginBottom': '10px'}),

                html.Div([
                    html.Span("🧠 RAM: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{memory.percent:.1f}% ({memory.used//1024//1024}MB)", style={'color': '#e67e22'})
                ], style={'marginBottom': '10px'}),

                html.Div([
                    html.Span("💾 Disque: ", style={'fontWeight': 'bold'}),
                    html.Span(f"{disk.percent:.1f}%", style={'color': '#9b59b6'})
                ], style={'marginBottom': '10px'}),

                html.Div([
                    html.Span("📅 Dernière Activité: ", style={'fontWeight': 'bold'}),
                    html.Span(last_log_time, style={'color': '#34495e'})
                ])
            ])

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
        log_file = 'logs/gold_bot.log'

        if not os.path.exists(log_file):
            return "Aucun fichier de log trouvé."

        # Lire les dernières 50 lignes
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()

        # Prendre les 50 dernières lignes
        recent_lines = lines[-50:] if len(lines) > 50 else lines

        # Formater pour l'affichage
        logs_content = ""
        for line in recent_lines:
            # Nettoyer et formater
            line = line.strip()
            if line:
                logs_content += line + "\n"

        return logs_content if logs_content else "Logs vides."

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
                    ]),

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
                    ]),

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
                    ]),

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
                    ]),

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

    def _load_config(self):
        """Charger la configuration depuis le fichier"""
        try:
            with open('config.yaml', 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Erreur chargement config: {e}")
            return {}

    def _save_config(self, config_data):
        """Sauvegarder la configuration dans le fichier"""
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
        with open('config.yaml', 'r', encoding='utf-8') as f:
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
