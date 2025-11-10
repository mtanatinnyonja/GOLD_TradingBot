#!/usr/bin/env python3
"""
Gestionnaire du dossier models - Analyse et nettoyage
"""
import os
import joblib
import pandas as pd
from datetime import datetime
import json

class ModelsManager:
    """Gestionnaire pour organiser et nettoyer le dossier models"""

    def __init__(self, models_path="models/"):
        self.models_path = models_path
        self.models_info = {}

    def analyze_models(self):
        """Analyser tous les modèles disponibles"""
        print("🔍 Analyse des modèles...")

        # Lister tous les fichiers
        files = os.listdir(self.models_path)
        model_files = [f for f in files if f.startswith('model_advanced_') and f.endswith('.pkl') and 'latest' not in f]
        scaler_files = [f for f in files if f.startswith('scaler_advanced_') and f.endswith('.pkl') and 'latest' not in f]
        metrics_files = [f for f in files if f.startswith('metrics_advanced_') and f.endswith('.txt')]

        print(f"📁 {len(model_files)} modèles, {len(scaler_files)} scalers, {len(metrics_files)} métriques")

        # Analyser chaque modèle
        for model_file in model_files:
            model_name = model_file.replace('model_advanced_', '').replace('.pkl', '')
            self._analyze_single_model(model_name)

        return self.models_info

    def _analyze_single_model(self, model_name):
        """Analyser un modèle spécifique"""
        try:
            # Charger les métriques
            metrics_file = os.path.join(self.models_path, f"metrics_advanced_{model_name}.txt")
            metrics = {}
            if os.path.exists(metrics_file):
                with open(metrics_file, 'r') as f:
                    for line in f:
                        if ':' in line:
                            key, value = line.strip().split(': ', 1)
                            try:
                                metrics[key] = float(value)
                            except:
                                metrics[key] = value

            # Charger la taille du modèle
            model_file = os.path.join(self.models_path, f"model_advanced_{model_name}.pkl")
            model_size = os.path.getsize(model_file) if os.path.exists(model_file) else 0

            # Informations
            self.models_info[model_name] = {
                'metrics': metrics,
                'size_mb': model_size / (1024*1024),
                'test_accuracy': metrics.get('test_accuracy', 0),
                'f1_score': metrics.get('f1', 0),
                'roc_auc': metrics.get('roc_auc', 0),
                'train_samples': metrics.get('train_samples', 0),
                'test_samples': metrics.get('test_samples', 0)
            }

        except Exception as e:
            print(f"⚠️ Erreur analyse {model_name}: {e}")

    def display_summary(self):
        """Afficher un résumé des modèles"""
        if not self.models_info:
            self.analyze_models()

        print("\n📊 RÉSUMÉ DES MODÈLES")
        print("=" * 80)

        # Trier par performance
        sorted_models = sorted(self.models_info.items(),
                             key=lambda x: x[1]['test_accuracy'],
                             reverse=True)

        for i, (name, info) in enumerate(sorted_models, 1):
            print(f"{i:2d}. {name}")
            print(f"    Test Accuracy: {info['test_accuracy']:.2%}")
            print(f"    F1-Score: {info['f1_score']:.2%}")
            print(f"    ROC-AUC: {info['roc_auc']:.2%}")
            print(f"    Samples: {info['train_samples']:.0f}+{info['test_samples']:.0f}")
            print(f"    Size: {info['size_mb']:.1f} MB")
            print()

    def cleanup_old_models(self, keep_best=3, keep_recent=2):
        """Nettoyer les anciens modèles, garder les meilleurs et plus récents"""
        if not self.models_info:
            self.analyze_models()

        print(f"🧹 Nettoyage: garder {keep_best} meilleurs + {keep_recent} plus récents...")

        # Trier par performance
        by_performance = sorted(self.models_info.items(),
                              key=lambda x: x[1]['test_accuracy'],
                              reverse=True)

        # Trier par date (nom = timestamp)
        by_date = sorted(self.models_info.items(),
                        key=lambda x: x[0],
                        reverse=True)

        # Sélectionner les modèles à garder
        keep_models = set()

        # Meilleurs modèles
        for name, _ in by_performance[:keep_best]:
            keep_models.add(name)

        # Plus récents
        for name, _ in by_date[:keep_recent]:
            keep_models.add(name)

        print(f"✅ Garder {len(keep_models)} modèles: {sorted(keep_models)}")

        # Supprimer les autres
        deleted_count = 0
        for name in self.models_info.keys():
            if name not in keep_models:
                self._delete_model_files(name)
                deleted_count += 1

        print(f"🗑️ Supprimé {deleted_count} anciens modèles")
        return len(keep_models)

    def auto_cleanup(self, min_accuracy=0.40, keep_recent=3):
        """Nettoyage automatique intelligent"""
        if not self.models_info:
            self.analyze_models()

        print("🧹 NETTOYAGE AUTOMATIQUE")
        print(f"   - Supprimer modèles < {min_accuracy:.0%} accuracy")
        print(f"   - Garder {keep_recent} plus récents")
        print(f"   - Supprimer doublons")

        initial_count = len(self.models_info)

        # 1. Supprimer les doublons d'abord
        duplicates_removed = 0
        metrics_groups = {}
        for name, info in list(self.models_info.items()):
            key = (info['test_accuracy'], info['f1_score'], info['roc_auc'], info['train_samples'])
            if key not in metrics_groups:
                metrics_groups[key] = []
            metrics_groups[key].append(name)

        for key, names in metrics_groups.items():
            if len(names) > 1:
                # Garder le plus récent, supprimer les autres
                names.sort(reverse=True)
                for dup_name in names[1:]:
                    print(f"  🗑️ Doublon - suppression: {dup_name}")
                    self._delete_model_files(dup_name)
                    del self.models_info[dup_name]
                    duplicates_removed += 1

        # 2. Supprimer les modèles sous-performants
        poor_models = []
        for name, info in list(self.models_info.items()):
            if info['test_accuracy'] < min_accuracy:
                poor_models.append(name)

        for name in poor_models:
            print(f"  📉 Performance faible ({self.models_info[name]['test_accuracy']:.1%}) - suppression: {name}")
            self._delete_model_files(name)
            del self.models_info[name]

        # 3. Garder seulement les N plus récents parmi les restants
        if len(self.models_info) > keep_recent:
            by_date = sorted(self.models_info.items(), key=lambda x: x[0], reverse=True)
            to_remove = by_date[keep_recent:]

            for name, _ in to_remove:
                print(f"  📅 Trop ancien - suppression: {name}")
                self._delete_model_files(name)
                del self.models_info[name]

        final_count = len(self.models_info)
        removed = initial_count - final_count

        print(f"\n� Nettoyage terminé:")
        print(f"   - Doublons supprimés: {duplicates_removed}")
        print(f"   - Modèles sous-performants: {len(poor_models)}")
        print(f"   - Modèles anciens: {max(0, removed - duplicates_removed - len(poor_models))}")
        print(f"   - Total supprimé: {removed}")
        print(f"   - Restant: {final_count}")

        return final_count

    def _delete_model_files(self, model_name):
        """Supprimer tous les fichiers d'un modèle"""
        files_to_delete = [
            f"model_advanced_{model_name}.pkl",
            f"scaler_advanced_{model_name}.pkl",
            f"metrics_advanced_{model_name}.txt"
        ]

        for filename in files_to_delete:
            filepath = os.path.join(self.models_path, filename)
            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                    print(f"  🗑️ {filename}")
                except Exception as e:
                    print(f"  ⚠️ Erreur suppression {filename}: {e}")

    def create_models_report(self):
        """Créer un rapport JSON des modèles"""
        if not self.models_info:
            self.analyze_models()

        report = {
            'generated_at': datetime.now().isoformat(),
            'total_models': len(self.models_info),
            'models': self.models_info,
            'best_model': max(self.models_info.items(), key=lambda x: x[1]['test_accuracy'])[0],
            'worst_model': min(self.models_info.items(), key=lambda x: x[1]['test_accuracy'])[0]
        }

        report_path = os.path.join(self.models_path, 'models_report.json')
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        print(f"📄 Rapport sauvegardé: {report_path}")
        return report

