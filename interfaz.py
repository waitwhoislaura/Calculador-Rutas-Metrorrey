import os
import unicodedata
import tkinter as tk
from itertools import groupby
from tkinter import ttk, messagebox
from tkinter import font as tkfont

from PIL import Image, ImageTk   # pip install pillow

import main
import conexiones
from datos import LINEAS, ESTACIONES

main.create_graph()

# ----------------------------- colores ----------------------------------
BLANCO = "#ffffff"
TEXTO = "#333333"
GRIS = "#777777"
ROJO = "#e22400"
ROJO_OSCURO = "#b81d00"
COLOR_LINEA = {"L1": "#ffcc00", "L2": "#5fd35f", "L3": "#c93535"}

# ----------------------------- recursos ----------------------------------
CARPETA_RECURSOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resources")
ANCHO_MAPA = 500   # ancho (px) con el que se muestra el plano; el resto de tamaños se ajustan a él
ALTO_LOGO = 36
ALTO_ICONO = 14

# Posición del centro de cada estación sobre la imagen original (en píxeles)
PIXELES_MAPA = {
    "Talleres": (68, 125), "San Bernabé": (189, 260), "Unidad Modelo": (352, 437),
    "Aztlán": (464, 606), "Penitenciaría": (541, 762), "Alfonso Reyes": (537, 891),
    "Mitras": (541, 1029), "Simón Bolívar": (529, 1154), "Hospital": (529, 1283),
    "Edison": (641, 1310), "Central": (754, 1333), "Cuauhtémoc": (889, 1345),
    "Del Golfo": (1060, 1343), "Félix U. Gómez": (1202, 1350),
    "Parque Fundidora": (1333, 1377), "Y Griega": (1502, 1416),
    "Eloy Cavazos": (1666, 1450), "Lerdo de Tejada": (1824, 1472),
    "Exposición": (2008, 1460), "Sendero": (1264, 31), "Santiago Tapia": (1241, 183),
    "San Nicolás": (1197, 312), "Anáhuac": (1127, 524), "Universidad": (1064, 700),
    "Niños Héroes": (1000, 881), "Regina": (958, 1010), "General Anaya": (914, 1158),
    "Alameda": (887, 1456), "Fundadores": (872, 1577), "Padre Mier": (970, 1643),
    "General I. Zaragoza": (1095, 1660), "Santa Lucía": (1170, 1566),
    "Colonia Obrera": (1237, 1460), "Metalúrgicos": (1289, 1097),
    "Colonia Moderna": (1443, 968), "Ruiz Cortines": (1635, 816),
    "Los Ángeles": (1810, 670), "Hospital Metropolitano": (2100, 460),
}

guardados = {"Casa": None, "Trabajo": None, "Favoritos": None}  # atajos

ESTACIONES_ORDENADAS = sorted(ESTACIONES)

# ----------------------------- utilidades ----------------------------------
def normalizar(texto):
    """Pasa un texto a minúsculas y sin acentos, para comparar nombres de estaciones.

    Args:
        texto (str): texto cualquiera

    Returns:
        str: texto en minúsculas y sin acentos
    """
    texto = unicodedata.normalize("NFD", texto.lower().strip())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")

NORMALIZADAS = {normalizar(e): e for e in ESTACIONES_ORDENADAS} 

def coincidencias(texto):
    """Estaciones cuyo nombre contiene el texto (sin tener en cuenta mayúsculas ni acentos)."""
    n = normalizar(texto)
    return [e for clave, e in NORMALIZADAS.items() if n in clave]

def resolver_estacion(texto):
    """Nombre oficial de la estación que corresponde al texto, o None si no existe o es ambiguo."""
    n = normalizar(texto)
    if n in NORMALIZADAS:
        return NORMALIZADAS[n]
    lista = coincidencias(texto)
    return lista[0] if len(lista) == 1 else None

def tramos_de_ruta(ruta):
    """Línea a la que pertenece cada tramo (par de estaciones consecutivas de la ruta)."""
    return [next(l for l, est in LINEAS.items() if a in est and b in est)
            for a, b in zip(ruta, ruta[1:])]

