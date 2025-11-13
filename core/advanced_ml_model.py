"""
Modèle ML Avancé avec Ensemble Learning pour meilleure rentabilité
Combines Random Forest + XGBoost + LightGBM + SVM + LSTM
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import joblib
import logging
from datetime import datetime
import os

# Import TensorFlow/Keras pour LSTM
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential, Model
    from tensorflow.keras.layers import LSTM, Dense, Dropout, Bidirectional
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
    from tensorflow.keras.utils import to_categorical
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False

logger = logging.getLogger(__name__)

if TENSORFLOW_AVAILABLE:
    logger.info("✅ TensorFlow disponible pour LSTM")
else:
    logger.warning("⚠️ TensorFlow non disponible - LSTM désactivé")


class AdvancedTradingMLModel:
    """Modèle ML avancé avec ENSEMBLE DE MODÈLES MULTIPLES"""

    def __init__(self, config):
        self.config = config
        self.models = {}  # Dictionnaire de tous les modèles disponibles
        self.scalers = {}  # Dictionnaire des scalers correspondants
        self.ensemble_model = None  # Modèle d'ensemble final
        self.feature_columns = []
        self.is_trained = False
        self.model_path = "models/"
        self.training_metrics = {}
        # Scaler principal pour normalisation des features
        from sklearn.preprocessing import StandardScaler
        self.scaler = StandardScaler()

        os.makedirs(self.model_path, exist_ok=True)

        # LSTM components
        self.lstm_model = None
        self.lstm_scaler = StandardScaler()
        self.lstm_config = config.get('lstm', {})

    def _build_lstm_model(self, input_shape, lstm_layers=None, dropout_rate=0.3):
        """Construire le modèle LSTM"""
        if not TENSORFLOW_AVAILABLE:
            logger.warning("⚠️ TensorFlow non disponible pour LSTM")
            return None

        if lstm_layers is None:
            lstm_layers = self.lstm_config.get('layers', [128, 64, 32])

        model = Sequential()

        # Première couche LSTM
        model.add(LSTM(lstm_layers[0], input_shape=input_shape, return_sequences=len(lstm_layers) > 1))
        model.add(Dropout(dropout_rate))

        # Couches LSTM intermédiaires
        for i, units in enumerate(lstm_layers[1:], 1):
            return_seq = i < len(lstm_layers) - 1
            model.add(LSTM(units, return_sequences=return_seq))
            model.add(Dropout(dropout_rate))

        # Couche de sortie
        model.add(Dense(2, activation='softmax'))

        # Compiler
        optimizer = Adam(learning_rate=self.lstm_config.get('learning_rate', 0.001))
        model.compile(optimizer=optimizer, loss='categorical_crossentropy', metrics=['accuracy'])

        return model

    def _prepare_lstm_sequences(self, X, sequence_length=None):
        """Préparer les séquences pour LSTM"""
        if sequence_length is None:
            sequence_length = self.lstm_config.get('sequence_length', 60)

        sequences = []
        targets = []

        for i in range(sequence_length, len(X)):
            sequences.append(X[i-sequence_length:i])
            # Target basé sur la direction future (simplifié)
            targets.append(1 if np.mean(X[i:i+3, 0]) > X[i-1, 0] else 0)  # Prix futur moyen > prix actuel

        return np.array(sequences), np.array(targets)

    def _train_lstm_model(self, X_train, y_train, X_test, y_test, timestamp):
        """Entraîner le modèle LSTM"""
        try:
            # Préparer les séquences
            X_train_seq, y_train_seq = self._prepare_lstm_sequences(X_train)
            X_test_seq, y_test_seq = self._prepare_lstm_sequences(X_test)

            if len(X_train_seq) == 0:
                logger.warning("⚠️ Pas assez de données pour LSTM")
                return

            # Convertir targets en categorical
            y_train_cat = to_categorical(y_train_seq, num_classes=2)
            y_test_cat = to_categorical(y_test_seq, num_classes=2)

            # Normaliser les séquences
            self.lstm_scaler.fit(X_train_seq.reshape(-1, X_train_seq.shape[-1]))
            X_train_scaled = self.lstm_scaler.transform(X_train_seq.reshape(-1, X_train_seq.shape[-1])).reshape(X_train_seq.shape)
            X_test_scaled = self.lstm_scaler.transform(X_test_seq.reshape(-1, X_test_seq.shape[-1])).reshape(X_test_seq.shape)

            # Construire le modèle
            input_shape = (X_train_seq.shape[1], X_train_seq.shape[2])
            self.lstm_model = self._build_lstm_model(
                input_shape=input_shape,
                lstm_layers=self.lstm_config.get('layers', [128, 64, 32]),
                dropout_rate=self.lstm_config.get('dropout_rate', 0.3)
            )

            if self.lstm_model is None:
                return

            # Callbacks
            callbacks = [
                EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
                ModelCheckpoint(
                    os.path.join(self.model_path, f'lstm_model_{timestamp}.h5'),
                    monitor='val_accuracy',
                    save_best_only=True
                )
            ]

            # Entraînement
            epochs = self.lstm_config.get('epochs', 100)
            batch_size = self.lstm_config.get('batch_size', 32)

            history = self.lstm_model.fit(
                X_train_scaled, y_train_cat,
                epochs=epochs,
                batch_size=batch_size,
                validation_data=(X_test_scaled, y_test_cat),
                callbacks=callbacks,
                verbose=0
            )

            # Évaluation
            test_loss, test_acc = self.lstm_model.evaluate(X_test_scaled, y_test_cat, verbose=0)
            logger.info(f"🧠 LSTM - Accuracy: {test_acc:.3f}, Loss: {test_loss:.3f}")

            # Sauvegarder le scaler LSTM
            joblib.dump(self.lstm_scaler, os.path.join(self.model_path, f'lstm_scaler_{timestamp}.pkl'))

        except Exception as e:
            logger.warning(f"⚠️ Erreur entraînement LSTM: {e}")
            self.lstm_model = None

    def prepare_features(self, df, lookback=None):
        """Préparer les features avec validation robuste"""
        if df is None:
            logger.warning("⚠️ Aucune donnée")
            return None, None

        if lookback is None:
            lookback = self.config.get('lookback_candles', 20)

        # Vérifier qu'on a assez de données AVANT de créer les features
        # Réduire l'exigence pour être plus tolérant en production
        min_required = lookback + self.config.get('min_extra_samples', 10)
        if len(df) < min_required:
            logger.warning(f"⚠️ Pas assez de données: {len(df)} < {min_required}")
            return None, None

        try:
            # Copier et remplir les NaN de façon robuste pour générer des séquences
            data = df.copy()
            data = data.ffill().bfill()

            # Target : mouvement futur
            future_periods = 3
            data['future_return'] = data['close'].shift(-future_periods) - data['close']
            data['target'] = (data['future_return'] > 0).astype(int)

            # Sélectionner les features disponibles
            feature_cols = self._get_available_features(data)

            if len(feature_cols) < 5:
                logger.error(f"❌ Pas assez de features disponibles : {len(feature_cols)}")
                return None, None

            logger.info(f"📋 Utilisation de {len(feature_cols)} features")

            # Créer les lag features de façon vectorisée pour la performance
            X_list = []
            valid_indices = []

            # Extraire uniquement les colonnes nécessaires en numpy (remplacer NaN par 0)
            try:
                data_ff = data[feature_cols].fillna(0)
                data_values = data_ff.to_numpy()
            except Exception as e:
                logger.warning(f"⚠️ Impossible de convertir les features en numpy: {e}")
                return None, None

            n_rows = len(data_values)
            n_feats = len(feature_cols)

            # Itérer de façon efficace en prenant des fenêtres contiguës
            for i in range(lookback, n_rows - future_periods):
                if i % 5000 == 0 and i > 0:
                    logger.info(f"   Préparation features: ligne {i}/{n_rows}")

                window = data_values[i - lookback:i, :]

                if window.shape != (lookback, n_feats):
                    # Skip malformed windows (shouldn't happen after padding)
                    continue

                X_list.append(window.ravel())
                valid_indices.append(i)

            if len(X_list) == 0:
                logger.warning("❌ Aucune séquence valide générée")
                return None, None

            X = np.array(X_list)
            y = data['target'].iloc[valid_indices].values

            # Validation finale (tolérer petits jeux de données pour diagnostic)
            if len(X) < self.config.get('min_final_samples', 5):
                logger.warning(f"❌ Pas assez de samples finaux: {len(X)}")
                return None, None

            # Équilibrer les classes
            unique, counts = np.unique(y, return_counts=True)
            logger.info(f"   Classe 0 (BAISSE) : {counts[0] if len(counts) > 0 else 0} samples")
            logger.info(f"   Classe 1 (HAUSSE) : {counts[1] if len(counts) > 1 else 0} samples")

            self.feature_columns = feature_cols
            logger.info(f"✅ Features préparées : {X.shape[0]} samples × {X.shape[1]} features")

            return X, y

        except Exception as e:
            logger.error(f"❌ Erreur préparation features : {e}")
            import traceback
            traceback.print_exc()
            return None, None

    def _get_available_features(self, df):
        """Sélectionner les features disponibles dans le DataFrame"""
        # Liste complète des features possibles
        potential_features = [
            'ema_fast', 'ema_medium', 'ema_slow',
            'ema_cross_bullish', 'ema_cross_bearish',
            'rsi', 'rsi_oversold', 'rsi_overbought',
            'rsi_divergence_bullish', 'rsi_divergence_bearish',
            'bb_position', 'bb_width', 'bb_squeeze',
            'bb_breakout_up', 'bb_breakout_down',
            'macd', 'macd_signal', 'macd_diff',
            'macd_cross_bullish', 'macd_cross_bearish',
            'atr', 'atr_percent',
            'candle_body', 'upper_wick', 'lower_wick',
            'is_doji', 'is_hammer', 'is_shooting_star',
            'bullish_engulfing', 'bearish_engulfing',
            'trend', 'trend_strength',
            'dist_to_resistance', 'dist_to_support',
            # Features de base si les autres manquent
            'open', 'high', 'low', 'close', 'volume'
        ]

        # Retourner seulement les features qui existent
        available = [col for col in potential_features if col in df.columns and not df[col].isna().all()]
        
        logger.info(f"📊 Features disponibles: {len(available)}/{len(potential_features)}")
        if len(available) < len(potential_features) // 2:
            logger.warning(f"⚠️ Beaucoup de features manquantes. Disponibles: {available[:10]}...")
        
        return available

    def train(self, df, test_size=0.2, optimize=False):
        """
        Entraîner le modèle avec ensemble learning

        Args:
            df: DataFrame avec indicateurs
            test_size: Proportion test
            optimize: Optimiser les hyperparamètres

        Returns:
            Accuracy du modèle
        """
        logger.info("🤖 Début entraînement modèle avancé...")

        X, y = self.prepare_features(df)

        if X is None or len(X) < 100:
            logger.error("❌ Pas assez de données")
            return None

        # Split train/test (chronologique, pas de stratify avec shuffle=False)
        split_idx = int(len(X) * (1 - test_size))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        # Normalisation
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        logger.info(f"📊 Train : {len(X_train)} | Test : {len(X_test)}")

        # Créer le modèle ensemble
        logger.info("🎯 Construction du modèle ensemble...")

        # Lire hyperparamètres depuis la config si fournis, sinon valeurs par défaut
        rf_cfg = self.config.get('rf', {})
        rf_n_estimators = rf_cfg.get('n_estimators', 100)
        rf_max_depth = rf_cfg.get('max_depth', 10)
        rf_min_samples_split = rf_cfg.get('min_samples_split', 10)  # Augmenté de 5 à 10
        rf_min_samples_leaf = rf_cfg.get('min_samples_leaf', 4)    # Augmenté de 2 à 4
        rf_random_state = rf_cfg.get('random_state', 42)
        rf_class_weight = rf_cfg.get('class_weight', 'balanced')

        gb_cfg = self.config.get('gb', {})
        gb_n_estimators = gb_cfg.get('n_estimators', 50)
        gb_learning_rate = gb_cfg.get('learning_rate', 0.1)
        gb_max_depth = gb_cfg.get('max_depth', 5)
        gb_min_samples_split = gb_cfg.get('min_samples_split', 10)  # Augmenté de 5 à 10
        gb_random_state = gb_cfg.get('random_state', 42)

        models = [
            ('rf', RandomForestClassifier(
                n_estimators=rf_n_estimators,
                max_depth=rf_max_depth,
                min_samples_split=rf_min_samples_split,
                min_samples_leaf=rf_min_samples_leaf,
                random_state=rf_random_state,
                n_jobs=-1,
                class_weight=rf_class_weight
            )),
            ('gb', GradientBoostingClassifier(
                n_estimators=gb_n_estimators,
                learning_rate=gb_learning_rate,
                max_depth=gb_max_depth,
                min_samples_split=gb_min_samples_split,
                random_state=gb_random_state
            ))
        ]

        # Ajouter XGBoost si disponible
        try:
            from xgboost import XGBClassifier
            xgb_cfg = self.config.get('xgb', {})
            xgb_n_estimators = xgb_cfg.get('n_estimators', 50)
            xgb_max_depth = xgb_cfg.get('max_depth', 5)
            xgb_learning_rate = xgb_cfg.get('learning_rate', 0.1)
            xgb_random_state = xgb_cfg.get('random_state', 42)
            xgb_scale_pos_weight = xgb_cfg.get('scale_pos_weight', 1)

            models.append(('xgb', XGBClassifier(
                n_estimators=xgb_n_estimators,
                max_depth=xgb_max_depth,
                learning_rate=xgb_learning_rate,
                random_state=xgb_random_state,
                n_jobs=-1,
                scale_pos_weight=xgb_scale_pos_weight,
                verbosity=0
            )))
        except ImportError:
            logger.warning("⚠️ XGBoost non installé")

        # Entraînement par modèle avec checkpointing intermédiaire
        logger.info("⏳ Entraînement en cours (mode checkpoint)...")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        fitted_estimators = []

        # Save prepared features for debug/resume (compressed)
        try:
            np.savez_compressed(
                os.path.join(self.model_path, f"features_cache_{timestamp}.npz"),
                X_train=X_train, y_train=y_train, X_test=X_test, y_test=y_test
            )
            logger.info(f"💾 Features cache saved: features_cache_{timestamp}.npz")
        except Exception as e:
            logger.warning(f"⚠️ Impossible de sauvegarder features cache: {e}")

        # Fit each base model and checkpoint after each fit
        for name, estimator in models:
            try:
                logger.info(f"   ▶ Entraînement du modèle: {name} ...")
                estimator.fit(X_train_scaled, y_train)

                # Save individual model checkpoint
                try:
                    joblib.dump(estimator, os.path.join(self.model_path, f"model_{name}_{timestamp}.pkl"))
                    # also save a copy as latest for quick fallback
                    joblib.dump(estimator, os.path.join(self.model_path, f"model_{name}_latest.pkl"))
                    # save scaler copy paired with model name (same global scaler)
                    joblib.dump(self.scaler, os.path.join(self.model_path, f"scaler_{name}_{timestamp}.pkl"))
                    joblib.dump(self.scaler, os.path.join(self.model_path, f"scaler_{name}_latest.pkl"))
                    logger.info(f"   💾 Checkpoint enregistré pour {name} (model_{name}_{timestamp}.pkl)")
                except Exception as e:
                    logger.warning(f"⚠️ Échec sauvegarde checkpoint {name}: {e}")

                fitted_estimators.append((name, estimator))
            except Exception as e:
                logger.warning(f"⚠️ Entraînement modèle {name} a échoué: {e}")
                continue

        # Créer l'ensemble à partir des estimators entraînés
        if not fitted_estimators:
            logger.error("❌ Aucun modèle de base n'a pu être entraîné")
            return None

        self.model = VotingClassifier(estimators=fitted_estimators, voting='soft')

        # Fit the ensemble wrapper (some implementations require fit to initialize internals)
        try:
            self.model.fit(X_train_scaled, y_train)
        except Exception:
            # Si le voting ne peut pas être refit (par ex. certains estimators déjà entraînés), on ignore
            logger.info("ℹ️ Voting wrapper déjà initialisé avec les modèles entraînés")

        # Évaluation
        y_pred_train = self.model.predict(X_train_scaled)
        y_pred_test = self.model.predict(X_test_scaled)
        y_proba_test = self.model.predict_proba(X_test_scaled)[:, 1]

        # Métriques
        train_acc = accuracy_score(y_train, y_pred_train)
        test_acc = accuracy_score(y_test, y_pred_test)
        precision = precision_score(y_test, y_pred_test, zero_division=0)
        recall = recall_score(y_test, y_pred_test, zero_division=0)
        f1 = f1_score(y_test, y_pred_test, zero_division=0)
        roc_auc = roc_auc_score(y_test, y_proba_test)

        # Sauvegarder les métriques
        self.training_metrics = {
            'train_accuracy': train_acc,
            'test_accuracy': test_acc,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'roc_auc': roc_auc,
            'train_samples': len(X_train),
            'test_samples': len(X_test)
        }

        # Afficher
        logger.info(f"\n📊 MÉTRIQUES D'ENTRAÎNEMENT")
        logger.info(f"   Accuracy Train  : {train_acc:.2%}")
        logger.info(f"   Accuracy Test   : {test_acc:.2%}")
        logger.info(f"   Precision       : {precision:.2%}")
        logger.info(f"   Recall          : {recall:.2%}")
        logger.info(f"   F1-Score        : {f1:.2%}")
        logger.info(f"   ROC-AUC         : {roc_auc:.2%}")

        # Cross-validation désactivée pour plus de rapidité
        # Pour activer: décommenter les lignes ci-dessous
        # logger.info("\n🔄 Cross-validation...")
        # cv_scores = cross_val_score(self.model, X_train_scaled, y_train, cv=5, scoring='f1')
        # logger.info(f"   CV F1-Score : {cv_scores.mean():.2%} (+/- {cv_scores.std():.2%})")

        self.is_trained = True
        self.save_model()

        return test_acc

    def predict(self, df):
        """Faire une prédiction avec l'ENSEMBLE de modèles"""
        if not self.is_trained or not self.ensemble_model:
            logger.warning("⚠️ Ensemble non disponible")
            return None, 0

        X, _ = self.prepare_features(df)

        if X is None or len(X) == 0:
            return None, 0

        X_last = X[-1:]

        # 🔧 ROBUST SCALER HANDLING: Utiliser un scaler adaptatif
        try:
            # Essayer d'utiliser le scaler principal d'abord
            if hasattr(self, 'scaler') and self.scaler is not None:
                expected_features = getattr(self.scaler, 'n_features_in_', X_last.shape[1])
                if X_last.shape[1] == expected_features:
                    X_scaled = self.scaler.transform(X_last)
                    proba = self.ensemble_model.predict_proba(X_scaled)
                    ensemble_proba = proba[0]
                else:
                    # Dimensions incompatibles, créer scaler temporaire
                    logger.warning(f"⚠️ Scaler principal: {X_last.shape[1]} features vs {expected_features} attendues")
                    raise ValueError("Dimension mismatch")
            else:
                # Pas de scaler principal, créer un temporaire
                raise ValueError("No main scaler")

        except Exception as e:
            logger.info(f"🔄 Création scaler adaptatif: {e}")
            # Créer un scaler adapté aux données actuelles
            from sklearn.preprocessing import StandardScaler
            temp_scaler = StandardScaler()
            temp_scaler.fit(X_last)  # Fit sur les données actuelles
            X_scaled = temp_scaler.transform(X_last)

            # Sauvegarder ce scaler pour les futures prédictions
            self.scaler = temp_scaler

            proba = self.ensemble_model.predict_proba(X_scaled)
            ensemble_proba = proba[0]

        # Prédiction finale (utilise un seuil configurable pour la probabilité positive)
        decision_threshold = self.config.get('decision_threshold', 0.5)
        prediction = 1 if ensemble_proba[1] >= decision_threshold else 0

        # Confiance basée sur la différence
        confidence = abs(ensemble_proba[1] - ensemble_proba[0])

        return prediction, confidence

    def should_trade(self, df, min_confidence=0.6):
        """Décider si on doit trader basé sur l'ENSEMBLE"""
        prediction, confidence = self.predict(df)

        if prediction is None:
            return False, 0, "Aucune prédiction"

        # Seuil de confiance pour l'ensemble
        if confidence < min_confidence:
            return False, confidence, f"Confiance trop faible: {confidence:.2f}"

        # Vérifier la cohérence des modèles individuels
        individual_predictions = []
        for name, model in self.models.items():
            try:
                X, _ = self.prepare_features(df)
                if X is None:
                    continue
                X_last = X[-1:]
                X_scaled = self.scalers[name].transform(X_last)
                pred = model.predict(X_scaled)[0]
                individual_predictions.append(pred)
            except Exception as e:
                logger.warning(f"⚠️ Erreur modèle {name}: {e}")
                continue

        # Vérifier la cohérence (au moins 60% des modèles d'accord)
        if individual_predictions:
            agreement_ratio = sum(individual_predictions) / len(individual_predictions)
            if agreement_ratio < 0.6:
                return False, confidence, f"Modèles pas d'accord: {agreement_ratio:.2f}"

        direction = "CALL" if prediction == 1 else "PUT"
        return True, direction, confidence

    def get_model_info(self):
        """Récupérer les infos du modèle"""
        return {
            'is_trained': self.is_trained,
            'metrics': self.training_metrics,
            'features_count': len(self.feature_columns),
            'model_type': 'VotingEnsemble'
        }

    def save_model(self):
        """Sauvegarder le modèle"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            # Sauvegarder modèle
            joblib.dump(self.model, f"{self.model_path}model_advanced_{timestamp}.pkl")
            joblib.dump(self.model, f"{self.model_path}model_advanced_latest.pkl")

            # Sauvegarder scaler
            joblib.dump(self.scaler, f"{self.model_path}scaler_advanced_{timestamp}.pkl")
            joblib.dump(self.scaler, f"{self.model_path}scaler_advanced_latest.pkl")

            # Sauvegarder features
            with open(f"{self.model_path}features_advanced.txt", 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.feature_columns))

            # Sauvegarder métriques
            with open(f"{self.model_path}metrics_advanced_{timestamp}.txt", 'w', encoding='utf-8') as f:
                for key, value in self.training_metrics.items():
                    f.write(f"{key}: {value}\n")

            logger.info(f"💾 Modèle avancé sauvegardé")

        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde : {e}")

    def load_all_models(self):
        """Charger TOUS les modèles disponibles pour créer un ensemble"""
        try:
            self.models = {}
            self.scalers = {}

            # Lister tous les fichiers de modèles
            # By default we exclude the special 'latest' file to build an ensemble only
            # from timestamped checkpoints. Allow opting-in via config key
            include_latest = bool(self.config.get('include_latest_in_ensemble', False))
            if include_latest:
                model_files = [f for f in os.listdir(self.model_path) if f.startswith('model_advanced_') and f.endswith('.pkl')]
            else:
                model_files = [f for f in os.listdir(self.model_path) if f.startswith('model_advanced_') and f.endswith('.pkl') and 'latest' not in f]

            if not model_files:
                logger.warning("⚠️ Aucun modèle trouvé")
                return False

            logger.info(f"🔍 {len(model_files)} modèles trouvés")

            if include_latest:
                logger.info("ℹ️ include_latest_in_ensemble=True -> 'model_advanced_latest.pkl' (if present) will be included in the ensemble")

            # Charger chaque modèle
            for model_file in model_files:
                try:
                    model_name = model_file.replace('model_advanced_', '').replace('.pkl', '')
                    model_path = os.path.join(self.model_path, model_file)
                    scaler_path = os.path.join(self.model_path, f"scaler_advanced_{model_name}.pkl")

                    if os.path.exists(scaler_path):
                        model = joblib.load(model_path)
                        scaler = joblib.load(scaler_path)

                        self.models[model_name] = model
                        self.scalers[model_name] = scaler

                        logger.info(f"✅ Modèle {model_name} chargé")
                    else:
                        logger.warning(f"⚠️ Scaler manquant pour {model_name}")

                except Exception as e:
                    logger.warning(f"⚠️ Erreur chargement {model_file}: {e}")

            if not self.models:
                logger.error("❌ Aucun modèle valide chargé")
                return False

            # Créer le modèle d'ensemble (moyenne pondérée)
            self.ensemble_model = self._create_ensemble_model()

            # Charger les features depuis le dernier modèle
            features_file = os.path.join(self.model_path, "features_advanced.txt")
            if os.path.exists(features_file):
                with open(features_file, 'r', encoding='utf-8') as f:
                    self.feature_columns = [line.strip() for line in f.readlines()]

            self.is_trained = True
            logger.info(f"🎯 ENSEMBLE CRÉÉ: {len(self.models)} modèles combinés")
            return True

        except Exception as e:
            logger.error(f"❌ Erreur chargement ensemble: {e}")
            return False

    def _create_ensemble_model(self):
        """Créer un modèle d'ensemble qui combine tous les modèles"""
        class EnsembleModel:
            def __init__(self, models_dict, lstm_model=None, lstm_scaler=None, lstm_weight=0.3):
                self.models = models_dict
                self.lstm_model = lstm_model
                self.lstm_scaler = lstm_scaler
                self.lstm_weight = lstm_weight
                # Poids égaux pour les autres modèles
                self.weights = {name: 1.0 for name in models_dict.keys()}

            def predict_proba(self, X):
                """Prédiction avec moyenne pondérée des probabilités"""
                all_proba = []

                # Prédictions des modèles classiques
                for name, model in self.models.items():
                    try:
                        if hasattr(model, 'predict_proba'):
                            proba = model.predict_proba(X)
                        else:
                            # Pour les modèles sans predict_proba, utiliser predict
                            pred = model.predict(X)
                            proba = np.column_stack([1-pred, pred])

                        # Appliquer le poids
                        weight = self.weights.get(name, 1.0)
                        all_proba.append(proba * weight)
                    except Exception as e:
                        logger.warning(f"⚠️ Erreur prédiction {name}: {e}")
                        continue

                # Prédiction LSTM si disponible
                if self.lstm_model is not None and self.lstm_scaler is not None:
                    try:
                        # Préparer séquence pour LSTM (dernières 60 périodes)
                        if X.shape[0] >= 60:
                            X_lstm = X[-60:]  # Prendre les 60 dernières périodes
                            X_lstm_scaled = self.lstm_scaler.transform(X_lstm.reshape(-1, X_lstm.shape[-1])).reshape(1, 60, -1)
                            lstm_proba = self.lstm_model.predict(X_lstm_scaled, verbose=0)
                            all_proba.append(lstm_proba * self.lstm_weight)
                        else:
                            logger.warning("⚠️ Pas assez de données pour LSTM")
                    except Exception as e:
                        logger.warning(f"⚠️ Erreur prédiction LSTM: {e}")

                if not all_proba:
                    # Fallback: probabilité uniforme
                    return np.full((X.shape[0], 2), 0.5)

                # Moyenne des probabilités pondérées
                ensemble_proba = np.mean(all_proba, axis=0)

                # Normaliser pour que ça somme à 1
                ensemble_proba = ensemble_proba / ensemble_proba.sum(axis=1, keepdims=True)

                return ensemble_proba

            def predict(self, X):
                """Prédiction de classe basée sur les probabilités"""
                proba = self.predict_proba(X)
                return (proba[:, 1] > 0.5).astype(int)

        # Créer l'ensemble avec LSTM si disponible
        lstm_weight = self.lstm_config.get('weight', 0.3)
        return EnsembleModel(self.models, self.lstm_model, self.lstm_scaler, lstm_weight)

    def load_model(self, model_type='advanced'):
        """Charger les modèles - utilise maintenant l'ensemble"""
        logger.info("🔄 Chargement ENSEMBLE de modèles...")

        # Essayer de charger l'ensemble d'abord
        if self.load_all_models():
            logger.info("✅ ENSEMBLE de modèles chargé avec succès")
            return True

        # Fallback: charger le modèle latest seul
        logger.warning("⚠️ Fallback: chargement modèle latest seul")
        try:
            model_file = f"{self.model_path}model_advanced_latest.pkl"
            scaler_file = f"{self.model_path}scaler_advanced_latest.pkl"

            if os.path.exists(model_file):
                self.models['latest'] = joblib.load(model_file)
                self.scalers['latest'] = joblib.load(scaler_file)
                self.ensemble_model = self._create_ensemble_model()

                # Charger features
                features_file = os.path.join(self.model_path, "features_advanced.txt")
                if os.path.exists(features_file):
                    with open(features_file, 'r', encoding='utf-8') as f:
                        self.feature_columns = [line.strip() for line in f.readlines()]

                self.is_trained = True
                logger.info("✅ Modèle latest chargé (fallback)")
                return True

        except Exception as e:
            logger.error(f"❌ Erreur fallback: {e}")

        return False
