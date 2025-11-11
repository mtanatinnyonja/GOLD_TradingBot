#!/bin/bash
# Script de test MT5 sur Ubuntu
# Vérifie que l'installation est fonctionnelle

echo "🧪 Test de l'installation MT5 sur Ubuntu..."
echo "=========================================="

# Variables
MT5_PATH="$HOME/.wine/drive_c/Program Files/MetaTrader 5"
TEST_LOG="$HOME/mt5_test.log"

# Fonction de test
test_result() {
    if [[ $? -eq 0 ]]; then
        echo "✅ $1"
        return 0
    else
        echo "❌ $1"
        return 1
    fi
}

# Test 1: Wine installé
echo "1. Vérification de Wine..."
wine --version >/dev/null 2>&1
test_result "Wine installé"

# Test 2: Architecture Wine
echo "2. Vérification architecture Wine..."
wine cmd /c "echo %PROCESSOR_ARCHITECTURE%" 2>/dev/null | grep -q "64"
test_result "Wine 64-bit configuré"

# Test 3: MT5 installé
echo "3. Vérification installation MT5..."
if [[ -f "$MT5_PATH/terminal64.exe" ]]; then
    echo "✅ MT5 installé"
    MT5_INSTALLED=true
else
    echo "❌ MT5 non trouvé"
    MT5_INSTALLED=false
fi

# Test 4: Variables d'environnement
echo "4. Vérification variables d'environnement..."
if [[ -n "$WINEPREFIX" ]] && [[ -n "$WINEARCH" ]]; then
    echo "✅ Variables Wine configurées"
else
    echo "❌ Variables Wine manquantes"
fi

# Test 5: DISPLAY configuré
echo "5. Vérification affichage graphique..."
if [[ -n "$DISPLAY" ]]; then
    echo "✅ DISPLAY configuré ($DISPLAY)"
else
    echo "⚠️ DISPLAY non configuré (nécessaire pour MT5)"
fi

# Test 6: Test lancement MT5 (si installé)
if [[ "$MT5_INSTALLED" == "true" ]]; then
    echo "6. Test lancement MT5..."

    # Démarrer Xvfb si nécessaire
    if [[ -z "$DISPLAY" ]]; then
        export DISPLAY=:99
        Xvfb :99 -screen 0 1024x768x24 >/dev/null 2>&1 &
        XVFB_PID=$!
        sleep 2
    fi

    # Test rapide de lancement
    timeout 10 wine "$MT5_PATH/terminal64.exe" >/dev/null 2>&1 &
    MT5_PID=$!
    sleep 5

    if kill -0 $MT5_PID 2>/dev/null; then
        echo "✅ MT5 se lance"
        kill $MT5_PID 2>/dev/null || true
    else
        echo "❌ MT5 ne se lance pas"
    fi

    # Nettoyer
    if [[ -n "$XVFB_PID" ]]; then
        kill $XVFB_PID 2>/dev/null || true
    fi
fi

# Test 7: Python et dépendances
echo "7. Vérification Python et dépendances..."
if command -v python3 >/dev/null 2>&1; then
    echo "✅ Python3 installé"

    # Test MetaTrader5
    python3 -c "import MetaTrader5 as mt5; print('MT5 OK' if mt5.initialize() else 'MT5 ERROR')" 2>/dev/null | grep -q "MT5 OK"
    if [[ $? -eq 0 ]]; then
        echo "✅ Bibliothèque MetaTrader5 fonctionnelle"
    else
        echo "❌ Bibliothèque MetaTrader5 défaillante"
    fi
else
    echo "❌ Python3 non installé"
fi

# Test 8: Interface graphique
echo "8. Test interface graphique..."
if [[ -n "$DISPLAY" ]]; then
    # Test avec une application simple
    timeout 5 xclock >/dev/null 2>&1 &
    XCLOCK_PID=$!
    sleep 2

    if kill -0 $XCLOCK_PID 2>/dev/null; then
        echo "✅ Interface graphique fonctionnelle"
        kill $XCLOCK_PID 2>/dev/null || true
    else
        echo "❌ Interface graphique défaillante"
    fi
else
    echo "⚠️ Interface graphique non testée (DISPLAY manquant)"
fi

# Test 9: Ressources système
echo "9. Vérification ressources système..."
MEM_GB=$(free -g | awk 'NR==2{printf "%.0f", $2}')
CPU_CORES=$(nproc)

if [[ $MEM_GB -ge 4 ]]; then
    echo "✅ RAM suffisante ($MEM_GB GB)"
else
    echo "⚠️ RAM limitée ($MEM_GB GB, 4GB recommandé)"
fi

if [[ $CPU_CORES -ge 2 ]]; then
    echo "✅ CPU suffisant ($CPU_CORES cœurs)"
else
    echo "⚠️ CPU limité ($CPU_CORES cœur, 2+ recommandé)"
fi

# Test 10: Réseau
echo "10. Test connexion réseau..."
ping -c 1 8.8.8.8 >/dev/null 2>&1
test_result "Connexion internet"

echo ""
echo "📊 RÉSULTATS DU TEST"
echo "==================="

# Compter les succès
SUCCESS_COUNT=$(grep -c "✅" "$TEST_LOG" 2>/dev/null || echo "0")
TOTAL_TESTS=10

echo "Tests réussis: $SUCCESS_COUNT/$TOTAL_TESTS"

if [[ $SUCCESS_COUNT -ge 8 ]]; then
    echo "🎉 Installation réussie ! MT5 est prêt."
    echo ""
    echo "🚀 Prochaines étapes:"
    echo "1. Lancez MT5: ~/launch_mt5.sh"
    echo "2. Configurez votre compte broker"
    echo "3. Déployez le bot: sudo ./install_server.sh"
elif [[ $SUCCESS_COUNT -ge 5 ]]; then
    echo "⚠️ Installation partiellement réussie."
    echo "Vérifiez les erreurs ci-dessus."
else
    echo "❌ Installation échouée."
    echo "Consultez MT5_Ubuntu_Install.md pour dépanner."
fi

echo ""
echo "📝 Log complet sauvegardé dans: $TEST_LOG"