import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent / "app"
ETIQUETAS_ICONO = {
    "chevron-left": "Volver",
    "x": "Cerrar",
    "chevron-right": "Siguiente",
    "user": "Mi perfil",
    "file-text": "Exportar a PDF",
    "share-2": "Compartir",
}
ETIQUETAS_ARCHIVO = {
    ("Paginador.js", "chevron-left"): "Página anterior",
    ("Paginador.js", "chevron-right"): "Página siguiente",
}
COLORES_VIEJOS = {
    'textoSuave: "#6e5a4c",': 'textoSuave: "#5e4b40",',
    'textoClaro: "#a08e78",': 'textoClaro: "#6b5848",',
}
cambios = {}


def contar(archivo, tipo):
    cambios.setdefault(archivo, {}).setdefault(tipo, 0)
    cambios[archivo][tipo] += 1


def fin_de_etiqueta(texto, inicio):
    llaves, comilla, i = 0, None, inicio
    while i < len(texto):
        c = texto[i]
        if comilla:
            if c == comilla and texto[i - 1] != "\\":
                comilla = None
        elif c in "\"'`" and llaves > 0 or c == '"' and llaves == 0:
            comilla = c
        elif c == "{":
            llaves += 1
        elif c == "}":
            llaves -= 1
        elif c == ">" and llaves == 0:
            return i
        i += 1
    return -1


def cierre_de(texto, desde):
    profundidad, i = 1, desde
    while profundidad:
        abre = texto.find("<Pressable", i)
        cierra = texto.find("</Pressable>", i)
        if cierra == -1:
            return -1
        if abre != -1 and abre < cierra and texto[abre + 10] in " \r\n>":
            fin = fin_de_etiqueta(texto, abre)
            if texto[fin - 1] != "/":
                profundidad += 1
            i = fin + 1
        else:
            profundidad -= 1
            i = cierra + len("</Pressable>")
    return i


def etiqueta_para(nombre, cuerpo):
    variable = re.search(r'name=\{(\w+) \? "eye-off" : "eye"\}', cuerpo)
    if variable:
        return "{" + variable.group(1) + ' ? "Ocultar contraseña" : "Mostrar contraseña"}'
    icono = re.search(r'<(?:Feather|MaterialCommunityIcons)[^>]*name="([\w-]+)"', cuerpo)
    if icono:
        texto = ETIQUETAS_ARCHIVO.get((nombre, icono.group(1))) or ETIQUETAS_ICONO.get(icono.group(1))
        if texto:
            return f'"{texto}"'
    return None


def botones(texto, nombre):
    partes, i = [], 0
    while True:
        j = texto.find("<Pressable", i)
        if j == -1:
            partes.append(texto[i:])
            break
        if texto[j + 10] not in " \r\n>":
            partes.append(texto[i:j + 10])
            i = j + 10
            continue
        fin = fin_de_etiqueta(texto, j)
        if fin == -1:
            partes.append(texto[i:])
            break
        etiqueta = texto[j:fin + 1]
        agregados = ""
        if "accessibilityRole" not in etiqueta and "role=" not in etiqueta:
            agregados += ' accessibilityRole="button"'
            contar(nombre, "botones")
        if "accessibilityLabel" not in etiqueta and "aria-label" not in etiqueta:
            autocierre = etiqueta.endswith("/>")
            if autocierre:
                agregados += ' accessibilityLabel="Cerrar"'
                contar(nombre, "etiquetas")
            else:
                cierre = cierre_de(texto, fin + 1)
                cuerpo = texto[fin + 1:cierre]
                if "<Text" not in cuerpo:
                    nueva = etiqueta_para(nombre, cuerpo)
                    if nueva:
                        agregados += f" accessibilityLabel={nueva}"
                        contar(nombre, "etiquetas")
                    else:
                        print(f"  Revisar a mano: botón sin texto en {nombre}, línea {texto.count(chr(10), 0, j) + 1}")
        partes.append(texto[i:j] + "<Pressable" + agregados + texto[j + 10:fin + 1])
        i = fin + 1
    return "".join(partes)


