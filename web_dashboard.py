"""
Dashboard Web Interactif pour le Trading Bot
Suivi en temps réel des performances et positions
"""

import dash
from dash import dcc, html, Input, Output
import plotly.graph_objs as go
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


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

        if not self.enabled:
            logger.info("ℹ️  Dashboard Web désactivé")
            return

        # Configuration dashboard
        self.port = config.get('dashboard', {}).get('port', 8050)
        self.host = config.get('dashboard', {}).get('host', '127.0.0.1')
        self.auto_open = config.get('dashboard', {}).get('auto_open_browser', True)

        # Créer l'application Dash
        self.app = dash.Dash(__name__, suppress_callback_exceptions=True)
        self._setup_layout()
        self._setup_callbacks()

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
            ])
        ], style={'fontFamily': 'Arial, sans-serif', 'padding': '20px'})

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
             Output('trades-history', 'children')],
            [Input('interval-component', 'n_intervals')]
        )
        def update_dashboard(n):
            """Mettre à jour toutes les données du dashboard"""
            try:
                # Récupérer données du bot
                if self.bot:
                    balance = self.bot.current_balance
                    daily_profit = self.bot.daily_profit
                    total_trades = self.bot.total_trades
                    winning_trades = self.bot.winning_trades
                    daily_trades = self.bot.daily_trades
                    positions = self.bot.open_positions
                else:
                    # Données de test si bot non disponible (mode standalone)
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

                return (balance_text, profit_text, profit_style, winrate_text,
                        trades_text, performance_fig, positions_table, trades_history)

            except Exception as e:
                logger.error(f"Erreur mise à jour dashboard: {e}")
                # Retourner des valeurs par défaut en cas d'erreur
                empty_fig = go.Figure()
                empty_fig.update_layout(
                    title="En attente de données...",
                    xaxis_title="Temps",
                    yaxis_title="Balance ($)"
                )
                return ("$0.00", "$0.00", {'textAlign': 'center'}, "0%", "0",
                        empty_fig,
                        html.Div("Aucune position", style={'textAlign': 'center', 'padding': '20px'}),
                        html.Div("Aucun trade", style={'textAlign': 'center', 'padding': '20px'}))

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
    # Configuration de test
    test_config = {
        'dashboard': {
            'enabled': True,
            'port': 8050,
            'host': '127.0.0.1',
            'auto_open_browser': True
        }
    }

    dashboard = TradingDashboard(test_config)
    dashboard.run(debug=True)
