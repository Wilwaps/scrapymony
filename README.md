# 🤖 Analicer Bot - Bot de Inteligencia de Mercado

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/analicer/analicer-bot)
[![Python](https://img.shields.io/badge/python-3.11+-green.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

Un bot de Telegram avanzado para análisis de mercado P2P de Binance y consulta de tasas oficiales del BCV de Venezuela.

## 🚀 Características

- **📊 Análisis BCV**: Consulta automática de la tasa oficial del dólar del Banco Central de Venezuela
- **💰 Análisis Binance P2P**: Monitoreo inteligente del mercado P2P de Binance para USDT/VES
- **🔍 Filtrado Inteligente**: Solo muestra anunciantes con más de 100 transacciones mensuales
- **⚡ Alta Velocidad**: Utiliza selenium-wire para interceptar APIs directamente
- **🛡️ Robusto**: Manejo avanzado de errores y descompresión automática
- **📱 Interfaz Elegante**: Mensajes formateados con MarkdownV2 para Telegram

## 🎯 Comandos Disponibles

| Comando | Descripción |
|---------|-------------|
| `/bcv` | Consulta la tasa oficial del USD del BCV |
| `/comprar` | Analiza vendedores (para cuando quieres comprar USDT) |
| `/vender` | Analiza compradores (para cuando quieres vender USDT) |

## 📋 Requisitos

- Python 3.11+
- Google Chrome instalado
- Token de bot de Telegram
- Conexión a internet estable

## 🛠️ Instalación

1. **Clonar el repositorio**:
   ```bash
   git clone https://github.com/analicer/analicer-bot.git
   cd analicer-bot
   ```

2. **Crear entorno virtual**:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/Mac
   ```

3. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar el token**:
   - Edita `telegram_bot.py` y reemplaza `TELEGRAM_TOKEN` con tu token de bot

5. **Ejecutar el bot**:
   ```bash
   # Windows
   run_bot.bat
   
   # O manualmente
   python telegram_bot.py
   ```

## 🏗️ Arquitectura

### Módulos Principales

- **Scrapers de Élite**: Motores de extracción de datos optimizados
  - `scrape_bcv()`: Scraper simple para el BCV
  - `scrape_binance_api()`: Interceptor de red para Binance P2P

- **Procesamiento Inteligente**: Análisis y filtrado de datos
  - Filtrado por volumen de transacciones (≥100)
  - Identificación de precios extremos
  - Formateo seguro para Telegram

- **Manejadores de Comandos**: Interfaz de usuario asíncrona
  - Procesamiento en hilos separados
  - Manejo robusto de errores
  - Respuestas formateadas

### Tecnologías Utilizadas

- **Selenium + Selenium-Wire**: Web scraping avanzado
- **python-telegram-bot**: API de Telegram
- **Chrome WebDriver**: Navegador automatizado
- **Asyncio**: Programación asíncrona

## 📊 Ejemplo de Uso

```
Usuario: /comprar

Bot: Analizando VENDEDORES en Binance P2P... 🚀

📈 Vendedor con el PRECIO MÁS ALTO (para COMPRAR)
👤 Anunciante: TraderPro123
📈 Precio: 38.50 VES
📊 Transacciones: 1,250 órdenes
💳 Métodos de Pago: Banesco, Mercantil
🔗 Ver Anuncio

📉 Vendedor con el PRECIO MÁS BAJO (para COMPRAR)
👤 Anunciante: FastExchange
📈 Precio: 37.80 VES
📊 Transacciones: 890 órdenes
💳 Métodos de Pago: Banesco
🔗 Ver Anuncio

💰 Diferencia de Precio: 0.70 VES
```

## 🔧 Configuración Avanzada

### Variables de Entorno (Opcional)
```env
TELEGRAM_TOKEN=tu_token_aqui
CHROME_HEADLESS=true
LOG_LEVEL=INFO
```

### Personalización
- Modifica los filtros de transacciones en las funciones `process_binance_*_request()`
- Ajusta los timeouts en `scrape_binance_api()`
- Personaliza los mensajes de respuesta

## 🐛 Solución de Problemas

### Errores Comunes

1. **ChromeDriver no encontrado**:
   - El bot descarga automáticamente ChromeDriver
   - Asegúrate de tener Chrome instalado

2. **Error de conexión**:
   - Verifica tu conexión a internet
   - Binance puede bloquear temporalmente IPs

3. **BadRequest de Telegram**:
   - El bot maneja automáticamente el escape de caracteres
   - Verifica que el token sea válido

## 📈 Roadmap

- [ ] Soporte para más criptomonedas
- [ ] Base de datos para histórico de precios
- [ ] Alertas automáticas de precios
- [ ] Dashboard web
- [ ] API REST

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Añadir nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo [LICENSE](LICENSE) para más detalles.

## 👨‍💻 Autor

Desarrollado con ❤️ por el equipo de Analicer Bot

## 🙏 Agradecimientos

- Binance por su API P2P
- BCV por los datos oficiales
- Comunidad de Python por las librerías

---

⭐ Si este proyecto te ayuda, ¡dale una estrella en GitHub!
