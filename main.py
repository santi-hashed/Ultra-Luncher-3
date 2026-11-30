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
from PIL import Image
from logo_ultra import asegurar_logo

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

ARCHIVO_DB = "ultra_cuentas.json"
FONDO, PANEL, TARJETA = "#09090b", "#121217", "#18181b"
BLANCO_PERLA = "#f8fafc"

TEMAS = {
    "⚡ Ultra Verde Neón": ("#4ade80", "#22c55e"),
    "🌊 Azul Profundo": ("#1e3a8a", "#172554"),
    "🔮 Morado Obsidiana": ("#a855f7", "#9333ea"),
    "💎 Azul Diamante": ("#38bdf8", "#0284c7"),
    "🌸 Rosa Cyberpunk": ("#ec4899", "#db2777"),
}

JUEGOS_GRATIS_SEMANA = [
    {"nombre": "Fortnite (Gratis)", "tienda": "Epic Games", "categoria": "Multijugador", "url": "https://epicgames.com", "tag": "GRATIS ESTA SEMANA"},
    {"nombre": "Counter-Strike 2", "tienda": "Steam", "categoria": "Acción", "url": "https://steampowered.com", "tag": "FREE TO PLAY"},
    {"nombre": "Cyberpunk 2077: Goodies Pack", "tienda": "GOG", "categoria": "Indie", "url": "https://gog.com", "tag": "REGALO SEMANAL"},
    {"nombre": "Overwatch 2", "tienda": "Battle.net", "categoria": "Multijugador", "url": "https://blizzard.com", "tag": "GRATIS"},
]

PLATAFORMAS_PC = {
    "Steam": (r"C:\Program Files (x86)\Steam\steam.exe", "https://steampowered.com"),
    "Epic Games": (r"C:\Program Files (x86)\Epic Games\Launcher\Portal\Binaries\Win32\EpicGamesLauncher.exe", "https://epicgames.com"),
    "GOG Galaxy": (r"C:\Program Files (x86)\GOG Galaxy\GalaxyClient.exe", "https://gog.com"),
    "Battle.net": (r"C:\Program Files (x86)\Battle.net\Battle.net Launcher.exe", "https://battle.net"),
}


