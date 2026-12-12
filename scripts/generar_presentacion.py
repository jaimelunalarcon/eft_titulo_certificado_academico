#!/usr/bin/env python3
"""Presentación NABC (~5 min) para la defensa EFT BCY0010."""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import nsmap
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
EVID = ROOT / "evidencias"
OUT = ROOT / "docs" / "Presentacion_EFT_NABC_5min.pptx"

NAVY = RGBColor(0x0A, 0x25, 0x40)
PURPLE = RGBColor(0x63, 0x5B, 0xFF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x42, 0x54, 0x66)
LIGHT = RGBColor(0xF6, 0xF9, 0xFC)
LINE = RGBColor(0xDB, 0xE3, 0xEC)
OK = RGBColor(0x06, 0x76, 0x47)
ERR = RGBColor(0xB4, 0x23, 0x18)

W = Inches(13.333)
H = Inches(7.5)


def _set_run(run, size=18, bold=False, color=NAVY, italic=False):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = "Calibri"


def add_bg(slide, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    # send to back
    spTree = slide.shapes._spTree
    sp = shape._element
    spTree.remove(sp)
    spTree.insert(2, sp)
    return shape


def add_bar(slide, top, height, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, top, W, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_text(slide, left, top, width, height, text, *, size=18, bold=False, color=NAVY, align=PP_ALIGN.LEFT, italic=False, valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    try:
        tf._txBody.bodyPr.set("anchor", {MSO_ANCHOR.TOP: "t", MSO_ANCHOR.MIDDLE: "ctr", MSO_ANCHOR.BOTTOM: "b"}[valign])
    except Exception:
        pass
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        _set_run(run, size=size, bold=bold, color=color, italic=italic)
    return box


def add_bullet_block(slide, left, top, width, height, items, *, size=16, color=NAVY, bullet="•"):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(8)
        run = p.add_run()
        run.text = f"{bullet}  {item}"
        _set_run(run, size=size, color=color)
    return box


def add_notes(slide, text):
    notes = slide.notes_slide
    notes.notes_text_frame.text = text


def add_image_fit(slide, path, left, top, max_w, max_h):
    if not path.exists():
        return None
    pic = slide.shapes.add_picture(str(path), left, top, width=max_w)
    # shrink height if needed
    if pic.height > max_h:
        ratio = max_h / pic.height
        pic.width = int(pic.width * ratio)
        pic.height = max_h
    return pic


def card(slide, left, top, width, height, fill=WHITE):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = LINE
    shape.line.width = Pt(1)
    shape.adjustments[0] = 0.08
    return shape


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # ========== 1 PORTADA ==========
    s = prs.slides.add_slide(blank)
    add_bg(s, NAVY)
    add_bar(s, Inches(0), Inches(0.12), PURPLE)
    add_text(s, Inches(0.8), Inches(1.6), Inches(11.5), Inches(0.4),
             "EFT BCY0010 · Fundamentos de Blockchain · Formato NABC · 5 min",
             size=14, color=RGBColor(0xA5, 0xB4, 0xFC), bold=True)
    add_text(s, Inches(0.8), Inches(2.2), Inches(11.5), Inches(1.6),
             "Registro Inmutable\nde Títulos Académicos",
             size=40, bold=True, color=WHITE)
    add_text(s, Inches(0.8), Inches(4.2), Inches(11.5), Inches(0.8),
             "La institución emite · cualquiera verifica · solo el owner revoca",
             size=20, color=RGBColor(0xCB, 0xD5, 0xE1))
    add_text(s, Inches(0.8), Inches(6.5), Inches(11.5), Inches(0.4),
             "Smart contract AcademicCertificates · DApp React + MetaMask · Hardhat Localhost",
             size=14, color=RGBColor(0x94, 0xA3, 0xB8))
    add_notes(s, "PORTADA (~15 s). Presentarse, decir el nombre del proyecto y que la demo ya está desplegada en localhost. Pasar rápido.")

    # ========== 2 NEED ==========
    s = prs.slides.add_slide(blank)
    add_bg(s, LIGHT)
    add_bar(s, Inches(0), Inches(0.08), PURPLE)
    add_text(s, Inches(0.7), Inches(0.35), Inches(12), Inches(0.35),
             "N — NEED  ·  El problema", size=14, bold=True, color=PURPLE)
    add_text(s, Inches(0.7), Inches(0.85), Inches(12), Inches(1.0),
             "Verificar un título hoy es lento,\nfácil de falsificar y poco trazable",
             size=28, bold=True, color=NAVY)
    add_bullet_block(s, Inches(0.9), Inches(2.3), Inches(11.5), Inches(3.5), [
        "Empleadores dependen de oficios o consultas manuales a la institución.",
        "El papel y el PDF se pueden alterar; no hay huella pública de integridad.",
        "Si un título se revoca, el mercado no se entera al instante.",
        "La confianza queda centralizada: hay que «creer» al intermediario.",
    ], size=18)
    add_notes(
        s,
        "NEED (~45 s). Contar el dolor con un ejemplo: un reclutador recibe un diploma PDF. ¿Cómo sabe que es real y vigente? Hoy: llamar a la U o confiar. Eso es lento y falsificable. Cerrar con: necesitamos un registro público de vigencia, firmado por la institución.",
    )

    # ========== 3 APPROACH ==========
    s = prs.slides.add_slide(blank)
    add_bg(s, LIGHT)
    add_bar(s, Inches(0), Inches(0.08), PURPLE)
    add_text(s, Inches(0.7), Inches(0.35), Inches(12), Inches(0.35),
             "A — APPROACH  ·  La solución", size=14, bold=True, color=PURPLE)
    add_text(s, Inches(0.7), Inches(0.8), Inches(12), Inches(0.7),
             "Registro on-chain + datos off-chain + firma con wallet",
             size=26, bold=True, color=NAVY)

    # three cards
    labels = [
        ("1. Institución", "Firma con MetaMask\nemitir / invalidar\n(solo owner)"),
        ("2. Cadena", "Folio + hash Keccak-256\n+ flag activo\nEventos auditables"),
        ("3. Verificador", "Consulta pública\nsin wallet ni gas\nLee vigencia al instante"),
    ]
    for i, (title, body) in enumerate(labels):
        left = Inches(0.7 + i * 4.1)
        card(s, left, Inches(2.0), Inches(3.8), Inches(3.6))
        add_text(s, left + Inches(0.25), Inches(2.25), Inches(3.3), Inches(0.5),
                 title, size=18, bold=True, color=PURPLE)
        add_text(s, left + Inches(0.25), Inches(2.9), Inches(3.3), Inches(2.4),
                 body, size=16, color=NAVY)
    add_notes(
        s,
        "APPROACH (~50 s). Explicar el flujo en 3 pasos: la U hashea el diploma y firma la emisión; queda folio+hash+activo en el contrato; cualquiera pega la wallet del egresado y verifica. Remarcar: no hay oráculo (la institución genera el hecho) y no hay DAO (responsabilidad legal).",
    )

    # ========== 4 TECH ==========
    s = prs.slides.add_slide(blank)
    add_bg(s, LIGHT)
    add_bar(s, Inches(0), Inches(0.08), PURPLE)
    add_text(s, Inches(0.7), Inches(0.35), Inches(12), Inches(0.35),
             "A — Decisiones técnicas (ruta crítica)", size=14, bold=True, color=PURPLE)
    add_text(s, Inches(0.7), Inches(0.8), Inches(12), Inches(0.5),
             "Qué elegimos — y qué no", size=26, bold=True, color=NAVY)

    left_items = [
        "EVM + Solidity 0.8.20 + OpenZeppelin",
        "Hardhat (tests) + Remix/local deploy",
        "React + ethers.js + MetaMask",
        "Hash Keccak-256 del diploma",
        "Revocación lógica (activo = false)",
        "Multisig como fase 2 (custodia)",
    ]
    right_items = [
        "No ERC-20: un título no se vende ni divide",
        "No NFT transferible: evita tráfico de títulos",
        "No DAO: la emisión exige responsable legal",
        "No oráculo: el emisor ya firma el hecho",
        "No red permisionada: el empleador debe poder consultar sin convenio",
    ]
    card(s, Inches(0.6), Inches(1.6), Inches(5.9), Inches(5.2))
    add_text(s, Inches(0.9), Inches(1.85), Inches(5.3), Inches(0.4),
             "Sí / adoptado", size=16, bold=True, color=OK)
    add_bullet_block(s, Inches(0.9), Inches(2.4), Inches(5.3), Inches(4.2), left_items, size=15)

    card(s, Inches(6.8), Inches(1.6), Inches(5.9), Inches(5.2))
    add_text(s, Inches(7.1), Inches(1.85), Inches(5.3), Inches(0.4),
             "No / descartado", size=16, bold=True, color=ERR)
    add_bullet_block(s, Inches(7.1), Inches(2.4), Inches(5.3), Inches(4.2), right_items, size=15)
    add_notes(
        s,
        "TECH (~45 s). Una frase por lado. Pila: Solidity Ownable, hash, React/MetaMask. Descartes: token/DAO/oráculo/permisionada. Si preguntan Merkle/UTXO: Ethereum usa cuentas+estado; Merkle asegura inclusión en el bloque; UTXO es el modelo de Bitcoin, no el nuestro.",
    )

    # ========== 5 BENEFITS + DEMO ==========
    s = prs.slides.add_slide(blank)
    add_bg(s, LIGHT)
    add_bar(s, Inches(0), Inches(0.08), PURPLE)
    add_text(s, Inches(0.7), Inches(0.3), Inches(12), Inches(0.3),
             "B — BENEFITS  ·  Qué gana el ecosistema", size=14, bold=True, color=PURPLE)
    add_text(s, Inches(0.7), Inches(0.7), Inches(6.5), Inches(0.5),
             "Ventajas concretas de blockchain aquí", size=22, bold=True, color=NAVY)
    add_bullet_block(s, Inches(0.8), Inches(1.4), Inches(6.2), Inches(3.2), [
        "Verificación en segundos, sin oficios.",
        "Integridad del diploma = hash comparable.",
        "Firma asimétrica: solo el owner emite/revoca.",
        "Historial público (eventos) aunque se revoque.",
        "Un registro, muchas consultas concurrentes.",
    ], size=15)
    add_image_fit(s, EVID / "06_mi_credencial_jaime.jpg", Inches(7.2), Inches(1.2), Inches(5.6), Inches(5.5))
    add_notes(
        s,
        "BENEFITS (~40 s). Leer 3-4 bullets y apuntar a la credencial en pantalla: esto es lo que ve el egresado/empleador. Remarcar hash y vigencia.",
    )

    # ========== 6 RESULTS ==========
    s = prs.slides.add_slide(blank)
    add_bg(s, LIGHT)
    add_bar(s, Inches(0), Inches(0.08), PURPLE)
    add_text(s, Inches(0.7), Inches(0.3), Inches(12), Inches(0.3),
             "B — Resultados de la demo", size=14, bold=True, color=PURPLE)
    add_text(s, Inches(0.7), Inches(0.75), Inches(12), Inches(0.5),
             "Demo ejecutada · 11 tests en verde", size=24, bold=True, color=NAVY)

    metrics = [
        ("2", "títulos emitidos\n(101 Jaime · 102 Ginger)"),
        ("1", "revocación\n(folio 102)"),
        ("1", "duplicado\nrechazado"),
        ("11", "tests\npassing"),
    ]
    for i, (num, label) in enumerate(metrics):
        left = Inches(0.7 + i * 3.15)
        card(s, left, Inches(1.5), Inches(2.95), Inches(2.4))
        add_text(s, left + Inches(0.15), Inches(1.7), Inches(2.65), Inches(0.7),
                 num, size=36, bold=True, color=PURPLE, align=PP_ALIGN.CENTER)
        add_text(s, left + Inches(0.15), Inches(2.5), Inches(2.65), Inches(1.1),
                 label, size=13, color=MUTED, align=PP_ALIGN.CENTER)

    add_image_fit(s, EVID / "08_actividad_eventos.png", Inches(0.7), Inches(4.2), Inches(6.0), Inches(2.9))
    add_image_fit(s, EVID / "07_certificado_revocado_ginger.png", Inches(6.9), Inches(4.2), Inches(5.8), Inches(2.9))
    add_notes(
        s,
        "RESULTADOS (~40 s). Citar números: emitimos dos, verificamos, rechazamos duplicado, invalidamos Ginger. Actividad muestra Emitido/Emitido/Invalidado. Jaime sigue vigente para la demo en vivo.",
    )

    # ========== 7 COMPETITION ==========
    s = prs.slides.add_slide(blank)
    add_bg(s, LIGHT)
    add_bar(s, Inches(0), Inches(0.08), PURPLE)
    add_text(s, Inches(0.7), Inches(0.35), Inches(12), Inches(0.35),
             "C — COMPETITION  ·  Alternativas", size=14, bold=True, color=PURPLE)
    add_text(s, Inches(0.7), Inches(0.85), Inches(12), Inches(0.55),
             "Por qué no bastaba «otra base de datos»", size=24, bold=True, color=NAVY)

    rows = [
        ("BD centralizada", "Control y corrección fácil", "Confianza unilateral · historial editable"),
        ("Red permisionada", "Privacidad entre Ues", "El empleador externo no consulta sin convenio"),
        ("Nuestro registro EVM", "Verificación pública + firma + eventos", "Hay que diseñar bien la privacidad"),
    ]
    headers = ["Opción", "A favor", "En contra para este caso"]
    # header bar
    card(s, Inches(0.6), Inches(1.7), Inches(12.1), Inches(0.55), fill=NAVY)
    xs = [0.75, 3.6, 7.5]
    widths = [2.7, 3.7, 4.8]
    for i, h in enumerate(headers):
        add_text(s, Inches(xs[i]), Inches(1.8), Inches(widths[i]), Inches(0.4),
                 h, size=14, bold=True, color=WHITE)

    for r_i, row in enumerate(rows):
        top = Inches(2.4 + r_i * 1.35)
        card(s, Inches(0.6), top, Inches(12.1), Inches(1.2))
        for c_i, val in enumerate(row):
            add_text(s, Inches(xs[c_i]), top + Inches(0.35), Inches(widths[c_i]), Inches(0.7),
                     val, size=15, bold=(c_i == 0), color=NAVY)
    add_notes(
        s,
        "COMPETITION (~40 s). Comparar rápido BD vs permisionada vs nosotros. El argumento ganador: el empleador sin convenio. Cerrar: blockchain aporta confianza distribuida donde hoy hay intermediario opaco.",
    )

    # ========== 8 NORMATIVA ==========
    s = prs.slides.add_slide(blank)
    add_bg(s, LIGHT)
    add_bar(s, Inches(0), Inches(0.08), PURPLE)
    add_text(s, Inches(0.7), Inches(0.35), Inches(12), Inches(0.35),
             "Marco normativo y ético (Chile)", size=14, bold=True, color=PURPLE)
    add_text(s, Inches(0.7), Inches(0.8), Inches(12), Inches(0.55),
             "Inmutabilidad con responsabilidad", size=24, bold=True, color=NAVY)

    card(s, Inches(0.6), Inches(1.7), Inches(5.9), Inches(4.6))
    add_text(s, Inches(0.9), Inches(2.0), Inches(5.3), Inches(0.5),
             "Ley N° 19.628", size=18, bold=True, color=PURPLE)
    add_text(s, Inches(0.9), Inches(2.6), Inches(5.3), Inches(3.2),
             "Derecho al olvido vs. cadena inmutable.\n\n"
             "Respuesta de diseño: minimizar datos personales on-chain; "
             "guardar el detalle off-chain; on-chain solo el hash.\n\n"
             "Si se borran los datos off-chain, el hash queda huérfano e irreversible.",
             size=15, color=NAVY)

    card(s, Inches(6.8), Inches(1.7), Inches(5.9), Inches(4.6))
    add_text(s, Inches(7.1), Inches(2.0), Inches(5.3), Inches(0.5),
             "Ley N° 21.542", size=18, bold=True, color=PURPLE)
    add_text(s, Inches(7.1), Inches(2.6), Inches(5.3), Inches(3.2),
             "Si escala a nivel país, la llave emisora es infraestructura crítica.\n\n"
             "Una sola llave privada = punto único de falla/extorsión.\n\n"
             "Mitigación: multisig 2-de-3 (rectoría, registro, TI) + procedimientos de custodia.",
             size=15, color=NAVY)
    add_notes(
        s,
        "NORMATIVA (~45 s). Dos leyes, una frase cada una. 19.628: hash+off-chain. 21.542: multisig si escala. Ética: menos fraude, pero el error humano queda registrado → por eso existe invalidar.",
    )

    # ========== 9 CIERRE ==========
    s = prs.slides.add_slide(blank)
    add_bg(s, NAVY)
    add_bar(s, Inches(0), Inches(0.12), PURPLE)
    add_text(s, Inches(0.8), Inches(1.8), Inches(11.5), Inches(1.2),
             "En 5 minutos, lo esencial", size=32, bold=True, color=WHITE)
    add_bullet_block(s, Inches(1.0), Inches(3.2), Inches(11), Inches(2.5), [
        "Problema: verificar títulos sin intermediarios lentos ni fraude fácil.",
        "Solución: contrato + DApp; hash on-chain; firma institucional.",
        "Demo viva: emitir · verificar · rechazar duplicado · revocar.",
        "Normativa: privacidad con hash off-chain · custodia multisig a escala.",
    ], size=18, color=RGBColor(0xE2, 0xE8, 0xF0), bullet="→")
    add_text(s, Inches(0.8), Inches(6.4), Inches(11.5), Inches(0.4),
             "¿Preguntas?", size=20, bold=True, color=PURPLE, align=PP_ALIGN.CENTER)
    add_notes(
        s,
        "CIERRE (~20 s). Recapitular NABC en 4 líneas. Ofrecer demo en vivo si hay tiempo. Preparar respuestas: pérdida de llave del egresado; hackeo del owner; por qué no token; diferencia UTXO vs cuentas.",
    )

    # Guion aparte como última “slide” de apoyo (opcional printable) — mejor archivo md
    prs.save(OUT)
    print(f"OK → {OUT}")

    guion = ROOT / "docs" / "GUION_PRESENTACION_5MIN.md"
    guion.write_text(
        """# Guion de presentación NABC — 5 minutos

Usar junto a `Presentacion_EFT_NABC_5min.pptx`. Las notas del presentador también están en cada diapositiva.

| Minuto | Diapositiva | Qué decir (≈) |
|---|---|---|
| 0:00–0:15 | Portada | Quiénes somos y qué presentamos: registro inmutable de títulos. |
| 0:15–1:00 | N — Need | El problema del reclutador con un PDF: lento, falsificable, sin vigencia pública. |
| 1:00–1:50 | A — Approach | Tres actores: institución firma, cadena guarda folio+hash+activo, verificador consulta sin gas. |
| 1:50–2:35 | Decisiones | Sí: EVM, hash, MetaMask, revocación lógica. No: ERC-20, NFT vendible, DAO, oráculo, red cerrada. |
| 2:35–3:15 | Benefits | Verificación en segundos, integridad por hash, firma del owner, historial aunque se revoque. Mostrar credencial. |
| 3:15–3:55 | Resultados | 2 emisiones, 1 revocación, 1 duplicado rechazado, 11 tests. Mostrar actividad + revocado. |
| 3:55–4:35 | Competition | BD centralizada vs permisionada vs nosotros: gana la consulta pública sin convenio. |
| 4:35–5:00 | Normativa + cierre | 19.628 → hash/off-chain. 21.542 → multisig. Recap NABC. ¿Preguntas? |

## Respuestas cortas (por si preguntan)

- **¿Por qué blockchain y no una BD?** Porque el empleador necesita verificar sin confiar en un solo administrador que puede editar el historial.
- **¿Qué es el hash?** Huella del diploma: si alteran el PDF, no coincide.
- **¿Quién puede emitir?** Solo la wallet owner (institución), firmando en MetaMask.
- **¿Se puede borrar un título?** No se borra el pasado; se pone `activo = false` (revocación lógica).
- **¿Y el derecho al olvido?** Datos personales off-chain; on-chain el hash. Borrar lo off-chain deja el hash inútil.
- **¿Qué pasa si pierden la llave del egresado?** El registro sigue en la wallet antigua; hay que definir re-emisión a wallet nueva (limitación actual: una wallet = un certificado).
- **¿Qué pasa si hackean al owner?** Pueden emitir títulos falsos “válidos” → en producción, multisig.
- **¿Por qué no un token/DAO?** Un título no se vende; emitir no es votación anónima, es acto con responsable legal.
- **¿UTXO o cuentas?** Bitcoin = UTXO; Ethereum = cuentas y estado (nuestro mapping es estado).
""",
        encoding="utf-8",
    )
    print(f"OK → {guion}")


if __name__ == "__main__":
    build()
