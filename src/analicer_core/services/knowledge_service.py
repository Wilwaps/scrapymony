#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Conocimiento de Criptomonedas
Integración con Wikipedia, fuentes externas y base de conocimientos
"""

import logging
import requests
import json
import re
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import Dict, List, Any, Optional
from datetime import datetime
from urllib.parse import quote_plus, urlparse, parse_qs, unquote
from bs4 import BeautifulSoup

from analicer_core.config_loader import get_config_path, load_bot_config
from analicer_core.utils.formatting import escape_markdown_v2

# Configurar logging
logger = logging.getLogger(__name__)

class CryptoKnowledge:
    """Sistema de conocimiento de criptomonedas con Wikipedia"""
    
    def __init__(self, referral_links: Optional[Dict[str, str]] = None):
        self.facebook_data = None
        self.wikipedia_api = "https://es.wikipedia.org/api/rest_v1"
        self.crypto_database = self.load_crypto_database()
        # Soporte de fuentes externas (resuelve siempre desde config/)
        self.sources_path: Path = get_config_path("fuentes_informacion.json")
        self.sources: List[Dict[str, Any]] = self.load_sources()
        # Referidos (pueden venir de bot_config.json o inyección externa)
        self.referrals: Dict[str, str] = referral_links or self.load_referrals()
        # Sesión HTTP con reintentos/backoff
        self.http = self._build_http_session()

    def _build_http_session(self) -> requests.Session:
        """Construir sesión HTTP con reintentos y backoff exponencial"""
        session = requests.Session()
        retry = Retry(
            total=3,
            connect=3,
            read=3,
            backoff_factor=1.2,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount('http://', adapter)
        session.mount('https://', adapter)
        session.headers.update({'User-Agent': 'Analicer Bot/2.1 (Educational Purpose)'})
        return session
        
    def load_crypto_database(self) -> Dict[str, Any]:
        """Cargar base de datos de criptomonedas"""
        return {
            "bitcoin": {
                "symbol": "BTC",
                "name": "Bitcoin",
                "keywords": ["bitcoin", "btc", "satoshi", "blockchain"],
                "wikipedia_page": "Bitcoin"
            },
            "ethereum": {
                "symbol": "ETH", 
                "name": "Ethereum",
                "keywords": ["ethereum", "eth", "ether", "vitalik", "smart contracts"],
                "wikipedia_page": "Ethereum"
            },
            "tether": {
                "symbol": "USDT",
                "name": "Tether",
                "keywords": ["tether", "usdt", "stablecoin", "dolar digital"],
                "wikipedia_page": "Tether_(criptomoneda)"
            },
            "binance": {
                "symbol": "BNB",
                "name": "Binance Coin",
                "keywords": ["binance", "bnb", "exchange", "cz"],
                "wikipedia_page": "Binance"
            },
            "cardano": {
                "symbol": "ADA",
                "name": "Cardano",
                "keywords": ["cardano", "ada", "charles hoskinson"],
                "wikipedia_page": "Cardano_(blockchain)"
            },
            "solana": {
                "symbol": "SOL",
                "name": "Solana",
                "keywords": ["solana", "sol", "proof of stake"],
                "wikipedia_page": "Solana_(blockchain)"
            },
            "dogecoin": {
                "symbol": "DOGE",
                "name": "Dogecoin",
                "keywords": ["dogecoin", "doge", "meme", "elon musk"],
                "wikipedia_page": "Dogecoin"
            }
        }
    
    def load_sources(self) -> List[Dict[str, Any]]:
        """Cargar fuentes externas desde fuentes_informacion.json"""
        try:
            if self.sources_path.exists():
                with self.sources_path.open('r', encoding='utf-8') as f:
                    data = json.load(f)
                    sources = data.get('sources', [])
                    # Solo habilitadas
                    enabled = [s for s in sources if s.get('enabled', True)]
                    logger.info(f"🔎 Fuentes cargadas: {len(enabled)} habilitadas")
                    return enabled
        except Exception as e:
            logger.error(f"Error cargando fuentes: {e}")
        return []

    def reload_sources(self) -> int:
        """Recargar fuentes desde el archivo. Retorna cantidad habilitada."""
        self.sources = self.load_sources()
        return len(self.sources)

    def list_sources(self) -> str:
        """Devolver un string con el listado de fuentes habilitadas"""
        if not self.sources:
            return (
                "📚 No hay fuentes habilitadas.\n\n"
                "Edita 'fuentes_informacion.json' y luego usa /recargar_fuentes."
            )
        lines = ["📚 Fuentes habilitadas:\n"]
        for s in self.sources:
            name = s.get('name', s.get('domain', ''))
            domain = s.get('domain', '')
            stype = s.get('type', 'html')
            lines.append(f"• {name} ({stype}) - {domain}")
        lines.append("\nPara editar: abre 'fuentes_informacion.json'. Luego ejecuta /recargar_fuentes.")
        return "\n".join(lines)
    
    # ===== Referidos =====
    def load_referrals(self) -> Dict[str, str]:
        """Cargar enlaces de referidos desde bot_config.json si existe."""
        try:
            cfg = load_bot_config()
            return cfg.get('referrals', {}) or {}
        except Exception as e:
            logger.warning(f"No se pudieron cargar referidos: {e}")
        return {}

    def set_referrals(self, referrals: Dict[str, str]):
        self.referrals = referrals or {}

    def get_referral(self, key: str) -> Optional[str]:
        return (self.referrals or {}).get(key)

    def build_binance_referral_message(self, intent: str = 'comprar') -> Optional[str]:
        """Construir mensaje con enlace enmascarado a Binance. Retorna None si no hay enlace."""
        url = self.get_referral('binance')
        if not url:
            return None
        verb = 'comprar' if intent == 'comprar' else 'vender'
        return (
            f"Te recomiendo [Binance]({url}) — la mayor plataforma de criptomonedas del mundo. "
            f"Es ideal para {verb} criptomonedas de forma segura."
        )
    
    def identify_crypto(self, text: str) -> Optional[str]:
        """Identificar criptomoneda en el texto"""
        text_lower = text.lower()
        
        for crypto_id, crypto_data in self.crypto_database.items():
            for keyword in crypto_data["keywords"]:
                if keyword in text_lower:
                    return crypto_id
        
        return None
    
    def search_wikipedia(self, query: str, lang: str = "es") -> Dict[str, Any]:
        """Buscar información en Wikipedia usando API pública.
        1) Intenta obtener por 'titles'.
        2) Si falla, usa búsqueda 'list=search' y toma el primer resultado.
        """
        try:
            search_url = f"https://{lang}.wikipedia.org/w/api.php"

            # Paso 1: consulta directa por título
            params_title = {
                'action': 'query',
                'format': 'json',
                'titles': query,
                'prop': 'extracts|pageimages',
                'exintro': True,
                'explaintext': True,
                'exsectionformat': 'plain',
                'piprop': 'original'
            }
            r1 = self.http.get(search_url, params=params_title, timeout=20)
            if r1.status_code == 200:
                d1 = r1.json()
                pages = d1.get('query', {}).get('pages', {})
                if pages:
                    page_id = list(pages.keys())[0]
                    page_data = pages.get(page_id, {})
                    if page_data.get('extract'):
                        title = page_data.get('title', query)
                        extract = page_data.get('extract', '')
                        url = f"https://{lang}.wikipedia.org/wiki/{title.replace(' ', '_')}"
                        return {"success": True, "title": title, "extract": extract, "url": url, "thumbnail": ""}

            # Paso 2: búsqueda por términos
            params_search = {
                'action': 'query',
                'format': 'json',
                'list': 'search',
                'srsearch': query,
                'srlimit': 1,
                'utf8': 1
            }
            r2 = self.http.get(search_url, params=params_search, timeout=20)
            if r2.status_code == 200:
                d2 = r2.json()
                results = d2.get('query', {}).get('search', [])
                if results:
                    title = results[0].get('title', query)
                    # Volver a pedir extracto con el título encontrado
                    return self.search_wikipedia(title, lang=lang)

            return {"success": False, "error": "No se encontró información"}

        except Exception as e:
            logger.error(f"Error buscando en Wikipedia: {e}")
            return {"success": False, "error": f"Error de conexión: {e}"}

    def search_external_sources(self, query: str) -> Dict[str, Any]:
        """Buscar en fuentes externas usando DuckDuckGo y extraer resumen simple.
        Devuelve {'success': True, 'title': str, 'extract': str, 'url': str, 'source': name}
        """
        for src in self.sources:
            if src.get('type') == 'wikipedia':
                # Wikipedia ya se consulta por otro camino
                continue
            domain = src.get('domain')
            name = src.get('name', domain)
            if not domain:
                continue
            try:
                # Buscar primer resultado en el dominio con DuckDuckGo (HTML simple)
                q = quote_plus(f"site:{domain} {query}")
                ddg_url = f"https://duckduckgo.com/html/?q={q}&kl=es-es"
                r = self.http.get(ddg_url, timeout=20)
                if r.status_code != 200:
                    continue
                soup = BeautifulSoup(r.text, 'html.parser')
                first_link = None
                # Preferir anchors de resultados principales
                for a in soup.select('a.result__a'):
                    href = a.get('href', '')
                    if not href:
                        continue
                    # Los resultados de DDG suelen venir como /l/?uddg=<url_codificada>
                    # o https://duckduckgo.com/l/?uddg=...
                    final_url = None
                    if href.startswith('/l/?'):
                        qs = parse_qs(urlparse(href).query)
                        if 'uddg' in qs:
                            final_url = unquote(qs['uddg'][0])
                    elif 'duckduckgo.com/l/?' in href:
                        qs = parse_qs(urlparse(href).query)
                        if 'uddg' in qs:
                            final_url = unquote(qs['uddg'][0])
                    elif href.startswith('http'):
                        final_url = href
                    # Validar dominio
                    if final_url:
                        parsed = urlparse(final_url)
                        netloc = parsed.netloc or ''
                        if domain in netloc:
                            # Si la fuente tiene pista de path, validar tokens presentes en URL
                            path_hint = src.get('path_hint')
                            if path_hint:
                                tokens = [t.strip() for t in re.split(r'[\\/]+', path_hint) if t.strip()]
                                url_all = f"{netloc}{parsed.path}"
                                if not all(tok.lower() in url_all.lower() for tok in tokens):
                                    # No cumple pista, continuar buscando otro resultado
                                    continue
                            first_link = final_url
                            break
                if not first_link:
                    continue
                # Obtener contenido de la página destino
                pr = self.http.get(first_link, timeout=20)
                if pr.status_code != 200:
                    continue
                psoup = BeautifulSoup(pr.text, 'html.parser')
                # Tomar párrafos significativos
                paragraphs = [p.get_text(strip=True) for p in psoup.select('article p, main p, .content p, p')]
                paragraphs = [p for p in paragraphs if len(p) > 60][:3]
                if not paragraphs:
                    continue
                extract = "\n\n".join(paragraphs)
                if len(extract) > 500:
                    extract = extract[:500] + "..."
                title_tag = psoup.find('title')
                title = title_tag.get_text(strip=True) if title_tag else query
                return {
                    'success': True,
                    'title': title,
                    'extract': extract,
                    'url': first_link,
                    'source': name
                }
            except Exception as e:
                logger.warning(f"Fuente externa falló ({name}): {e}")
                continue
        return {'success': False, 'error': 'Sin resultados en fuentes externas'}
    
    def get_crypto_info(self, crypto_id: str) -> Dict[str, Any]:
        """Obtener información completa de una criptomoneda"""
        if crypto_id not in self.crypto_database:
            return {"success": False, "error": "Criptomoneda no encontrada"}
        
        crypto_data = self.crypto_database[crypto_id]
        wikipedia_page = crypto_data["wikipedia_page"]
        
        # Buscar en Wikipedia
        wiki_info = self.search_wikipedia(wikipedia_page)
        
        if wiki_info["success"]:
            return {
                "success": True,
                "crypto": crypto_data,
                "wikipedia": wiki_info,
                "summary": self.create_crypto_summary(crypto_data, wiki_info)
            }
        else:
            return {
                "success": False,
                "error": "No se pudo obtener información de Wikipedia",
                "crypto": crypto_data
            }
    
    def create_crypto_summary(self, crypto_data: Dict, wiki_info: Dict) -> str:
        """Crear resumen formateado de la criptomoneda"""
        name = crypto_data["name"]
        symbol = crypto_data["symbol"]
        extract = wiki_info["extract"]
        url = wiki_info["url"]
        
        # Limpiar y truncar el extracto
        clean_extract = re.sub(r'\([^)]*\)', '', extract)
        if len(clean_extract) > 300:
            clean_extract = clean_extract[:300] + "..."
        
        summary = f"""🪙 **{name} ({symbol})**

