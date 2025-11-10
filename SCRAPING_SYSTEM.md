# 🕷️ Sistema de Webscraping — Analicer Bot v2.1/v2.1.1

Fecha: 2025-10-07
Python: 3.11

## 🎯 Alcance
Documenta cómo el proyecto extrae y procesa datos de:
- BCV (tasa oficial USD/VES)
- Binance P2P (comprar/vender USDT)
- Fuentes informativas externas (para respuestas educativas)
- Scraper genérico configurable (comandos dinámicos)

## 🏗️ Arquitectura General
```mermaid
graph TD
  U[Usuario/Telegram] -->|/bcv, /comprar, /vender| B(Engine del Bot)
  B --> BCV[scrape_bcv()\nSelenium a bcv.org.ve\n#dolar -> texto]
  B --> BIN[scrape_binance_api(trade_type)\nSelenium-Wire a p2p.binance.com\nIntercepta /bapi/c2c/... -> JSON]
  B --> GEN[scrape_generic(url, selector)\nSelenium + WebDriverWait\nFallback body]
  B --> CK[CryptoKnowledge]
  CK --> W[Wikipedia API]
  CK --> EXT[requests + bs4\nDuckDuckGo HTML -> fuente]
  BCV --> P[Procesamiento y formateo]
  BIN --> F[Filtrado: ≥100 tx\n2do anuncio]
  F --> P
  GEN --> P
  W --> P
  EXT --> P
  P --> R[Respuesta MarkdownV2]
```

## 📂 Archivos y Funciones Clave
- `telegram_bot.py`
  - `scrape_bcv()`
  - `scrape_binance_api(trade_type)`
- `telegram_bot_dynamic.py` (motor v2.0 dinámico)
  - `scrape_bcv()`
  - `scrape_binance_api(trade_type)`
  - `scrape_generic(url, selector)`
  - `process_bcv_request()`, `process_binance_request(trade_type)`
- `telegram_bot_standalone.py` (v2.1 conversación)
  - `scrape_bcv()`
  - `scrape_binance_api(trade_type)`
  - `process_bcv_enhanced()` (BCV + Binance + promedio)
- `crypto_knowledge.py`
  - `search_wikipedia()`, `search_external_sources()` (requests + BeautifulSoup)
- Configuración:
  - `bot_config.json` → sección `scraping_settings` y `commands`
  - `fuentes_informacion.json` → fuentes educativas habilitadas

## 🔧 Dependencias (scraping)
- Selenium (`selenium`, `webdriver-manager`)
- Selenium Wire (`selenium-wire`) para interceptar red
- Requests (`requests`) y BeautifulSoup (`beautifulsoup4`) para scraping ligero

`requirements.txt` contiene las versiones mínimas recomendadas.

## 🏦 Scraper BCV
- Ubicación: `telegram_bot.py:scrape_bcv()`, `telegram_bot_dynamic.py:scrape_bcv()`, `telegram_bot_standalone.py:scrape_bcv()`
- Flujo:
  1) Chrome headless (user-agent configurable) con `webdriver_manager`
  2) Carga `https://www.bcv.org.ve/`
  3) Obtiene el elemento `#dolar` (v2.x usa `WebDriverWait`; v1 usa `time.sleep(5)`)
  4) Retorna `{"success": True, "text": contenido}`
- Observaciones:
  - Preferir `WebDriverWait` sobre `sleep` (mejor estabilidad y tiempo)
  - Cerrar el driver en `finally` (ya implementado)

## 💰 Scraper Binance P2P
- Ubicación: `telegram_bot*.py:scrape_binance_api(trade_type)`
- URL cargada: `https://p2p.binance.com/es/trade/{trade_type}/USDT?fiat=VES`
- Mecanismo:
  - Usa `selenium-wire` para interceptar la llamada `"/bapi/c2c/v2/friendly/c2c/adv/search"`
  - Si la respuesta viene en Gzip, se descomprime (con `gzip.decompress`)
  - Se parsea JSON y se valida `success` + `data`
- Post-proceso (anuncios):
  - Filtro de calidad: `advertiser.monthOrderCount >= 100`
  - v2.1.1: Se usa el 2º anuncio (índice 1) para evitar promocionados inflados
    - Referencia: `MEJORA_BINANCE_2DO_ANUNCIO.md`
  - Cálculos de extremos y diferencias de precio para `/comprar` y `/vender`

