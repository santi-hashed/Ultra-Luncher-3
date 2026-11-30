from datetime import datetime
import hashlib
import json
import os
import random
import subprocess
import threading
import time
from tkinter import filedialog, messagebox
import webbrowser
import customtkinter as ctk
from PIL import Image, ImageDraw

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

ARCHIVO_DB = "ultra_cuentas.json"
FONDO, PANEL, TARJETA, PERLA = "#09090b", "#121217", "#18181b", "#f8fafc"

TEMAS = {
    "⚡ Ultra Verde Neón": ("#4ade80", "#22c55e"),
    "🌊 Azul Profundo": ("#1e3a8a", "#172554"),
    "🔮 Morado Obsidiana": ("#a855f7", "#9333ea"),
    "💎 Azul Diamante": ("#38bdf8", "#0284c7"),
    "🌸 Rosa Cyberpunk": ("#ec4899", "#db2777"),
}

TIENDA_GRATIS = (
    {"nombre": "Fortnite (Gratis)", "tienda": "Epic Games", "url": "https://epicgames.com"},
    {"nombre": "Counter-Strike 2", "tienda": "Steam", "url": "https://steampowered.com"},
    {"nombre": "Goodies Pack Gratis", "tienda": "GOG", "url": "https://gog.com"},
    {"nombre": "Overwatch 2", "tienda": "Battle.net", "url": "https://blizzard.com"},
)

PLATAFORMAS = {
    "Steam": (r"C:\Program Files (x86)\Steam\steam.exe", "https://steampowered.com"),
    "Epic Games": (r"C:\Program Files (x86)\Epic Games\Launcher\Portal\Binaries\Win32\EpicGamesLauncher.exe", "https://epicgames.com"),
    "GOG Galaxy": (r"C:\Program Files (x86)\GOG Galaxy\GalaxyClient.exe", "https://gog.com"),
    "Battle.net": (r"C:\Program Files (x86)\Battle.net\Battle.net Launcher.exe", "https://battle.net"),
}


def crear_logo_propio():
  if not os.path.exists("ultra_logo.png"):
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, 120, 120), radius=28, fill="#1e3a8a", outline="#4ade80", width=5)
    d.polygon([(64, 22), (104, 64), (64, 106), (24, 64)], fill="#121217", outline="#38bdf8")
    d.polygon([(58, 34), (78, 34), (66, 60), (82, 60), (52, 96), (62, 66), (46, 66)], fill="#4ade80")
    img.save("ultra_logo.png")
  return "ultra_logo.png"


