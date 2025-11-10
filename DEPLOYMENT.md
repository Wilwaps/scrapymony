# 🚀 Guía de Despliegue - Analicer Bot V2

## Railway Deployment

### Opción 1: Desde GitHub

1. **Preparar Repositorio**
   ```bash
   git add .
   git commit -m "Deploy Analicer Bot V2 - Modular Architecture"
   git push origin main
   ```

2. **En Railway Dashboard**
   - New Project → Deploy from GitHub
   - Seleccionar repositorio `analicer-bot`
   - Railway detectará automáticamente `Procfile`

3. **Variables de Entorno**
   ```
   TELEGRAM_BOT_TOKEN=tu_token_aqui
   CHROME_HEADLESS=true
   LOG_LEVEL=INFO
   ```

4. **Deploy**
   - Railway construirá usando `requirements.txt`
   - Iniciará con comando en `Procfile`

### Opción 2: Railway CLI

```bash
# Instalar Railway CLI
npm install -g @railway/cli

# Login
railway login

# Iniciar proyecto
railway init

# Agregar variables de entorno
railway variables set TELEGRAM_BOT_TOKEN=tu_token

# Deploy
railway up
```

## Render Deployment

1. **New Web Service**
   - Connect GitHub repository
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python -m src.analicer_telegram.standalone_bot`

2. **Environment Variables**
   ```
   TELEGRAM_BOT_TOKEN=tu_token
   PYTHON_VERSION=3.11.9
   ```

## Heroku Deployment

```bash
# Login
heroku login

# Crear app
heroku create analicer-bot

# Configurar buildpack
heroku buildpacks:set heroku/python

# Variables de entorno
heroku config:set TELEGRAM_BOT_TOKEN=tu_token

# Deploy
git push heroku main
```

## VPS Deployment (Ubuntu/Debian)

```bash
# 1. Instalar dependencias del sistema
sudo apt update
sudo apt install python3.11 python3-pip chromium-browser

# 2. Clonar repositorio
git clone https://github.com/tu-usuario/analicer-bot.git
cd analicer-bot

# 3. Crear entorno virtual
python3.11 -m venv venv
source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Configurar variables de entorno
cp .env.example .env
nano .env  # Editar y agregar token

# 6. Ejecutar como servicio con systemd
sudo nano /etc/systemd/system/analicer-bot.service
```

**Contenido de `analicer-bot.service`:**
```ini
[Unit]
Description=Analicer Bot V2
After=network.target

[Service]
Type=simple
User=tu_usuario
WorkingDirectory=/ruta/a/analicer-bot
Environment="PATH=/ruta/a/analicer-bot/venv/bin"
ExecStart=/ruta/a/analicer-bot/venv/bin/python -m src.analicer_telegram.standalone_bot
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Activar y ejecutar servicio
sudo systemctl daemon-reload
sudo systemctl enable analicer-bot
sudo systemctl start analicer-bot
sudo systemctl status analicer-bot
```

## Docker Deployment (Opcional)

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Instalar Chrome para Selenium
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# Copiar archivos
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Variables de entorno
ENV TELEGRAM_BOT_TOKEN=""
ENV CHROME_HEADLESS=true

CMD ["python", "-m", "src.analicer_telegram.standalone_bot"]
```

```bash
# Build y run
docker build -t analicer-bot .
docker run -e TELEGRAM_BOT_TOKEN=tu_token analicer-bot
```

## Verificación Post-Deploy

1. **Verificar Logs**
   ```bash
   # Railway
   railway logs

   # Heroku
   heroku logs --tail

   # VPS
   sudo journalctl -u analicer-bot -f
   ```

2. **Probar Bot en Telegram**
   - Enviar `/start` o `/help`
   - Probar `/bcv`
   - Probar conversación libre

3. **Monitoreo**
   - Railway: Dashboard automático
   - Otros: Configurar alertas

## Troubleshooting

### Error: ChromeDriver
```bash
# Railway/Heroku requiere buildpack adicional
# Agregar en dashboard o railway.toml:
# - heroku/python
# - heroku-community/chrome-for-testing
```

### Error: Memoria
```
# Aumentar RAM en plan de Railway/Render
# O usar headless mode para Selenium
```

### Bot no responde
```bash
# Verificar token
echo $TELEGRAM_BOT_TOKEN

# Verificar logs
# Validar conectividad de red
```

## Comandos Útiles

```bash
# Actualizar deployment
git push origin main  # Auto-deploy en Railway/Render

# Rollback
railway rollback  # Railway
heroku releases:rollback  # Heroku

# Escalar
railway scale  # Railway
heroku ps:scale web=1  # Heroku
```

## Modos de Operación

### Standalone Bot (Recomendado para producción)
```bash
python -m src.analicer_telegram.standalone_bot
```
- Conversación IA + Wikipedia
- Todos los comandos habilitados

### Dynamic Bot (Comandos personalizables)
```bash
python -m src.analicer_telegram.dynamic_bot
```
- Comandos desde JSON
- Recarga en caliente

### GUI Manager (Solo local)
```bash
python start_bot_manager.py
```
- Interfaz gráfica CustomTkinter
- No compatible con servidores sin display