# ----------------------------- ventana base ----------------------------------
ventana = tk.Tk()
ventana.title("Navegador Metro Monterrey")
ventana.resizable(False, False)
ventana.option_add("*Background", BLANCO)   # fondo y color de texto por defecto de todos los widgets
ventana.option_add("*Foreground", TEXTO)

FUENTE = next((f for f in ("Consolas", "Menlo", "DejaVu Sans Mono", "Courier New")
               if f in tkfont.families()), "Courier")


def fuente(tamano, estilo="normal"):
    return (FUENTE, tamano, estilo)


ventana.option_add("*TCombobox*Listbox.font", fuente(11))


def cargar_imagen(nombre, ancho=None, alto=None):
    """Carga resources/<nombre>.png ajustada al ancho o al alto indicado.

    Returns:
        tuple: (imagen para Tkinter, factor de escala aplicado)
    """
    img = Image.open(os.path.join(CARPETA_RECURSOS, nombre + ".png")).convert("RGBA")
    f = ancho / img.width if ancho else alto / img.height
    img = img.resize((round(img.width * f), round(img.height * f)), Image.LANCZOS)
    return ImageTk.PhotoImage(img), f


foto_mapa, ESCALA = cargar_imagen("mapa_metrorrey", ancho=ANCHO_MAPA)
foto_logo, _ = cargar_imagen("logo_metrorrey", alto=ALTO_LOGO)


def a_canvas(estacion):
    """Posición de la estación sobre el plano ya escalado."""
    x, y = PIXELES_MAPA[estacion]
    return x * ESCALA, y * ESCALA

# --------------------------------------------------------------- estilos ttk
estilo = ttk.Style()
estilo.theme_use("clam")
estilo.configure("Metro.TCombobox", fieldbackground=BLANCO, background=BLANCO, foreground=TEXTO,
                 arrowcolor=GRIS, padding=5, bordercolor=GRIS, lightcolor=BLANCO, darkcolor=BLANCO)
estilo.map("Metro.TCombobox", bordercolor=[("focus", ROJO)])
estilo.configure("Hint.Metro.TCombobox", foreground=GRIS)   # texto de ayuda


class CampoEstacion(ttk.Combobox):
    """Desplegable editable con texto de ayuda y filtrado mientras se escribe.
    Su get() devuelve '' mientras se muestra la ayuda, como un Entry vacío."""

    def __init__(self, master, ayuda, al_cambiar):
        super().__init__(master, values=ESTACIONES_ORDENADAS, width=30, font=fuente(11))
        self.ayuda = ayuda
        self.al_cambiar = al_cambiar
        self.mostrar_ayuda()
        self.bind("<FocusIn>", self.al_enfocar)
        self.bind("<FocusOut>", lambda e: self.get() or self.mostrar_ayuda())
        self.bind("<KeyRelease>", self.filtrar)
        self.bind("<Return>", lambda e: al_cambiar())
        self.bind("<<ComboboxSelected>>", self.al_elegir)

    def get(self):
        return "" if self.hay_ayuda else super().get().strip()

    def mostrar_ayuda(self):
        self.configure(style="Hint.Metro.TCombobox")
        self.set(self.ayuda)
        self.hay_ayuda = True

    def fijar(self, texto):
        """Escribe un texto normal (no de ayuda) y restaura la lista completa."""
        self.configure(style="Metro.TCombobox", values=ESTACIONES_ORDENADAS)
        self.set(texto)
        self.hay_ayuda = False

    def al_enfocar(self, evento):
        if self.hay_ayuda:
            self.fijar("")

    def filtrar(self, evento):
        if evento.keysym not in ("Return", "Tab", "Up", "Down", "Left", "Right", "Escape"):
            self.configure(values=coincidencias(self.get()) or ESTACIONES_ORDENADAS)

    def al_elegir(self, evento):
        self.fijar(super().get())
        self.selection_clear()
        self.al_cambiar()

# ------------------------------------------------------------ cuadros de texto
def crear_tarjeta(master):
    """Marco blanco con borde rojo."""
    return tk.Frame(master, highlightthickness=1, highlightbackground=ROJO)