📖 **Información:**
{clean_extract}

🔗 **Más información:** [Wikipedia]({url})

💡 **Datos técnicos disponibles en /bcv, /comprar, /vender**"""
        
        return summary
    
    def search_crypto_general(self, query: str) -> Dict[str, Any]:
        """Búsqueda general de criptomonedas"""
        # Primero intentar identificar una criptomoneda específica
        crypto_id = self.identify_crypto(query)
        
        if crypto_id:
            return self.get_crypto_info(crypto_id)
        
        # Si no se identifica, buscar directamente en Wikipedia
        search_terms = [
            f"{query} criptomoneda",
            f"{query} cryptocurrency", 
            f"{query} blockchain",
            query
        ]
        
        for term in search_terms:
            result = self.search_wikipedia(term)
            if result["success"] and result["extract"]:
                return {
                    "success": True,
                    "type": "general_search",
                    "wikipedia": result,
                    "summary": self.create_general_summary(result)
                }
        # Fallback a fuentes externas
        ext = self.search_external_sources(query)
        if ext.get('success'):
            title = ext['title']
            extract = re.sub(r'\([^)]*\)', '', ext['extract'])
            if len(extract) > 400:
                extract = extract[:400] + '...'
            url = ext['url']
            source = ext.get('source', 'Fuente externa')
            summary = (
                f"""🧭 **{title}**

