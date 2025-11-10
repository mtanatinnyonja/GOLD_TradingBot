#!/usr/bin/env python3
"""
Gestionnaire de Données - Utilisation simplifiée
Placez ce script dans le dossier data/ pour une gestion facile
"""
import sys
import os

# Ajouter le répertoire parent au path pour importer les modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_manager import DataManager

def quick_cleanup():
    """Nettoyage rapide du dossier data"""
    print("🧹 NETTOYAGE RAPIDE DU DOSSIER DATA/")
    print("=" * 50)

    manager = DataManager(".")

    # Analyser rapidement
    manager.analyze_data_files()

    # Nettoyage automatique
    kept = manager.cleanup_old_data(keep_days=30, keep_recent=5, max_total_size_mb=200)

    print(f"\n✅ Nettoyage terminé - {kept} fichiers gardés")
    return kept

def quick_archive():
    """Archivage rapide des anciens fichiers"""
    print("📦 ARCHIVAGE RAPIDE")
    print("=" * 30)

    manager = DataManager(".")

    # Archiver les fichiers > 90 jours
    archived = manager.archive_old_data(days_old=90)

    print(f"\n✅ Archivé {archived} fichiers anciens")
    return archived

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "cleanup":
            quick_cleanup()
        elif sys.argv[1] == "archive":
            quick_archive()
        else:
            print("Usage: python manage_data.py [cleanup|archive]")
    else:
        # Interface interactive simple
        print("🔧 GESTION RAPIDE DES DONNÉES")
        print("1. Nettoyage automatique")
        print("2. Archivage des anciens fichiers")
        print("3. Analyse seulement")

        choice = input("\nChoix (1-3) [3]: ").strip() or "3"

        if choice == "1":
            quick_cleanup()
        elif choice == "2":
            quick_archive()
        elif choice == "3":
            manager = DataManager(".")
            manager.analyze_data_files()
            manager.display_data_summary()
        else:
            print("❌ Choix invalide")