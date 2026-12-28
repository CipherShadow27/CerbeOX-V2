"""
============================================================
BIGSHADOW LABS | CerberOX
------------------------------------------------------------
Module:  CerberOX Engine
Version: 0.1.0-beta
------------------------------------------------------------
@Author:  CypherWolf
@Module:   crimson_optic.py
@Description:  es el proceso demonio que vivira en scs validando y confirmando, nunca quitando la mirada ni a sus guardianes la trinidada se salvan de su monitoreo constante
============================================================
"""
# widgets/crimson_optic.py
import tkinter as tk
import math
import random

# Ajusta las rutas de importación según tu árbol de carpetas SCS
from core.sistema.scs_guardia import PALETA, TURNOS, NEUTROS, guardia_actual
from ui.marco_pantalla import _RITMO, _COLOR_ESTADO
from core.veil_decrypt import GlitchVeiLoop

class CerberusDaemon(tk.Canvas):
    """
    Ojo óptico del proceso demonio de SCS.
    Audita y vigila constantemente tanto la integridad del sistema
    como el desempeño de la Trinidad (PrimeNodeX, XentinelX, CypherX).
    """

    def __init__(self, master, size=230, turno=None, bg_color=None, **kwargs):
        self.size = size
        self.cx = size / 2
        self.cy = size / 2
        self.outer_radius = size * 0.38

        datos_guardia = guardia_actual()
        self.turno = turno if turno in TURNOS else datos_guardia["turno"]
        self.clave_agente = TURNOS[self.turno]["clave"]
        self.agente = TURNOS[self.turno]["agente"]
        self.estado_led = "reposo"

        self.bg_color = bg_color or NEUTROS["panel"]
        super().__init__(
            master, width=size, height=size,
            bg=self.bg_color, highlightthickness=0, bd=0, **kwargs
        )

        self.colors = self._resolver_colores()
        self.prev_color = self.colors["primary"]

        # Audio táctico del demonio
        self.sfx = GlitchVeiLoop(habilitado=True, volumen=0.25)
        self._estaba_bloqueado = False

        # Variables ópticas y cinemática
        self.angle_outer = 0.0
        self.angle_inner = 0.0
        self.pulse_phase = 0.0
        self.idle_phase = 0.0
        self.look_x = 0.0
        self.look_y = 0.0
        self.target_x = 0.0
        self.target_y = 0.0

        self.focus_level = 0.0
        self.target_focus = 0.0
        self.blink_progress = 0.0
        self.blink_dir = 0
        self.glitch_frames = 0
        self._activo = True

        self.after(100, self._bind_root_motion)
        self._tick()

    def _resolver_colores(self) -> dict:
        p_agente = PALETA[self.clave_agente]
        primary = _COLOR_ESTADO.get(self.estado_led, p_agente["activo"])
        return {
            "primary": primary,
            "secondary": p_agente["reposo"],
            "core": "#FFFFFF" if self.estado_led in ("alerta", "error_clave") else primary,
            "scan": p_agente["fondo"],
        }

    def auditar_guardia(self, nuevo_turno: str):
        """Sincroniza el espectro óptico del demonio con el guardián bajo supervisión."""
        if nuevo_turno in TURNOS and nuevo_turno != self.turno:
            self.prev_color = self.colors["primary"]
            self.turno = nuevo_turno
            self.clave_agente = TURNOS[nuevo_turno]["clave"]
            self.agente = TURNOS[nuevo_turno]["agente"]
            self._disparar_transicion()

    # Alias compatible con MarcoPantallaTactica
    cambiar_turno = auditar_guardia

    def set_estado(self, estado: str):
        """Sincroniza el estado de alerta del demonio con los LEDs de SCS."""
        if estado in _RITMO and estado != self.estado_led:
            self.prev_color = self.colors["primary"]
            self.estado_led = estado
            self.sfx.habilitado = (estado != "silencio_xnx")
            self._disparar_transicion()

    def trigger_glitch(self, frames=10):
        """Dispara una sacudida visual y sonora ante anomalías."""
        self.prev_color = self.colors["primary"]
        self.glitch_frames = frames
        self.sfx.play("glitch")

    def detener(self):
        """Detiene el bucle óptico antes de destruir o cambiar de pantalla."""
        self._activo = False

    def _disparar_transicion(self):
        self.blink_dir = 1
        self.glitch_frames = 12
        sonido = "alert" if self.estado_led in ("alerta", "error_clave", "bloqueo") else "servo"
        self.sfx.play(sonido)

    def _bind_root_motion(self):
        try:
            self.winfo_toplevel().bind("<Motion>", self._on_mouse_move, add="+")
        except tk.TclError:
            pass

    def _compute_vector(self, dx: float, dy: float):
        dist = math.hypot(dx, dy)
        max_r = self.outer_radius * 0.36
        if dist > 0:
            factor = min(dist / 240.0, 1.0)
            self.target_x = (dx / dist) * max_r * factor
            self.target_y = (dy / dist) * max_r * factor
        else:
            self.target_x, self.target_y = 0.0, 0.0

        focus_radius = self.outer_radius * 1.75
        self.target_focus = max(0.0, 1.0 - (dist / focus_radius)) if dist < focus_radius else 0.0

    def _on_mouse_move(self, event):
        try:
            root = self.winfo_toplevel()
            eye_x = self.winfo_x() + self.cx
            eye_y = self.winfo_y() + self.cy
            mx = event.x_root - root.winfo_rootx()
            my = event.y_root - root.winfo_rooty()
            self._compute_vector(mx - eye_x, my - eye_y)
        except tk.TclError:
            pass

    def _update_gaze(self):
        try:
            px, py = self.winfo_pointerx(), self.winfo_pointery()
            if px != -1 and py != -1:
                self._compute_vector(px - (self.winfo_rootx() + self.cx), py - (self.winfo_rooty() + self.cy))
        except tk.TclError:
            pass

        self.idle_phase += 0.04
        amp = 1.0 - (self.focus_level * 0.8)
        ox = math.cos(self.idle_phase) * 2.0 * amp
        oy = math.sin(self.idle_phase * 1.3) * 1.5 * amp

        self.look_x += ((self.target_x + ox) - self.look_x) * 0.18
        self.look_y += ((self.target_y + oy) - self.look_y) * 0.18
        self.focus_level += (self.target_focus - self.focus_level) * 0.16

        bloqueado_ahora = self.focus_level >= 0.75
        if bloqueado_ahora and not self._estaba_bloqueado:
            self.sfx.play("lock")
        self._estaba_bloqueado = bloqueado_ahora

    def _draw_segmented_ring(self, cx, cy, r, segs, gap, offset, w, col):
        step = 360.0 / segs
        bbox = (cx - r, cy - r, cx + r, cy + r)
        for i in range(segs):
            self.create_arc(bbox, start=(i * step + offset) % 360, extent=step - gap,
                            style=tk.ARC, outline=col, width=w, tags="eye")

    def _draw_hud(self, cx, cy, r_main, c):
        r_hud = r_main * 1.18
        bbox = (cx - r_hud, cy - r_hud, cx + r_hud, cy + r_hud)
        self.create_arc(bbox, start=105, extent=65, style=tk.ARC, outline="#1A1A24", width=2, tags="eye")
        self.create_arc(bbox, start=285, extent=65, style=tk.ARC, outline="#1A1A24", width=2, tags="eye")

        foc_ext = 65 * self.focus_level
        if foc_ext > 1:
            self.create_arc(bbox, start=170 - foc_ext, extent=foc_ext, style=tk.ARC,
                            outline=c["primary"], width=3, tags="eye")

        energy_ext = 20 + 45 * ((math.sin(self.pulse_phase) + 1) / 2)
        self.create_arc(bbox, start=285, extent=energy_ext, style=tk.ARC,
                        outline=c["secondary"], width=2, tags="eye")

        pad = 6
        f_hud = ("Consolas", 8, "bold")
        foc_pct = int(self.focus_level * 100)
        estado_txt = self.estado_led.upper()
        trk_txt = "TARGET LOCKED" if foc_pct >= 75 else f"SCS: {estado_txt}"

        self.create_text(pad, pad, anchor="nw", text=f"AUDIT: {self.agente.upper()}",
                         fill=c["primary"], font=f_hud, tags="eye")
        self.create_text(self.size - pad, pad, anchor="ne", text=f"FOC:{foc_pct:02d}%",
                         fill=c["primary"], font=f_hud, tags="eye")
        self.create_text(pad, self.size - pad, anchor="sw", text=trk_txt,
                         fill=c["primary"] if foc_pct >= 75 else NEUTROS["gris"],
                         font=f_hud, tags="eye")
        self.create_text(self.size - pad, self.size - pad, anchor="se", text="CERBERUS // SCS",
                         fill=NEUTROS["gris"], font=f_hud, tags="eye")

    def _tick(self):
        if not self._activo or not self.winfo_exists():
            return
        self.delete("eye")
        self._update_gaze()

        if self.blink_dir == 1:
            self.blink_progress += 0.24
            if self.blink_progress >= 1.0:
                self.blink_progress = 1.0
                self.colors = self._resolver_colores()
                self.blink_dir = -1
        elif self.blink_dir == -1:
            self.blink_progress = max(0.0, self.blink_progress - 0.18)
            if self.blink_progress == 0.0:
                self.blink_dir = 0

        c = self.colors
        ms_ritmo = _RITMO.get(self.estado_led, 900)
        speed = (900.0 / max(ms_ritmo, 120)) * (1.0 + self.focus_level * 0.7)

        self.angle_outer = (self.angle_outer + 1.5 * speed) % 360
        self.angle_inner = (self.angle_inner - 2.6 * speed) % 360
        self.pulse_phase += 0.12 * speed
        pulse = math.sin(self.pulse_phase)

        jx = random.randint(-4, 4) if self.glitch_frames > 0 else 0
        jy = random.randint(-2, 2) if self.glitch_frames > 0 else 0
        cx_j, cy_j = self.cx + jx, self.cy + jy
        r_main = self.outer_radius

        # 1. HUD y cavidad 3D
        self._draw_hud(cx_j, cy_j, r_main, c)
        self.create_oval(cx_j - r_main * 1.07, cy_j - r_main * 1.07,
                         cx_j + r_main * 1.07, cy_j + r_main * 1.07,
                         outline="#1A1A24", fill=NEUTROS["fondo"], width=2, tags="eye")
        self.create_oval(cx_j - r_main, cy_j - r_main, cx_j + r_main, cy_j + r_main,
                         outline=c["primary"], fill=c["scan"], width=2, tags="eye")

        # 2. Iris y pupila
        if self.blink_progress < 0.98:
            ox, oy = cx_j + self.look_x * 0.65, cy_j + self.look_y * 0.65
            px, py = cx_j + self.look_x, cy_j + self.look_y
            zoom = 1.0 - (self.focus_level * 0.25)

            self._draw_segmented_ring(ox, oy, r_main * 0.52 * zoom, 4, 22, self.angle_outer, 3, c["primary"])
            r_in = r_main * 0.34 * zoom

        if not self._activo or not self.winfo_exists():
            return
        self.delete("eye")
        self._update_gaze()

        if self.blink_dir == 1:
            self.blink_progress += 0.24
            if self.blink_progress >= 1.0:
                self.blink_progress = 1.0
                self.colors = self._resolver_colores()
                self.blink_dir = -1
        elif self.blink_dir == -1:
            self.blink_progress = max(0.0, self.blink_progress - 0.18)
            if self.blink_progress == 0.0:
                self.blink_dir = 0

        c = self.colors
        ms_ritmo = _RITMO.get(self.estado_led, 900)
        speed = (900.0 / max(ms_ritmo, 120)) * (1.0 + self.focus_level * 0.7)

        self.angle_outer = (self.angle_outer + 1.5 * speed) % 360
        self.angle_inner = (self.angle_inner - 2.6 * speed) % 360
        self.pulse_phase += 0.12 * speed
        pulse = math.sin(self.pulse_phase)

        jx = random.randint(-4, 4) if self.glitch_frames > 0 else 0
        jy = random.randint(-2, 2) if self.glitch_frames > 0 else 0
        cx_j, cy_j = self.cx + jx, self.cy + jy
        r_main = self.outer_radius

        # 1. HUD y cavidad 3D
        self._draw_hud(cx_j, cy_j, r_main, c)
        self.create_oval(cx_j - r_main * 1.07, cy_j - r_main * 1.07,
                         cx_j + r_main * 1.07, cy_j + r_main * 1.07,
                         outline="#1A1A24", fill=NEUTROS["fondo"], width=2, tags="eye")
        self.create_oval(cx_j - r_main, cy_j - r_main, cx_j + r_main, cy_j + r_main,
                         outline=c["primary"], fill=c["scan"], width=2, tags="eye")

        # 2. Iris y pupila
        if self.blink_progress < 0.98:
            ox, oy = cx_j + self.look_x * 0.65, cy_j + self.look_y * 0.65
            px, py = cx_j + self.look_x, cy_j + self.look_y
            zoom = 1.0 - (self.focus_level * 0.25)

            self._draw_segmented_ring(ox, oy, r_main * 0.52 * zoom, 4, 22, self.angle_outer, 3, c["primary"])
            r_in = r_main * 0.34 * zoom
            self._draw_segmented_ring(px, py, r_in, 6, 18, self.angle_inner, 2, c["secondary"])

            rp = (r_main * 0.14 * zoom) + (pulse * 2.0)
            self.create_oval(px - rp, py - rp, px + rp, py + rp,
                             fill=c["primary"], outline=c["core"], width=2, tags="eye")
            self.create_oval(px - 2, py - 2, px + 2, py + 2,
                             fill="#FFFFFF", outline="", tags="eye")

        # 3. Diafragma mecánico
        closure = max(self.blink_progress, self.focus_level * 0.42)
        if closure > 0.02:
            r_open = r_main * 0.96 * (1.0 - closure)
            twist = closure * 0.85
            for i in range(8):
                a1, a2 = (2 * math.pi * i) / 8, (2 * math.pi * (i + 1.35)) / 8
                p1x, p1y = cx_j + math.cos(a1) * r_main * 0.96, cy_j + math.sin(a1) * r_main * 0.96
                p2x, p2y = cx_j + math.cos(a2) * r_main * 0.96, cy_j + math.sin(a2) * r_main * 0.96
                tx, ty = cx_j + math.cos(a1 + twist) * r_open, cy_j + math.sin(a1 + twist) * r_open
                self.create_polygon(p1x, p1y, p2x, p2y, tx, ty,
                                    fill=NEUTROS["fondo"], outline=c["primary"], width=1, tags="eye")

        # 4. Reflejo de cristal 3D y glitch
        rg = r_main * 0.84
        self.create_arc((cx_j - rg, cy_j - rg, cx_j + rg, cy_j + rg),
                        start=112, extent=40, style=tk.ARC, outline="#38445A", width=3, tags="eye")
        if self.glitch_frames > 0:
            gx, gy = random.randint(-8, 8), random.randint(-4, 4)
            self.create_oval(self.cx - r_main + gx, self.cy - r_main + gy,
                             self.cx + r_main + gx, self.cy + r_main + gy,
                             outline=self.prev_color, width=2, tags="eye")
            self.glitch_frames -= 1
        self.after(25, self._tick)