def crear_texto(master, alto):
    """Cuadro de texto de solo lectura con scroll y las etiquetas de formato usadas en la interfaz.

    Returns:
        tuple: (marco que se coloca en la ventana, cuadro de texto)
    """
    marco = tk.Frame(master)
    barra = ttk.Scrollbar(marco, orient="vertical")
    texto = tk.Text(marco, height=alto, width=1, wrap="word", bd=0, highlightthickness=0,
                    font=fuente(9), cursor="arrow", state="disabled",
                    yscrollcommand=barra.set, spacing1=2)
    barra.config(command=texto.yview)
    barra.pack(side="right", fill="y")
    texto.pack(side="left", fill="both", expand=True)
    for linea, color in COLOR_LINEA.items():
        texto.tag_configure(linea, foreground=color)
    texto.tag_configure("origen", foreground=TEXTO, font=fuente(9, "bold"))
    texto.tag_configure("destino", foreground=ROJO, font=fuente(9, "bold"))
    texto.tag_configure("negrita", font=fuente(9, "bold"))
    texto.tag_configure("transbordo", foreground=ROJO)
    texto.tag_configure("suave", foreground=GRIS)
    return marco, texto


def escribir(texto, partes):
    """Sustituye el contenido del cuadro por una lista de pares (cadena, etiqueta)."""
    texto.config(state="normal")
    texto.delete("1.0", "end")
    for cadena, etiqueta in partes:
        texto.insert("end", cadena, etiqueta)
    texto.config(state="disabled")

# ------------------------------------------------------------ búsqueda de ruta
def obtener_ruta(event=None):
    """Acción del botón: valida lo escrito, calcula la ruta y la muestra."""
    texto_o, texto_d = entry_origen.get(), entry_destino.get()
    if not texto_o or not texto_d:
        mostrar_mensaje("Introduce la estación de origen y la de destino.")
        return
    origen, destino = resolver_estacion(texto_o), resolver_estacion(texto_d)
    if origen is None:
        mostrar_mensaje(f"No se reconoce la estación de origen «{texto_o}».")
        return
    if destino is None:
        mostrar_mensaje(f"No se reconoce la estación de destino «{texto_d}».")
        return
    if origen == destino:
        mostrar_mensaje("El origen y el destino son la misma estación.")
        return
    entry_origen.fijar(origen)      # se muestran los nombres oficiales
    entry_destino.fijar(destino)

    ruta = main.calculo_ruta(origen, destino)
    mostrar_mensaje("")
    mostrar_resultado(ruta, main.calculo_tiempo(ruta))
    escribir_conexiones(texto_conex_origen, origen, "A", "origen")
    escribir_conexiones(texto_conex_destino, destino, "B", "destino")
    dibujar_ruta(ruta)

# ------------------------------------------------------- mostrar el resultado
def mostrar_mensaje(texto):
    label_mensaje.config(text=texto)


def mostrar_resultado(ruta, coste):
    """Rellena la tarjeta de resultado: tiempo, paradas, líneas y recorrido."""
    tramos = tramos_de_ruta(ruta)
    valor_tiempo.config(text=f"{coste:.0f} min")
    valor_paradas.config(text=str(len(ruta) - 1))
    valor_lineas.config(text=" › ".join(linea for linea, _ in groupby(tramos)))

    partes = []
    for i, estacion in enumerate(ruta):
        if i > 0:
            partes.append(("\n", ""))
        if i == 0:
            partes += [("A ", "origen"), (estacion, "negrita")]
        elif i == len(ruta) - 1:
            partes += [("B ", "destino"), (estacion, "negrita")]
        else:
            partes += [("● ", tramos[i]), (estacion, "")]
            if tramos[i] != tramos[i - 1]:
                partes.append((f"   ⇄ transbordo {tramos[i - 1]} → {tramos[i]}", "transbordo"))
    escribir(texto_ruta, partes)


