"""Generic scraping helpers based on Selenium."""

from __future__ import annotations

import logging
from typing import Any, Dict

from selenium.webdriver.common.by import By
from selenium.webdriver.support.expected_conditions import presence_of_element_located
from selenium.webdriver.support.ui import WebDriverWait

from .browser import create_driver

logger = logging.getLogger(__name__)


def scrape_generic(url: str, selector: str, scraping_settings: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """Scrape a configurable web page and return extracted text."""
    scraping_settings = scraping_settings or {}
    driver = None

    try:
        driver = create_driver(scraping_settings)
        driver.get(url)

        timeout = scraping_settings.get("timeout", 30)
        wait = WebDriverWait(driver, timeout)

        try:
            if selector.startswith('#'):
                element = wait.until(presence_of_element_located((By.ID, selector[1:])))
            elif selector.startswith('.'):
                element = wait.until(presence_of_element_located((By.CLASS_NAME, selector[1:])))
            else:
                element = wait.until(presence_of_element_located((By.CSS_SELECTOR, selector)))

            content = element.text.strip()
            if content:
                logger.info("✅ Scraper genérico OK: %s", url)
                return {"success": True, "text": content, "source": url}
            return {"success": False, "error": "Elemento encontrado pero sin contenido"}

        except Exception:
            logger.warning("⚠️ Selector %s falló, intentando fallback", selector)
            body = driver.find_element(By.TAG_NAME, "body")
            content = body.text[:500]
            if content:
                return {"success": True, "text": content, "source": url, "fallback": True}
            return {"success": False, "error": "No se pudo extraer contenido"}

    except Exception as exc:  # pragma: no cover - Selenium environments vary
        logger.error("❌ Error en scraping genérico (%s): %s", url, exc)
        return {"success": False, "error": f"Error durante el scraping: {exc}"}
    finally:
        if driver:
            driver.quit()
