"""Utilities to build Selenium Chrome drivers for Analicer scrapers."""

from __future__ import annotations

from selenium import webdriver
from seleniumwire import webdriver as wire_webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager


DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
)


def build_chrome_options(scraping_settings: dict | None = None, *, use_wire: bool = False):
    """Return configured Chrome options using project scraping settings."""
    scraping_settings = scraping_settings or {}
    options_cls = wire_webdriver.ChromeOptions if use_wire else webdriver.ChromeOptions
    options = options_cls()

    if scraping_settings.get("headless", True):
        options.add_argument("--headless")

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--log-level=3")

    user_agent = scraping_settings.get("user_agent", DEFAULT_USER_AGENT)
    options.add_argument(f"user-agent={user_agent}")

    for extra in scraping_settings.get("extra_arguments", []):
        options.add_argument(extra)

    return options


def create_driver(scraping_settings: dict | None = None, *, use_wire: bool = False):
    """Instantiate a Chrome driver (selenium-wire optional)."""
    options = build_chrome_options(scraping_settings, use_wire=use_wire)
    driver_cls = wire_webdriver.Chrome if use_wire else webdriver.Chrome
    service = ChromeService(ChromeDriverManager().install())
    return driver_cls(service=service, options=options)
