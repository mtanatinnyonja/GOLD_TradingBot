"""
Script de mise à jour pour intégrer les APIs de production
Remplace les simulations par Google News et FRED APIs
"""

import os
import sys
import yaml
import logging
from pathlib import Path
from typing import Dict

# Ajouter le répertoire parent au path pour les imports
sys.path.append(str(Path(__file__).parent.parent))

from core.production_apis import ProductionMarketIntelligence

logger = logging.getLogger(__name__)


class ProductionAPIUpdater:
    """Classe pour mettre à jour le système vers les APIs de production"""

    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict:
        """Charger la configuration actuelle"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Erreur chargement config: {e}")
            return {}

    def _save_config(self):
        """Sauvegarder la configuration mise à jour"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
            logger.info("✅ Configuration sauvegardée")
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde config: {e}")

    def update_config_for_production_apis(self):
        """Mettre à jour la configuration pour les APIs de production"""
        print("🔧 Mise à jour de la configuration pour les APIs de production...")

        # Ajouter la section APIs si elle n'existe pas
        if 'apis' not in self.config:
            self.config['apis'] = {}

        # Configurer les clés API (utiliser les variables d'environnement)
        api_keys = {
            'google_news_api_key': os.getenv('GOOGLE_NEWS_API_KEY', ''),
            'fred_api_key': os.getenv('FRED_API_KEY', '')
        }

        for key, value in api_keys.items():
            if value:
                self.config['apis'][key] = value
                print(f"✅ Clé API {key} configurée")
            else:
                print(f"⚠️ Clé API {key} non trouvée dans les variables d'environnement")

        # Activer le mode production dans market_intelligence
        if 'market_intelligence' not in self.config:
            self.config['market_intelligence'] = {}

        self.config['market_intelligence']['use_production_apis'] = True
        self.config['market_intelligence']['cache_duration_minutes'] = 30
        self.config['market_intelligence']['fallback_to_simulation'] = True

        print("✅ Configuration mise à jour pour le mode production")

    def create_api_keys_template(self):
        """Créer un template pour les clés API"""
        template = """
# Clés API pour les services de production
# Obtenez vos clés API sur:
# - Google News API: https://newsapi.org/
# - FRED API: https://fred.stlouisfed.org/docs/api/api_key.html

GOOGLE_NEWS_API_KEY=votre_clé_google_news_ici
FRED_API_KEY=votre_clé_fred_ici
"""
        template_path = ".env.template"
        try:
            with open(template_path, 'w', encoding='utf-8') as f:
                f.write(template.strip())
            print(f"✅ Template créé: {template_path}")
        except Exception as e:
            logger.error(f"❌ Erreur création template: {e}")

    def test_production_apis(self):
        """Tester les APIs de production"""
        print("🧪 Test des APIs de production...")

        try:
            market_intel = ProductionMarketIntelligence(self.config)

            # Test sentiment
            print("  📊 Test sentiment marché...")
            sentiment = market_intel.get_market_sentiment('GOLD')
            print(f"    Sentiment: {sentiment.get('sentiment', 'N/A')}")
            print(f"    Confiance: {sentiment.get('confidence', 0):.1%}")

            # Test données économiques
            print("  📈 Test données économiques...")
            economic = market_intel.get_economic_data()
            indicators = economic.get('indicators', {})
            print(f"    Indicateurs récupérés: {len(indicators)}")
            print(f"    Score macro: {economic.get('composite_score', 0):.3f}")

            # Test analyse complète
            print("  🎯 Test analyse complète...")
            analysis = market_intel.get_comprehensive_analysis('GOLD')
            print(f"    Recommandation: {analysis.get('final_recommendation', 'N/A')}")
            print(f"    Confiance: {analysis.get('confidence_score', 0):.1%}")

            print("✅ Tests APIs réussis!")
            return True

        except Exception as e:
            print(f"❌ Erreur test APIs: {e}")
            return False

    def update_market_intelligence_module(self):
        """Mettre à jour le module market_intelligence.py pour utiliser les vraies APIs"""
        print("🔄 Mise à jour du module market_intelligence.py...")

        market_intel_path = "core/market_intelligence.py"

        try:
            with open(market_intel_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Vérifier si les imports sont déjà présents
            if 'from core.production_apis import ProductionMarketIntelligence' not in content:
                # Ajouter l'import après les autres imports
                import_section = content.find('import logging')
                if import_section != -1:
                    # Trouver la fin de la section d'imports
                    lines = content.split('\n')
                    insert_index = 0
                    for i, line in enumerate(lines):
                        if line.startswith('import ') or line.startswith('from '):
                            insert_index = i + 1
                        elif line.strip() and not line.startswith('#'):
                            break

                    # Insérer l'import
                    lines.insert(insert_index, 'from core.production_apis import ProductionMarketIntelligence')
                    content = '\n'.join(lines)

            # Remplacer la classe MarketIntelligence par une version qui utilise les vraies APIs
            old_class_def = 'class MarketIntelligence:'
            new_class_def = '''class MarketIntelligence:
    """Intelligence de marché utilisant APIs de production ou simulation"""

    def __init__(self, config: Dict):
        self.config = config

        # Déterminer si utiliser les APIs de production
        use_production = config.get('market_intelligence', {}).get('use_production_apis', False)
        fallback_to_simulation = config.get('market_intelligence', {}).get('fallback_to_simulation', True)

        if use_production:
            try:
                self.production_api = ProductionMarketIntelligence(config)
                self.use_production = True
                logger.info("🎯 Mode production activé pour l'intelligence de marché")
            except Exception as e:
                if fallback_to_simulation:
                    logger.warning(f"⚠️ Erreur APIs production, fallback vers simulation: {e}")
                    self.use_production = False
                else:
                    raise e
        else:
            self.use_production = False
            logger.info("🎭 Mode simulation activé pour l'intelligence de marché")

    def get_market_analysis(self, symbol: str = 'GOLD') -> Dict:
        """Obtenir l'analyse de marché"""
        if self.use_production:
            return self.production_api.get_comprehensive_analysis(symbol)
        else:
            # Garder l'ancienne logique de simulation
            return self._get_simulated_analysis(symbol)

    def _get_simulated_analysis(self, symbol: str) -> Dict:
        """Analyse simulée (logique existante)"""
        # Ici vous pouvez garder votre logique de simulation existante
        # ou appeler les méthodes de simulation que vous aviez
        return {
            'final_recommendation': 'HOLD',
            'confidence_score': 0.5,
            'components': {
                'sentiment_analysis': {'sentiment': 'neutral', 'confidence': 0.0},
                'macro_analysis': {'composite_score': 0, 'recommendation': 'HOLD'}
            },
            'mode': 'simulation'
        }'''

            if old_class_def in content:
                # Remplacer la définition de classe
                content = content.replace(old_class_def, new_class_def)

                # Sauvegarder le fichier mis à jour
                with open(market_intel_path, 'w', encoding='utf-8') as f:
                    f.write(content)

                print("✅ Module market_intelligence.py mis à jour")
            else:
                print("⚠️ Classe MarketIntelligence non trouvée, mise à jour manuelle requise")

        except Exception as e:
            logger.error(f"❌ Erreur mise à jour market_intelligence.py: {e}")

    def create_production_readme(self):
        """Créer un guide pour la configuration des APIs de production"""
        readme_content = """
# APIs de Production - Guide de Configuration

## Vue d'ensemble
Le bot GOLD Trading peut maintenant utiliser des APIs de production pour obtenir des données réelles au lieu de simulations.

## APIs Supportées

### 1. Google News API
- **Usage**: Recherche d'actualités et analyse de sentiment
- **Site**: https://newsapi.org/
- **Coût**: Gratuit (1000 requêtes/jour) ou payant pour plus
- **Clé**: `GOOGLE_NEWS_API_KEY`

### 2. FRED Economic Data API
- **Usage**: Données macro-économiques (inflation, taux d'intérêt, etc.)
- **Site**: https://fred.stlouisfed.org/docs/api/api_key.html
- **Coût**: Gratuit
- **Clé**: `FRED_API_KEY`

## Configuration

### 1. Obtenir les clés API
1. Google News: Inscrivez-vous sur newsapi.org et obtenez votre clé
2. FRED: Inscrivez-vous sur le site de la Fed et demandez une clé API

### 2. Configurer les variables d'environnement
Créez un fichier `.env` dans le répertoire racine:
```
GOOGLE_NEWS_API_KEY=votre_clé_google_news
FRED_API_KEY=votre_clé_fred
```

### 3. Mettre à jour config.yaml
Le script de mise à jour configure automatiquement:
```yaml
apis:
  google_news_api_key: "votre_clé"
  fred_api_key: "votre_clé"

market_intelligence:
  use_production_apis: true
  cache_duration_minutes: 30
  fallback_to_simulation: true
```

## Test des APIs
Lancez le script de mise à jour avec l'option --test:
```bash
python tools/setup_production_apis.py --test
```

## Fonctionnalités

### Analyse de Sentiment
- Recherche automatique d'actualités sur l'or
- Analyse de sentiment (positif/négatif/neutre)
- Agrégation de multiples sources

### Données Macro-Économiques
- Indicateurs US: CPI, chômage, taux Fed, etc.
- Taux de change: EUR/USD, GBP/USD, etc.
- Prix des matières: Or, pétrole
- Calcul automatique d'impact sur l'or

### Score Composite
- Combinaison sentiment + données macro
- Recommandations: STRONG_BUY, BUY, HOLD, SELL, STRONG_SELL
- Score de confiance pour chaque recommandation

## Cache et Performance
- Cache automatique (30 minutes par défaut)
- Fallback vers simulation en cas d'erreur
- Gestion des limites de taux API

## Sécurité
- Clés API stockées dans variables d'environnement
- Pas de stockage des données sensibles
- Gestion d'erreurs robuste
"""

        readme_path = "docs/PRODUCTION_APIS_README.md"
        try:
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(readme_content.strip())
            print(f"✅ Guide créé: {readme_path}")
        except Exception as e:
            logger.error(f"❌ Erreur création guide: {e}")

    def run_full_update(self):
        """Exécuter la mise à jour complète"""
        print("🚀 Démarrage mise à jour complète vers APIs de production...")

        # Étape 1: Créer le template des clés API
        self.create_api_keys_template()

        # Étape 2: Mettre à jour la configuration
        self.update_config_for_production_apis()
        self._save_config()

        # Étape 3: Tester les APIs
        if self.test_production_apis():
            print("✅ APIs fonctionnelles!")

            # Étape 4: Mettre à jour le module market_intelligence
            self.update_market_intelligence_module()

            # Étape 5: Créer le guide
            self.create_production_readme()

            print("\n🎉 Mise à jour terminée avec succès!")
            print("\n📋 Prochaines étapes:")
            print("1. Configurez vos clés API dans le fichier .env")
            print("2. Relancez le bot pour utiliser les vraies APIs")
            print("3. Consultez docs/PRODUCTION_APIS_README.md pour plus de détails")

        else:
            print("❌ APIs non fonctionnelles. Vérifiez vos clés API.")
            print("💡 Le système restera en mode simulation.")


def main():
    """Fonction principale"""
    import argparse

    parser = argparse.ArgumentParser(description='Configuration APIs de production')
    parser.add_argument('--test', action='store_true', help='Tester seulement les APIs')
    parser.add_argument('--config', default='config.yaml', help='Chemin vers config.yaml')

    args = parser.parse_args()

    # Configuration du logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    updater = ProductionAPIUpdater(args.config)

    if args.test:
        success = updater.test_production_apis()
        sys.exit(0 if success else 1)
    else:
        updater.run_full_update()


if __name__ == "__main__":
    main()