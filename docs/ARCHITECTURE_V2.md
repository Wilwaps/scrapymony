# Analicer Bot v2 Architecture

## Vision

Unificar el código del bot en un núcleo modular que permita:

1. **Bots de Telegram** (estándar, dinámico, conversación).
2. **Servicios de Scraping** reutilizables (BCV, Binance, fuentes externas).
3. **Motor de Conocimiento** con caché y enriquecimiento.
4. **Interfaz GUI** como cliente administrativo opcional.
5. **API REST futura** para exponer precios y conocimiento.

## Target Directory Layout

```
scrapymony/
├── codemap.json
├── config/
│   ├── bot_config.json
│   ├── bot_config_example.json
│   └── fuentes_informacion.json
├── docs/
│   └── ARCHITECTURE_V2.md
├── logs/
├── requirements.txt
└── src/
    ├── analicer_core/
    │   ├── __init__.py
    │   ├── config_loader.py
    │   ├── logging_setup.py
    │   ├── models/
    │   │   ├── __init__.py
    │   │   └── price_snapshot.py
    │   ├── scraping/
    │   │   ├── __init__.py
    │   │   ├── bcv_scraper.py
    │   │   └── binance_scraper.py
    │   ├── services/
    │   │   ├── __init__.py
    │   │   ├── price_service.py
    │   │   └── knowledge_service.py
    │   └── utils/
    │       ├── __init__.py
    │       └── formatting.py
    ├── analicer_gui/
    │   ├── __init__.py
    │   └── manager_app.py
    └── analicer_telegram/
        ├── __init__.py
        ├── standalone_bot.py
        ├── dynamic_bot.py
        └── handlers/
            ├── __init__.py
            ├── commands.py
            └── conversation.py
```

> **Nota:** La carpeta `src/` permitirá empaquetar el proyecto como módulo instalable y aislar componentes de infraestructura de los archivos raíz.

## Components Overview

### analicer_core
- **config_loader.py:** Carga y valida configuraciones desde `config/`.
- **logging_setup.py:** Inicializa logging en tiempo real y soporta múltiples `handlers` (archivo + consola).
- **models/price_snapshot.py:** Data class para representar valores BCV/Binance/promedio.
- **scraping/**: Adaptadores que exponen funciones async/sync para obtener datos externos.
- **services/price_service.py:** Orquesta scrapers y calcula promedios; será el punto de entrada de la futura API.
- **services/knowledge_service.py:** Version modular del contenido de `crypto_knowledge.py` con inyección de sesiones HTTP, caché, etc.
- **utils/formatting.py:** Helpers compartidos para Markdown y texto.

### analicer_telegram
- **standalone_bot.py**: Evolución de `telegram_bot_standalone.py` que reutiliza servicios y handlers.
- **dynamic_bot.py**: Evolución de `telegram_bot_dynamic.py` simplificada para la nueva estructura.
- **handlers/**: Comandos, mensajes genéricos y conversación basados en servicios.

### analicer_gui
- **manager_app.py**: Refactor del `bot_manager_v2.py` apuntando a los nuevos servicios.

## Legacy Removal Plan

1. Mover scripts v1 (`telegram_bot.py`, `telegram_bot_v1_stable.py`, `bot_manager.py`, `run_bot_fixed.py`, bat de v1) a `legacy/` temporal y eliminar tras verificación.
2. Consolidar documentación: conservar `README_v2.md` como README principal, archivar docs v1.
3. Actualizar `requirements.txt` eliminando duplicados y dependencias no usadas.
4. Renombrar/importar `crypto_knowledge.py` dentro de `analicer_core/services/knowledge_service.py`.

## API Roadmap

1. `analicer_core.services.price_service.PriceService` expondrá métodos:
   - `get_rates()` → retorna `PriceSnapshot`.
   - `get_binance_ads(trade_type)`.
2. `analicer_core.services.knowledge_service.KnowledgeService` expondrá métodos:
   - `search_crypto(query)`.
   - `get_conversation_response(message)`.
3. API REST (FastAPI plan):
   - `GET /api/v1/rates/current`
   - `GET /api/v1/rates/binance?type=buy`
   - `GET /api/v1/knowledge/crypto?query=bitcoin`

## Next Steps

1. Crear estructura `src/` y nuevos paquetes.
2. Migrar código de scraping y conocimiento a módulos core reutilizables.
3. Refactorizar bots y GUI para importar desde `analicer_core`.
4. Ejecutar pruebas (`test_v2.1_complete.py`) y revisar logs.
5. Limpiar archivos v1, actualizar documentación y generar plan de API detallado.
