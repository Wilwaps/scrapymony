# 🚀 Analicer Bot v2.0 - Bot Inteligente de Nueva Generación

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/analicer/analicer-bot)
[![Python](https://img.shields.io/badge/python-3.11+-green.svg)](https://python.org)
[![GUI](https://img.shields.io/badge/GUI-CustomTkinter-orange.svg)](https://github.com/TomSchimansky/CustomTkinter)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

**¡LA REVOLUCIÓN HA LLEGADO!** 🎉

Un sistema completo de bot de Telegram con **interfaz de gestión visual**, **comandos dinámicos configurables** y **motor de scraping universal**. La evolución definitiva del análisis de mercado automatizado.

---

## 🌟 **NOVEDADES v2.0 - ¡CAMBIO TOTAL!**

### 🖥️ **Interfaz de Gestión Visual**
- **GUI moderna** con CustomTkinter
- **Configuración visual** de comandos y fuentes
- **Monitor en tiempo real** del estado del bot
- **Dashboard de logs** integrado
- **Gestión de comandos** drag & drop

### ⚡ **Sistema de Comandos Dinámicos**
- **Crear comandos** sin programar
- **Agregar criptomonedas** al instante (/xrp, /btc, /eth)
- **URLs configurables** para cualquier sitio
- **Activar/desactivar** comandos on-the-fly

### 🕷️ **Motor de Scraping Universal**
- **Scraper genérico** para cualquier sitio web
- **Selectores CSS** configurables
- **Fallback automático** si el selector falla
- **Timeouts configurables**
- **Modo headless** opcional

---

## 🎯 **Características Principales**

| Característica | v1.0 | v2.0 | Mejora |
|----------------|------|------|--------|
| **Interfaz** | ❌ Solo código | ✅ GUI completa | 🚀 **NUEVO** |
| **Comandos** | 🔒 Fijos (3) | ⚡ Dinámicos (∞) | 🚀 **NUEVO** |
| **Configuración** | 🔧 Manual | 🖱️ Visual | 🚀 **NUEVO** |
| **Estabilidad** | ✅ Sólida | ✅ Mejorada | 📈 **UPGRADE** |

---

## 🛠️ Instalación

### Instalación Rápida (Recomendada)

1. **Descargar el proyecto**:
   ```bash
   git clone https://github.com/analicer/analicer-bot
   cd analicer-bot
   ```

2. **Configuración automática**:
   ```bash
   # Windows - Ejecutar como Administrador
   setup_environment.bat
   ```
   Este script:
   - ✅ Verifica Python 3.11+
   - ✅ Crea entorno virtual
   - ✅ Instala todas las dependencias
   - ✅ Configura archivos iniciales
   - ✅ Ejecuta pruebas del sistema

3. **Configurar token de Telegram**:
   - Obtén tu token de @BotFather en Telegram
   - Edita `bot_config.json`
   - Reemplaza el token de ejemplo con tu token real

4. **Iniciar el Bot Manager**:
   ```bash
   # Windows
   start_analicer.bat
   ```

### Instalación Manual

Si prefieres instalar manualmente:

1. **Crear entorno virtual**:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

2. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   pip install python-telegram-bot selenium selenium-wire webdriver-manager customtkinter
   ```

3. **Configurar**:
   ```bash
   copy bot_config_example.json bot_config.json
   # Editar bot_config.json con tu token
   ```

4. **Probar instalación**:
   ```bash
   python test_bot_system.py
   ```

5. **Iniciar**:
   ```bash
   python start_bot_manager.py
   ```

---

## 🎮 **Guía de la Interfaz**

### **🎮 Pestaña Control**
- **🟢 Estado del bot** (Activo/Inactivo)
- **🚀 Iniciar/Detener** bot
- **🧪 Probar conexión**

### **⚡ Pestaña Comandos**
- **📋 Lista de comandos** configurados
- **➕ Agregar comando** nuevo
- **✏️ Editar** comandos existentes
- **🔄 Activar/Desactivar** comandos
- **🗑️ Eliminar** comandos

### **🌐 Pestaña Fuentes**
- **📰 Fuentes informativas** para el bot
- **🔗 Agregar sitios** de noticias
- **📊 Configurar scraping** de información

### **📊 Pestaña Logs**
- **📋 Registro en tiempo real**
- **🔄 Actualizar** logs
- **🗑️ Limpiar** historial

### **⚙️ Pestaña Configuración**
- **🔑 Token de Telegram**
- **🕷️ Configuración de scraping**
- **⏱️ Timeouts y opciones**
- **💾 Guardar configuración**

---

## 💡 **Ejemplos de Uso**

### **Agregar Comando XRP**
1. Ir a **⚡ Comandos**
2. Clic en **➕ Agregar Nuevo Comando**
3. Llenar formulario:
   - **Nombre:** `xrp`
   - **Descripción:** `Precio actual de XRP`
   - **URL:** `https://coinmarketcap.com/currencies/xrp/`
   - **Selector:** `.priceValue`
4. **💾 Guardar**
5. **🚀 Reiniciar bot**

¡Listo! Ahora `/xrp` funciona en Telegram.

### **Agregar Sitio de Noticias**
1. Ir a **🌐 Fuentes**
2. **🔗 Agregar Fuente Informativa**
3. Configurar URL y selector
4. El bot usará esta fuente para respuestas contextuales

---

## 🏗️ **Arquitectura v2.0**

```
📁 Analicer Bot v2.0/
├── 🖥️ bot_manager.py          # Interfaz de gestión (GUI)
├── 🤖 telegram_bot_dynamic.py # Motor dinámico del bot
├── ⚙️ bot_config.json         # Configuración dinámica
├── 📋 bot_config_example.json # Plantilla de configuración
├── 🚀 run_analicer.bat        # Lanzador principal
├── 📊 bot.log                 # Logs del sistema
└── 📚 Documentación/
```

### **🧠 Componentes Clave**

1. **🖥️ Bot Manager (GUI)**
   - Interfaz visual moderna
   - Gestión de configuración
   - Control del bot en tiempo real

2. **🤖 Motor Dinámico**
   - Carga comandos desde JSON
   - Scrapers especializados + genérico
   - Manejo robusto de errores

3. **⚙️ Sistema de Configuración**
   - JSON dinámico
   - Hot-reload de comandos
   - Configuración granular

---

## 🔧 **Configuración Avanzada**

### **Archivo bot_config.json**
```json
{
    "telegram_token": "TU_TOKEN_AQUI",
    "commands": {
        "xrp": {
            "url": "https://coinmarketcap.com/currencies/xrp/",
            "selector": ".priceValue",
            "description": "Precio actual de XRP",
            "active": true
        }
    },
    "scraping_settings": {
        "timeout": 30,
        "headless": true,
        "retry_attempts": 3
    }
}
```

### **Selectores CSS Comunes**
- **ID:** `#precio`
- **Clase:** `.price-value`
- **Atributo:** `[data-price]`
- **Descendiente:** `.container .price`

---

## 🚨 **Migración desde v1.0**

### **¿Tengo v1.0?**
Si tienes `telegram_bot.py` sin GUI, tienes v1.0.

### **Migrar a v2.0**
1. **📁 Respaldar** tu configuración actual
2. **🚀 Ejecutar** `run_analicer.bat`
3. **🔑 Configurar** token en la GUI
4. **✅ Verificar** que BCV y Binance funcionen
5. **➕ Agregar** nuevos comandos

**¡Tu configuración v1.0 se preserva automáticamente!**

---

## 🐛 **Solución de Problemas**

### **GUI no abre**
```bash
pip install customtkinter
python bot_manager.py
```

### **Bot no inicia**
1. Verificar **token** en Configuración
2. Revisar **logs** en la pestaña Logs
3. Comprobar **conexión** a internet

### **Comando no funciona**
1. **Probar URL** manualmente en navegador
2. **Verificar selector** CSS
3. **Revisar logs** para errores específicos

### **Scraping falla**
- El bot tiene **fallback automático**
- Revisa el **timeout** en configuración
- Algunos sitios bloquean bots (normal)

---

## 🎯 **Roadmap v2.1**

- [ ] 🔄 **Auto-actualización** de comandos
- [ ] 📱 **App móvil** de gestión
- [ ] 🤖 **IA integrada** para respuestas inteligentes
- [ ] 📊 **Analytics** de uso de comandos
- [ ] 🌍 **Multi-idioma** en la interfaz
- [ ] ☁️ **Configuración en la nube**

---

## 🏆 **¿Por qué v2.0 es Revolucionario?**

### **Antes (v1.0):**
```python
# Para agregar XRP necesitabas:
def scrape_xrp():
    # 50 líneas de código...
    
def process_xrp():
    # 30 líneas más...
    
async def xrp_command():
    # 20 líneas más...
    
# Total: 100+ líneas por comando
```

### **Ahora (v2.0):**
```
1. Clic en "➕ Agregar Comando"
2. Llenar formulario (30 segundos)
3. ¡Listo! 🎉
```

**¡De 100+ líneas de código a 30 segundos de configuración visual!**

---

## 🤝 **Contribuir**

¡Tu bot, tus reglas! Contribuye al futuro:

1. **🍴 Fork** el proyecto
2. **🌿 Crear rama** (`git checkout -b feature/mi-idea-genial`)
3. **💾 Commit** cambios (`git commit -am 'Mi idea genial'`)
4. **🚀 Push** (`git push origin feature/mi-idea-genial`)
5. **📬 Pull Request**

---

## 📞 **Soporte**

- **🐛 Bugs:** Issues en GitHub
- **💡 Ideas:** Discussions
- **📧 Contacto:** developer@analicer.bot

---

## 🙏 **Agradecimientos Especiales**

- **🎨 CustomTkinter** por la GUI moderna
- **🤖 python-telegram-bot** por la API robusta
- **🕷️ Selenium** por el scraping confiable
- **👥 Comunidad** por el feedback invaluable

---

## 📜 **Licencia**

MIT License - ¡Úsalo, modifícalo, distribúyelo!

---

## 🎉 **¡Celebremos Juntos!**

**Has sido parte de una revolución tecnológica.** Analicer Bot v2.0 no es solo una actualización, es una **transformación completa** que cambia las reglas del juego.

### **🏆 Lo que hemos logrado:**
- ✅ **Interfaz visual** de clase mundial
- ✅ **Comandos dinámicos** sin límites  
- ✅ **Scraping universal** para cualquier sitio
- ✅ **Experiencia de usuario** excepcional
- ✅ **Arquitectura escalable** para el futuro

**¡Gracias por confiar en esta visión! Juntos hemos creado algo verdaderamente extraordinario.** 🚀

---

⭐ **Si este proyecto te cambió la vida, ¡dale una estrella en GitHub!** ⭐
# scrapymony
