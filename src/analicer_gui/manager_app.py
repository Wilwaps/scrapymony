#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bot Manager v2.1 - Interfaz de Gestión Avanzada
Incluye funcionalidad para agregar fuentes y modo conversación
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
import customtkinter as ctk
import json
import threading
import subprocess
import os
import sys
from datetime import datetime
from pathlib import Path
import webbrowser

from analicer_core.config_loader import get_config_path, load_bot_config
from analicer_core.logging_setup import configure_logging

# Configuración de CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

CONFIG_PATH = get_config_path("bot_config.json")
PROJECT_ROOT = Path(__file__).resolve().parents[3]
LOGS_DIR = PROJECT_ROOT / "logs"
LOG_PATH = LOGS_DIR / "manager_gui.log"


class BotManagerAdvanced:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("🤖 Analicer Bot Manager v2.1 - Modo Conversación")
        self.root.geometry("1400x900")
        self.root.resizable(True, True)
        
        # Variables
        self.bot_process = None
        LOGS_DIR.mkdir(exist_ok=True)
        configure_logging(__name__)
        self.config_data = self.load_config()
        
        # Configurar la interfaz
        self.setup_ui()
        self.load_commands_to_ui()
        
    def load_config(self):
        """Cargar configuración desde archivo JSON"""
        try:
            return load_bot_config()
        except FileNotFoundError:
            # Configuración por defecto
            default_config = {
                "telegram_token": "",
                "commands": {
                    "bcv": {
                        "url": "https://www.bcv.org.ve/",
                        "selector": "#dolar",
                        "description": "Tasa oficial del BCV",
                        "active": True
                    },
                    "comprar": {
                        "url": "https://p2p.binance.com/es/trade/buy/USDT?fiat=VES",
                        "selector": "api",
                        "description": "Análisis de vendedores Binance P2P",
                        "active": True
                    },
                    "vender": {
                        "url": "https://p2p.binance.com/es/trade/sell/USDT?fiat=VES",
                        "selector": "api",
                        "description": "Análisis de compradores Binance P2P",
                        "active": True
                    }
                },
                "scraping_settings": {
                    "timeout": 30,
                    "headless": True,
                    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                },
                "conversation_mode": {
                    "enabled": True,
                    "wikipedia_integration": True,
                    "crypto_knowledge": True
                }
            }
            self.save_config(default_config)
            return default_config
    
    def save_config(self, config_data=None):
        """Guardar configuración en archivo JSON"""
        if config_data is None:
            config_data = self.config_data
        
        try:
            CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            with CONFIG_PATH.open('w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar la configuración: {e}")
            return False
    
    def setup_ui(self):
        """Configurar la interfaz de usuario"""
        # Frame principal
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame, 
            text="🤖 Analicer Bot Manager v2.1",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=(20, 10))
        
        subtitle_label = ctk.CTkLabel(
            main_frame,
            text="Gestión Avanzada con Modo Conversación y Wikipedia",
            font=ctk.CTkFont(size=14)
        )
        subtitle_label.pack(pady=(0, 20))
        
        # Notebook para pestañas
        self.notebook = ctk.CTkTabview(main_frame)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Pestañas
        self.setup_control_tab()
        self.setup_commands_tab()
        self.setup_sources_tab()
        self.setup_conversation_tab()
        self.setup_logs_tab()
    
    def setup_control_tab(self):
        """Configurar pestaña de control"""
        control_tab = self.notebook.add("🎮 Control")
        
        # Estado del bot
        status_frame = ctk.CTkFrame(control_tab)
        status_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(status_frame, text="Estado del Bot", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        self.status_label = ctk.CTkLabel(status_frame, text="🔴 Bot Detenido", font=ctk.CTkFont(size=16))
        self.status_label.pack(pady=10)
        
        # Botones de control
        buttons_frame = ctk.CTkFrame(control_tab)
        buttons_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkButton(
            buttons_frame, 
            text="🚀 Iniciar Bot", 
            command=self.start_bot,
            width=150,
            height=40
        ).pack(side="left", padx=10, pady=20)
        
        ctk.CTkButton(
            buttons_frame, 
            text="⏹️ Detener Bot", 
            command=self.stop_bot,
            width=150,
            height=40
        ).pack(side="left", padx=10, pady=20)
        
        ctk.CTkButton(
            buttons_frame, 
            text="🧪 Probar Conexión", 
            command=self.test_connection,
            width=150,
            height=40
        ).pack(side="left", padx=10, pady=20)
        
        # Información del bot
        info_frame = ctk.CTkFrame(control_tab)
        info_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(info_frame, text="Información del Bot", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        info_text = """
🤖 Analicer Bot v2.1 - Modo Conversación

✨ NUEVAS FUNCIONALIDADES:
• 💬 Modo conversación inteligente
• 🔍 Integración con Wikipedia
• 🪙 Base de conocimientos de criptomonedas
• ➕ Agregar fuentes personalizadas

📋 COMANDOS DISPONIBLES:
• /bcv - Análisis completo (BCV + Binance + Promedio)
• /comprar - Análisis de vendedores Binance P2P
• /vender - Análisis de compradores Binance P2P
• /crypto - Búsqueda de criptomonedas
• /help - Ayuda completa

💬 CONVERSACIÓN:
Ahora puedes preguntarle directamente al bot:
• "¿Qué es Bitcoin?"
• "Explícame Ethereum"
• "¿Cuánto vale el USDT?"
        """
        
        info_display = ctk.CTkTextbox(info_frame, height=300)
        info_display.pack(fill="both", expand=True, padx=20, pady=20)
        info_display.insert("0.0", info_text)
        info_display.configure(state="disabled")
    
    def setup_commands_tab(self):
        """Configurar pestaña de comandos"""
        commands_tab = self.notebook.add("⚡ Comandos")
        
        # Lista de comandos
        commands_frame = ctk.CTkFrame(commands_tab)
        commands_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(commands_frame, text="Gestión de Comandos", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        # Treeview para comandos
        self.commands_tree = ttk.Treeview(commands_frame, columns=("URL", "Descripción", "Estado"), show="tree headings")
        self.commands_tree.heading("#0", text="Comando")
        self.commands_tree.heading("URL", text="URL/Fuente")
        self.commands_tree.heading("Descripción", text="Descripción")
        self.commands_tree.heading("Estado", text="Estado")
        
        self.commands_tree.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Botones de comandos
        cmd_buttons_frame = ctk.CTkFrame(commands_tab)
        cmd_buttons_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkButton(cmd_buttons_frame, text="✏️ Editar", command=self.edit_command).pack(side="left", padx=10, pady=10)
        ctk.CTkButton(cmd_buttons_frame, text="🔄 Activar/Desactivar", command=self.toggle_command).pack(side="left", padx=10, pady=10)
        ctk.CTkButton(cmd_buttons_frame, text="💾 Guardar Cambios", command=self.save_commands).pack(side="left", padx=10, pady=10)
    
    def setup_sources_tab(self):
        """Configurar pestaña de fuentes"""
        sources_tab = self.notebook.add("📊 Fuentes")
        
        # Agregar nueva fuente
        add_frame = ctk.CTkFrame(sources_tab)
        add_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(add_frame, text="Agregar Nueva Fuente", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        # Formulario para nueva fuente
        form_frame = ctk.CTkFrame(add_frame)
        form_frame.pack(fill="x", padx=20, pady=20)
        
        # Nombre del comando
        ctk.CTkLabel(form_frame, text="Nombre del Comando:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.cmd_name_entry = ctk.CTkEntry(form_frame, width=200)
        self.cmd_name_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # URL
        ctk.CTkLabel(form_frame, text="URL:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.cmd_url_entry = ctk.CTkEntry(form_frame, width=400)
        self.cmd_url_entry.grid(row=1, column=1, padx=10, pady=10)
        
        # Selector
        ctk.CTkLabel(form_frame, text="Selector CSS:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.cmd_selector_entry = ctk.CTkEntry(form_frame, width=200)
        self.cmd_selector_entry.grid(row=2, column=1, padx=10, pady=10)
        
        # Descripción
        ctk.CTkLabel(form_frame, text="Descripción:").grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.cmd_desc_entry = ctk.CTkEntry(form_frame, width=400)
        self.cmd_desc_entry.grid(row=3, column=1, padx=10, pady=10)
        
        # Botón agregar
        ctk.CTkButton(
            form_frame, 
            text="➕ Agregar Fuente", 
            command=self.add_new_source,
            width=150,
            height=40
        ).grid(row=4, column=1, padx=10, pady=20)
        
        # Lista de fuentes existentes
        existing_frame = ctk.CTkFrame(sources_tab)
        existing_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(existing_frame, text="Fuentes Configuradas", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        self.sources_text = ctk.CTkTextbox(existing_frame, height=200)
        self.sources_text.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Botón actualizar lista
        ctk.CTkButton(existing_frame, text="🔄 Actualizar Lista", command=self.update_sources_list).pack(pady=10)
    
    def setup_conversation_tab(self):
        """Configurar pestaña de conversación"""
        conv_tab = self.notebook.add("💬 Conversación")
        
        # Configuración de conversación
        config_frame = ctk.CTkFrame(conv_tab)
        config_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(config_frame, text="Configuración del Modo Conversación", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        # Switches de configuración
        switches_frame = ctk.CTkFrame(config_frame)
        switches_frame.pack(fill="x", padx=20, pady=20)
        
        self.conv_enabled = ctk.CTkSwitch(switches_frame, text="Habilitar Modo Conversación")
        self.conv_enabled.pack(anchor="w", padx=20, pady=10)
        
        self.wiki_enabled = ctk.CTkSwitch(switches_frame, text="Integración con Wikipedia")
        self.wiki_enabled.pack(anchor="w", padx=20, pady=10)
        
        self.crypto_knowledge_enabled = ctk.CTkSwitch(switches_frame, text="Base de Conocimientos de Criptomonedas")
        self.crypto_knowledge_enabled.pack(anchor="w", padx=20, pady=10)
        
        # Información sobre conversación
        info_frame = ctk.CTkFrame(conv_tab)
        info_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(info_frame, text="Cómo Funciona el Modo Conversación", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        conv_info = """
🤖 MODO CONVERSACIÓN INTELIGENTE

El bot ahora puede mantener conversaciones naturales sobre criptomonedas:

📝 EJEMPLOS DE PREGUNTAS:
• "¿Qué es Bitcoin?"
• "Explícame cómo funciona Ethereum"
• "¿Cuál es la diferencia entre Bitcoin y Ethereum?"
• "¿Qué es una stablecoin?"
• "¿Cuánto vale el Bitcoin hoy?"

🔍 INVESTIGACIÓN AUTOMÁTICA:
• Busca información en Wikipedia automáticamente
• Base de datos de criptomonedas integrada
• Respuestas contextuales y educativas

💡 COMANDOS ESPECIALES:
• /crypto <nombre> - Búsqueda específica de criptomonedas
• Mensajes directos - Conversación natural

🎯 INTEGRACIÓN COMPLETA:
• Combina datos de mercado (BCV, Binance) con información educativa
• Respuestas en español con fuentes confiables
• Actualización automática de conocimientos
        """
        
        conv_display = ctk.CTkTextbox(info_frame, height=300)
        conv_display.pack(fill="both", expand=True, padx=20, pady=20)
        conv_display.insert("0.0", conv_info)
        conv_display.configure(state="disabled")
        
        # Botón guardar configuración
        ctk.CTkButton(conv_tab, text="💾 Guardar Configuración de Conversación", command=self.save_conversation_config).pack(pady=20)
    
    def setup_logs_tab(self):
        """Configurar pestaña de logs"""
        logs_tab = self.notebook.add("📋 Logs")
        
        # Área de logs
        logs_frame = ctk.CTkFrame(logs_tab)
        logs_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(logs_frame, text="Logs del Sistema", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        self.logs_text = ctk.CTkTextbox(logs_frame, height=400)
        self.logs_text.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Botones de logs
        logs_buttons_frame = ctk.CTkFrame(logs_tab)
        logs_buttons_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkButton(logs_buttons_frame, text="🔄 Actualizar Logs", command=self.update_logs).pack(side="left", padx=10, pady=10)
        ctk.CTkButton(logs_buttons_frame, text="🗑️ Limpiar Logs", command=self.clear_logs).pack(side="left", padx=10, pady=10)
        ctk.CTkButton(logs_buttons_frame, text="💾 Exportar Logs", command=self.export_logs).pack(side="left", padx=10, pady=10)
    
    def load_commands_to_ui(self):
        """Cargar comandos en la interfaz"""
        # Limpiar tree
        for item in self.commands_tree.get_children():
            self.commands_tree.delete(item)
        
        # Cargar comandos
        commands = self.config_data.get("commands", {})
        for cmd_name, cmd_data in commands.items():
            url = cmd_data.get("url", "")
            description = cmd_data.get("description", "")
            active = "✅ Activo" if cmd_data.get("active", False) else "❌ Inactivo"
            
            self.commands_tree.insert("", "end", text=f"/{cmd_name}", values=(url, description, active))
    
    def add_new_source(self):
        """Agregar nueva fuente"""
        cmd_name = self.cmd_name_entry.get().strip()
        cmd_url = self.cmd_url_entry.get().strip()
        cmd_selector = self.cmd_selector_entry.get().strip()
        cmd_desc = self.cmd_desc_entry.get().strip()
        
        if not all([cmd_name, cmd_url, cmd_selector, cmd_desc]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
        
        # Agregar a configuración
        if "commands" not in self.config_data:
            self.config_data["commands"] = {}
        
        self.config_data["commands"][cmd_name] = {
            "url": cmd_url,
            "selector": cmd_selector,
            "description": cmd_desc,
            "active": True
        }
        
        # Guardar configuración
        if self.save_config():
            messagebox.showinfo("Éxito", f"Fuente '{cmd_name}' agregada correctamente")
            
            # Limpiar campos
            self.cmd_name_entry.delete(0, "end")
            self.cmd_url_entry.delete(0, "end")
            self.cmd_selector_entry.delete(0, "end")
            self.cmd_desc_entry.delete(0, "end")
            
            # Actualizar UI
            self.load_commands_to_ui()
            self.update_sources_list()
        else:
            messagebox.showerror("Error", "No se pudo guardar la nueva fuente")
    
    def update_sources_list(self):
        """Actualizar lista de fuentes"""
        sources_info = "📊 FUENTES CONFIGURADAS:\n\n"
        
        commands = self.config_data.get("commands", {})
        for cmd_name, cmd_data in commands.items():
            status = "✅ ACTIVA" if cmd_data.get("active", False) else "❌ INACTIVA"
            sources_info += f"🔹 /{cmd_name} - {status}\n"
            sources_info += f"   📝 {cmd_data.get('description', 'Sin descripción')}\n"
            sources_info += f"   🔗 {cmd_data.get('url', 'Sin URL')}\n\n"
        
        self.sources_text.delete("0.0", "end")
        self.sources_text.insert("0.0", sources_info)
    
    def save_conversation_config(self):
        """Guardar configuración de conversación"""
        if "conversation_mode" not in self.config_data:
            self.config_data["conversation_mode"] = {}
        
        self.config_data["conversation_mode"]["enabled"] = self.conv_enabled.get()
        self.config_data["conversation_mode"]["wikipedia_integration"] = self.wiki_enabled.get()
        self.config_data["conversation_mode"]["crypto_knowledge"] = self.crypto_knowledge_enabled.get()
        
        if self.save_config():
            messagebox.showinfo("Éxito", "Configuración de conversación guardada")
        else:
            messagebox.showerror("Error", "No se pudo guardar la configuración")
    
    def start_bot(self):
        """Iniciar el bot"""
        try:
            if self.bot_process and self.bot_process.poll() is None:
                messagebox.showwarning("Advertencia", "El bot ya está ejecutándose")
                return

            module_path = "src.analicer_telegram.standalone_bot"
            self.bot_process = subprocess.Popen(
                [sys.executable, "-m", module_path],
                cwd=str(PROJECT_ROOT),
            )
            
            self.status_label.configure(text="🟢 Bot Ejecutándose")
            messagebox.showinfo("Éxito", "Bot iniciado correctamente")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el bot: {e}")
    
    def stop_bot(self):
        """Detener el bot"""
        try:
            if self.bot_process and self.bot_process.poll() is None:
                self.bot_process.terminate()
                self.bot_process.wait(timeout=5)
            
            self.status_label.configure(text="🔴 Bot Detenido")
            messagebox.showinfo("Éxito", "Bot detenido correctamente")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al detener el bot: {e}")
    
    def test_connection(self):
        """Probar conexión"""
        # Implementar prueba de conexión
        messagebox.showinfo("Prueba", "Funcionalidad de prueba en desarrollo")
    
    def edit_command(self):
        """Editar comando seleccionado"""
        # Implementar edición de comandos
        messagebox.showinfo("Editar", "Funcionalidad de edición en desarrollo")
    
    def toggle_command(self):
        """Activar/desactivar comando"""
        # Implementar toggle de comandos
        messagebox.showinfo("Toggle", "Funcionalidad de toggle en desarrollo")
    
    def save_commands(self):
        """Guardar cambios en comandos"""
        if self.save_config():
            messagebox.showinfo("Éxito", "Comandos guardados correctamente")
    
    def update_logs(self):
        """Actualizar logs"""
        try:
            target_log = LOGS_DIR / "analicer_bot.log"
            with target_log.open('r', encoding='utf-8') as f:
                logs = f.read()
            
            self.logs_text.delete("0.0", "end")
            self.logs_text.insert("0.0", logs)
            
        except FileNotFoundError:
            self.logs_text.delete("0.0", "end")
            self.logs_text.insert("0.0", "No hay logs disponibles")
    
    def clear_logs(self):
        """Limpiar logs"""
        self.logs_text.delete("0.0", "end")
    
    def export_logs(self):
        """Exportar logs"""
        messagebox.showinfo("Exportar", "Funcionalidad de exportación en desarrollo")
    
    def run(self):
        """Ejecutar la aplicación"""
        # Cargar configuración de conversación
        conv_config = self.config_data.get("conversation_mode", {})
        self.conv_enabled.select() if conv_config.get("enabled", True) else self.conv_enabled.deselect()
        self.wiki_enabled.select() if conv_config.get("wikipedia_integration", True) else self.wiki_enabled.deselect()
        self.crypto_knowledge_enabled.select() if conv_config.get("crypto_knowledge", True) else self.crypto_knowledge_enabled.deselect()
        
        # Actualizar listas
        self.update_sources_list()
        
        # Iniciar aplicación
        self.root.mainloop()

def main():
    """Función principal"""
    app = BotManagerAdvanced()
    app.run()

if __name__ == "__main__":
    main()