def titulos(texto, nombre):
    def poner(m):
        contar(nombre, "títulos")
        return m.group(0)[:-1] + ' accessibilityRole="header">'
    return re.sub(r'<Text style=\{(?:estilos\.titulo|\[estilos\.titulo[^\]]*\])\}>', poner, texto)


def valor_de(etiqueta, atributo):
    inicio = etiqueta.find(atributo + "=")
    if inicio == -1:
        return None
    i = inicio + len(atributo) + 1
    if etiqueta[i] == '"':
        return etiqueta[i:etiqueta.index('"', i + 1) + 1]
    if etiqueta[i] != "{":
        return None
    llaves, j = 0, i
    while j < len(etiqueta):
        if etiqueta[j] == "{":
            llaves += 1
        elif etiqueta[j] == "}":
            llaves -= 1
            if llaves == 0:
                return etiqueta[i:j + 1]
        j += 1
    return None


def etiqueta_visible(texto, posicion):
    previo = texto[max(0, posicion - 500):posicion]
    coincidencias = list(re.finditer(r"<Text style=\{(?:estilos\.etiqueta|\[estilos\.etiqueta[^\]]*\])\}>", previo))
    if not coincidencias or "<TextInput" in previo[coincidencias[-1].start():]:
        return None
    contenido = previo[coincidencias[-1].end():]
    contenido = contenido[:contenido.find("</Text>")] if "</Text>" in contenido else ""
    if re.fullmatch(r"\{\w+\}", contenido):
        return contenido
    if contenido and "{" not in contenido and "<" not in contenido and '"' not in contenido:
        return f'"{contenido.strip()}"'
    return None


def fechas_y_deslizadores(texto, nombre):
    nuevo = texto
    if "function CampoFecha({ etiqueta" in nuevo:
        nuevo = re.sub(r'(\n(\s*)type: "date",)(?!\s*"aria-label")', r'\1\n\2"aria-label": etiqueta,', nuevo)
        nuevo = re.sub(r'(\n(\s*)type="date")(?!\s*aria-label)', r'\1\n\2aria-label={etiqueta}', nuevo)
    nuevo = re.sub(r"<Slider(?![^>]*accessibilityLabel)", '<Slider accessibilityLabel="Presupuesto"', nuevo)
    if nuevo != texto:
        contar(nombre, "campos")
    return nuevo


def campos(texto, nombre):
    partes, i = [], 0
    while True:
        j = texto.find("<TextInput", i)
        if j == -1:
            partes.append(texto[i:])
            break
        fin = fin_de_etiqueta(texto, j)
        if fin == -1:
            partes.append(texto[i:])
            break
        etiqueta = texto[j:fin + 1]
        if "accessibilityLabel" not in etiqueta:
            nombre_campo = etiqueta_visible(texto, j) or valor_de(etiqueta, "placeholder")
            if nombre_campo and nombre_campo.startswith('"') and "@" in nombre_campo:
                nombre_campo = '"Correo electrónico"'
            if nombre_campo:
                etiqueta = "<TextInput accessibilityLabel=" + nombre_campo + etiqueta[len("<TextInput"):]
                contar(nombre, "campos")
            else:
                print(f"  Revisar a mano: campo sin nombre en {nombre}, línea {texto.count(chr(10), 0, j) + 1}")
        partes.append(texto[i:j] + etiqueta)
        i = fin + 1
    return "".join(partes)


