# Changelog

Todos los cambios notables de este proyecto serán documentados en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/),
y este proyecto adhiere al [Versionado Semántico](https://semver.org/lang/es/).

## [1.0.0] - 2025-09-29

### 🎉 Lanzamiento Inicial

#### Añadido
- **Bot de Telegram completo** con arquitectura robusta y modular
- **Comando `/bcv`**: Consulta automática de tasa oficial del BCV
- **Comando `/comprar`**: Análisis de vendedores en Binance P2P
- **Comando `/vender`**: Análisis de compradores en Binance P2P
- **Motor de scraping avanzado** con selenium-wire para máxima velocidad
- **Filtrado inteligente** por volumen de transacciones (≥100 órdenes)
- **Descompresión automática** de respuestas Gzip de APIs
- **Formateo a prueba de balas** para MarkdownV2 de Telegram
- **Manejo robusto de errores** con logs detallados
- **Configuración headless** para ejecución en servidores
- **Enlaces directos** a perfiles de anunciantes
- **Cálculo automático** de diferencias de precios

#### Características Técnicas
- Arquitectura asíncrona con `asyncio`
- Scraping en hilos separados para no bloquear el bot
- Interceptación de red en tiempo real
- Escape automático de caracteres especiales
- Timeouts configurables
- User-Agent spoofing para evitar detección

#### Archivos del Sistema
- `telegram_bot.py`: Motor principal del bot
- `requirements.txt`: Dependencias del proyecto
- `run_bot.bat`: Lanzador para Windows
- `.gitignore`: Configuración de Git
- `README.md`: Documentación completa
- `CHANGELOG.md`: Este archivo de cambios

### 🔧 Detalles de Implementación

#### Scrapers Implementados
- **BCV Scraper**: Extracción directa del div #dolar
- **Binance P2P Scraper**: Interceptación de API `/bapi/c2c/v2/friendly/c2c/adv/search`

#### Algoritmos de Análisis
- Ordenamiento por precio con desempate por volumen de transacciones
- Identificación de extremos (precio más alto/bajo)
- Filtrado por reputación (mínimo 100 transacciones mensuales)

#### Seguridad y Robustez
- Validación de respuestas de API
- Manejo de excepciones granular
- Limpieza automática de recursos (drivers)
- Formateo seguro para prevenir inyecciones

---

## Plantilla para Futuras Versiones

### [Unreleased]

#### Añadido
- Nuevas características que se añadirán

#### Cambiado
- Cambios en funcionalidades existentes

#### Deprecated
- Características que serán removidas

#### Removido
- Características removidas

#### Arreglado
- Bugs corregidos

#### Seguridad
- Mejoras de seguridad

---

### Tipos de Cambios
- **Añadido** para nuevas características
- **Cambiado** para cambios en funcionalidades existentes
- **Deprecated** para características que serán removidas
- **Removido** para características removidas
- **Arreglado** para corrección de bugs
- **Seguridad** para mejoras de seguridad