class UltraLauncher(ctk.CTk):

  def __init__(self):
    super().__init__()
    self.title("ULTRA LAUNCHER")
    self.geometry("1260x710")
    self.configure(fg_color=FONDO)
    self.logo_path = crear_logo_propio()
    self.usuarios = self.cargar_db()
    self.usuario = None
    self.vista = "📚 Biblioteca"
    self.tema = "⚡ Ultra Verde Neón"
    self.pantalla_login()

  def cargar_db(self):
    if os.path.exists(ARCHIVO_DB):
      try:
        with open(ARCHIVO_DB, "r", encoding="utf-8") as f:
          return json.load(f)
      except Exception:
        return {}
    return {}

  def guardar_db(self):
    with open(ARCHIVO_DB, "w", encoding="utf-8") as f:
      json.dump(self.usuarios, f, indent=4, ensure_ascii=False)

  def hash_clave(self, txt):
    return hashlib.sha256(txt.encode("utf-8")).hexdigest()

  def limpiar(self):
    for w in self.winfo_children():
      w.destroy()

  def colores(self):
    return TEMAS.get(self.tema, ("#4ade80", "#22c55e"))

  def img_logo(self, tam):
    pil = Image.open(self.logo_path).resize((tam, tam))
    return ctk.CTkImage(light_image=pil, dark_image=pil, size=(tam, tam))

  def preparar_user(self, u):
    d = self.usuarios.get(u, {})
    d.setdefault("juegos", [])
    d.setdefault("amigos", [])
    d.setdefault("estado", "● En línea")
    d.setdefault("chats", {})
    d.setdefault("tema", "⚡ Ultra Verde Neón")
    d.setdefault("avatar", "")
    d.setdefault("fondo", "")
    for j in d.get("juegos", []):
      j.setdefault("minutos", 0)
      j.setdefault("favorito", False)
      j.setdefault("categoria", "Local")

  def datos_nivel(self, u):
    d = self.usuarios.get(u, {})
    juegos, amigos = d.get("juegos", []), d.get("amigos", [])
    mins = sum(j.get("minutos", 0) for j in juegos)
    xp = len(juegos) * 50 + len(amigos) * 40 + mins * 2
    nv = (xp // 150) + 1
    prog = (xp % 150) / 150.0
    meds = []
    if len(juegos) >= 1:
      meds.append("🎮")
    if len(amigos) >= 1:
      meds.append("🤝")
    if mins >= 60:
      meds.append("⏱")
    return nv, xp, prog, mins, " ".join(meds)

  def pantalla_login(self):
    self.limpiar()
    c1, c2 = self.colores()
    card = ctk.CTkFrame(self, width=380, height=495, corner_radius=16, fg_color=PANEL, border_width=1, border_color="#27272a")
    card.place(relx=0.5, rely=0.5, anchor="center")
    card.pack_propagate(False)

    ctk.CTkLabel(card, image=self.img_logo(64), text="").pack(pady=(24, 6))
    ctk.CTkLabel(card, text="ULTRA LAUNCHER", font=("Segoe UI", 24, "bold"), text_color=PERLA).pack()
    ctk.CTkLabel(card, text="Steam • Epic • GOG • Battle.net • Local", font=("Segoe UI", 11), text_color=c1).pack(pady=(0, 18))

    self.in_user = ctk.CTkEntry(card, placeholder_text="Usuario", width=280, height=40, fg_color=TARJETA)
    self.in_user.pack(pady=6)
    self.in_pass = ctk.CTkEntry(card, placeholder_text="Contraseña", show="•", width=280, height=40, fg_color=TARJETA)
    self.in_pass.pack(pady=6)

    ctk.CTkButton(card, text="Iniciar Sesión", width=280, height=42, font=("Segoe UI", 14, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=self.login).pack(pady=(14, 8))
    ctk.CTkButton(card, text="Crear Cuenta Nueva", width=280, height=36, fg_color="transparent", border_width=1, border_color="#3f3f46", text_color=PERLA, command=self.registro).pack(pady=4)
    ctk.CTkButton(card, text="🔑 Migrar / Recuperar por Hash", width=280, height=32, font=("Segoe UI", 11), fg_color="transparent", text_color=c1, hover_color=TARJETA, command=self.modal_migracion).pack(pady=(6, 0))

  def login(self):
    u, p = self.in_user.get().strip(), self.in_pass.get().strip()
    if u not in self.usuarios or self.usuarios.get(u, {}).get("clave") != self.hash_clave(p):
      messagebox.showerror("Error", "Usuario o contraseña incorrectos.")
      return
    self.preparar_user(u)
    self.guardar_db()
    self.usuario = u
    self.tema = self.usuarios.get(u, {}).get("tema", "⚡ Ultra Verde Neón")
    self.pantalla_principal()

  def registro(self):
    u, p = self.in_user.get().strip(), self.in_pass.get().strip()
    if len(u) < 3 or len(p) < 4:
      messagebox.showwarning("Aviso", "Usuario mínimo 3 letras y contraseña 4.")
      return
    if u in self.usuarios:
      messagebox.showerror("Error", "Ese usuario ya existe.")
      return
    self.usuarios[u] = {"clave": self.hash_clave(p), "juegos": [], "amigos": [], "estado": "● En línea", "chats": {}, "tema": "⚡ Ultra Verde Neón", "avatar": "", "fondo": ""}
    self.guardar_db()
    self.usuario = u
    self.pantalla_principal()

  def pantalla_principal(self):
    self.limpiar()
    c1, c2 = self.colores()
    datos = self.usuarios.get(self.usuario, {})

    side = ctk.CTkFrame(self, width=255, corner_radius=0, fg_color=PANEL)
    side.pack(side="left", fill="y")
    side.pack_propagate(False)

    brand = ctk.CTkFrame(side, fg_color="transparent")
    brand.pack(fill="x", padx=16, pady=(16, 8))
    ctk.CTkLabel(brand, image=self.img_logo(32), text="").pack(side="left", padx=(0, 8))
    ctk.CTkLabel(brand, text="ULTRA LAUNCHER", font=("Segoe UI", 16, "bold"), text_color=PERLA).pack(side="left")

    p_box = ctk.CTkFrame(side, fg_color=TARJETA, corner_radius=10)
    p_box.pack(fill="x", padx=15, pady=(2, 10))
    av = datos.get("avatar", "")
    if av and os.path.exists(av):
      pil = Image.open(av).resize((46, 46))
      ctk_av = ctk.CTkImage(light_image=pil, dark_image=pil, size=(46, 46))
      ctk.CTkButton(p_box, image=ctk_av, text="", width=46, height=46, fg_color="transparent", command=self.cambiar_avatar).pack(pady=(6, 2))
    else:
      ctk.CTkButton(p_box, text="📷 Foto", height=20, font=("Segoe UI", 10), fg_color="#27272a", hover_color=c1, command=self.cambiar_avatar).pack(pady=(6, 2))

    nv, xp, prog, mins, meds = self.datos_nivel(self.usuario)
    top_p = ctk.CTkFrame(p_box, fg_color="transparent")
    top_p.pack(fill="x", padx=12, pady=2)
    ctk.CTkLabel(top_p, text=f"👤 {self.usuario}", font=("Segoe UI", 13, "bold"), text_color=PERLA).pack(side="left")
    ctk.CTkLabel(top_p, text=f"NV.{nv}", font=("Segoe UI", 11, "bold"), text_color=c1).pack(side="right")

    bar = ctk.CTkProgressBar(p_box, height=5, progress_color=c1)
    bar.pack(fill="x", padx=12, pady=3)
    bar.set(prog)
    ctk.CTkLabel(p_box, text=f"XP: {xp} • {mins}m • {meds}", font=("Segoe UI", 9), text_color="#a1a1aa").pack(anchor="w", padx=12)

    c_est = ctk.CTkOptionMenu(p_box, values=("● En línea", "🌙 Ausente", "⛔ Ocupado", "🎮 Jugando"), height=24, font=("Segoe UI", 10), fg_color="#27272a", command=self.set_estado)
    c_est.set(datos.get("estado", "● En línea"))
    c_est.pack(fill="x", padx=10, pady=6)

    for sec in ("📚 Biblioteca", "🎁 Tienda Gratis", "🕹 Jueguitos Locales", "🌐 Plataformas PC"):
      act = self.vista == sec
      ctk.CTkButton(side, text=f"  {sec}", anchor="w", height=30, font=("Segoe UI", 12, "bold" if act else "normal"), fg_color=TARJETA if act else "transparent", text_color=c1 if act else PERLA, command=lambda s=sec: self.set_vista(s)).pack(fill="x", padx=14, pady=1)

    ctk.CTkButton(side, text="+ Añadir Juego Local", height=34, font=("Segoe UI", 12, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=self.modal_agregar).pack(fill="x", padx=15, pady=(10, 6))
    c_tema = ctk.CTkOptionMenu(side, values=tuple(TEMAS.keys()), height=26, font=("Segoe UI", 10), fg_color=TARJETA, button_color=c1, command=self.set_tema)
    c_tema.set(self.tema)
    c_tema.pack(fill="x", padx=15, pady=(0, 4))
    ctk.CTkButton(side, text="🖼 Fondo Custom", height=24, font=("Segoe UI", 10), fg_color=TARJETA, hover_color=c1, command=self.cambiar_fondo).pack(fill="x", padx=15)

    ctk.CTkButton(side, text="🔄 Cambiar Cuenta", height=28, fg_color="#1e3a8a", hover_color="#172554", font=("Segoe UI", 11, "bold"), command=self.modal_cambiar_cuenta).pack(side="bottom", fill="x", padx=15, pady=(0, 5))
    if __name__ == "__main__":
  UltraLauncher().mainloop()