📖 {extract}

🔗 **Fuente:** [{source}]({url})

💡 Usa /bcv, /comprar, /vender para datos de mercado"""
            )
            return {
                'success': True,
                'type': 'external',
                'summary': summary,
                'external': ext
            }
        
        return {
            "success": False,
            "error": "No se encontró información sobre esa criptomoneda"
        }
    
    def create_general_summary(self, wiki_info: Dict) -> str:
        """Crear resumen general de búsqueda"""
        title = wiki_info["title"]
        extract = wiki_info["extract"]
        url = wiki_info["url"]
        
        # Limpiar extracto
        clean_extract = re.sub(r'\([^)]*\)', '', extract)
        if len(clean_extract) > 400:
            clean_extract = clean_extract[:400] + "..."
        
        summary = f"""🔍 **{title}**

📖 **Información encontrada:**
{clean_extract}

🔗 **Fuente:** [Wikipedia]({url})

💡 **Para datos de mercado usa:** /bcv, /comprar, /vender"""
        
        return summary
    
    def get_conversation_response(self, user_message: str) -> str:
        """Generar respuesta conversacional sobre criptomonedas"""
        user_message_lower = user_message.lower()
        
        # Intenciones compra/venta -> sugerir referido
        buy_triggers = [
            'donde puedo comprar', 'dónde puedo comprar', 'quiero comprar',
            'comprar criptomoneda', 'comprar criptomonedas', 'comprar usdt',
            'como compro', 'cómo compro'
        ]
        sell_triggers = [
            'donde puedo vender', 'dónde puedo vender', 'quiero vender',
            'vender criptomoneda', 'vender criptomonedas', 'vender usdt',
            'como vendo', 'cómo vendo'
        ]

        if any(t in user_message_lower for t in buy_triggers):
            ref = self.build_binance_referral_message('comprar')
            if ref:
                return f"💡 {ref}\n\nPara precios usa: /comprar y /bcv"
        if any(t in user_message_lower for t in sell_triggers):
            ref = self.build_binance_referral_message('vender')
            if ref:
                return f"💡 {ref}\n\nPara precios usa: /vender y /bcv"
        
        # Respuestas a preguntas comunes
        if any(word in user_message_lower for word in ["qué es", "que es", "explica", "define"]):
            crypto_id = self.identify_crypto(user_message)
            if crypto_id:
                info = self.get_crypto_info(crypto_id)
                if info["success"]:
                    return info["summary"]
        
        # Preguntas sobre precios
        if any(word in user_message_lower for word in ["precio", "valor", "cuesta", "vale"]):
            if "bitcoin" in user_message_lower or "btc" in user_message_lower:
                return """💰 **Precios de Bitcoin:**

