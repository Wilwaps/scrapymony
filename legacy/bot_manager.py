#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bot Manager - Interfaz de Gestión para Analicer Bot
Versión: 2.0.0
Autor: Analicer Team
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import customtkinter as ctk
import json
import threading
import subprocess
import os
import sys
from datetime import datetime
import webbrowser

# Configuración de CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class BotManagerGUI:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("🤖 Analicer Bot Manager v2.0")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        
        # Variables
        self.bot_process = None
        self.config_data = self.load_config()
        
        # Configurar la interfaz
        self.setup_ui()
        self.load_commands_to_ui()
        
    def load_config(self):
        """Cargar configuración desde archivo JSON"""
        try:
            with open('bot_config.json', 'r', encoding='utf-8') as f:
                return json.load(f)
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
                }
            }
            self.save_config(default_config)
            return default_config
    
    def save_config(self, config=None):
        """Guardar configuración en archivo JSON"""
        if config is None:
            config = self.config_data
        try:
            with open('bot_config.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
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
            text="🤖 Analicer Bot Manager", 
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(pady=(20, 30))
        
        # Notebook para pestañas
        self.notebook = ctk.CTkTabview(main_frame)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Pestañas
        self.setup_control_tab()
        self.setup_commands_tab()
        self.setup_sources_tab()
        self.setup_logs_tab()
        self.setup_settings_tab()
    
    def setup_control_tab(self):
        """Pestaña de control del bot"""
        control_tab = self.notebook.add("🎮 Control")
        
        # Estado del bot
        status_frame = ctk.CTkFrame(control_tab)
        status_frame.pack(fill="x", padx=20, pady=20)
        
        self.status_label = ctk.CTkLabel(
            status_frame, 
            text="🔴 Bot Detenido", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.status_label.pack(pady=20)
        
        # Botones de control
        buttons_frame = ctk.CTkFrame(control_tab)
        buttons_frame.pack(fill="x", padx=20, pady=10)
        
        self.start_btn = ctk.CTkButton(
            buttons_frame,
            text="🚀 Iniciar Bot",
            command=self.start_bot,
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50
        )
        self.start_btn.pack(side="left", padx=10, pady=20)
        
        self.stop_btn = ctk.CTkButton(
            buttons_frame,
            text="⏹️ Detener Bot", 
            command=self.stop_bot,
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50,
            state="disabled"
        )
        self.stop_btn.pack(side="left", padx=10, pady=20)
        
        self.test_btn = ctk.CTkButton(
            buttons_frame,
            text="🧪 Probar Conexión",
            command=self.test_connection,
            font=ctk.CTkFont(size=16, weight="bold"), 
            height=50
        )
        self.test_btn.pack(side="left", padx=10, pady=20)
    
    def setup_commands_tab(self):
        """Pestaña de gestión de comandos"""
        commands_tab = self.notebook.add("⚡ Comandos")
        
        # Frame para lista de comandos
        list_frame = ctk.CTkFrame(commands_tab)
        list_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        ctk.CTkLabel(
            list_frame, 
            text="📋 Comandos Configurados", 
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(20, 10))
        
        # Scrollable frame para comandos
        self.commands_scroll = ctk.CTkScrollableFrame(list_frame)
        self.commands_scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Botón para agregar comando
        add_btn = ctk.CTkButton(
            list_frame,
            text="➕ Agregar Nuevo Comando",
            command=self.add_new_command,
            font=ctk.CTkFont(size=16, weight="bold"),
            height=40
        )
        add_btn.pack(pady=(10, 20))
    
    def setup_sources_tab(self):
        """Pestaña de fuentes informativas"""
        sources_tab = self.notebook.add("🌐 Fuentes")
        
        # Frame principal
        main_frame = ctk.CTkFrame(sources_tab)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            main_frame,
            text="📰 Fuentes de Información",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(20, 10))
        
        # Lista de fuentes
        self.sources_scroll = ctk.CTkScrollableFrame(main_frame)
        self.sources_scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Botón agregar fuente
        add_source_btn = ctk.CTkButton(
            main_frame,
            text="🔗 Agregar Fuente Informativa",
            command=self.add_information_source,
            font=ctk.CTkFont(size=16, weight="bold"),
            height=40
        )
        add_source_btn.pack(pady=(10, 20))
    
    def setup_logs_tab(self):
        """Pestaña de logs y monitoreo"""
        logs_tab = self.notebook.add("📊 Logs")
        
        # Frame de logs
        logs_frame = ctk.CTkFrame(logs_tab)
        logs_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            logs_frame,
            text="📋 Registro de Actividad",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(20, 10))
        
        # Área de texto para logs
        self.logs_text = ctk.CTkTextbox(logs_frame)
        self.logs_text.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Botones de logs
        logs_buttons = ctk.CTkFrame(logs_frame)
        logs_buttons.pack(fill="x", padx=20, pady=(0, 20))
        
        ctk.CTkButton(
            logs_buttons,
            text="🔄 Actualizar",
            command=self.refresh_logs
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            logs_buttons,
            text="🗑️ Limpiar",
            command=self.clear_logs
        ).pack(side="left", padx=5)
    
    def setup_settings_tab(self):
        """Pestaña de configuración"""
        settings_tab = self.notebook.add("⚙️ Configuración")
        
        # Frame de configuración
        config_frame = ctk.CTkFrame(settings_tab)
        config_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            config_frame,
            text="🔧 Configuración del Bot",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(20, 30))
        
        # Token de Telegram
        token_frame = ctk.CTkFrame(config_frame)
        token_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(token_frame, text="🔑 Token de Telegram:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        self.token_entry = ctk.CTkEntry(
            token_frame,
            placeholder_text="Ingresa tu token de bot de Telegram",
            width=400,
            show="*"
        )
        self.token_entry.pack(padx=20, pady=(0, 20))
        self.token_entry.insert(0, self.config_data.get("telegram_token", ""))
        
        # Configuración de scraping
        scraping_frame = ctk.CTkFrame(config_frame)
        scraping_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(scraping_frame, text="🕷️ Configuración de Scraping:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 10))
        
        # Timeout
        timeout_frame = ctk.CTkFrame(scraping_frame)
        timeout_frame.pack(fill="x", padx=20, pady=5)
        
        ctk.CTkLabel(timeout_frame, text="⏱️ Timeout (segundos):").pack(side="left", padx=(20, 10))
        self.timeout_entry = ctk.CTkEntry(timeout_frame, width=100)
        self.timeout_entry.pack(side="left", padx=10)
        self.timeout_entry.insert(0, str(self.config_data.get("scraping_settings", {}).get("timeout", 30)))
        
        # Modo headless
        self.headless_var = ctk.BooleanVar(value=self.config_data.get("scraping_settings", {}).get("headless", True))
        headless_check = ctk.CTkCheckBox(
            scraping_frame,
            text="🔇 Modo Headless (sin ventana del navegador)",
            variable=self.headless_var
        )
        headless_check.pack(anchor="w", padx=20, pady=10)
        
        # Botón guardar configuración
        save_config_btn = ctk.CTkButton(
            config_frame,
            text="💾 Guardar Configuración",
            command=self.save_configuration,
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50
        )
        save_config_btn.pack(pady=30)
    
    def load_commands_to_ui(self):
        """Cargar comandos existentes en la interfaz"""
        # Limpiar frame actual
        for widget in self.commands_scroll.winfo_children():
            widget.destroy()
        
        # Cargar cada comando
        for cmd_name, cmd_data in self.config_data.get("commands", {}).items():
            self.create_command_widget(cmd_name, cmd_data)
    
    def create_command_widget(self, cmd_name, cmd_data):
        """Crear widget para un comando"""
        cmd_frame = ctk.CTkFrame(self.commands_scroll)
        cmd_frame.pack(fill="x", padx=10, pady=5)
        
        # Información del comando
        info_frame = ctk.CTkFrame(cmd_frame)
        info_frame.pack(fill="x", padx=20, pady=15)
        
        # Nombre y estado
        header_frame = ctk.CTkFrame(info_frame)
        header_frame.pack(fill="x", pady=(10, 5))
        
        status_icon = "🟢" if cmd_data.get("active", True) else "🔴"
        cmd_label = ctk.CTkLabel(
            header_frame,
            text=f"{status_icon} /{cmd_name}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        cmd_label.pack(side="left", padx=(20, 10))
        
        # Descripción
        desc_label = ctk.CTkLabel(
            info_frame,
            text=f"📝 {cmd_data.get('description', 'Sin descripción')}",
            font=ctk.CTkFont(size=12)
        )
        desc_label.pack(anchor="w", padx=20, pady=2)
        
        # URL
        url_label = ctk.CTkLabel(
            info_frame,
            text=f"🔗 {cmd_data.get('url', 'No configurada')}",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        url_label.pack(anchor="w", padx=20, pady=2)
        
        # Botones de acción
        buttons_frame = ctk.CTkFrame(info_frame)
        buttons_frame.pack(fill="x", pady=(10, 10))
        
        edit_btn = ctk.CTkButton(
            buttons_frame,
            text="✏️ Editar",
            command=lambda: self.edit_command(cmd_name),
            width=80,
            height=30
        )
        edit_btn.pack(side="left", padx=(20, 5))
        
        toggle_btn = ctk.CTkButton(
            buttons_frame,
            text="🔄 Toggle",
            command=lambda: self.toggle_command(cmd_name),
            width=80,
            height=30
        )
        toggle_btn.pack(side="left", padx=5)
        
        delete_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑️ Eliminar",
            command=lambda: self.delete_command(cmd_name),
            width=80,
            height=30,
            fg_color="red"
        )
        delete_btn.pack(side="left", padx=5)
    
    def start_bot(self):
        """Iniciar el bot de Telegram"""
        try:
            if self.bot_process and self.bot_process.poll() is None:
                messagebox.showwarning("Advertencia", "El bot ya está ejecutándose")
                return
            
            # Verificar configuración
            if not self.config_data.get("telegram_token"):
                messagebox.showerror("Error", "Por favor configura el token de Telegram primero")
                self.notebook.set("⚙️ Configuración")
                return
            
            # Iniciar bot en proceso separado
            self.bot_process = subprocess.Popen(
                [sys.executable, "telegram_bot_dynamic.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Actualizar UI
            self.status_label.configure(text="🟢 Bot Ejecutándose")
            self.start_btn.configure(state="disabled")
            self.stop_btn.configure(state="normal")
            
            self.log_message("✅ Bot iniciado correctamente")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el bot: {e}")
            self.log_message(f"❌ Error al iniciar bot: {e}")
    
    def stop_bot(self):
        """Detener el bot de Telegram"""
        try:
            if self.bot_process:
                self.bot_process.terminate()
                self.bot_process = None
            
            # Actualizar UI
            self.status_label.configure(text="🔴 Bot Detenido")
            self.start_btn.configure(state="normal")
            self.stop_btn.configure(state="disabled")
            
            self.log_message("⏹️ Bot detenido")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al detener el bot: {e}")
    
    def test_connection(self):
        """Probar conexión del bot"""
        self.log_message("🧪 Probando conexión...")
        # Aquí iría la lógica de prueba
        messagebox.showinfo("Prueba", "Funcionalidad de prueba en desarrollo")
    
    def add_new_command(self):
        """Agregar nuevo comando"""
        self.open_command_dialog()
    
    def edit_command(self, cmd_name):
        """Editar comando existente"""
        self.open_command_dialog(cmd_name)
    
    def open_command_dialog(self, cmd_name=None):
        """Abrir diálogo para crear/editar comando"""
        dialog = CommandDialog(self.root, cmd_name, self.config_data, self.on_command_saved)
    
    def on_command_saved(self, cmd_name, cmd_data):
        """Callback cuando se guarda un comando"""
        self.config_data["commands"][cmd_name] = cmd_data
        self.save_config()
        self.load_commands_to_ui()
        self.log_message(f"💾 Comando /{cmd_name} guardado")
    
    def toggle_command(self, cmd_name):
        """Activar/desactivar comando"""
        if cmd_name in self.config_data["commands"]:
            current_state = self.config_data["commands"][cmd_name].get("active", True)
            self.config_data["commands"][cmd_name]["active"] = not current_state
            self.save_config()
            self.load_commands_to_ui()
            
            status = "activado" if not current_state else "desactivado"
            self.log_message(f"🔄 Comando /{cmd_name} {status}")
    
    def delete_command(self, cmd_name):
        """Eliminar comando"""
        if messagebox.askyesno("Confirmar", f"¿Eliminar el comando /{cmd_name}?"):
            if cmd_name in self.config_data["commands"]:
                del self.config_data["commands"][cmd_name]
                self.save_config()
                self.load_commands_to_ui()
                self.log_message(f"🗑️ Comando /{cmd_name} eliminado")
    
    def add_information_source(self):
        """Agregar fuente de información"""
        messagebox.showinfo("Info", "Funcionalidad en desarrollo")
    
    def save_configuration(self):
        """Guardar configuración general"""
        try:
            # Actualizar token
            self.config_data["telegram_token"] = self.token_entry.get()
            
            # Actualizar configuración de scraping
            scraping_settings = self.config_data.setdefault("scraping_settings", {})
            scraping_settings["timeout"] = int(self.timeout_entry.get())
            scraping_settings["headless"] = self.headless_var.get()
            
            if self.save_config():
                messagebox.showinfo("Éxito", "Configuración guardada correctamente")
                self.log_message("💾 Configuración guardada")
            
        except ValueError:
            messagebox.showerror("Error", "El timeout debe ser un número válido")
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar configuración: {e}")
    
    def log_message(self, message):
        """Agregar mensaje al log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.logs_text.insert("end", log_entry)
        self.logs_text.see("end")
    
    def refresh_logs(self):
        """Actualizar logs"""
        self.log_message("🔄 Logs actualizados")
    
    def clear_logs(self):
        """Limpiar logs"""
        self.logs_text.delete("1.0", "end")
    
    def run(self):
        """Ejecutar la aplicación"""
        self.root.mainloop()

class CommandDialog:
    """Diálogo para crear/editar comandos"""
    def __init__(self, parent, cmd_name=None, config_data=None, callback=None):
        self.cmd_name = cmd_name
        self.config_data = config_data or {}
        self.callback = callback
        
        # Crear ventana
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("➕ Nuevo Comando" if not cmd_name else f"✏️ Editar /{cmd_name}")
        self.dialog.geometry("600x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_dialog()
        
        # Cargar datos si es edición
        if cmd_name and cmd_name in self.config_data.get("commands", {}):
            self.load_command_data()
    
    def setup_dialog(self):
        """Configurar el diálogo"""
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title = "➕ Crear Nuevo Comando" if not self.cmd_name else f"✏️ Editar Comando /{self.cmd_name}"
        ctk.CTkLabel(
            main_frame,
            text=title,
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(20, 30))
        
        # Nombre del comando
        ctk.CTkLabel(main_frame, text="📝 Nombre del comando:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(10, 5))
        self.name_entry = ctk.CTkEntry(main_frame, placeholder_text="ej: xrp, btc, eth")
        self.name_entry.pack(fill="x", padx=20, pady=(0, 15))
        
        # Descripción
        ctk.CTkLabel(main_frame, text="📋 Descripción:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(10, 5))
        self.desc_entry = ctk.CTkEntry(main_frame, placeholder_text="ej: Precio actual de XRP")
        self.desc_entry.pack(fill="x", padx=20, pady=(0, 15))
        
        # URL
        ctk.CTkLabel(main_frame, text="🔗 URL a scrapear:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(10, 5))
        self.url_entry = ctk.CTkEntry(main_frame, placeholder_text="https://ejemplo.com/xrp-price")
        self.url_entry.pack(fill="x", padx=20, pady=(0, 15))
        
        # Selector CSS
        ctk.CTkLabel(main_frame, text="🎯 Selector CSS:", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(10, 5))
        self.selector_entry = ctk.CTkEntry(main_frame, placeholder_text="ej: .price, #valor, .crypto-price")
        self.selector_entry.pack(fill="x", padx=20, pady=(0, 15))
        
        # Activo
        self.active_var = ctk.BooleanVar(value=True)
        active_check = ctk.CTkCheckBox(main_frame, text="✅ Comando activo", variable=self.active_var)
        active_check.pack(anchor="w", padx=20, pady=15)
        
        # Botones
        buttons_frame = ctk.CTkFrame(main_frame)
        buttons_frame.pack(fill="x", padx=20, pady=(20, 20))
        
        save_btn = ctk.CTkButton(
            buttons_frame,
            text="💾 Guardar",
            command=self.save_command,
            font=ctk.CTkFont(size=16, weight="bold"),
            height=40
        )
        save_btn.pack(side="left", padx=(0, 10))
        
        cancel_btn = ctk.CTkButton(
            buttons_frame,
            text="❌ Cancelar",
            command=self.dialog.destroy,
            font=ctk.CTkFont(size=16, weight="bold"),
            height=40,
            fg_color="gray"
        )
        cancel_btn.pack(side="left")
    
    def load_command_data(self):
        """Cargar datos del comando para edición"""
        cmd_data = self.config_data["commands"][self.cmd_name]
        
        self.name_entry.insert(0, self.cmd_name)
        self.name_entry.configure(state="disabled")  # No permitir cambiar nombre en edición
        
        self.desc_entry.insert(0, cmd_data.get("description", ""))
        self.url_entry.insert(0, cmd_data.get("url", ""))
        self.selector_entry.insert(0, cmd_data.get("selector", ""))
        self.active_var.set(cmd_data.get("active", True))
    
    def save_command(self):
        """Guardar el comando"""
        try:
            # Validar campos
            name = self.name_entry.get().strip().lower()
            desc = self.desc_entry.get().strip()
            url = self.url_entry.get().strip()
            selector = self.selector_entry.get().strip()
            
            if not all([name, desc, url, selector]):
                messagebox.showerror("Error", "Todos los campos son obligatorios")
                return
            
            # Crear datos del comando
            cmd_data = {
                "description": desc,
                "url": url,
                "selector": selector,
                "active": self.active_var.get()
            }
            
            # Llamar callback
            if self.callback:
                self.callback(name, cmd_data)
            
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar comando: {e}")

def main():
    """Función principal"""
    try:
        app = BotManagerGUI()
        app.run()
    except Exception as e:
        print(f"Error al iniciar la aplicación: {e}")

if __name__ == "__main__":
    main()
