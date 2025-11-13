"""
Online Learning - Apprentissage Continu en Temps Réel
Le bot apprend de chaque trade immédiatement

⚠️ TODO: Ce module est prêt mais NON UTILISÉ actuellement par gold_bot.py
Pour activer l'apprentissage online en temps réel:
1. Importer dans gold_bot.py: from core.online_learning import OnlineLearningModel
2. Initialiser après ML model: self.online_model = OnlineLearningModel(config)
3. Appeler après chaque trade: self.online_model.learn_from_trade(...)

Le bot utilise actuellement seulement le batch training (AdvancedTradingMLModel)
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import SGDClassifier
from sklearn.preprocessing import StandardScaler
import joblib
import logging
import os
import json
from datetime import datetime, timedelta
import time
from typing import Callable, Optional
from collections import deque
import threading

logger = logging.getLogger(__name__)


class OnlineLearningModel:
    """
    Modèle d'apprentissage continu qui apprend de chaque trade
    Utilise SGD (Stochastic Gradient Descent) pour apprentissage incrémental
    """

    def __init__(self, config):
        self.config = config
        self.model = SGDClassifier(
            loss='log_loss',  # Pour classification probabiliste
            learning_rate='adaptive',
            eta0=0.01,
            max_iter=1,
            warm_start=True,  # CRUCIAL : permet l'apprentissage incrémental
            random_state=42
        )
        self.scaler = StandardScaler()
        self.is_fitted = False

        # Historique d'apprentissage pour le graphique
        self.learning_history = deque(maxlen=1000)  # Garde les 1000 derniers points

        # Buffer de données récentes pour stabilité
        self.recent_trades = deque(maxlen=100)

        # Métriques en temps réel
        self.current_accuracy = 0.0
        self.total_predictions = 0
        self.correct_predictions = 0
        self.last_update = datetime.now()

        # Sauvegarde
        self.model_path = "models/online_model.pkl"
        self.scaler_path = "models/online_scaler.pkl"
        self.history_path = "models/learning_history.json"

        # Thread-safe lock
        self.lock = threading.Lock()
        # Live monitoring (initialise ici pour éviter NameError au niveau de la classe)
        self.connector = None  # MT5Connector instance (set via attach_connector)
        self.feature_extractor: Optional[Callable] = None  # function(features_from_trade_or_candle) -> feature_vector
        self._live_thread = None
        self._live_stop = threading.Event()
        self._last_deal_check = None

        # Continuous learning
        self._continuous_thread = None
        self._continuous_stop = threading.Event()
        self._last_price_check = None
        self._learning_interval = 5

        # Charger si existe
        self.load_model()

    def _is_quiet_mode(self):
        """Vérifier si le mode quiet est activé (config YAML ou env var)"""
        # Vérifier d'abord la config YAML
        if self.config and 'logging' in self.config:
            if self.config['logging'].get('online_learning_quiet', False):
                return True

        # Fallback vers variable d'environnement
        return os.getenv('ONLINE_LEARNING_QUIET', 'false').lower() == 'true'

    def partial_fit(self, X, y):
        """
        Apprentissage incrémental - apprend d'un seul exemple ou d'un batch
        """
        with self.lock:
            try:
                X = np.array(X).reshape(1, -1) if len(np.array(X).shape) == 1 else np.array(X)
                y = np.array(y).reshape(-1)

                # Vérifier si le scaler est déjà ajusté (plus robuste que self.is_fitted)
                scaler_is_fitted = hasattr(self.scaler, 'mean_') and self.scaler.mean_ is not None

                if not scaler_is_fitted:
                    # Premier ajustement
                    self.scaler.fit(X)
                    self.is_fitted = True
                    logger.info("🏁 Premier apprentissage - scaler initialisé")

                X_scaled = self.scaler.transform(X)

                # Apprentissage incrémental
                classes = np.array([0, 1])  # BUY=1, SELL=0
                self.model.partial_fit(X_scaled, y, classes=classes)

                # Mettre à jour métriques
                self._update_metrics(X_scaled, y)

                # Sauvegarder historique
                self._save_history_point()

                # Log selon le mode configuré
                quiet_mode = self._is_quiet_mode()
                if not quiet_mode:
                    logger.info(f"✅ Apprentissage incrémental réussi : Précision = {self.current_accuracy:.2%} | Total prédictions: {self.total_predictions}")
                else:
                    # Log seulement tous les 50 apprentissages en mode quiet
                    if self.total_predictions % 50 == 0:
                        logger.info(f"✅ Apprentissage incrémental : {self.total_predictions} prédictions, Précision = {self.current_accuracy:.2%}")

                return True

            except Exception as e:
                logger.error(f"❌ Erreur apprentissage incrémental: {e}")
                return False

    def learn_from_trade(self, features, actual_profit):
        """
        Apprend d'un trade terminé

        Args:
            features: Features qui ont été utilisées pour la prédiction
            actual_profit: Profit réel (positif = bon trade, négatif = mauvais)
        """
        # Convertir profit en label (1 = bon trade, 0 = mauvais trade)
        label = 1 if actual_profit > 0 else 0

        # Ajouter au buffer
        self.recent_trades.append({
            'features': features,
            'label': label,
            'profit': actual_profit,
            'timestamp': datetime.now()
        })

        # Apprendre immédiatement
        success = self.partial_fit(features, [label])

        if success:
            # Sauvegarder le modèle mis à jour
            self.save_model()
            logger.info(f"🧠 Bot a appris du trade (Profit: ${actual_profit:+.2f})")

        return success

    def learn_from_price_movement(self, features, price_change, timeframe_minutes=5):
        """
        Apprend des mouvements de prix en temps réel (même sans trades)

        Args:
            features: Features techniques actuelles
            price_change: Changement de prix sur la période (positif = hausse, négatif = baisse)
            timeframe_minutes: Période d'observation en minutes
        """
        logger.debug(f"🔍 learn_from_price_movement appelée: price_change={price_change:+.6f}, seuil={0.0001}")

        # Label basé sur le mouvement de prix
        # Si prix augmente > seuil -> BUY signal était bon
        # Si prix diminue < -seuil -> SELL signal était bon
        threshold = 0.00001  # 0.001% de mouvement minimum (encore plus réduit pour l'or)

        if price_change > threshold:
            label = 1  # Hausse = signal BUY était bon
        elif price_change < -threshold:
            label = 0  # Baisse = signal SELL était bon
        else:
            logger.debug(f"⚠️ Mouvement trop faible: {price_change:+.6f} < {threshold}")
            return False  # Mouvement trop faible, ignorer

        logger.debug(f"✅ Apprentissage déclenché: label={label} ({'HAUSSE' if label else 'BAISSE'})")

        # Ajouter au buffer avec contexte temporel
        self.recent_trades.append({
            'features': features,
            'label': label,
            'price_change': price_change,
            'timestamp': datetime.now(),
            'type': 'price_movement',
            'timeframe': timeframe_minutes
        })

        # Apprendre immédiatement
        success = self.partial_fit(features, [label])

        if success:
            # Sauvegarder périodiquement le modèle (tous les 100 apprentissages)
            if len(self.recent_trades) % 100 == 0:
                self.save_model()
                logger.info(f"💾 Modèle online sauvegardé après {len(self.recent_trades)} sessions d'apprentissage")

            if len(self.recent_trades) % 10 == 0:  # Log tous les 10 apprentissages
                quiet_mode = self._is_quiet_mode()
                if not quiet_mode:
                    logger.info(f"🧠 Apprentissage prix: {price_change:+.4f} ({'↗️ HAUSSE' if label else '↘️ BAISSE'}) | Précision: {self.current_accuracy:.2%}")
                elif len(self.recent_trades) % 50 == 0:  # En mode quiet, log seulement tous les 50
                    logger.info(f"🧠 Apprentissage continu: {len(self.recent_trades)} sessions, Précision: {self.current_accuracy:.2%}")

        return success

    def attach_connector(self, connector, feature_extractor: Optional[Callable] = None):
        """
        Attacher un `MT5Connector` pour permettre la surveillance en temps réel des deals.

        Args:
            connector: instance de `core.mt5_connector.MT5Connector`
            feature_extractor: callable(deal_dict, recent_candles_df) -> feature_vector
        """
        self.connector = connector
        if feature_extractor is not None:
            self.feature_extractor = feature_extractor

    def start_live_monitor(self, poll_interval_sec: int = 30):
        """
        Démarrer un thread qui surveille l'historique MT5 pour détecter les nouveaux deals fermés
        et appeler `learn_from_trade` pour chaque nouveau deal trouvé.

        Le thread est non bloquant et safe: il n'appelle `partial_fit` que via la méthode existante.
        """
        if self._live_thread and self._live_thread.is_alive():
            logger.info("ℹ️ Live monitor déjà démarré")
            return

        if self.connector is None:
            logger.error("❌ Aucun connector attaché — appeler attach_connector(connector) avant start_live_monitor")
            return

        # initialize last check to now minus small buffer
        self._last_deal_check = datetime.now()
        self._live_stop.clear()

        def _worker():
            logger.info("🔎 Live monitor démarré (surveillance des deals MT5)")
            while not self._live_stop.is_set():
                try:
                    # fetch deals since last check
                    start = self._last_deal_check
                    # keep a small overlap to avoid missed items
                    start_check = start - timedelta(seconds=5) if start else None
                    deals = self.connector.get_trade_history_deals(start_date=start_check, end_date=datetime.now())

                    # filter deals newer than last check
                    new_deals = []
                    for d in deals:
                        try:
                            t = d.get('time') or d.get('timestamp')
                            if isinstance(t, str):
                                t_dt = datetime.fromisoformat(t)
                            elif isinstance(t, datetime):
                                t_dt = t
                            else:
                                t_dt = None
                        except Exception:
                            t_dt = None

                        if t_dt and (self._last_deal_check is None or t_dt > self._last_deal_check):
                            new_deals.append(d)

                    if new_deals:
                        logger.info(f"🟢 {len(new_deals)} nouveaux deals détectés par le live monitor")
                        for d in new_deals:
                            # attempt to extract features via feature_extractor if provided
                            feat = None
                            try:
                                if self.feature_extractor and callable(self.feature_extractor):
                                    # the extractor should handle missing candle context if needed
                                    feat = self.feature_extractor(d, None)
                                else:
                                    # fallback: use simple features from deal
                                    feat = [d.get('price'), d.get('volume'), d.get('profit')]
                            except Exception as ex:
                                logger.debug(f"⚠️ Feature extractor failed: {ex}")
                                feat = [d.get('price'), d.get('volume'), d.get('profit')]

                            # label from profit
                            profit = d.get('profit') if d.get('profit') is not None else 0
                            try:
                                profit = float(profit)
                            except Exception:
                                profit = 0.0

                            # learn from the trade (this calls partial_fit internally)
                            try:
                                self.learn_from_trade(feat, profit)
                            except Exception as ex:
                                logger.error(f"❌ Échec learning from deal: {ex}")

                    # update last check
                    self._last_deal_check = datetime.now()

                except Exception as e:
                    logger.error(f"❌ Erreur live monitor: {e}")

                # wait
                self._live_stop.wait(poll_interval_sec)

            logger.info("🔴 Live monitor arrêté")

        self._live_thread = threading.Thread(target=_worker, daemon=True)
        self._live_thread.start()

    def stop_live_monitor(self):
        """Stoppe le thread de surveillance live."""
        if self._live_thread and self._live_thread.is_alive():
            self._live_stop.set()
            self._live_thread.join(timeout=5)
            logger.info("🔴 Stop demandé au live monitor")
        else:
            logger.info("ℹ️ Live monitor non démarré")

    def start_continuous_learning(self, connector, feature_extractor, interval_minutes=5):
        """
        Démarre l'apprentissage continu basé sur les mouvements de prix

        Args:
            connector: MT5Connector pour accéder aux données de prix
            feature_extractor: Fonction pour extraire les features
            interval_minutes: Intervalle d'apprentissage en minutes
        """
        if self._continuous_thread and self._continuous_thread.is_alive():
            logger.info("ℹ️ Apprentissage continu déjà démarré")
            return

        self.connector = connector
        self.feature_extractor = feature_extractor
        self._continuous_stop = threading.Event()
        self._last_price_check = None
        self._learning_interval = interval_minutes

        def _continuous_worker():
            logger.info(f"🧠 Apprentissage continu démarré (toutes les {interval_minutes}min)")

            while not self._continuous_stop.is_set():
                try:
                    logger.debug(f"🔄 Vérification prix à {datetime.now()}")
                    # Obtenir les données actuelles
                    current_data = self.connector.get_current_market_data()

                    if current_data and 'close' in current_data:
                        current_price = current_data['close']
                        logger.debug(f"📈 Prix actuel: {current_price}")

                        # Calculer le changement depuis la dernière vérification
                        if self._last_price_check is not None and self._last_price_check > 0:
                            price_change = (current_price - self._last_price_check) / self._last_price_check
                            logger.debug(f"📊 Changement prix: {price_change:+.6f}")

                            # Extraire les features actuelles
                            try:
                                features = self.feature_extractor(current_data)
                                if features is not None:
                                    logger.debug(f"🔧 Features extraites: {len(features)} valeurs")
                                    self.learn_from_price_movement(features, price_change, self._learning_interval)
                                else:
                                    logger.debug("⚠️ Aucune feature extraite")
                            except Exception as e:
                                logger.debug(f"Erreur extraction features: {e}")
                        elif self._last_price_check is None:
                            # Première itération, juste stocker le prix
                            logger.debug("🏁 Première itération - stockage prix de référence")
                        else:
                            logger.debug(f"Prix de référence invalide: {self._last_price_check}")

                        # Mettre à jour le dernier prix
                        self._last_price_check = current_price

                    # Attendre l'intervalle suivant (en secondes pour les tests)
                    wait_time = interval_minutes * 60 if interval_minutes >= 1 else interval_minutes
                    logger.debug(f"⏰ Attente de {wait_time} secondes")
                    self._continuous_stop.wait(wait_time)

                except Exception as e:
                    logger.error(f"❌ Erreur apprentissage continu: {e}")
                    self._continuous_stop.wait(60)  # Attendre 1min en cas d'erreur

            logger.info("🔴 Apprentissage continu arrêté")

        self._continuous_thread = threading.Thread(target=_continuous_worker, daemon=True)
        self._continuous_thread.start()

    def stop_continuous_learning(self):
        """Stoppe l'apprentissage continu."""
        if self._continuous_thread and self._continuous_thread.is_alive():
            self._continuous_stop.set()
            self._continuous_thread.join(timeout=5)
            logger.info("🔴 Stop demandé à l'apprentissage continu")
        else:
            logger.info("ℹ️ Apprentissage continu non démarré")

    def predict_proba(self, X):
        """
        Prédire avec le modèle en ligne
        """
        with self.lock:
            if not self.is_fitted:
                logger.warning("⚠️ Modèle pas encore entraîné")
                return np.array([0.5, 0.5])  # Neutre

            try:
                X = np.array(X).reshape(1, -1) if len(np.array(X).shape) == 1 else np.array(X)
                X_scaled = self.scaler.transform(X)
                proba = self.model.predict_proba(X_scaled)
                return proba[0]
            except Exception as e:
                logger.error(f"❌ Erreur prédiction: {e}")
                return np.array([0.5, 0.5])

    def _update_metrics(self, X_scaled, y_true):
        """
        Mettre à jour les métriques de performance
        """
        try:
            # Prédire sur les nouvelles données
            y_pred = self.model.predict(X_scaled)

            # Calculer accuracy sur ce batch
            correct = np.sum(y_pred == y_true)
            total = len(y_true)

            # Mettre à jour compteurs globaux
            self.total_predictions += total
            self.correct_predictions += correct

            # Accuracy globale
            if self.total_predictions > 0:
                self.current_accuracy = self.correct_predictions / self.total_predictions

            self.last_update = datetime.now()

        except Exception as e:
            logger.error(f"❌ Erreur mise à jour métriques: {e}")

    def _save_history_point(self):
        """
        Sauvegarder un point d'historique pour le graphique
        """
        history_point = {
            'timestamp': self.last_update.isoformat(),
            'accuracy': float(self.current_accuracy),
            'total_predictions': int(self.total_predictions),
            'correct_predictions': int(self.correct_predictions)
        }

        self.learning_history.append(history_point)

    def get_learning_history(self):
        """
        Obtenir l'historique d'apprentissage pour le graphique
        """
        with self.lock:
            return list(self.learning_history)

    def get_current_stats(self):
        """
        Obtenir les statistiques actuelles
        """
        with self.lock:
            return {
                'accuracy': self.current_accuracy,
                'total_predictions': self.total_predictions,
                'correct_predictions': self.correct_predictions,
                'last_update': self.last_update.isoformat(),
                'is_fitted': self.is_fitted,
                'buffer_size': len(self.recent_trades)
            }

    def save_model(self):
        """
        Sauvegarder le modèle et l'historique
        """
        try:
            # Ne sauvegarder que si le scaler est ajusté
            if not (hasattr(self.scaler, 'mean_') and self.scaler.mean_ is not None):
                logger.warning("⚠️ Scaler pas encore ajusté - sauvegarde ignorée")
                return False

            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)

            # Sauvegarder modèle et scaler
            joblib.dump(self.model, self.model_path)
            joblib.dump(self.scaler, self.scaler_path)

            # Sauvegarder historique
            with open(self.history_path, 'w') as f:
                json.dump(list(self.learning_history), f, indent=2)

            logger.info("💾 Modèle online sauvegardé")
            return True

        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde: {e}")
            return False

    def load_model(self):
        """
        Charger le modèle existant
        """
        try:
            if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
                self.model = joblib.load(self.model_path)
                self.scaler = joblib.load(self.scaler_path)

                # Vérifier que le scaler est bien chargé et ajusté
                if hasattr(self.scaler, 'mean_') and self.scaler.mean_ is not None:
                    self.is_fitted = True
                    logger.info(f"✅ Modèle online chargé - Précision: {self.current_accuracy:.2%}")
                else:
                    logger.warning("⚠️ Scaler chargé mais pas ajusté - remise à zéro du modèle")
                    # Remettre à zéro le modèle pour recommencer proprement
                    self._reset_model()
                    return False

                # Charger historique
                if os.path.exists(self.history_path):
                    with open(self.history_path, 'r') as f:
                        history = json.load(f)
                        self.learning_history = deque(history, maxlen=1000)

                        # Restaurer métriques
                        if history:
                            last = history[-1]
                            self.current_accuracy = last.get('accuracy', 0.0)
                            self.total_predictions = last.get('total_predictions', 0)
                            self.correct_predictions = last.get('correct_predictions', 0)

                return True
            else:
                logger.info("ℹ️ Pas de modèle online existant, nouveau modèle créé")
                return False

        except Exception as e:
            logger.error(f"❌ Erreur chargement: {e}")
            return False

    def _reset_model(self):
        """
        Remettre à zéro le modèle online
        """
        self.model = SGDClassifier(
            loss='log_loss',
            learning_rate='adaptive',
            eta0=0.01,
            max_iter=1,
            warm_start=True,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.learning_history.clear()
        self.recent_trades.clear()
        self.current_accuracy = 0.0
        self.total_predictions = 0
        self.correct_predictions = 0
        self.last_update = datetime.now()
        logger.info("🔄 Modèle online remis à zéro")

    def retrain_from_buffer(self):
        """
        Réentraîner sur tout le buffer pour stabiliser
        Utile après avoir accumulé plusieurs trades
        """
        with self.lock:
            if len(self.recent_trades) < 10:
                logger.warning("⚠️ Pas assez de trades dans le buffer")
                return False

            try:
                # Extraire features et labels
                X = [trade['features'] for trade in self.recent_trades]
                y = [trade['label'] for trade in self.recent_trades]

                # Apprentissage par batch
                self.partial_fit(X, y)

                logger.info(f"✅ Réentraînement sur {len(X)} trades du buffer")
                return True

            except Exception as e:
                logger.error(f"❌ Erreur réentraînement buffer: {e}")
                return False


class HybridLearningSystem:
    """
    Système hybride combinant:
    - Apprentissage online (temps réel après chaque trade)
    - Apprentissage batch (réentraînement périodique sur CSV)
    """

    def __init__(self, config, ml_model, online_model):
        self.config = config
        self.ml_model = ml_model  # Modèle batch (RF, XGB, etc.)
        self.online_model = online_model  # Modèle online (SGD)

        # Poids de combinaison
        self.online_weight = 0.7  # 70% online (plus réactif)
        self.batch_weight = 0.3   # 30% batch (plus stable)

    def predict(self, features):
        """
        Prédiction hybride combinant les deux modèles
        """
        # Prédiction online
        online_proba = self.online_model.predict_proba(features)

        # Prédiction batch
        batch_proba = self.ml_model.predict(features)
        if isinstance(batch_proba, (int, np.integer)):
            # Convertir en probabilités
            batch_proba = [1-batch_proba, batch_proba]

        # Combiner avec pondération
        combined_proba = (
            self.online_weight * online_proba[1] +
            self.batch_weight * batch_proba[1]
        )

        # Retourner signal (1=BUY, 0=SELL)
        return 1 if combined_proba > 0.5 else 0

    def get_confidence(self, features):
        """
        Niveau de confiance de la prédiction
        """
        online_proba = self.online_model.predict_proba(features)

        # Confiance = écart par rapport à 0.5
        confidence = abs(online_proba[1] - 0.5) * 2

        return confidence