## 🌐 Scraper Genérico (Comandos Dinámicos)
- Ubicación: `telegram_bot_dynamic.py:scrape_generic(url, selector)`
- Uso: comandos definidos en `bot_config.json` con `url`, `selector`, `description`
- Soporta:
  - Selectores por `#id`, `.class` y CSS genérico
  - Fallback: si el selector falla, toma `body.text[:500]`

## 📚 Fuentes Educativas (no precios)
- Ubicación: `crypto_knowledge.py`
- `search_wikipedia(query)`: API pública de Wikipedia (headers con `User-Agent` propio)
- `search_external_sources(query)`: 
  - Busca en DuckDuckGo HTML restringido a un `domain` de `fuentes_informacion.json`
  - Valida opcionalmente `path_hint`
  - Descarga la página final con `requests` y extrae párrafos con `BeautifulSoup`

## ⚙️ Configuración
- Archivo: `bot_config.json`
  - `scraping_settings.timeout` (segundos)
  - `scraping_settings.headless` (bool)
  - `scraping_settings.user_agent` (UA personalizado)
  - `commands.bcv/comprar/vender` (metadatos; lógicos resueltos por funciones dedicadas)
  - `referrals.binance` (mensaje de referido opcional)
- Archivo: `fuentes_informacion.json`
  - Lista de fuentes educativas habilitadas/deshabilitadas para `CryptoKnowledge`

## 🛡️ Robustez y Manejo de Errores
- `try/except` y retorno de `{"success": False, "error": ...}` en scrapers
- Descompresión Gzip condicional (Binance)
- Cierre garantizado de WebDriver en `finally`
- Logging a archivo + consola:
  - `telegram_bot_dynamic.py` → `bot.log`
  - `telegram_bot_standalone.py` → `bot_standalone.log`
- Timeouts configurables vía `bot_config.json`

## 🧪 Pruebas relacionadas
- `test_commands.py` valida:
  - Scraper BCV
  - Scraper Binance (buy/sell)
  - Procesamiento de comandos
- `TESTING_REPORT.md` y `test_v2.1_complete.py` documentan y verifican estado general (100% PASS)

## 🔍 Rendimiento (observado)
- BCV: ~3s
- Binance P2P: ~15s (incluye carga del sitio + intercept)

## ✅ Buenas Prácticas Aplicadas
- User-Agent personalizado
- Headless configurable
- `WebDriverWait` para elementos críticos
- Interceptación de API para evitar CORS/scraping frágil del DOM
- Filtro por reputación (≥100 transacciones)
- Evitar sesgo por anuncios promocionados (usar 2º anuncio)
- Escape MarkdownV2 para Telegram

## ⚠️ Notas y Seguridad
- Evitar exponer tokens en repositorio: mover `telegram_token` a variables de entorno
- Mantener Chrome/Driver alineados (lo gestiona `webdriver-manager`)
- Si Binance aplica mitigaciones anti-bot, considerar:
  - Rotación de UA/timeout
  - Backoff/reintentos controlados
  - Proxy residencial si es necesario

## 🧭 Recomendaciones de Mejora
1) Unificar scrapers en un módulo `scrapers/` reutilizable (evitar duplicación entre `telegram_bot.py`, `telegram_bot_dynamic.py`, `telegram_bot_standalone.py`)
2) Sustituir `time.sleep(5)` por `WebDriverWait` en `telegram_bot.py`
3) Añadir reintentos con backoff en `crypto_knowledge.py` (`requests`)
4) Añadir `RotatingFileHandler` y/o logging estructurado JSON
5) Cache corto (1–2 min) para Binance/BCV para reducir latencia
6) Evaluar Playwright en reemplazo de Selenium si se buscan tiempos más consistentes

## 🔧 Operación y Mantenimiento
- Verificar `scraping_settings` antes de despliegues (headless/timeout/UA)
- Revisar periódicamente selectores/IDs (BCV `#dolar`)
- Monitorear logs: `bot.log`, `bot_standalone.log`
- Ejecutar pruebas: `python test_commands.py` y `python test_v2.1_complete.py`

## 📝 Referencias Internas
- `MEJORA_BINANCE_2DO_ANUNCIO.md` — Justificación del 2º anuncio en Binance
- `ANALICER_BOT_V2.1_FINAL.md` — Resumen técnico v2.1
- `README_v2.md` — Arquitectura v2.0 y GUI

---
Este documento resume la arquitectura de scraping vigente y sirve como guía de mantenimiento y futuras mejoras.
