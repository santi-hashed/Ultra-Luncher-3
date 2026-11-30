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
        self.area_central = ctk.CTkScrollableFrame(self.centro, fg_color="transparent")
    self.area_central.pack(fill="both", expand=True, padx=22, pady=20)
    self.dibujar_centro()
     ctk.CTkButton(ca, text="✕", width=26, height=28, fg_color="transparent", hover_color="#dc2626", command=lambda x=a: self.del_amigo(x)).pack(side="right", padx=4)
        self.area_central = ctk.CTkScrollableFrame(self.centro, fg_color="transparent")
    self.area_central.pack(fill="both", expand=True, padx=22, pady=20)
    self.dibujar_centro()

  def set_estado(self, v):
    self.usuarios.get(self.usuario, {})["estado"] = v
    self.guardar_db()

  def set_vista(self, s):
    self.vista = s
    self.pantalla_principal()

  def set_tema(self, t):
    self.tema = t
    self.usuarios.get(self.usuario, {})["tema"] = t
    self.guardar_db()
    self.pantalla_principal()

  def logout(self):
    self.usuario = None
    self.pantalla_login()

  def dibujar_centro(self):
    for w in self.area_central.winfo_children():
      w.destroy()
    c1, c2 = self.colores()

    if self.vista == "📚 Biblioteca":
      todos = self.usuarios.get(self.usuario, {}).get("juegos", [])
      todos.sort(key=lambda x: not x.get("favorito", False))
      ctk.CTkLabel(self.area_central, text=f"📚 Mi Biblioteca ({len(todos)})", font=("Segoe UI", 22, "bold"), text_color=PERLA).pack(anchor="w", pady=(0, 14))
      for j in todos:
        card = ctk.CTkFrame(self.area_central, fg_color=TARJETA, corner_radius=10)
        card.pack(fill="x", pady=5)
        fav = j.get("favorito", False)
        ctk.CTkButton(card, text="⭐" if fav else "☆", width=32, fg_color="transparent", text_color="#fbbf24" if fav else "#71717a", command=lambda x=j: self.toggle_fav(x)).pack(side="left", padx=(10, 4), pady=10)
        inf = ctk.CTkFrame(card, fg_color="transparent")
        inf.pack(side="left", fill="both", expand=True, padx=4, pady=8)
        ctk.CTkLabel(inf, text=j.get("nombre", ""), font=("Segoe UI", 15, "bold"), text_color=PERLA).pack(anchor="w")
        ctk.CTkLabel(inf, text=f"🏷 {j.get('categoria', 'Local')} • ⏱ {j.get('minutos', 0)} min", font=("Segoe UI", 11), text_color=c1).pack(anchor="w")
        ctk.CTkButton(card, text="🗑", width=36, height=32, fg_color="#27272a", hover_color="#dc2626", command=lambda x=j: self.del_juego(x)).pack(side="right", padx=(4, 12))
        ctk.CTkButton(card, text="🎁", width=36, height=32, fg_color="#27272a", hover_color=c1, command=lambda x=j: self.modal_compartir(x)).pack(side="right", padx=4)
        ctk.CTkButton(card, text="▶ JUGAR", width=100, height=32, font=("Segoe UI", 12, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=lambda x=j: self.jugar(x)).pack(side="right", padx=4)

    elif self.vista == "🎁 Tienda Gratis":
      ctk.CTkLabel(self.area_central, text="🎁 Juegos Gratis de la Semana", font=("Segoe UI", 22, "bold"), text_color=PERLA).pack(anchor="w", pady=(0, 14))
      for it in TIENDA_GRATIS:
        card = ctk.CTkFrame(self.area_central, fg_color=TARJETA, corner_radius=10)
        card.pack(fill="x", pady=6)
        ctk.CTkLabel(card, text=f"{it.get('nombre')}  •  {it.get('tienda')}", font=("Segoe UI", 15, "bold"), text_color=PERLA).pack(side="left", padx=16, pady=14)
        ctk.CTkButton(card, text="🌐 Web", width=70, height=32, fg_color="#27272a", command=lambda u=it.get("url"): webbrowser.open(u)).pack(side="right", padx=(4, 14))
        ctk.CTkButton(card, text="+ Reclamar", width=110, height=32, font=("Segoe UI", 12, "bold"), fg_color=c1, text_color="#09090b", command=lambda x=it: self.reclamar_gratis(x)).pack(side="right", padx=4)

    elif self.vista == "🕹 Jueguitos Locales":
      ctk.CTkLabel(self.area_central, text="🕹 Ultra Arcade • Jueguitos Locales", font=("Segoe UI", 22, "bold"), text_color=PERLA).pack(anchor="w", pady=(0, 14))
      c1_box = ctk.CTkFrame(self.area_central, fg_color=TARJETA, corner_radius=10)
      c1_box.pack(fill="x", pady=6)
      ctk.CTkLabel(c1_box, text="🐍 Ultra Snake Neón", font=("Segoe UI", 15, "bold"), text_color=PERLA).pack(side="left", padx=16, pady=14)
      ctk.CTkButton(c1_box, text="▶ Jugar", width=110, height=34, font=("Segoe UI", 12, "bold"), fg_color=c1, text_color="#09090b", command=self.jugar_snake).pack(side="right", padx=16)
      c2_box = ctk.CTkFrame(self.area_central, fg_color=TARJETA, corner_radius=10)
      c2_box.pack(fill="x", pady=6)
      ctk.CTkLabel(c2_box, text="🔐 Hack the Code (PIN 1 - 50)", font=("Segoe UI", 15, "bold"), text_color=PERLA).pack(side="left", padx=16, pady=14)
      ctk.CTkButton(c2_box, text="▶ Jugar", width=110, height=34, font=("Segoe UI", 12, "bold"), fg_color=c1, text_color="#09090b", command=self.jugar_hack).pack(side="right", padx=16)

    elif self.vista == "🌐 Plataformas PC":
      ctk.CTkLabel(self.area_central, text="🌐 Steam, Epic, GOG y Battle.net", font=("Segoe UI", 22, "bold"), text_color=PERLA).pack(anchor="w", pady=(0, 14))
      for plat, dp in PLATAFORMAS.items():
        rp, up = dp
        inst = os.path.exists(rp)
        card = ctk.CTkFrame(self.area_central, fg_color=TARJETA, corner_radius=10)
        card.pack(fill="x", pady=6)
        ctk.CTkLabel(card, text=f"{plat}  •  {'✅ Instalado' if inst else '🌐 Web Oficial'}", font=("Segoe UI", 15, "bold"), text_color=PERLA).pack(side="left", padx=16, pady=14)
        ctk.CTkButton(card, text="Abrir", width=100, height=32, font=("Segoe UI", 12, "bold"), fg_color=c1 if inst else "#1e3a8a", text_color="#09090b" if inst else PERLA, command=lambda r=rp, u=up: subprocess.Popen(r) if os.path.exists(r) else webbrowser.open(u)).pack(side="right", padx=16)

  def reclamar_gratis(self, it):
    juegos = self.usuarios.get(self.usuario, {}).setdefault("juegos", [])
    if not any(j.get("nombre") == it.get("nombre") for j in juegos):
      juegos.append({"nombre": it.get("nombre"), "ruta": it.get("url"), "categoria": it.get("tienda"), "minutos": 0, "favorito": False})
      self.guardar_db()
      messagebox.showinfo("¡Listo!", f"'{it.get('nombre')}' añadido a tu biblioteca.")

  def jugar_snake(self):
    win = ctk.CTkToplevel(self)
    win.title("Ultra Snake")
    win.geometry("420x440")
    win.configure(fg_color=PANEL)
    win.grab_set()
    cv = ctk.CTkCanvas(win, width=400, height=400, bg="#09090b", highlightthickness=0)
    cv.pack(pady=10)
    snk, d, com = [(200, 200), (180, 200)], "Right", (100, 100)

    def tecla(ev):
      nonlocal d
      if ev.keysym in ("Up", "Down", "Left", "Right"):
        d = ev.keysym

    win.bind("<Key>", tecla)

    def loop():
      nonlocal com
      if not win.winfo_exists():
        return
      x, y = snk
      if d == "Up":
        y -= 20
      elif d == "Down":
        y += 20
      elif d == "Left":
        x -= 20
      elif d == "Right":
        x += 20
      nv = (x % 400, y % 400)
      if nv in snk:
        cv.create_text(200, 200, text="GAME OVER", fill="#ef4444", font=("Segoe UI", 24, "bold"))
        return
      snk.insert(0, nv)
      if nv == com:
        com = (random.randrange(0, 20) * 20, random.randrange(0, 20) * 20)
      else:
        snk.pop()
      cv.delete("all")
      cv.create_oval(com, com, com + 18, com + 18, fill="#ec4899")
      for sx, sy in snk:
        cv.create_rectangle(sx, sy, sx + 18, sy + 18, fill="#4ade80")
      win.after(110, loop)

    loop()

  def jugar_hack(self):
    sec = random.randint(1, 50)
    mod = ctk.CTkToplevel(self)
    mod.title("Hack the Code")
    mod.geometry("340x210")
    mod.configure(fg_color=PANEL)
    mod.grab_set()
    lbl = ctk.CTkLabel(mod, text="Adivina el PIN (1 - 50):", font=("Segoe UI", 14, "bold"))
    lbl.pack(pady=(20, 8))
    ent = ctk.CTkEntry(mod, width=150, justify="center")
    ent.pack(pady=6)

    def probar():
      if ent.get().isdigit():
        n = int(ent.get())
        lbl.configure(text=f"🎉 ¡ERA {sec}!" if n == sec else ("⬆ Más alto" if n < sec else "⬇ Más bajo"))

    ctk.CTkButton(mod, text="Probar", fg_color="#4ade80", text_color="#09090b", command=probar).pack(pady=10)

  def dibujar_amigos(self):
    for w in self.panel_amigos.winfo_children():
      w.destroy()
    c1, c2 = self.colores()
    amigos = self.usuarios.get(self.usuario, {}).get("amigos", [])
    ctk.CTkLabel(self.panel_amigos, text=f"👥 AMIGOS ({len(amigos)})", font=("Segoe UI", 13, "bold"), text_color="#a1a1aa").pack(anchor="w", padx=16, pady=(20, 10))
    row = ctk.CTkFrame(self.panel_amigos, fg_color="transparent")
    row.pack(fill="x", padx=14, pady=(0, 12))
    self.in_amigo = ctk.CTkEntry(row, placeholder_text="Amigo...", height=32, fg_color=TARJETA)
    self.in_amigo.pack(side="left", fill="x", expand=True, padx=(0, 6))
    ctk.CTkButton(row, text="+", width=34, height=32, font=("Segoe UI", 15, "bold"), fg_color=c1, text_color="#09090b", command=self.add_amigo).pack(side="right")
    sc = ctk.CTkScrollableFrame(self.panel_amigos, fg_color="transparent")
    sc.pack(fill="both", expand=True, padx=10)
    for a in amigos:
      if a in self.usuarios:
        da = self.usuarios.get(a, {})
        ca = ctk.CTkFrame(sc, fg_color=TARJETA, corner_radius=8)
        ca.pack(fill="x", pady=4)
        ia = ctk.CTkFrame(ca, fg_color="transparent")
        ia.pack(side="left", fill="both", expand=True, padx=10, pady=6)
        ctk.CTkLabel(ia, text=a, font=("Segoe UI", 13, "bold")).pack(anchor="w")
        ctk.CTkLabel(ia, text=f"{da.get('estado', '● En línea')} • {len(da.get('juegos', []))}j", font=("Segoe UI", 10), text_color="#a1a1aa").pack(anchor="w")
        ctk.CTkButton(ca, text="💬", width=28, height=28, fg_color="#27272a", hover_color=c1, command=lambda x=a: self.modal_chat(x)).pack(side="left", padx=2)
        ctk.CTkButton(ca, text="✕", width=26, height=28, fg_color="transparent", hover_color="#dc2626", command=lambda x=a: self.del_amigo(x)).pack(side="right", padx=4)

  def add_amigo(self):
    am = self.in_amigo.get().strip()
    if am and am != self.usuario and am in self.usuarios:
      mis = self.usuarios.get(self.usuario, {}).setdefault("amigos", [])
      if am not in mis:
        mis.append(am)
        self.usuarios.get(am, {}).setdefault("amigos", []).append(self.usuario)
        self.guardar_db()
        self.pantalla_principal()

  def del_amigo(self, am):
    if am in self.usuarios.get(self.usuario, {}).get("amigos", []):
if name == "main":
    UltraLauncher().mainloop()