def main():
    """Fonction principale"""
    print("🤖 GESTIONNAIRE DE MODÈLES")
    print("=" * 40)

    manager = ModelsManager()

    # Analyser
    manager.analyze_models()

    # Afficher résumé
    manager.display_summary()

    # Créer rapport
    manager.create_models_report()

    # Demander nettoyage
    print("\n🔧 OPTIONS DE NETTOYAGE:")
    print("1. Nettoyage automatique (recommandé)")
    print("2. Garder seulement les 3 meilleurs modèles")
    print("3. Garder les 2 meilleurs + 2 plus récents")
    print("4. Ne rien supprimer (analyse seulement)")
    print("5. Supprimer tous sauf le dernier")

    choice = input("\nVotre choix (1-5) [4]: ").strip() or "4"

    if choice == "1":
        manager.auto_cleanup(min_accuracy=0.40, keep_recent=3)
    elif choice == "2":
        manager.cleanup_old_models(keep_best=3, keep_recent=0)
    elif choice == "3":
        manager.cleanup_old_models(keep_best=2, keep_recent=2)
    elif choice == "4":
        print("✅ Aucun fichier supprimé")
    elif choice == "5":
        manager.cleanup_old_models(keep_best=1, keep_recent=0)
    else:
        print("❌ Choix invalide")

    print("\n🎉 Analyse terminée!")

if __name__ == "__main__":
    main()