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
from datetime import datetime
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

        # Charger si existe
        self.load_model()

    def partial_fit(self, X, y):
        """
        Apprentissage incrémental - apprend d'un seul exemple ou d'un batch
        """
        with self.lock:
            try:
                X = np.array(X).reshape(1, -1) if len(np.array(X).shape) == 1 else np.array(X)
                y = np.array(y).reshape(-1)

                # Normaliser
                if not self.is_fitted:
                    # Premier ajustement
                    self.scaler.fit(X)
                    self.is_fitted = True

                X_scaled = self.scaler.transform(X)

                # Apprentissage incrémental
                classes = np.array([0, 1])  # BUY=1, SELL=0
                self.model.partial_fit(X_scaled, y, classes=classes)

                # Mettre à jour métriques
                self._update_metrics(X_scaled, y)

                # Sauvegarder historique
                self._save_history_point()

                logger.info(f"✅ Apprentissage incrémental : Précision = {self.current_accuracy:.2%}")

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
                self.is_fitted = True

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

                logger.info(f"✅ Modèle online chargé - Précision: {self.current_accuracy:.2%}")
                return True
            else:
                logger.info("ℹ️ Pas de modèle online existant, nouveau modèle créé")
                return False

        except Exception as e:
            logger.error(f"❌ Erreur chargement: {e}")
            return False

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
