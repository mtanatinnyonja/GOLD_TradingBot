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