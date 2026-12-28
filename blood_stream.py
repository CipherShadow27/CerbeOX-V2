"""
============================================================
BIGSHADOW LABS | CerberOX
------------------------------------------------------------
Module:  CerberOX Engine
Version: 0.1.0-beta
------------------------------------------------------------
@Author:  CypherWolf
@Module:     main.py
@Description: Nunca se cansa de casar es como si siempre tuviera hambre.por lo que su  flujo de sangre es igual para los datos  y al streaming constante de telemetria
============================================================
"""

import customtkinter as ctk
import threading
import time
from  widgets.crimson_optic import CerberusDaemon  # Importas tu componente


class blood_stream(ctk.CTk):
    """recursos compartidos. themes.py define los colores oficiales y audio_fx.py sintetiza y dispara los sonidos en segundo plano sin bloquear la ventana."""

    def __init__(self):
        super().__init__()
        self.title("SISTEMA DE CIBERSEGURIDAD IA")        
        self.geometry("920x560")
        self.configure(fg_color="#08080C")

        # --- PANEL IZQUIERDO: NÚCLEO ÓPTICO Y CONTROLES ---
        self.side_panel = ctk.CTkFrame(
            self, width=330, fg_color="#0D0D14",
            border_width=1, border_color="#1F1F2E"
        )
        self.side_panel.pack(side="left", fill="y", padx=12, pady=12)
        self.side_panel.pack_propagate(False)

        # Instancias el ojo de Ultrón dentro del panel lateral
        self.eye = CerberusDaemon(self.side_panel, size=290, state="STANDBY")
        self.eye.pack(pady=(20, 10))

        self.status_lbl = ctk.CTkLabel(
            self.side_panel,
            text="NÚCLEO EN ESPERA",
            font=("Consolas", 13, "bold"),
            text_color="#00FF66"
        )
        self.status_lbl.pack(pady=5)

        # Botones de acción rápida
        ctk.CTkButton(
            self.side_panel, text="INICIAR ESCANEO",
            fg_color="#14141F", border_width=1, border_color="#00F3FF",
            text_color="#00F3FF", command=self.iniciar_escaneo
        ).pack(fill="x", padx=25, pady=6)

        ctk.CTkButton(
            self.side_panel, text="SIMULAR AMENAZA",
            fg_color="#14141F", border_width=1, border_color="#FF0033",
            text_color="#FF0033", command=self.activar_alerta
        ).pack(fill="x", padx=25, pady=6)

        # --- PANEL DERECHO: CONSOLA / ÁREA PRINCIPAL ---
        self.main_panel = ctk.CTkFrame(self, fg_color="#0D0D14", border_width=1, border_color="#1F1F2E")
        self.main_panel.pack(side="right", fill="both", expand=True, padx=(0, 12), pady=12)

        self.console = ctk.CTkTextbox(
            self.main_panel, fg_color="#08080C",
            text_color="#E0E0E0", font=("Consolas", 13)
        )
        self.console.pack(fill="both", expand=True, padx=12, pady=(12, 6))

        self.cmd_entry = ctk.CTkEntry(
            self.main_panel, placeholder_text="Escribe un comando (/scan, /override, /reset)...",
            fg_color="#14141F", border_color="#00F3FF", font=("Consolas", 13)
        )
        self.cmd_entry.pack(fill="x", padx=12, pady=(0, 12))
        self.cmd_entry.bind("<Return>", self.procesar_comando)

        self.log("[SISTEMA] Núcleo óptico inicializado correctamente.")

    def log(self, mensaje: str):
        self.console.insert("end", f"{mensaje}\n")
        self.console.see("end")

    def cambiar_modo(self, estado: str, texto: str, color: str):
        """Sincroniza el estado del ojo con las etiquetas de la interfaz."""
        self.eye.set_state(estado)  # type: ignore[reportAttributeAccessIssue]
        self.status_lbl.configure(text=texto, text_color=color)

    def iniciar_escaneo(self):
        self.cambiar_modo("SCANNING", "ESCANEANDO RED...", "#00F3FF")
        self.log("[SCAN] Analizando puertos y servicios activos...")
        # Ejecutar tareas pesadas en un hilo secundario para NO congelar la animación del ojo
        threading.Thread(target=self._tarea_escaneo, daemon=True).start()

    def _tarea_escaneo(self):
        time.sleep(3)
        # Para actualizar la UI desde un hilo, usa self.after(0, ...)
        self.after(0, lambda: self.log("[OK] Escaneo completado sin anomalías."))
        self.after(0, lambda: self.cambiar_modo("STANDBY", "SISTEMA NOMINAL", "#00FF66"))

    def activar_alerta(self):
        self.cambiar_modo("HOSTILE", "¡AMENAZA DETECTADA!", "#FF0033")
        self.log("[ALERTA] Intrusión o puerto crítico detectado.")

    def procesar_comando(self, event=None):
        cmd = self.cmd_entry.get().strip().lower()
        self.cmd_entry.delete(0, "end")
        if not cmd:
            return

        self.log(f"> {cmd}")
        if cmd == "/scan":
            self.iniciar_escaneo()
        elif cmd == "/override":
            self.cambiar_modo("OVERRIDE", "MODO OVERRIDE ACTIVO", "#B5179E")
            self.log("[SYS] Privilegios elevados activados.")
        elif cmd == "/reset":
            self.cambiar_modo("STANDBY", "NÚCLEO EN ESPERA", "#00FF66")
        else:
            self.eye.trigger_glitch(frames=8)  # Glitch breve si el comando no existe
            self.log("[ERROR] Comando no reconocido.")


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    app = blood_stream()
    app.mainloop()
