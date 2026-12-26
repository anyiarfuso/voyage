import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent / "app" / "src"
EXCLUIDOS = {"tema.js", "apariencia.js", "CodigoQR.js", "MapaCalor.web.js", "Generando.js", "PanelBienvenida.js"}
COLOR = re.compile(r"""(?<![\w(])(["'])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\1""")
IMPORTE = re.compile(r"""import \{([^}]*)\} from (["'])(\.{1,2}/)+tema\2;""")


def reemplazar(texto):
    cambios = 0
    partes = []
    ultimo = 0
    for m in COLOR.finditer(texto):
        previo = texto[:m.start()]
        if previo.count("`") % 2:
            continue
        antes = previo[previo.rfind("\n") + 1:].rstrip()
        if antes.endswith(("shadowColor:", "tono(", "==", "!=")):
            continue
        nuevo = f'tono("#{m.group(2).lower()}")'
        if previo.endswith("="):
            nuevo = "{" + nuevo + "}"
        partes.append(texto[ultimo:m.start()])
        partes.append(nuevo)
        ultimo = m.end()
        cambios += 1
    partes.append(texto[ultimo:])
    return "".join(partes), cambios


def importar(texto, archivo):
    m = IMPORTE.search(texto)
    if m:
        nombres = [n.strip() for n in m.group(1).split(",") if n.strip()]
        if "tono" in nombres:
            return texto
        nombres.append("tono")
        nuevo = m.group(0).replace("{" + m.group(1) + "}", "{ " + ", ".join(nombres) + " }")
        return texto[:m.start()] + nuevo + texto[m.end():]
    ruta = "./tema" if archivo.parent == RAIZ else "../tema"
    importes = list(re.finditer(r"^import .*?;\s*$", texto, re.M | re.S))
    fin = importes[-1].end() if importes else 0
    return texto[:fin] + f'\nimport {{ tono }} from "{ruta}";' + texto[fin:]


def main():
    if not (RAIZ / "apariencia.js").exists():
        print("Primero creá app/src/apariencia.js y reemplazá app/src/tema.js (están en el mensaje).")
        return
    tocados = 0
    total = 0
    for archivo in sorted(RAIZ.rglob("*.js")):
        if archivo.name in EXCLUIDOS:
            continue
        original = archivo.read_text(encoding="utf-8")
        texto, cambios = reemplazar(original)
        if not cambios:
            continue
        texto = importar(texto, archivo)
        archivo.write_text(texto, encoding="utf-8", newline="")
        tocados += 1
        total += cambios
    print(f"Listo: {total} colores en {tocados} archivos.")


main()