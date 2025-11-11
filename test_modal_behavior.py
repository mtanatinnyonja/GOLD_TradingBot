#!/usr/bin/env python3
"""
Test script pour vérifier le comportement du modal de configuration
"""

import time
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def test_modal_behavior():
    """Test que le modal ne s'ouvre pas automatiquement au rechargement"""

    print("🧪 Test du comportement du modal de configuration...")

    # Configuration Chrome en mode headless
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    try:
        driver = webdriver.Chrome(options=chrome_options)

        # Charger la page
        driver.get("http://127.0.0.1:8050/")
        time.sleep(2)

        # Vérifier que le modal n'est pas ouvert initialement
        try:
            modal = driver.find_element(By.ID, "config-modal")
            is_open = modal.get_attribute("style") or ""
            if "display: none" in is_open or "display:none" in is_open:
                print("✅ Modal fermé au chargement initial - OK")
            else:
                print("❌ Modal ouvert au chargement initial - PROBLÈME")
                return False
        except:
            # Si on ne trouve pas le modal avec dbc, essayer l'approche alternative
            try:
                modal = driver.find_element(By.ID, "config-modal")
                # Pour dbc, vérifier l'attribut is_open ou la classe
                if "modal-open" not in driver.page_source:
                    print("✅ Modal fermé au chargement initial (dbc) - OK")
                else:
                    print("❌ Modal ouvert au chargement initial (dbc) - PROBLÈME")
                    return False
            except:
                print("⚠️ Impossible de vérifier l'état initial du modal")

        # Ouvrir le modal manuellement
        try:
            config_btn = driver.find_element(By.ID, "config-btn")
            config_btn.click()
            time.sleep(1)

            # Vérifier que le modal s'ouvre
            if "modal-open" in driver.page_source or "display: block" in driver.page_source:
                print("✅ Modal s'ouvre correctement après clic - OK")
            else:
                print("❌ Modal ne s'ouvre pas après clic - PROBLÈME")
                return False

        except Exception as e:
            print(f"❌ Erreur lors de l'ouverture du modal: {e}")
            return False

        # Recharger la page
        driver.refresh()
        time.sleep(2)

        # Vérifier que le modal reste fermé après rechargement
        try:
            if "modal-open" not in driver.page_source and "display: block" not in driver.page_source:
                print("✅ Modal reste fermé après rechargement - OK")
                return True
            else:
                print("❌ Modal s'ouvre automatiquement après rechargement - PROBLÈME")
                return False
        except Exception as e:
            print(f"❌ Erreur lors de la vérification après rechargement: {e}")
            return False

    except Exception as e:
        print(f"❌ Erreur générale du test: {e}")
        return False
    finally:
        try:
            driver.quit()
        except:
            pass

if __name__ == "__main__":
    success = test_modal_behavior()
    if success:
        print("\n🎉 Test réussi ! Le modal se comporte correctement.")
    else:
        print("\n💥 Test échoué ! Le problème persiste.")