def escribir_conexiones(texto, estacion, marca, etiqueta):
    """Rellena una columna con las conexiones de Transmetro y bus urbano de la estación."""
    partes = [(f"{marca} ", etiqueta), (estacion, "negrita")]
    for titulo, lista in (("Transmetro", conexiones.estaciones_transmetro(estacion)),
                          ("Bus urbano", conexiones.estaciones_bus(estacion))):
        partes += [(f"\n{titulo}: ", "suave"), (", ".join(lista) or "sin conexión", "")]
    escribir(texto, partes)


def dibujar_ruta(ruta):
    """Dibuja la ruta sobre el plano: línea negra, puntos en las paradas y A / B en los extremos."""
    canvas.delete("ruta")
    puntos = [a_canvas(e) for e in ruta]
    canvas.create_line(puntos, fill=TEXTO, width=2, tags="ruta")
    for x, y in puntos[1:-1]:
        canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=TEXTO, outline=TEXTO, tags="ruta")
    for (x, y), letra in ((puntos[0], "A"), (puntos[-1], "B")):
        canvas.create_oval(x - 10, y - 10, x + 10, y + 10, fill=TEXTO, outline=BLANCO, width=2, tags="ruta")
        canvas.create_text(x, y, text=letra, fill=BLANCO, font=fuente(9, "bold"), tags="ruta")

# ---------------------------------------------------------------------- atajos
def usar_atajo(nombre):
    """Casa / Trabajo / Favoritos: usa la estación guardada como destino.
    Si aún no hay ninguna, guarda el destino actualmente escrito."""
    if guardados[nombre] is None:
        guardar_atajo(nombre)
    else:
        entry_destino.fijar(guardados[nombre])
        obtener_ruta()


def guardar_atajo(nombre):
    destino = resolver_estacion(entry_destino.get())
    if destino is None:
        messagebox.showinfo(nombre, f"Escribe o elige primero una estación de destino para guardarla como «{nombre}».")
    elif messagebox.askyesno(nombre, f"¿Guardar «{destino}» como {nombre}?"):
        guardados[nombre] = destino

# ------------------------------------------------------------------ cabecera
cabecera = tk.Frame(ventana, height=56)
cabecera.pack(fill="x")
cabecera.pack_propagate(False)
tk.Label(cabecera, image=foto_logo).pack(side="left", padx=(24, 0))
tk.Label(cabecera, text="Navegador Metro Monterrey", font=fuente(18, "bold"), fg=ROJO).pack(side="left", padx=24)
tk.Frame(ventana, height=2, bg=ROJO).pack(fill="x")   # línea roja bajo la cabecera

# ----------------------------------------------------------------- contenido
contenido = tk.Frame(ventana)
contenido.pack(padx=24, pady=14)

panel = tk.Frame(contenido)
panel.grid(row=0, column=0, sticky="n")
zona_mapa = tk.Frame(contenido)
zona_mapa.grid(row=0, column=1, sticky="n", padx=(24, 0))

# --- panel izquierdo: formulario
tk.Label(panel, text="Calculadora de rutas", font=fuente(16, "bold")).pack(anchor="w", pady=(0, 10))

tk.Label(panel, text="Introduce la estación de origen:", font=fuente(10)).pack(anchor="w")
entry_origen = CampoEstacion(panel, "ej. Talleres, Mitras...", obtener_ruta)
entry_origen.pack(anchor="w", pady=(3, 8))

tk.Label(panel, text="Introduce la estación de destino:", font=fuente(10)).pack(anchor="w")
entry_destino = CampoEstacion(panel, "ej. Regina, Exposición...", obtener_ruta)
entry_destino.pack(anchor="w", pady=(3, 12))

# Botón "Obtener ruta" + atajos
fila_botones = tk.Frame(panel)
fila_botones.pack(fill="x")

boton_buscar = tk.Label(fila_botones, text="Obtener ruta", font=fuente(10), fg=BLANCO, bg=ROJO, padx=14, pady=7, cursor="hand2")
boton_buscar.pack(side="left")
boton_buscar.bind("<Button-1>", obtener_ruta)
boton_buscar.bind("<Enter>", lambda e: boton_buscar.config(bg=ROJO_OSCURO))
boton_buscar.bind("<Leave>", lambda e: boton_buscar.config(bg=ROJO))