class UltraLauncher(ctk.CTk):

  def __init__(self):
    super().__init__()
    self.title("ULTRA LAUNCHER • Ecosistema Gamer")
    self.geometry("1260x710")
    self.configure(fg_color=FONDO)
    self.ruta_logo = asegurar_logo()
    self.usuarios = self.cargar_db()
    self.usuario = None
    self.vista = "Biblioteca"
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
      meds.append("🎮 Gamer")
    if len(juegos) >= 5:
      meds.append("📚 Coleccionista")
    if len(amigos) >= 1:
      meds.append("🤝 Sociable")
    if mins >= 60:
      meds.append("⏱ Veterano")
    return nv, xp, prog, mins, meds

  def obtener_img_logo(self, tam):
    pil = Image.open(self.ruta_logo).resize((tam, tam))
    return ctk.CTkImage(light_image=pil, dark_image=pil, size=(tam, tam))

  def pantalla_login(self):
    self.limpiar()
    c1, c2 = self.colores()
    card = ctk.CTkFrame(self, width=380, height=495, corner_radius=16, fg_color=PANEL, border_width=1, border_color="#27272a")
    card.place(relx=0.5, rely=0.5, anchor="center")
    card.pack_propagate(False)

    ctk.CTkLabel(card, image=self.obtener_img_logo(64), text="").pack(pady=(24, 6))
    ctk.CTkLabel(card, text="ULTRA LAUNCHER", font=("Segoe UI", 24, "bold"), text_color=BLANCO_PERLA).pack()
    ctk.CTkLabel(card, text="Steam • Epic • GOG • Battle.net • Local", font=("Segoe UI", 11), text_color=c1).pack(pady=(0, 18))

    self.in_user = ctk.CTkEntry(card, placeholder_text="Usuario", width=280, height=40, fg_color=TARJETA)
    self.in_user.pack(pady=6)
    self.in_pass = ctk.CTkEntry(card, placeholder_text="Contraseña", show="•", width=280, height=40, fg_color=TARJETA)
    self.in_pass.pack(pady=6)

    ctk.CTkButton(card, text="Iniciar Sesión", width=280, height=42, font=("Segoe UI", 14, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=self.login).pack(pady=(14, 8))
    ctk.CTkButton(card, text="Crear Cuenta Nueva", width=280, height=36, fg_color="transparent", border_width=1, border_color="#3f3f46", text_color=BLANCO_PERLA, command=self.registro).pack(pady=4)
    ctk.CTkButton(card, text="🔑 Migrar / Recuperar cuenta por Hash", width=280, height=32, font=("Segoe UI", 11), fg_color="transparent", text_color=c1, hover_color=TARJETA, command=self.modal_migracion).pack(pady=(6, 0))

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
    ctk.CTkLabel(brand, image=self.obtener_img_logo(32), text="").pack(side="left", padx=(0, 8))
    ctk.CTkLabel(brand, text="ULTRA LAUNCHER", font=("Segoe UI", 16, "bold"), text_color=BLANCO_PERLA).pack(side="left")

    p_box = ctk.CTkFrame(side, fg_color=TARJETA, corner_radius=10)
    p_box.pack(fill="x", padx=15, pady=(2, 10))

    ruta_av = datos.get("avatar", "")
    if ruta_av and os.path.exists(ruta_av):
      img_pil = Image.open(ruta_av).resize((46, 46))
      ctk_av = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(46, 46))
      ctk.CTkButton(p_box, image=ctk_av, text="", width=46, height=46, fg_color="transparent", command=self.cambiar_avatar).pack(pady=(6, 2))
    else:
      ctk.CTkButton(p_box, text="📷 Foto", height=20, font=("Segoe UI", 10), fg_color="#27272a", hover_color=c1, command=self.cambiar_avatar).pack(pady=(6, 2))

    nv, xp, prog, mins, meds = self.datos_nivel(self.usuario)
    top_p = ctk.CTkFrame(p_box, fg_color="transparent")
    top_p.pack(fill="x", padx=12, pady=(2, 2))
    ctk.CTkLabel(top_p, text=f"👤 {self.usuario}", font=("Segoe UI", 13, "bold"), text_color=BLANCO_PERLA).pack(side="left")
    ctk.CTkLabel(top_p, text=f"NV.{nv}", font=("Segoe UI", 11, "bold"), text_color=c1).pack(side="right")

    bar = ctk.CTkProgressBar(p_box, height=5, progress_color=c1)
    bar.pack(fill="x", padx=12, pady=3)
    bar.set(prog)

    t_str = f"{mins}m" if mins < 60 else f"{round(mins / 60, 1)}h"
    ctk.CTkLabel(p_box, text=f"XP: {xp} • {t_str} • {' '.join(meds)}", font=("Segoe UI", 9), text_color="#a1a1aa").pack(anchor="w", padx=12)

    c_est = ctk.CTkOptionMenu(p_box, values=("● En línea", "🌙 Ausente", "⛔ Ocupado", "🎮 Jugando"), height=24, font=("Segoe UI", 10), fg_color="#27272a", command=self.set_estado)
    c_est.set(datos.get("estado", "● En línea"))
    c_est.pack(fill="x", padx=10, pady=6)

    ctk.CTkLabel(side, text="NAVEGACIÓN", font=("Segoe UI", 10, "bold"), text_color="#71717a").pack(anchor="w", padx=18, pady=(2, 2))
    for sec in ("📚 Biblioteca", "🎁 Tienda Gratis", "🕹 Jueguitos Locales", "🌐 Plataformas PC"):
      act = self.vista == sec
      ctk.CTkButton(side, text=f"  {sec}", anchor="w", height=30, font=("Segoe UI", 12, "bold" if act else "normal"), fg_color=TARJETA if act else "transparent", text_color=c1 if act else BLANCO_PERLA, command=lambda s=sec: self.set_vista(s)).pack(fill="x", padx=14, pady=1)

    ctk.CTkButton(side, text="+ Añadir Juego Local", height=34, font=("Segoe UI", 12, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=self.modal_agregar).pack(fill="x", padx=15, pady=(10, 8))

    c_tema = ctk.CTkOptionMenu(side, values=tuple(TEMAS.keys()), height=26, font=("Segoe UI", 10), fg_color=TARJETA, button_color=c1, command=self.set_tema)
    c_tema.set(self.tema)
    c_tema.pack(fill="x", padx=15, pady=(0, 4))

    ctk.CTkButton(side, text="🖼 Fondo Custom", height=24, font=("Segoe UI", 10), fg_color=TARJETA, hover_color=c1, command=self.cambiar_fondo).pack(fill="x", padx=15)

    ctk.CTkButton(side, text="🔄 Cambiar Cuenta", height=28, fg_color="#1e3a8a", hover_color="#172554", font=("Segoe UI", 11, "bold"), command=self.modal_cambiar_cuenta).pack(side="bottom", fill="x", padx=15, pady=(0, 5))
    ctk.CTkButton(side, text="Cerrar Sesión", height=28, fg_color=TARJETA, hover_color="#dc2626", font=("Segoe UI", 11), command=self.logout).pack(side="bottom", fill="x", padx=15, pady=(0, 10))

    self.panel_amigos = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=PANEL)
    self.panel_amigos.pack(side="right", fill="y")
    self.panel_amigos.pack_propagate(False)
    self.dibujar_amigos()

    self.centro = ctk.CTkFrame(self, fg_color="transparent")
    self.centro.pack(side="left", fill="both", expand=True)

    ruta_bg = datos.get("fondo", "")
    if ruta_bg and os.path.exists(ruta_bg):
      bg_pil = Image.open(ruta_bg).resize((960, 720))
      ctk_bg = ctk.CTkImage(light_image=bg_pil, dark_image=bg_pil, size=(960, 720))
      ctk.CTkLabel(self.centro, image=ctk_bg, text="").place(x=0, y=0, relwidth=1, relheight=1)

    self.area_central = ctk.CTkScrollableFrame(self.centro, fg_color="transparent")
    self.area_central.pack(fill="both", expand=True, padx=22, pady=20)
    self.dibujar_contenido_central()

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

  def dibujar_contenido_central(self):
    for w in self.area_central.winfo_children():
      w.destroy()
    c1, c2 = self.colores()

    if self.vista == "📚 Biblioteca":
      todos = self.usuarios.get(self.usuario, {}).get("juegos", [])
      todos.sort(key=lambda x: not x.get("favorito", False))
      ctk.CTkLabel(self.area_central, text=f"📚 Mi Biblioteca Unificada ({len(todos)})", font=("Segoe UI", 22, "bold"), text_color=BLANCO_PERLA).pack(anchor="w", pady=(0, 14))
      if not todos:
        ctk.CTkLabel(self.area_central, text="Tu biblioteca está vacía. Agrega un .exe local o reclama juegos en la Tienda Gratis.", text_color="#a1a1aa").pack(pady=60)
        return
      for j in todos:
        card = ctk.CTkFrame(self.area_central, fg_color=TARJETA, corner_radius=10)
        card.pack(fill="x", pady=5)
        fav = j.get("favorito", False)
        ctk.CTkButton(card, text="⭐" if fav else "☆", width=32, fg_color="transparent", text_color="#fbbf24" if fav else "#71717a", command=lambda x=j: self.toggle_fav(x)).pack(side="left", padx=(10, 4), pady=10)
        inf = ctk.CTkFrame(card, fg_color="transparent")
        inf.pack(side="left", fill="both", expand=True, padx=4, pady=8)
        ctk.CTkLabel(inf, text=j.get("nombre", ""), font=("Segoe UI", 15, "bold"), text_color=BLANCO_PERLA).pack(anchor="w")
        ctk.CTkLabel(inf, text=f"🏷 {j.get('categoria', 'Local')} • ⏱ {j.get('minutos', 0)} min", font=("Segoe UI", 11), text_color=c1).pack(anchor="w")
        ctk.CTkButton(card, text="🗑", width=36, height=32, fg_color="#27272a", hover_color="#dc2626", command=lambda x=j: self.del_juego(x)).pack(side="right", padx=(4, 12))
        ctk.CTkButton(card, text="🎁", width=36, height=32, fg_color="#27272a", hover_color=c1, command=lambda x=j: self.modal_compartir_juego(x)).pack(side="right", padx=4)
        ctk.CTkButton(card, text="▶ JUGAR", width=100, height=32, font=("Segoe UI", 12, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=lambda x=j: self.jugar(x)).pack(side="right", padx=4)

    elif self.vista == "🎁 Tienda Gratis":
      ctk.CTkLabel(self.area_central, text="🎁 Juegos Gratis de la Semana", font=("Segoe UI", 22, "bold"), text_color=BLANCO_PERLA).pack(anchor="w", pady=(0, 4))
      ctk.CTkLabel(self.area_central, text="Reclama títulos gratuitos de Epic, Steam, GOG y Battle.net directo a tu biblioteca", font=("Segoe UI", 12), text_color="#a1a1aa").pack(anchor="w", pady=(0, 14))
      for item in JUEGOS_GRATIS_SEMANA:
        card = ctk.CTkFrame(self.area_central, fg_color=TARJETA, corner_radius=10, border_width=1, border_color="#27272a")
        card.pack(fill="x", pady=6)
        inf = ctk.CTkFrame(card, fg_color="transparent")
        inf.pack(side="left", fill="both", expand=True, padx=16, pady=12)
        ctk.CTkLabel(inf, text=f"{item.get('nombre')}  [{item.get('tag')}]", font=("Segoe UI", 15, "bold"), text_color=BLANCO_PERLA).pack(anchor="w")
        ctk.CTkLabel(inf, text=f"Tienda Oficial: {item.get('tienda')} • Género: {item.get('categoria')}", font=("Segoe UI", 11), text_color=c1).pack(anchor="w")
        ctk.CTkButton(card, text="🌐 Web", width=70, height=32, fg_color="#27272a", command=lambda u=item.get("url"): webbrowser.open(u)).pack(side="right", padx=(4, 14))
        ctk.CTkButton(card, text="+ Reclamar Gratis", width=130, height=32, font=("Segoe UI", 12, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=lambda it=item: self.reclamar_gratis(it)).pack(side="right", padx=4)

    elif self.vista == "🕹 Jueguitos Locales":
      ctk.CTkLabel(self.area_central, text="🕹 Ultra Arcade • Jueguitos Locales Integrados", font=("Segoe UI", 22, "bold"), text_color=BLANCO_PERLA).pack(anchor="w", pady=(0, 14))
      c_snake = ctk.CTkFrame(self.area_central, fg_color=TARJETA, corner_radius=10)
      c_snake.pack(fill="x", pady=6)
      ctk.CTkLabel(c_snake, text="🐍 Ultra Snake Neón (Mini-juego nativo instantáneo)", font=("Segoe UI", 15, "bold"), text_color=BLANCO_PERLA).pack(side="left", padx=16, pady=14)
      ctk.CTkButton(c_snake, text="▶ Jugar Ahora", width=120, height=34, font=("Segoe UI", 12, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=self.jugar_snake).pack(side="right", padx=16)

      c_num = ctk.CTkFrame(self.area_central, fg_color=TARJETA, corner_radius=10)
      c_num.pack(fill="x", pady=6)
      ctk.CTkLabel(c_num, text="🔐 Hack the Code (Adivina el PIN secreto de 1 a 50)", font=("Segoe UI", 15, "bold"), text_color=BLANCO_PERLA).pack(side="left", padx=16, pady=14)
      ctk.CTkButton(c_num, text="▶ Jugar Ahora", width=120, height=34, font=("Segoe UI", 12, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=self.jugar_hack).pack(side="right", padx=16)

    elif self.vista == "🌐 Plataformas PC":
      ctk.CTkLabel(self.area_central, text="🌐 Steam, Epic, GOG y Battle.net", font=("Segoe UI", 22, "bold"), text_color=BLANCO_PERLA).pack(anchor="w", pady=(0, 14))
      for plat, datos_p in PLATAFORMAS_PC.items():
        ruta_p, url_p = datos_p
        instalado = os.path.exists(ruta_p)
        card = ctk.CTkFrame(self.area_central, fg_color=TARJETA, corner_radius=10)
        card.pack(fill="x", pady=6)
        estado_txt = "✅ Detectado en PC" if instalado else "🌐 Abrir Web"
        ctk.CTkLabel(card, text=f"{plat}  •  {estado_txt}", font=("Segoe UI", 15, "bold"), text_color=BLANCO_PERLA).pack(side="left", padx=16, pady=14)
        ctk.CTkButton(card, text="Abrir", width=100, height=32, font=("Segoe UI", 12, "bold"), fg_color=c1 if instalado else "#1e3a8a", text_color="#09090b" if instalado else BLANCO_PERLA, command=lambda r=ruta_p, u=url_p: subprocess.Popen(r) if os.path.exists(r) else webbrowser.open(u)).pack(side="right", padx=16)

  def reclamar_gratis(self, item):
    juegos = self.usuarios.get(self.usuario, {}).setdefault("juegos", [])
    if any(j.get("nombre") == item.get("nombre") for j in juegos):
      messagebox.showinfo("Ya reclamado", "Este juego gratuito ya está en tu biblioteca.")
      return
    juegos.append({"nombre": item.get("nombre"), "ruta": item.get("url"), "categoria": item.get("tienda"), "minutos": 0, "favorito": False})
    self.guardar_db()
    messagebox.showinfo("¡Reclamado!", f"'{item.get('nombre')}' añadido a tu biblioteca.")

  def jugar_snake(self):
    win = ctk.CTkToplevel(self)
    win.title("Ultra Snake Neón")
    win.geometry("420x440")
    win.configure(fg_color=PANEL)
    win.grab_set()
    canvas = ctk.CTkCanvas(win, width=400, height=400, bg="#09090b", highlightthickness=0)
    canvas.pack(pady=10)
    serpiente, direccion, comida = [(200, 200), (180, 200)], "Right", (100, 100)

    def tecla(ev):
      nonlocal direccion
      if ev.keysym in ("Up", "Down", "Left", "Right"):
        direccion = ev.keysym

    win.bind("<Key>", tecla)

    def ciclo():
      nonlocal comida
      if not win.winfo_exists():
        return
      x, y = serpiente[0]
      if direccion == "Up":
        y -= 20
      elif direccion == "Down":
        y += 20
      elif direccion == "Left":
        x -= 20
      elif direccion == "Right":
        x += 20
      nueva = (x % 400, y % 400)
      if nueva in serpiente:
        canvas.create_text(200, 200, text="GAME OVER", fill="#ef4444", font=("Segoe UI", 24, "bold"))
        return
      serpiente.insert(0, nueva)
      if nueva == comida:
        comida = (random.randrange(0, 20) * 20, random.randrange(0, 20) * 20)
      else:
        serpiente.pop()
      canvas.delete("all")
      canvas.create_oval(comida[0], comida[1], comida[0] + 18, comida[1] + 18, fill="#ec4899")
      for sx, sy in serpiente:
        canvas.create_rectangle(sx, sy, sx + 18, sy + 18, fill="#4ade80")
      win.after(110, ciclo)

    ciclo()

  def jugar_hack(self):
    secreto = random.randint(1, 50)
    mod = ctk.CTkToplevel(self)
    mod.title("Hack the Code")
    mod.geometry("340x220")
    mod.configure(fg_color=PANEL)
    mod.grab_set()
    lbl = ctk.CTkLabel(mod, text="Adivina el PIN secreto (1 - 50):", font=("Segoe UI", 14, "bold"))
    lbl.pack(pady=(22, 10))
    ent = ctk.CTkEntry(mod, width=160, justify="center")
    ent.pack(pady=6)

def probar():
      try:
        n = int(ent.get())
        if n == secreto:
          lbl.configure(text=f"🎉 ¡HACKEADO! Era {secreto}", text_color="#4ade80")
        elif n < secreto:
          lbl.configure(text="⬆ Más alto...", text_color="#38bdf8")
        else:
          lbl.configure(text="⬇ Más bajo...", text_color="#ec4899")
      except ValueError:
        pass
          
    ctk.CTkButton(mod, text="Probar PIN", fg_color="#4ade80", text_color="#09090b", command=probar).pack(pady=12)
      
def dibujar_amigos(self):
    for w in self.panel_amigos.winfo_children():
      w.destroy()
    c1, c2 = self.colores()
    amigos = self.usuarios.get(self.usuario, {}).get("amigos", [])
    ctk.CTkLabel(self.panel_amigos, text=f"👥 AMIGOS ({len(amigos)})", font=("Segoe UI", 13, "bold"), text_color="#a1a1aa").pack(anchor="w", padx=16, pady=(20, 10))
    row_a = ctk.CTkFrame(self.panel_amigos, fg_color="transparent")
    row_a.pack(fill="x", padx=14, pady=(0, 12))
    self.in_amigo = ctk.CTkEntry(row_a, placeholder_text="Usuario amigo...", height=32, fg_color=TARJETA)
    self.in_amigo.pack(side="left", fill="x", expand=True, padx=(0, 6))
    ctk.CTkButton(row_a, text="+", width=34, height=32, font=("Segoe UI", 15, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=self.add_amigo).pack(side="right")
    scroll_a = ctk.CTkScrollableFrame(self.panel_amigos, fg_color="transparent")
    scroll_a.pack(fill="both", expand=True, padx=10)
    for a in amigos:
      if a not in self.usuarios:
        continue
      da = self.usuarios.get(a, {})
      ca = ctk.CTkFrame(scroll_a, fg_color=TARJETA, corner_radius=8)
      ca.pack(fill="x", pady=4)
      ia = ctk.CTkFrame(ca, fg_color="transparent")
      ia.pack(side="left", fill="both", expand=True, padx=10, pady=6)
      ctk.CTkLabel(ia, text=a, font=("Segoe UI", 13, "bold")).pack(anchor="w")
      ctk.CTkLabel(ia, text=f"{da.get('estado', '● En línea')} • {len(da.get('juegos', []))} juegos", font=("Segoe UI", 10), text_color="#a1a1aa").pack(anchor="w")
      ctk.CTkButton(ca, text="💬", width=28, height=28, fg_color="#27272a", hover_color=c1, command=lambda x=a: self.modal_chat(x)).pack(side="left", padx=2)
      ctk.CTkButton(ca, text="✕", width=26, height=28, fg_color="transparent", hover_color="#dc2626", command=lambda x=a: self.del_amigo(x)).pack(side="right", padx=4)

  def add_amigo(self):
    am = self.in_amigo.get().strip()
    if not am or am == self.usuario or am not in self.usuarios:
      messagebox.showwarning("Aviso", "Usuario inválido o no encontrado.")
      return
    mis_a = self.usuarios.get(self.usuario, {}).setdefault("amigos", [])
    if am not in mis_a:
      mis_a.append(am)
      self.usuarios.get(am, {}).setdefault("amigos", []).append(self.usuario)
      self.guardar_db()
      self.pantalla_principal()

  def del_amigo(self, am):
    if am in self.usuarios.get(self.usuario, {}).get("amigos", []):
      self.usuarios.get(self.usuario, {}).get("amigos", []).remove(am)
    if self.usuario in self.usuarios.get(am, {}).get("amigos", []):
      self.usuarios.get(am, {}).get("amigos", []).remove(self.usuario)
    self.guardar_db()
    self.pantalla_principal()

  def modal_chat(self, amigo):
    c1, c2 = self.colores()
    clave = f"{min(self.usuario, amigo)}_{max(self.usuario, amigo)}"
    mod = ctk.CTkToplevel(self)
    mod.title(f"Chat • {amigo}")
    mod.geometry("420x460")
    mod.configure(fg_color=PANEL)
    mod.grab_set()
    nva, _, _, _, _ = self.datos_nivel(amigo)
    ctk.CTkLabel(mod, text=f"👤 {amigo} (NV.{nva})", font=("Segoe UI", 17, "bold"), text_color=c1).pack(pady=(14, 6))
    box = ctk.CTkScrollableFrame(mod, fg_color=TARJETA, height=280)
    box.pack(fill="x", padx=18, pady=4)

    def pintar():
      for w in box.winfo_children():
        w.destroy()
      for m in self.usuarios.get(self.usuario, {}).setdefault("chats", {}).get(clave, []):
        mio = m.get("autor") == self.usuario
        b = ctk.CTkFrame(box, fg_color=c1 if mio else "#27272a", corner_radius=8)
        b.pack(anchor="e" if mio else "w", padx=6, pady=3)
        ctk.CTkLabel(b, text=f"{m.get('autor')} ({m.get('hora')}): {m.get('texto')}", font=("Segoe UI", 12), text_color="#09090b" if mio else BLANCO_PERLA, wraplength=260).pack(padx=8, pady=4)

    pintar()
    row = ctk.CTkFrame(mod, fg_color="transparent")
    row.pack(fill="x", padx=18, pady=10)
    in_m = ctk.CTkEntry(row, placeholder_text="Mensaje...", height=36, fg_color=TARJETA)
    in_m.pack(side="left", fill="x", expand=True, padx=(0, 6))

    def enviar():
      txt = in_m.get().strip()
      if txt:
        msg = {"autor": self.usuario, "texto": txt, "hora": datetime.now().strftime("%H:%M")}
        self.usuarios.get(self.usuario, {}).setdefault("chats", {}).setdefault(clave, []).append(msg)
        self.usuarios.get(amigo, {}).setdefault("chats", {}).setdefault(clave, []).append(msg)
        self.guardar_db()
        in_m.delete(0, "end")
        pintar()

    ctk.CTkButton(row, text="Enviar", width=75, height=36, fg_color=c1, hover_color=c2, text_color="#09090b", command=enviar).pack(side="right")

  def toggle_fav(self, j):
    j["favorito"] = not j.get("favorito", False)
    self.guardar_db()
    self.dibujar_contenido_central()

  def modal_agregar(self):
    c1, c2 = self.colores()
    mod = ctk.CTkToplevel(self)
    mod.title("Añadir Juego")
    mod.geometry("410x260")
    mod.configure(fg_color=PANEL)
    mod.grab_set()
    rv = ctk.StringVar()
    rf = ctk.CTkFrame(mod, fg_color="transparent")
    rf.pack(fill="x", padx=22, pady=(22, 8))
    ctk.CTkEntry(rf, textvariable=rv, placeholder_text="Ruta del .exe...", height=34).pack(side="left", fill="x", expand=True, padx=(0, 6))
    ctk.CTkButton(rf, text="Explorar", width=75, height=34, fg_color=TARJETA, command=lambda: rv.set(filedialog.askopenfilename(filetypes=(("Ejecutables", "*.exe"),)))).pack(side="right")
    en = ctk.CTkEntry(mod, placeholder_text="Nombre del juego", height=34)
    en.pack(fill="x", padx=22, pady=6)

    def guardar():
      if os.path.exists(rv.get()) and en.get().strip():
        self.usuarios.get(self.usuario, {}).get("juegos", []).append({"nombre": en.get().strip(), "ruta": rv.get(), "categoria": "Local", "minutos": 0, "favorito": False})
        self.guardar_db()
        mod.destroy()
        self.pantalla_principal()

    ctk.CTkButton(mod, text="Guardar", height=38, font=("Segoe UI", 13, "bold"), fg_color=c1, hover_color=c2, text_color="#09090b", command=guardar).pack(fill="x", padx=22, pady=16)

  def jugar(self, j):
    ruta = j.get("ruta", "")
    if ruta.startswith("http"):
      webbrowser.open(ruta)
      return
    if not os.path.exists(ruta):
      messagebox.showerror("Error", "Archivo .exe no encontrado.")
      return

    def run():
      ini = time.time()
      try:
        subprocess.Popen(ruta, cwd=os.path.dirname(ruta)).wait()
      finally:
        j["minutos"] = j.get("minutos", 0) + max(1, int((time.time() - ini) / 60))
        self.guardar_db()
        self.after(0, self.pantalla_principal)

    threading.Thread(target=run, daemon=True).start()

  def del_juego(self, j):
    self.usuarios.get(self.usuario, {}).get("juegos", []).remove(j)
    self.guardar_db()
    self.pantalla_principal()

  def cambiar_avatar(self):
    arch = filedialog.askopenfilename(filetypes=(("Imágenes", "*.png *.jpg *.jpeg"),))
    if arch:
      self.usuarios.get(self.usuario, {})["avatar"] = arch
      self.guardar_db()
      self.pantalla_principal()

  def cambiar_fondo(self):
    arch = filedialog.askopenfilename(filetypes=(("Imágenes", "*.png *.jpg *.jpeg"),))
    if arch:
      self.usuarios.get(self.usuario, {})["fondo"] = arch
      self.guardar_db()
      self.pantalla_principal()

  def modal_cambiar_cuenta(self):
    c1, c2 = self.colores()
    mod = ctk.CTkToplevel(self)
    mod.title("Cuentas Guardadas")
    mod.geometry("360x360")
    mod.configure(fg_color=PANEL)
    mod.grab_set()
    ctk.CTkLabel(mod, text="🔄 Cambiar de Cuenta", font=("Segoe UI", 18, "bold"), text_color=c1).pack(pady=(18, 10))
    scroll = ctk.CTkScrollableFrame(mod, fg_color=TARJETA, height=200)
    scroll.pack(fill="x", padx=20, pady=4)
    for u in self.usuarios.keys():
      act = u == self.usuario
      fila = ctk.CTkFrame(scroll, fg_color="#27272a" if act else "transparent", corner_radius=8)
      fila.pack(fill="x", pady=3, padx=4)
      ctk.CTkLabel(fila, text=f"👤 {u}" + (" (Activa)" if act else "")).pack(side="left", padx=10, pady=8)
      if not act:
        ctk.CTkButton(fila, text="Entrar", width=65, height=28, fg_color=c1, text_color="#09090b", command=lambda x=u: [mod.destroy(), self.preparar_user(x), setattr(self, "usuario", x), self.pantalla_principal()]).pack(side="right", padx=8)
    ctk.CTkButton(mod, text="+ Otra cuenta", height=34, fg_color=TARJETA, command=lambda: [mod.destroy(), self.logout()]).pack(fill="x", padx=20, pady=12)

  def modal_compartir_juego(self, juego):
    otras = [u for u in self.usuarios.keys() if u != self.usuario]
    if not otras:
      messagebox.showinfo("Aviso", "Crea otra cuenta primero para compartir juegos.")
      return
    c1, c2 = self.colores()
    mod = ctk.CTkToplevel(self)
    mod.title("Compartir Juego")
    mod.geometry("360x230")
    mod.configure(fg_color=PANEL)
    mod.grab_set()
    ctk.CTkLabel(mod, text=f"🎁 Compartir '{juego.get('nombre')}'", font=("Segoe UI", 15, "bold"), text_color=c1).pack(pady=(20, 10))
    combo = ctk.CTkOptionMenu(mod, values=tuple(otras), height=36, fg_color=TARJETA)
    combo.pack(fill="x", padx=25, pady=6)

    def enviar_j():
      dest = combo.get()
      self.usuarios.get(dest, {}).setdefault("juegos", []).append({"nombre": f"{juego.get('nombre')} (De {self.usuario})", "ruta": juego.get("ruta"), "categoria": juego.get("categoria", "Local"), "minutos": 0, "favorito": False})
      self.guardar_db()
      mod.destroy()
      messagebox.showinfo("¡Enviado!", f"Juego enviado a '{dest}'.")

    ctk.CTkButton(mod, text="Enviar", height=38, font=("Segoe UI", 13, "bold"), fg_color=c1, text_color="#09090b", command=enviar_j).pack(fill="x", padx=25, pady=14)

  def modal_migracion(self):
    c1, c2 = self.colores()
    mod = ctk.CTkToplevel(self)
    mod.title("Migración por Hash")
    mod.geometry("430x340")
    mod.configure(fg_color=PANEL)
    mod.grab_set()

 if name == "main":
UltraLauncher().mainloop()
