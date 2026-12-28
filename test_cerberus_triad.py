import customtkinter as ctk
import tkinter as tk
import threading
import time
import random

# Ajusta estas rutas si tus archivos están en subcarpetas distintas (ej. core/ o widgets/)
from crimson_optic import CerberusDaemon
from veil_decrypt import GlitchVeiLoop

# Si ya tienes tu clase k3rbeye en blood_stream.py, puedes importarla;
# aquí incluimos un simulador ligero por si aún estás terminando blood_stream.py
try:
    from blood_stream import k3rbeye
except ImportError:
    k3rbeye = None

class CerberusLabTest(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SCS // LABORATORIO DE PRUEBA - CERBERUS DAEMON")
        self.geometry("760x440")
        self.configure(fg_color="#070709")

        self._cazando = True

        # --- COLUMNA IZQUIERDA: EL OJO (CerberusDaemon) ---
        left_frame = ctk.CTkFrame(self, width=320, fg_color="#0C0D12", border_width=1, border_color="#1A1A24")
        left_frame.pack(side="left", fill="y", padx=12, pady=12)
        left_frame.pack_propagate(False)

        self.daemon_eye = CerberusDaemon(left_frame, size=270, bg_color="#0C0D12")
        self.daemon_eye.pack(pady=(15, 5))

        # Botones para auditar turnos de la Trinidad
        turnos_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        turnos_frame.pack(pady=8)

        botones_trinidad = [
            ("PNX", "MATUTINO", "#4DFF88"),
            ("XNX", "VESPERTINO", "#C86BFF"),
            ("CPX", "NOCTURNO", "#E61938"),
        ]

        for texto, turno, color in botones_trinidad:
            btn = ctk.CTkButton(
                turnos_frame, text=texto, width=75, height=28,
                fg_color="#12131A", border_width=1, border_color=color,
                text_color=color, hover_color="#1E202B",
                command=lambda t=turno: self._cambiar_guardia_test(t)
            )
            btn.pack(side="left", padx=5)
            # Vincular el pitido hover discreto de GlitchVeiLoop
            if hasattr(self.daemon_eye, "sfx"):
                self.daemon_eye.sfx.vincular_hover(btn)

        # --- COLUMNA DERECHA: FLUJO DE TELEMETRÍA (k3rbeye) Y ESTADOS LED ---
        right_frame = ctk.CTkFrame(self, fg_color="#0C0D12", border_width=1, border_color="#1A1A24")
        right_frame.pack(side="right", fill="both", expand=True, padx=(0, 12), pady=12)

        ctk.CTkLabel(
            right_frame, text="BLOOD_STREAM // TELEMETRÍA EN VIVO (k3rbeye)",
            font=("Consolas", 12, "bold"), text_color="#00F0FF"
        ).pack(anchor="w", padx=12, pady=(10, 4))

        self.log_box = ctk.CTkTextbox(
            right_frame, height=220, fg_color="#070709",
            text_color="#D4D4DC", font=("Consolas", 11)
        )
        self.log_box.pack(fill="both", expand=True, padx=12, pady=6)

        # Botones para probar estados LED y Glitch
        estados_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        estados_frame.pack(fill="x", padx=12, pady=(4, 12))

        for label, st, col in [
            ("REPOSO", "reposo", "#4DFF88"),
            ("TOR", "tor", "#00F0FF"),
            ("CUARENTENA", "cuarentena", "#FFB020"),
            ("ALERTA", "alerta", "#E61938"),
            ("GLITCH", "glitch", "#C86BFF"),
        ]:
            b = ctk.CTkButton(
                estados_frame, text=label, width=72, height=28,
                fg_color="#12131A", border_width=1, border_color=col,
                text_color=col, font=("Consolas", 10, "bold"),
                command=lambda s=st: self._probar_estado(s)
            )
            b.pack(side="left", padx=3)
            if hasattr(self.daemon_eye, "sfx"):
                self.daemon_eye.sfx.vincular_hover(b)

        self.protocol("WM_DELETE_WINDOW", self._cerrar_limpio)

        # Arrancar flujo simulado de k3rbeye en segundo plano
        threading.Thread(target=self._bucle_telemetria_prueba, daemon=True).start()

    def _log(self, msg: str):
        self.log_box.insert("end", f"{msg}\n")
        self.log_box.see("end")

    def _cambiar_guardia_test(self, turno: str):
        self.daemon_eye.auditar_guardia(turno)
        self._log(f"[AUDIT] Cambio de guardia detectado -> {turno}")

    def _probar_estado(self, estado: str):
        if estado == "glitch":
            self.daemon_eye.trigger_glitch(frames=12)
            self._log("[VEIL] Susurro glitch interceptado por CypherX.")
        else:
            self.daemon_eye.set_estado(estado)
            self._log(f"[LED] Estado del sistema actualizado -> {estado.upper()}")

    def _bucle_telemetria_prueba(self):
        """Simula paquetes entrando desde blood_stream.py cada 2.5 segundos."""
        while self._cazando:
            time.sleep(2.5)
            if not self._cazando:
                break
            cpu = random.randint(12, 96)
            rx = round(random.uniform(0.4, 48.5), 1)
            anomalia = cpu > 88

            if anomalia:
                self.after(0, lambda c=cpu, r=rx: (
                    self._log(f"[!] PICO DETECTADO: CPU {c}% | Rx {r} KB/s -> Disparando alerta"),
                    self.daemon_eye.set_estado("alerta")
                ))
            else:
                self.after(0, lambda c=cpu, r=rx: (
                    self._log(f"[OK] Flujo nominal: CPU {c}% | Rx {r} KB/s")
                ))

    def _cerrar_limpio(self):
        self._cazando = False
        self.daemon_eye.detener()
        self.destroy()

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    app = CerberusLabTest()
    app.mainloop()
