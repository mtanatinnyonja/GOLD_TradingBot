"""
Optimisation automatique des seuils de confiance ML
Analyse les performances passées et ajuste les seuils pour optimiser les résultats
"""

import json
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import yaml
from typing import Dict, List, Tuple, Optional
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)


class ConfidenceOptimizer:
    """Optimiseur automatique des seuils de confiance ML"""

    def __init__(self, config_path: str = 'config.yaml'):
        self.config_path = config_path
        self.config = self._load_config()
        self.results_dir = 'models/optimization_results'
        os.makedirs(self.results_dir, exist_ok=True)

    def _load_config(self) -> Dict:
        """Charger la configuration"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Erreur chargement config: {e}")
            return {}

    def _save_config(self, config: Dict):
        """Sauvegarder la configuration"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
            logger.info("✅ Configuration sauvegardée")
        except Exception as e:
            logger.error(f"Erreur sauvegarde config: {e}")

    def load_trade_history(self, days: int = 30) -> pd.DataFrame:
        """Charger l'historique des trades pour analyse"""
        try:
            history_file = 'logs/trades_history.json'

            if not os.path.exists(history_file):
                logger.warning("Aucun historique de trades trouvé")
                return pd.DataFrame()

            with open(history_file, 'r', encoding='utf-8') as f:
                trades = json.load(f)

            # Convertir en DataFrame
            df = pd.DataFrame(trades)

            if df.empty:
                return df

            # Convertir timestamps
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')

            # Filtrer par période
            cutoff_date = datetime.now() - timedelta(days=days)
            df = df[df['timestamp'] >= cutoff_date]

            # Extraire la confiance des commentaires (format: "GoldBot XX%")
            def extract_confidence(comment):
                if not comment or not isinstance(comment, str):
                    return None
                import re
                match = re.search(r'GoldBot (\d+)%', comment)
                return int(match.group(1)) / 100 if match else None

            df['confidence'] = df.get('comment', '').apply(extract_confidence)

            # Calculer le résultat (positif = gain, négatif = perte)
            df['result'] = df['profit'].fillna(0)

            logger.info(f"📊 {len(df)} trades chargés pour analyse (derniers {days} jours)")
            return df

        except Exception as e:
            logger.error(f"Erreur chargement historique: {e}")
            return pd.DataFrame()

    def analyze_confidence_performance(self, df: pd.DataFrame, confidence_thresholds: List[float] = None) -> Dict:
        """Analyser les performances par seuil de confiance"""
        if df.empty:
            return {}

        if confidence_thresholds is None:
            confidence_thresholds = [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90]

        results = {}

        for threshold in confidence_thresholds:
            # Filtrer les trades au-dessus du seuil
            high_conf_trades = df[df['confidence'] >= threshold]

            if len(high_conf_trades) < 5:  # Minimum 5 trades pour analyse
                logger.warning(f"Seuil {threshold:.0%}: seulement {len(high_conf_trades)} trades - ignoré")
                continue

            # Calculer métriques
            total_trades = len(high_conf_trades)
            winning_trades = len(high_conf_trades[high_conf_trades['result'] > 0])
            losing_trades = len(high_conf_trades[high_conf_trades['result'] < 0])

            win_rate = winning_trades / total_trades if total_trades > 0 else 0
            total_profit = high_conf_trades['result'].sum()
            avg_profit = high_conf_trades['result'].mean()
            avg_win = high_conf_trades[high_conf_trades['result'] > 0]['result'].mean()
            avg_loss = high_conf_trades[high_conf_trades['result'] < 0]['result'].mean()

            # Profit factor
            total_wins = high_conf_trades[high_conf_trades['result'] > 0]['result'].sum()
            total_losses = abs(high_conf_trades[high_conf_trades['result'] < 0]['result'].sum())
            profit_factor = total_wins / total_losses if total_losses > 0 else float('inf')

            # Sharpe-like ratio (simplifié)
            returns = high_conf_trades['result']
            if len(returns) > 1:
                sharpe_ratio = returns.mean() / returns.std() if returns.std() > 0 else 0
            else:
                sharpe_ratio = 0

            results[threshold] = {
                'threshold': threshold,
                'total_trades': total_trades,
                'win_rate': win_rate,
                'total_profit': total_profit,
                'avg_profit': avg_profit,
                'avg_win': avg_win if not pd.isna(avg_win) else 0,
                'avg_loss': avg_loss if not pd.isna(avg_loss) else 0,
                'profit_factor': profit_factor,
                'sharpe_ratio': sharpe_ratio,
                'win_loss_ratio': avg_win / abs(avg_loss) if avg_loss != 0 and not pd.isna(avg_win) else float('inf')
            }

        return results

    def find_optimal_threshold(self, performance_results: Dict) -> Tuple[float, Dict]:
        """Trouver le seuil optimal basé sur les performances"""
        if not performance_results:
            return 0.65, {}  # Valeur par défaut

        # Critères d'optimisation (pondérés)
        weights = {
            'win_rate': 0.3,
            'profit_factor': 0.25,
            'sharpe_ratio': 0.2,
            'total_trades': 0.15,  # Préférer seuils avec suffisamment de trades
            'avg_profit': 0.1
        }

        best_score = -float('inf')
        best_threshold = 0.65
        best_metrics = {}

        for threshold, metrics in performance_results.items():
            # Normaliser et calculer score composite
            score = 0

            # Win rate (0-1, idéal = 1)
            score += weights['win_rate'] * metrics['win_rate']

            # Profit factor (0-inf, idéal = élevé)
            pf_score = min(metrics['profit_factor'] / 3.0, 1.0)  # Cap à 3.0
            score += weights['profit_factor'] * pf_score

            # Sharpe ratio (normalisé)
            sharpe_score = max(0, min((metrics['sharpe_ratio'] + 2) / 4, 1))  # -2 à +2 → 0 à 1
            score += weights['sharpe_ratio'] * sharpe_score

            # Nombre de trades (normalisé, minimum 10 trades = score 1)
            trades_score = min(metrics['total_trades'] / 20.0, 1.0)
            score += weights['total_trades'] * trades_score

            # Profit moyen (normalisé par écart-type des profits)
            all_profits = [m['avg_profit'] for m in performance_results.values()]
            if all_profits and np.std(all_profits) > 0:
                profit_score = (metrics['avg_profit'] - np.mean(all_profits)) / np.std(all_profits)
                profit_score = (profit_score + 2) / 4  # Normaliser -2σ à +2σ → 0 à 1
                profit_score = max(0, min(profit_score, 1))
            else:
                profit_score = 0.5
            score += weights['avg_profit'] * profit_score

            if score > best_score:
                best_score = score
                best_threshold = threshold
                best_metrics = metrics

        logger.info(f"🎯 Seuil optimal trouvé: {best_threshold:.0%} (score: {best_score:.3f})")
        return best_threshold, best_metrics

    def generate_optimization_report(self, performance_results: Dict, optimal_threshold: float,
                                   optimal_metrics: Dict) -> str:
        """Générer un rapport d'optimisation détaillé"""
        report = []
        report.append("=" * 80)
        report.append("📊 RAPPORT D'OPTIMISATION DES SEUILS DE CONFIANCE ML")
        report.append("=" * 80)
        report.append(f"Généré le: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        if not performance_results:
            report.append("❌ AUCUNE DONNÉE DISPONIBLE")
            report.append("Vérifiez que des trades ont été exécutés récemment.")
            return "\n".join(report)

        report.append("📈 PERFORMANCES PAR SEUIL:")
        report.append("-" * 80)
        report.append("<10")
        report.append("-" * 80)

        for threshold in sorted(performance_results.keys()):
            metrics = performance_results[threshold]
            marker = "🎯" if threshold == optimal_threshold else "  "
            report.append("<10")
            report.append("<10")
            report.append("<10")
            report.append("<10")
            report.append("<10")
            report.append("<10")
            report.append("<10")
            report.append("<10")
            report.append("<10")

        report.append("")
        report.append("🎯 RECOMMANDATION:")
        report.append("-" * 80)
        report.append(f"Seuil optimal recommandé: {optimal_threshold:.0%}")
        report.append("")
        report.append("Métriques du seuil optimal:")
        report.append(f"  • Trades analysés: {optimal_metrics['total_trades']}")
        report.append(f"  • Win Rate: {optimal_metrics['win_rate']:.1%}")
        report.append(f"  • Profit Total: ${optimal_metrics['total_profit']:.2f}")
        report.append(f"  • Profit Moyen: ${optimal_metrics['avg_profit']:.2f}")
        report.append(f"  • Profit Factor: {optimal_metrics['profit_factor']:.2f}")
        report.append(f"  • Ratio Win/Loss: {optimal_metrics['win_loss_ratio']:.2f}")
        report.append(f"  • Sharpe Ratio: {optimal_metrics['sharpe_ratio']:.2f}")
        report.append("")

        # Analyse des résultats
        if optimal_metrics['win_rate'] > 0.6 and optimal_metrics['profit_factor'] > 1.5:
            report.append("✅ EXCELLENT: Ce seuil montre d'excellentes performances.")
        elif optimal_metrics['win_rate'] > 0.55 and optimal_metrics['profit_factor'] > 1.2:
            report.append("👍 BON: Ce seuil montre de bonnes performances.")
        elif optimal_metrics['win_rate'] > 0.5:
            report.append("⚠️ CORRECT: Performances acceptables mais améliorable.")
        else:
            report.append("❌ MAUVAIS: Ce seuil montre de mauvaises performances.")

        report.append("")
        report.append("💡 RECOMMANDATIONS:")
        report.append("- Surveillez les performances après application du nouveau seuil")
        report.append("- Ré-optimisez régulièrement (toutes les 2-4 semaines)")
        report.append("- Considérez les conditions de marché actuelles")
        report.append("- Un seuil plus élevé = moins de trades mais plus fiables")

        return "\n".join(report)

    def create_visualization(self, performance_results: Dict, optimal_threshold: float):
        """Créer des visualisations des résultats d'optimisation"""
        try:
            if not performance_results:
                return

            # Préparer les données
            thresholds = []
            win_rates = []
            profits = []
            profit_factors = []
            trade_counts = []

            for threshold, metrics in performance_results.items():
                thresholds.append(threshold)
                win_rates.append(metrics['win_rate'])
                profits.append(metrics['total_profit'])
                profit_factors.append(metrics['profit_factor'])
                trade_counts.append(metrics['total_trades'])

            # Créer le graphique
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
            fig.suptitle('Optimisation des Seuils de Confiance ML', fontsize=16, fontweight='bold')

            # Win Rate
            ax1.plot(thresholds, win_rates, 'bo-', linewidth=2, markersize=8)
            ax1.axvline(x=optimal_threshold, color='red', linestyle='--', alpha=0.7, label=f'Optimal: {optimal_threshold:.0%}')
            ax1.set_title('Win Rate par Seuil')
            ax1.set_xlabel('Seuil de Confiance')
            ax1.set_ylabel('Win Rate')
            ax1.grid(True, alpha=0.3)
            ax1.legend()

            # Profit Total
            colors = ['green' if p > 0 else 'red' for p in profits]
            ax2.bar(thresholds, profits, color=colors, alpha=0.7)
            ax2.axvline(x=optimal_threshold, color='red', linestyle='--', alpha=0.7)
            ax2.set_title('Profit Total par Seuil')
            ax2.set_xlabel('Seuil de Confiance')
            ax2.set_ylabel('Profit ($)')
            ax2.grid(True, alpha=0.3)

            # Profit Factor
            ax3.plot(thresholds, profit_factors, 'go-', linewidth=2, markersize=8)
            ax3.axhline(y=1.0, color='black', linestyle='-', alpha=0.5, label='Break-even')
            ax3.axvline(x=optimal_threshold, color='red', linestyle='--', alpha=0.7)
            ax3.set_title('Profit Factor par Seuil')
            ax3.set_xlabel('Seuil de Confiance')
            ax3.set_ylabel('Profit Factor')
            ax3.grid(True, alpha=0.3)
            ax3.legend()

            # Nombre de Trades
            ax4.bar(thresholds, trade_counts, color='orange', alpha=0.7)
            ax4.axvline(x=optimal_threshold, color='red', linestyle='--', alpha=0.7)
            ax4.set_title('Nombre de Trades par Seuil')
            ax4.set_xlabel('Seuil de Confiance')
            ax4.set_ylabel('Nombre de Trades')
            ax4.grid(True, alpha=0.3)

            plt.tight_layout()

            # Sauvegarder
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{self.results_dir}/confidence_optimization_{timestamp}.png"
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()

            logger.info(f"📊 Graphique sauvegardé: {filename}")

        except Exception as e:
            logger.error(f"Erreur création visualisation: {e}")

    def optimize_and_apply(self, days_history: int = 30, apply_changes: bool = True) -> Dict:
        """Optimiser les seuils et appliquer les changements"""
        logger.info("🎯 Démarrage optimisation des seuils de confiance ML")
        logger.info("=" * 60)

        # Charger les données historiques
        df = self.load_trade_history(days=days_history)

        if df.empty:
            logger.error("❌ Aucune donnée historique disponible pour l'optimisation")
            return {}

        # Analyser les performances
        performance_results = self.analyze_confidence_performance(df)

        if not performance_results:
            logger.error("❌ Impossible d'analyser les performances")
            return {}

        # Trouver le seuil optimal
        optimal_threshold, optimal_metrics = self.find_optimal_threshold(performance_results)

        # Générer le rapport
        report = self.generate_optimization_report(performance_results, optimal_threshold, optimal_metrics)

        # Créer les visualisations
        self.create_visualization(performance_results, optimal_threshold)

        # Sauvegarder le rapport
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = f"{self.results_dir}/optimization_report_{timestamp}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        logger.info(f"📄 Rapport sauvegardé: {report_file}")

        # Appliquer les changements si demandé
        if apply_changes:
            logger.info(f"🔧 Application du nouveau seuil: {optimal_threshold:.0%}")

            # Mettre à jour la configuration
            if 'model' not in self.config:
                self.config['model'] = {}

            old_threshold = self.config['model'].get('min_confidence', 0.65)
            self.config['model']['min_confidence'] = optimal_threshold

            # Sauvegarder
            self._save_config(self.config)

            logger.info(f"✅ Seuil mis à jour: {old_threshold:.0%} → {optimal_threshold:.0%}")
        else:
            logger.info(f"🔍 Seuil recommandé (non appliqué): {optimal_threshold:.0%}")

        # Afficher le rapport
        print("\n" + report)

        return {
            'optimal_threshold': optimal_threshold,
            'optimal_metrics': optimal_metrics,
            'performance_results': performance_results,
            'report': report,
            'applied': apply_changes
        }


def main():
    """Fonction principale"""
    import argparse

    parser = argparse.ArgumentParser(description='Optimisation des seuils de confiance ML')
    parser.add_argument('--days', type=int, default=30, help='Nombre de jours d\'historique à analyser')
    parser.add_argument('--no-apply', action='store_true', help='Ne pas appliquer les changements automatiquement')
    parser.add_argument('--config', type=str, default='config.yaml', help='Chemin vers le fichier de configuration')

    args = parser.parse_args()

    # Configurer le logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    # Lancer l'optimisation
    optimizer = ConfidenceOptimizer(args.config)
    result = optimizer.optimize_and_apply(
        days_history=args.days,
        apply_changes=not args.no_apply
    )

    if result:
        print(f"\n🎯 Optimisation terminée!")
        print(f"Seuil optimal: {result['optimal_threshold']:.0%}")
        if result.get('applied'):
            print("✅ Changements appliqués automatiquement")
        else:
            print("🔍 Analyse seulement - changements non appliqués")
    else:
        print("\n❌ Échec de l'optimisation")
        exit(1)


if __name__ == "__main__":
    main()