Para obtener precios actuales, usa:
• `/bcv` - Tasa oficial BCV y análisis completo
• `/comprar` - Precios de vendedores en Binance P2P
• `/vender` - Precios de compradores en Binance P2P

🔍 **¿Quieres información sobre Bitcoin?** Pregúntame "¿Qué es Bitcoin?"
"""
        
        # Búsqueda general
        search_result = self.search_crypto_general(user_message)
        if search_result["success"]:
            return search_result["summary"]
        
        # Respuesta por defecto
        return """🤖 **Analicer Bot - Experto en Criptomonedas**

Puedo ayudarte con:
• 📊 **Precios actuales:** /bcv, /comprar, /vender
• 🪙 **Información de criptos:** Pregúntame sobre Bitcoin, Ethereum, etc.
• 🔍 **Investigación:** Busco en Wikipedia automáticamente
• 💡 **Análisis de mercado:** Datos de BCV y Binance P2P

**Ejemplos de preguntas:**
- "¿Qué es Bitcoin?"
- "Explícame Ethereum"
- "¿Cuánto vale el Bitcoin?"
- "Información sobre Dogecoin"

¡Pregúntame cualquier cosa sobre criptomonedas! 🚀"""

# Función de utilidad para escape de Markdown
def escape_markdown_v2(text: str) -> str:
    """Escapar caracteres especiales para MarkdownV2"""
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    return re.sub(f'([\\{re.escape(escape_chars)}])', r'\\\1', text)
