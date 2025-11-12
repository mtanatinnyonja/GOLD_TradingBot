"""
Modèle IA Avancé avec Deep Learning (LSTM) et Multi-Timeframe Analysis
Analyse simultanée M15, H1, H4 pour prédictions précises
"""

import pandas as pd
import numpy as np
import logging
import os
from datetime import datetime
import joblib

# Machine Learning classique
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

# Deep Learning (optionnel - si disponible)
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential, Model, load_model
    from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization, Input, Bidirectional
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
    from tensorflow.keras.optimizers import Adam
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    print("⚠️ TensorFlow non disponible - Mode classique ML uniquement")

# XGBoost (optionnel)
try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

logger = logging.getLogger(__name__)


class AdvancedAIModel:
    """Modèle IA avec Deep Learning LSTM et analyse multi-timeframe"""

    def __init__(self, config):
        self.config = config
        self.model_type = config.get('model_type', 'ensemble')  # 'ensemble', 'lstm', 'hybrid'

        # Modèles
        self.ensemble_model = None
        self.lstm_model = None
        self.scaler = RobustScaler()  # Plus robuste aux outliers que StandardScaler

        # Features
        self.feature_columns = []
        self.is_trained = False
        self.model_path = "models/"
        self.training_metrics = {}

        os.makedirs(self.model_path, exist_ok=True)

        # Configuration multi-timeframe
        self.timeframes = ['M15', 'H1', 'H4']  # Analyser 3 timeframes simultanément

    def prepare_multi_timeframe_features(self, data_dict, lookback=None):
        """
        Préparer les features avec analyse multi-timeframe

        Args:
            data_dict: Dict avec données de plusieurs timeframes {'M15': df, 'H1': df, 'H4': df}
            lookback: Nombre de bougies historiques

        Returns:
            X, y: Features et targets
        """
        if lookback is None:
            lookback = self.config.get('lookback_candles', 50)

        try:
            all_features = []
            target = None

            # Pour chaque timeframe
            for tf, df in data_dict.items():
                if df is None or len(df) < 100:
                    logger.warning(f"⚠️ Pas assez de données pour {tf}")
                    continue

                # Préparer features pour ce timeframe
                X_tf, y_tf = self._prepare_single_timeframe(df, lookback, tf)

                if X_tf is not None:
                    all_features.append(X_tf)
                    if target is None:
                        target = y_tf  # Le target vient du timeframe principal (H1)

            if len(all_features) == 0:
                return None, None

            # Concaténer toutes les features
            X = np.concatenate(all_features, axis=1)

            logger.info(f"✅ Features multi-timeframe : {X.shape[0]} samples × {X.shape[1]} features")

            return X, target

        except Exception as e:
            logger.error(f"❌ Erreur préparation multi-timeframe : {e}")
            return None, None

    def _prepare_single_timeframe(self, df, lookback, timeframe_name):
        """Préparer features pour un seul timeframe"""
        try:
            data = df.copy()

            # Vérifier que nous avons assez de données
            if len(data) < lookback + 10:
                logger.warning(f"⚠️ Pas assez de données pour {timeframe_name}: {len(data)} < {lookback + 10}")
                return None, None

            # Target : mouvement futur (seulement pour H1)
            if timeframe_name == 'H1':
                future_periods = 3
                data['future_return'] = data['close'].shift(-future_periods) - data['close']
                data['target'] = (data['future_return'] > 0).astype(int)

            # Sélectionner les features
            feature_cols = self._get_enhanced_features(data)

            if len(feature_cols) < 5:
                logger.warning(f"⚠️ Pas assez de features pour {timeframe_name}: {len(feature_cols)}")
                return None, None

            logger.info(f"📊 {timeframe_name}: {len(data)} lignes, {len(feature_cols)} features")

            # Créer les lag features de manière optimisée
            # Utiliser pd.concat pour éviter la fragmentation
            lag_dfs = []
            for lag in range(1, lookback + 1):
                lag_df = data[feature_cols].shift(lag)
                lag_df.columns = [f"{col}_lag_{lag}" for col in feature_cols]
                lag_dfs.append(lag_df)

            # Concaténer toutes les lags d'un coup
            if lag_dfs:
                lag_data = pd.concat(lag_dfs, axis=1)
                data = pd.concat([data, lag_data], axis=1)

            # Sélectionner seulement les colonnes lag
            lag_cols = [f"{col}_lag_{lag}" for lag in range(1, lookback + 1) for col in feature_cols]

            # Créer X en une fois (plus efficace)
            X_df = data[lag_cols].iloc[lookback:]  # Commencer après lookback
            X = X_df.values

            # Target
            if timeframe_name == 'H1':
                y = data['target'].iloc[lookback:].values
            else:
                y = None

            # Supprimer les NaN
            mask = ~np.isnan(X).any(axis=1)
            X = X[mask]
            if y is not None:
                y = y[mask]

            logger.info(f"✅ {timeframe_name}: {len(X)} échantillons préparés")

            # Mémoriser les features
            if len(self.feature_columns) == 0:
                self.feature_columns = feature_cols

            return X, y

        except Exception as e:
            logger.error(f"❌ Erreur {timeframe_name} : {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None, None

    def _get_enhanced_features(self, df):
        """Sélectionner features avancées"""
        feature_cols = [
            # Moyennes mobiles
            'ema_fast', 'ema_medium', 'ema_slow',
            'ema_cross_bullish', 'ema_cross_bearish',

            # RSI et divergences
            'rsi', 'rsi_oversold', 'rsi_overbought',
            'rsi_divergence_bullish', 'rsi_divergence_bearish',

            # Bollinger Bands
            'bb_position', 'bb_width', 'bb_squeeze',
            'bb_breakout_up', 'bb_breakout_down',

            # MACD
            'macd', 'macd_signal', 'macd_diff',
            'macd_cross_bullish', 'macd_cross_bearish',

            # Volatilité
            'atr', 'atr_percent',

            # Patterns de bougies
            'candle_body', 'upper_wick', 'lower_wick',
            'is_doji', 'is_hammer', 'is_shooting_star',
            'bullish_engulfing', 'bearish_engulfing',

            # Tendance
            'trend', 'trend_strength',
            'dist_to_resistance', 'dist_to_support',

            # Features avancées (si disponibles)
            'volume_ratio', 'high_low_range'
        ]

        return [col for col in feature_cols if col in df.columns]

    def build_lstm_model(self, input_shape):
        """Construire le modèle LSTM"""
        if not TENSORFLOW_AVAILABLE:
            logger.warning("⚠️ TensorFlow non disponible")
            return None

        model = Sequential([
            # Première couche LSTM bidirectionnelle
            Bidirectional(LSTM(128, return_sequences=True), input_shape=input_shape),
            Dropout(0.3),
            BatchNormalization(),

            # Deuxième couche LSTM
            Bidirectional(LSTM(64, return_sequences=False)),
            Dropout(0.3),
            BatchNormalization(),

            # Couches denses
            Dense(64, activation='relu'),
            Dropout(0.3),
            Dense(32, activation='relu'),
            Dropout(0.2),

            # Sortie
            Dense(1, activation='sigmoid')
        ])

        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='binary_crossentropy',
            metrics=['accuracy', tf.keras.metrics.AUC(), tf.keras.metrics.Precision(), tf.keras.metrics.Recall()]
        )

        return model

    def train_ensemble(self, X_train, y_train, X_test, y_test):
        """Entraîner le modèle ensemble classique"""
        logger.info("🎯 Construction du modèle ensemble...")

        models = [
            ('rf', RandomForestClassifier(
                n_estimators=300,
                max_depth=20,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'
            )),
            ('gb', GradientBoostingClassifier(
                n_estimators=200,
                learning_rate=0.05,
                max_depth=10,
                min_samples_split=5,
                random_state=42
            ))
        ]

        # Ajouter XGBoost si disponible
        if XGBOOST_AVAILABLE:
            models.append(('xgb', XGBClassifier(
                n_estimators=200,
                max_depth=10,
                learning_rate=0.05,
                random_state=42,
                n_jobs=-1,
                scale_pos_weight=1
            )))
            logger.info("   ✅ XGBoost ajouté")

        # Voter ensemble
        self.ensemble_model = VotingClassifier(
            estimators=models,
            voting='soft',
            n_jobs=-1
        )

        # Entraînement
        logger.info("⏳ Entraînement ensemble en cours...")
        self.ensemble_model.fit(X_train, y_train)

        # Évaluation
        y_pred_train = self.ensemble_model.predict(X_train)
        y_pred_test = self.ensemble_model.predict(X_test)
        y_proba_test = self.ensemble_model.predict_proba(X_test)[:, 1]

        train_acc = accuracy_score(y_train, y_pred_train)
        test_acc = accuracy_score(y_test, y_pred_test)
        precision = precision_score(y_test, y_pred_test, zero_division=0)
        recall = recall_score(y_test, y_pred_test, zero_division=0)
        f1 = f1_score(y_test, y_pred_test, zero_division=0)
        roc_auc = roc_auc_score(y_test, y_proba_test)

        logger.info(f"\n📊 MÉTRIQUES ENSEMBLE")
        logger.info(f"   Accuracy Train  : {train_acc:.2%}")
        logger.info(f"   Accuracy Test   : {test_acc:.2%}")
        logger.info(f"   Precision       : {precision:.2%}")
        logger.info(f"   Recall          : {recall:.2%}")
        logger.info(f"   F1-Score        : {f1:.2%}")
        logger.info(f"   ROC-AUC         : {roc_auc:.2%}")

        return {
            'train_accuracy': train_acc,
            'test_accuracy': test_acc,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'roc_auc': roc_auc
        }

    def train_lstm(self, X_train, y_train, X_test, y_test):
        """Entraîner le modèle LSTM"""
        if not TENSORFLOW_AVAILABLE:
            logger.warning("⚠️ LSTM non disponible (TensorFlow manquant)")
            return None

        logger.info("🧠 Construction du modèle LSTM...")

        # Reshape pour LSTM (samples, timesteps, features)
        # Pour simplifier, on considère que chaque sample est une séquence
        n_features = X_train.shape[1] // self.config.get('lookback_candles', 50)
        timesteps = self.config.get('lookback_candles', 50)

        X_train_lstm = X_train.reshape((X_train.shape[0], timesteps, n_features))
        X_test_lstm = X_test.reshape((X_test.shape[0], timesteps, n_features))

        # Construire le modèle
        self.lstm_model = self.build_lstm_model((timesteps, n_features))

        # Callbacks
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
            ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5),
            ModelCheckpoint(
                f"{self.model_path}lstm_best.h5",
                monitor='val_accuracy',
                save_best_only=True
            )
        ]

        # Entraînement
        logger.info("⏳ Entraînement LSTM en cours...")
        history = self.lstm_model.fit(
            X_train_lstm, y_train,
            validation_data=(X_test_lstm, y_test),
            epochs=50,
            batch_size=32,
            callbacks=callbacks,
            verbose=0
        )

        # Évaluation
        y_pred_test = (self.lstm_model.predict(X_test_lstm) > 0.5).astype(int).flatten()
        y_proba_test = self.lstm_model.predict(X_test_lstm).flatten()

        test_acc = accuracy_score(y_test, y_pred_test)
        precision = precision_score(y_test, y_pred_test, zero_division=0)
        recall = recall_score(y_test, y_pred_test, zero_division=0)
        f1 = f1_score(y_test, y_pred_test, zero_division=0)
        roc_auc = roc_auc_score(y_test, y_proba_test)

        logger.info(f"\n🧠 MÉTRIQUES LSTM")
        logger.info(f"   Accuracy Test   : {test_acc:.2%}")
        logger.info(f"   Precision       : {precision:.2%}")
        logger.info(f"   Recall          : {recall:.2%}")
        logger.info(f"   F1-Score        : {f1:.2%}")
        logger.info(f"   ROC-AUC         : {roc_auc:.2%}")

        return {
            'test_accuracy': test_acc,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'roc_auc': roc_auc,
            'history': history.history
        }

    def train(self, data_dict, test_size=0.2):
        """
        Entraîner le modèle (ensemble + LSTM si disponible)

        Args:
            data_dict: Dict avec données multi-timeframe ou DataFrame simple
            test_size: Proportion test

        Returns:
            Métriques d'entraînement
        """
        logger.info("🤖 Début entraînement modèle avancé...")

        # Si dict, c'est multi-timeframe
        if isinstance(data_dict, dict):
            X, y = self.prepare_multi_timeframe_features(data_dict)
        else:
            # Sinon, c'est un DataFrame simple
            X, y = self._prepare_single_timeframe(
                data_dict,
                self.config.get('lookback_candles', 50),
                'H1'
            )

        if X is None or len(X) < 100:
            logger.error("❌ Pas assez de données")
            return None

        # Split train/test (chronologique)
        split_idx = int(len(X) * (1 - test_size))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        # Normalisation
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        logger.info(f"📊 Train : {len(X_train)} | Test : {len(X_test)}")

        # Entraîner ensemble
        ensemble_metrics = self.train_ensemble(X_train_scaled, y_train, X_test_scaled, y_test)

        # Entraîner LSTM si disponible
        lstm_metrics = None
        if TENSORFLOW_AVAILABLE and self.model_type in ['lstm', 'hybrid']:
            lstm_metrics = self.train_lstm(X_train_scaled, y_train, X_test_scaled, y_test)

        # Combiner les métriques
        self.training_metrics = {
            'ensemble': ensemble_metrics,
            'lstm': lstm_metrics,
            'train_samples': len(X_train),
            'test_samples': len(X_test)
        }

        self.is_trained = True
        self.save_model()

        return ensemble_metrics['test_accuracy']

    def predict(self, data):
        """Faire une prédiction avec confiance calibrée"""
        if not self.is_trained:
            logger.warning("⚠️ Modèle non entraîné")
            return None, 0

        # Préparer les données
        if isinstance(data, dict):
            X, _ = self.prepare_multi_timeframe_features(data)
        else:
            X, _ = self._prepare_single_timeframe(
                data,
                self.config.get('lookback_candles', 50),
                'H1'
            )

        if X is None or len(X) == 0:
            return None, 0

        X_last = X[-1:]
        X_scaled = self.scaler.transform(X_last)

        # Prédiction ensemble
        prediction_ensemble = self.ensemble_model.predict(X_scaled)[0]
        probabilities_ensemble = self.ensemble_model.predict_proba(X_scaled)[0]
        confidence_ensemble = max(probabilities_ensemble) - min(probabilities_ensemble)

        # Si LSTM disponible, faire aussi une prédiction LSTM
        if self.lstm_model is not None and TENSORFLOW_AVAILABLE:
            try:
                n_features = X_scaled.shape[1] // self.config.get('lookback_candles', 50)
                timesteps = self.config.get('lookback_candles', 50)
                X_lstm = X_scaled.reshape((1, timesteps, n_features))

                prediction_lstm = (self.lstm_model.predict(X_lstm, verbose=0) > 0.5).astype(int)[0][0]
                confidence_lstm = abs(self.lstm_model.predict(X_lstm, verbose=0)[0][0] - 0.5) * 2

                # Combiner les prédictions (moyenne pondérée)
                if prediction_ensemble == prediction_lstm:
                    # Les deux modèles sont d'accord
                    prediction = prediction_ensemble
                    confidence = (confidence_ensemble + confidence_lstm) / 2
                else:
                    # Désaccord - prendre le plus confiant
                    if confidence_ensemble > confidence_lstm:
                        prediction = prediction_ensemble
                        confidence = confidence_ensemble * 0.7  # Pénalité pour désaccord
                    else:
                        prediction = prediction_lstm
                        confidence = confidence_lstm * 0.7
            except:
                prediction = prediction_ensemble
                confidence = confidence_ensemble
        else:
            prediction = prediction_ensemble
            confidence = confidence_ensemble

        return prediction, confidence

    def should_trade(self, data):
        """Décider si trader avec confiance"""
        prediction, confidence = self.predict(data)

        if prediction is None:
            return False, None, 0

        min_confidence = self.config.get('min_confidence', 0.60)

        if confidence < min_confidence:
            return False, None, confidence

        direction = "CALL" if prediction == 1 else "PUT"
        logger.info(f"✅ Signal : {direction} (confiance: {confidence:.2%})")

        return True, direction, confidence

    def save_model(self):
        """Sauvegarder tous les modèles"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            # Sauvegarder ensemble
            joblib.dump(self.ensemble_model, f"{self.model_path}ensemble_latest.pkl")
            joblib.dump(self.scaler, f"{self.model_path}scaler_latest.pkl")

            # Sauvegarder LSTM si disponible
            if self.lstm_model is not None:
                self.lstm_model.save(f"{self.model_path}lstm_latest.h5")

            # Sauvegarder features
            with open(f"{self.model_path}features_ai.txt", 'w') as f:
                f.write('\n'.join(self.feature_columns))

            # Sauvegarder métriques
            with open(f"{self.model_path}metrics_ai_{timestamp}.txt", 'w') as f:
                for key, value in self.training_metrics.items():
                    f.write(f"{key}: {value}\n")

            logger.info(f"💾 Modèle AI sauvegardé")

        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde : {e}")

    def load_model(self):
        """Charger les modèles sauvegardés"""
        try:
            ensemble_file = f"{self.model_path}ensemble_latest.pkl"
            scaler_file = f"{self.model_path}scaler_latest.pkl"
            lstm_file = f"{self.model_path}lstm_latest.h5"

            if not os.path.exists(ensemble_file):
                logger.info(f"ℹ️  IA LSTM avancée non trouvée (optionnel)")
                logger.debug(f"   Fichier recherché : {ensemble_file}")
                return False

            # Charger ensemble
            self.ensemble_model = joblib.load(ensemble_file)
            self.scaler = joblib.load(scaler_file)

            # Charger LSTM si disponible
            if os.path.exists(lstm_file) and TENSORFLOW_AVAILABLE:
                self.lstm_model = load_model(lstm_file)
                logger.info("✅ Modèle LSTM chargé")

            # Charger features
            with open(f"{self.model_path}features_ai.txt", 'r') as f:
                self.feature_columns = [line.strip() for line in f.readlines()]

            self.is_trained = True
            logger.info(f"✅ Modèle AI chargé")
            return True

        except Exception as e:
            logger.error(f"❌ Erreur chargement : {e}")
            return False