iconos_atajos = []   # referencias a las imágenes (si no, Tkinter las libera y no se ven)
for nombre in guardados:
    icono, _ = cargar_imagen("icono_" + nombre.lower(), alto=ALTO_ICONO)
    iconos_atajos.append(icono)
    atajo = tk.Label(fila_botones, image=icono, text=f" {nombre}", compound="left", font=fuente(9), padx=8, pady=5,
                     cursor="hand2", highlightthickness=1, highlightbackground=ROJO)
    atajo.pack(side="left", padx=(8, 0))
    atajo.bind("<Button-1>", lambda e, n=nombre: usar_atajo(n))
    atajo.bind("<Button-2>", lambda e, n=nombre: guardar_atajo(n))   # clic derecho en macOS
    atajo.bind("<Button-3>", lambda e, n=nombre: guardar_atajo(n))   # clic derecho en Windows/Linux

label_mensaje = tk.Label(panel, font=fuente(9), fg=ROJO, anchor="w", justify="left", wraplength=330)
label_mensaje.pack(fill="x", pady=(6, 4))

# --- tarjeta de resultado
tarjeta = crear_tarjeta(panel)
tarjeta.pack(fill="x")

tk.Label(tarjeta, text="Resultado", font=fuente(11, "bold")).pack(anchor="w", padx=12, pady=(8, 2))

estadisticas = tk.Frame(tarjeta)
estadisticas.pack(fill="x", padx=12)
for c in range(3):
    estadisticas.columnconfigure(c, weight=1, uniform="est")


def crear_estadistica(columna, titulo):
    valor = tk.Label(estadisticas, text="—", font=fuente(13, "bold"), fg=ROJO)
    valor.grid(row=0, column=columna)
    tk.Label(estadisticas, text=titulo, font=fuente(8), fg=GRIS).grid(row=1, column=columna)
    return valor


valor_tiempo = crear_estadistica(0, "Tiempo")
valor_paradas = crear_estadistica(1, "Paradas")
valor_lineas = crear_estadistica(2, "Líneas")

tk.Frame(tarjeta, height=1, bg=ROJO).pack(fill="x", padx=12, pady=(8, 4))

marco_ruta, texto_ruta = crear_texto(tarjeta, alto=8)
marco_ruta.pack(fill="x", padx=(12, 6), pady=(0, 8))

# --- zona derecha: plano del metro y, debajo, las conexiones
marco_mapa = crear_tarjeta(zona_mapa)
marco_mapa.pack()
canvas = tk.Canvas(marco_mapa, width=foto_mapa.width(), height=foto_mapa.height(), highlightthickness=0)
canvas.pack(padx=6, pady=6)
canvas.create_image(0, 0, anchor="nw", image=foto_mapa)

tarjeta_conex = crear_tarjeta(zona_mapa)
tarjeta_conex.pack(fill="x", pady=(8, 0))
tk.Label(tarjeta_conex, text="Conexiones", font=fuente(11, "bold")).pack(anchor="w", padx=12, pady=(8, 2))

columnas_conex = tk.Frame(tarjeta_conex)
columnas_conex.pack(fill="x", padx=12, pady=(0, 8))
for c in range(2):
    columnas_conex.columnconfigure(c, weight=1, uniform="conex")

marco_conex_o, texto_conex_origen = crear_texto(columnas_conex, alto=5)
marco_conex_o.grid(row=0, column=0, sticky="ew", padx=(0, 8))
marco_conex_d, texto_conex_destino = crear_texto(columnas_conex, alto=5)
marco_conex_d.grid(row=0, column=1, sticky="ew")

# ----------------------------- arranque ----------------------------------
ventana.update_idletasks()
x = (ventana.winfo_screenwidth() - ventana.winfo_reqwidth()) // 2
y = (ventana.winfo_screenheight() - ventana.winfo_reqheight()) // 3
ventana.geometry(f"+{x}+{y}")

ventana.mainloop()