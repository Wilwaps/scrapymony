"""BCV scraper helpers."""

from __future__ import annotations

import logging
from typing import Any, Dict

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .browser import create_driver

logger = logging.getLogger(__name__)


def scrape_bcv(scraping_settings: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """Scrape BCV homepage and return USD text content."""
    driver = None
    scraping_settings = scraping_settings or {}

    try:
        driver = create_driver(scraping_settings)
        driver.get("https://www.bcv.org.ve/")

        timeout = scraping_settings.get("timeout", 30)
        wait = WebDriverWait(driver, timeout)

        usd_element = wait.until(EC.presence_of_element_located((By.ID, "dolar")))
        content = usd_element.text

        logger.info("✅ BCV scrapeado exitosamente")
        return {"success": True, "text": content, "source": "BCV"}

    except Exception as exc:  # pragma: no cover - Selenium environments vary
        logger.error("❌ Error scrapeando BCV: %s", exc)
        return {"success": False, "error": f"Error durante el scraping del BCV: {exc}"}
    finally:
        if driver:
            driver.quit()
