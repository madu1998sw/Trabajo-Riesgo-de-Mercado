"""Genera las memorias en Word (.docx) a partir de las mismas fuentes LaTeX que los PDF.

Expande los \\input y los números de valores.tex, cambia las figuras PDF por PNG
y convierte con pandoc (las ecuaciones salen como ecuaciones de Word editables).
Uso: python gen_word.py  (requiere pandoc y pdftoppm)
"""
import pathlib
import re
import subprocess
import tempfile

H = pathlib.Path(__file__).resolve().parent
LX = H / "latex"
DOCS = {"Memoria_Caso1": H / "caso1", "Memoria_Caso2": H / "caso2", "Memoria_Conjunta": H}

macros = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}", (H / "valores.tex").read_text(encoding="utf-8")))


def expandir(texto):
    texto = re.sub(r"\\input\{(\w+)\}", lambda m: "" if m.group(1) == "preambulo"
                   else expandir((LX / f"{m.group(1)}.tex").read_text(encoding="utf-8")), texto)
    return texto


def limpiar(t):
    # números de valores.tex (los nombres más largos primero para no pisar prefijos)
    for k in sorted(macros, key=len, reverse=True):
        t = re.sub(r"\\" + k + r"(?![A-Za-z])", lambda m, v=macros[k]: v, t)
    t = t.replace("\\ensuremath{-}", "−").replace("\\eur", "\\,€").replace("\\thinspace", "\\,")
    t = t.replace("\\texteuro", "€")
    t = re.sub(r"\\color\{\w+\}", "", t)
    t = re.sub(r"\\fbox\{\\begin\{minipage\}\{[^}]*\}", "", t).replace("\\end{minipage}}", "")
    t = re.sub(r"\\includegraphics(\[[^]]*\])?\{([\w_]+)\.pdf\}", r"\\includegraphics[width=6.3in]{\2.png}", t)
    t = t.replace("\\newpage", "")
    return t


with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    for pdf in list((H / "caso1" / "figuras").glob("*.pdf")) + list((H / "caso2" / "figuras").glob("*.pdf")):
        subprocess.run(["pdftoppm", "-r", "200", "-png", "-singlefile", str(pdf), str(tmp / pdf.stem)], check=True)
    for nombre, destino in DOCS.items():
        fuente = limpiar(expandir((LX / f"{nombre}.tex").read_text(encoding="utf-8")))
        tex = tmp / f"{nombre}.tex"
        tex.write_text(fuente, encoding="utf-8")
        salida = destino / f"{nombre}.docx"
        cmd = ["pandoc", str(tex), "-f", "latex", "-t", "docx", "-o", str(salida),
               f"--resource-path={tmp}", "--metadata", "lang=es-ES"]
        if "\\tableofcontents" in fuente:
            cmd += ["--toc", "--metadata", "toc-title=Índice"]
        if (H / "word_referencia.docx").exists():
            cmd += [f"--reference-doc={H / 'word_referencia.docx'}"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(salida.relative_to(H), "OK" if r.returncode == 0 else "ERROR", r.stderr.strip()[:500])