def colores_accesibles(texto, nombre):
    nuevo = texto.replace('const MOSTAZA = "#c98a1b";', "const MOSTAZA = colores.mostaza;")
    nuevo = nuevo.replace('const VERDE = "#5f7a4a";', "const VERDE = colores.verde;")
    nuevo = nuevo.replace('"#4f7a55"', '"#3f6646"')
    if nombre == "CalidadDatos.js":
        nuevo = nuevo.replace('Baja: "#9c8f7a"', "Baja: colores.textoClaro")
    if nombre in ("TendenciaCanjes.js", "ResumenPeriodo.js"):
        nuevo = nuevo.replace('backgroundColor: "#c98a1b"', "backgroundColor: colores.mostaza")
        nuevo = nuevo.replace('color="#c98a1b"', "color={colores.mostaza}")
    if nombre == "PanelAdmin.js":
        nuevo = nuevo.replace(
            "<Text style={[estilos.textoCantidad, !f.cantidad && { color: colores.textoSuave }]}>",
            '<Text style={[estilos.textoCantidad, !f.cantidad && { color: colores.textoSuave }, f.tipo === "anomalia" && { color: "#ffffff" }]}>',
        )
    if nuevo != texto:
        contar(nombre, "colores")
    return nuevo


def tema():
    archivo = RAIZ / "src" / "tema.js"
    texto = archivo.read_text(encoding="utf-8")
    if "mostaza:" in texto:
        return
    for viejo, nuevo in COLORES_VIEJOS.items():
        if viejo not in texto:
            sys.exit(f"No encontré {viejo} en tema.js: no se cambió nada.")
        texto = texto.replace(viejo, nuevo)
    texto = texto.replace('    error: "#a3302f",', '    error: "#a3302f",\n    mostaza: "#8f5d0c",\n    verde: "#4a6536",', 1)
    archivo.write_text(texto, encoding="utf-8")
    contar("tema.js", "colores")


def app_js():
    archivo = RAIZ / "App.js"
    texto = archivo.read_text(encoding="utf-8")
    if "prepararAccesibilidad" in texto:
        return
    ancla = 'import { colores } from "./src/tema";'
    if ancla not in texto:
        sys.exit("No encontré el import de tema en App.js: no se cambió nada.")
    texto = texto.replace(ancla, ancla + '\nimport { prepararAccesibilidad } from "./src/accesibilidad";', 1)
    texto = texto.replace("export default function App() {", "prepararAccesibilidad();\n\nexport default function App() {", 1)
    archivo.write_text(texto, encoding="utf-8")
    contar("App.js", "configuración")


def aviso():
    archivo = RAIZ / "src" / "componentes" / "Aviso.js"
    texto = archivo.read_text(encoding="utf-8")
    viejo = "<View style={[estilos.caja, { backgroundColor: estilo.fondo }]}>"
    if "role=" in texto or viejo not in texto:
        return
    nuevo = ('<View style={[estilos.caja, { backgroundColor: estilo.fondo }]} role={aviso.tipo === "error" ? "alert" : "status"}'
             ' aria-live={aviso.tipo === "error" ? "assertive" : "polite"}>')
    archivo.write_text(texto.replace(viejo, nuevo, 1), encoding="utf-8")
    contar("Aviso.js", "anuncios")


def main():
    if not (RAIZ / "src" / "accesibilidad.js").exists():
        sys.exit("Primero creá app/src/accesibilidad.js (está en el mensaje) y después corré este script.")
    tema()
    app_js()
    aviso()
    archivos = sorted((RAIZ / "src").rglob("*.js")) + [RAIZ / "App.js"]
    for archivo in archivos:
        if archivo.name in ("accesibilidad.js", "tema.js", "api.js"):
            continue
        texto = archivo.read_text(encoding="utf-8")
        nuevo = botones(texto, archivo.name)
        nuevo = titulos(nuevo, archivo.name)
        nuevo = campos(nuevo, archivo.name)
        nuevo = fechas_y_deslizadores(nuevo, archivo.name)
        nuevo = colores_accesibles(nuevo, archivo.name)
        if nuevo != texto:
            archivo.write_text(nuevo, encoding="utf-8")
    total = {}
    for tipos in cambios.values():
        for tipo, n in tipos.items():
            total[tipo] = total.get(tipo, 0) + n
    print(f"Listo: {len(cambios)} archivos modificados.")
    for tipo, n in sorted(total.items()):
        print(f"  {tipo}: {n}")


main()