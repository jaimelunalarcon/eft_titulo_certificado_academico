#!/usr/bin/env python3
"""Genera el informe EFT en formato DOCX con evidencias embebidas."""

from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(__file__).resolve().parents[1]
EVID = ROOT / "evidencias"
OUT = ROOT / "docs" / "Informe_EFT_Registro_Titulos_Academicos.docx"


def set_run_font(run, size=11, bold=False, italic=False, color=None):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color


def add_heading_custom(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16 if level == 1 else 12)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    sizes = {1: 16, 2: 13, 3: 12}
    set_run_font(run, size=sizes.get(level, 12), bold=True, color=RGBColor(0x0A, 0x25, 0x40))
    return p


def add_para(doc, text, *, first_line=True, size=11, italic=False, bold=False, space_after=8):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    if first_line:
        pf.first_line_indent = Cm(0.75)
    run = p.add_run(text)
    set_run_font(run, size=size, italic=italic, bold=bold)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(12)
    run = p.add_run(text)
    set_run_font(run, size=9, italic=True, color=RGBColor(0x42, 0x54, 0x66))
    return p


def add_image(doc, path, width_cm=14.5, caption=None):
    if not path.exists():
        add_para(doc, f"[Imagen no encontrada: {path.name}]", first_line=False, italic=True)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    if caption:
        add_caption(doc, caption)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        set_run_font(run, size=9, bold=True, color=RGBColor(0x0A, 0x25, 0x40))
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), "E8EEF6")
        shading.set(qn("w:val"), "clear")
        cell._tePr = cell._tc.get_or_add_tcPr()
        cell._tc.get_or_add_tcPr().append(shading)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = table.rows[r_i + 1].cells[c_i]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            set_run_font(run, size=8)
    doc.add_paragraph()


def build():
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # Portada
    for _ in range(2):
        doc.add_paragraph()
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("EVALUACIÓN FINAL TRANSVERSAL")
    set_run_font(r, size=14, bold=True, color=RGBColor(0x0A, 0x25, 0x40))

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("Registro Inmutable de Títulos Académicos\nsobre Blockchain")
    set_run_font(r, size=18, bold=True, color=RGBColor(0x0A, 0x25, 0x40))

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run(
        "Asignatura: Fundamentos de Blockchain (BCY0010)\n"
        "Encargo grupal — Informe técnico\n"
        "DUOC UC — 2025"
    )
    set_run_font(r, size=11, color=RGBColor(0x42, 0x54, 0x66))

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run(
        "\nProyecto: eft_titulo_certificado_academico\n"
        "Contrato: AcademicCertificates.sol\n"
        "Red de demostración: Hardhat Localhost (chainId 31337)\n"
        "Dirección del contrato: 0x5FbDB2315678afecb367f032d93F642f64180aa3"
    )
    set_run_font(r, size=10)

    doc.add_page_break()

    # ========== 1.1 ==========
    add_heading_custom(doc, "1.1 Resumen ejecutivo", 1)
    add_para(
        doc,
        "El fraude y la verificación lenta de títulos profesionales siguen afectando a instituciones "
        "educativas, empleadores y egresados. Este proyecto propone un registro inmutable de certificados "
        "académicos sobre Ethereum: la institución emite, cualquier tercero verifica sin permisos y solo "
        "el administrador puede revocar. La solución combina un smart contract en Solidity "
        "(AcademicCertificates) con una aplicación web React + ethers.js + MetaMask. On-chain se "
        "persiste el folio, un hash Keccak-256 del diploma y el estado de vigencia; los datos personales "
        "sensibles se tratan como información off-chain. La arquitectura descarta tokens fungibles y DAOs "
        "de gobernanza —inadecuados para un acto con responsabilidad legal— y no requiere oráculos, porque "
        "el hecho a registrar lo genera y firma la propia institución. En la demostración local se emitieron "
        "dos títulos (folios 101 y 102), se verificaron públicamente, se rechazó una emisión duplicada y se "
        "revocó el segundo certificado, dejando trazabilidad en eventos on-chain. Once pruebas unitarias "
        "validan el control de acceso, las validaciones de seguridad y el flujo de revocación. El informe "
        "documenta la ruta de decisión tecnológica, la implementación, la evaluación de riesgos y el "
        "marco normativo chileno (Leyes N° 19.628 y N° 21.542).",
        first_line=True,
    )

    # ========== 1.2 ==========
    add_heading_custom(doc, "1.2 Introducción", 1)
    add_para(
        doc,
        "En Chile, la autenticidad de un título profesional aún depende con frecuencia de oficios, "
        "consultas manuales a la institución emisora o documentos en papel fáciles de falsificar. "
        "Ese modelo concentra la confianza en intermediarios, introduce demoras y deja poco rastro "
        "público cuando un certificado es alterado o revocado. La crisis de confianza digital —y el "
        "riesgo de que un mismo documento se presente como válido en contextos distintos sin forma "
        "sencilla de comprobarlo— motiva buscar un registro compartido, transparente y resistente "
        "a la manipulación unilateral.",
    )
    add_para(
        doc,
        "El problema que aborda este proyecto es, por tanto, doble: (1) permitir que un empleador o "
        "tercero verifique en segundos si una wallet posee un título vigente, sin depender de un "
        "call-center institucional; y (2) que la institución conserve la autoridad de emitir y "
        "revocar, con firma criptográfica y sin poder reescribir la historia de la cadena. Se "
        "optó por un caso de identidad académica (no financiera): no hay intercambio de valor ni "
        "mercado de títulos, sino un libro contable de credenciales.",
    )
    add_para(
        doc,
        "La decisión de proyecto fue construir una DApp de tres roles —institución, egresado y "
        "verificador— sobre un contrato Ownable con emisión, invalidación lógica y consulta pública. "
        "Se privilegió la claridad pedagógica y la demostrabilidad frente a una solución productiva "
        "completa (sin SBT ni multisig en código, pero diseñados como fase 2).",
    )

    # ========== 1.3 ==========
    add_heading_custom(doc, "1.3 Explicación de la ruta de decisiones", 1)
    add_para(
        doc,
        "La ruta crítica partió de una pregunta: ¿qué debe ser inmutable y qué puede vivir fuera "
        "de la cadena? Se decidió que la verdad sobre la vigencia del título (folio, hash del "
        "diploma, activo/inactivo y asociación a una wallet) vive on-chain; el PDF y los datos "
        "personales detallados, off-chain. Esa separación permite verificación pública sin "
        "exponer de más, y abre la puerta a ejercer cancelación de datos personales sin pretender "
        "borrar bloques históricos.",
    )
    add_para(
        doc,
        "Se eligió la familia Ethereum (EVM) con Solidity 0.8.20, Hardhat y OpenZeppelin "
        "(Ownable, ReentrancyGuard) por el ecosistema de herramientas, la abundancia de "
        "documentación y la posibilidad de demostrar el flujo en Remix o en un nodo local. "
        "Frente a Bitcoin u otras cadenas no programables, Ethereum ofrece contratos con "
        "lógica de negocio (emisión condicionada, revocación, eventos). Frente a una "
        "blockchain permisionada (Hyperledger Fabric/Besu), una red pública o de prueba "
        "compatible con EVM preserva la propiedad clave del caso: que cualquier empleador "
        "verifique sin convenios previos.",
    )
    add_para(
        doc,
        "Se descartó modelar el título como token fungible (ERC-20): un título no es divisible "
        "ni intercambiable. Un NFT transferible tampoco: permitiría vender la credencial. La "
        "variante soulbound (intransferible) se deja como evolución; el registro por mapping "
        "ya cumple la función autoritativa. Tampoco se adoptó una DAO: emitir o revocar "
        "títulos exige responsabilidad legal identificable; se prefiere multisig institucional "
        "en producción. Los oráculos (p. ej. Chainlink) no se integraron: el dato “esta "
        "persona se tituló” lo genera la institución y lo firma con su llave al enviar la "
        "transacción; un oráculo solo añadiría un tercero de confianza.",
    )
    add_para(
        doc,
        "Para la interfaz se eligió React + Vite + ethers.js v6 + MetaMask, de modo que la "
        "institución firme emisiones/revocaciones, el egresado consulte su wallet y el "
        "verificador opere sin wallet ni gas. La red de demo fue Hardhat Localhost (chainId "
        "31337); en producción se contempla una L2 de Ethereum (p. ej. Base o Arbitrum) por "
        "costo y seguridad heredada.",
    )

    # ========== 1.4 ==========
    add_heading_custom(doc, "1.4 Desarrollo", 1)

    add_heading_custom(doc, "A. Análisis de las tecnologías", 2)
    add_para(
        doc,
        "La tabla siguiente resume la evaluación de alternativas frente a los criterios del "
        "caso: verificabilidad pública, trazabilidad, control institucional, privacidad y costo.",
        first_line=False,
    )
    add_table(
        doc,
        ["Alternativa", "Ventajas", "Desventajas para este caso"],
        [
            [
                "Base de datos centralizada (MINEDUC / institución)",
                "Control total, corrección fácil (UPDATE), bajo costo operativo conocido",
                "Confianza unilateral; verificación lenta; historial editable sin rastro público",
            ],
            [
                "Hyperledger / red permisionada",
                "Privacidad y gobernanza entre universidades",
                "El empleador externo no verifica sin membresía; pierde el valor “cualquiera consulta”",
            ],
            [
                "ERC-20 / mercado de tokens",
                "Liquidez y tooling DeFi maduro",
                "Incentiva comercializar títulos; regulación financiera sin beneficio pedagógico",
            ],
            [
                "NFT ERC-721 transferible",
                "Portabilidad visual en wallet",
                "El título se puede vender; rompe el vínculo persona–credencial",
            ],
            [
                "Registro EVM + hash (opción adoptada)",
                "Verificación pública, eventos auditables, firma con wallet, costo bajo en L2",
                "Datos mal diseñados on-chain chocan con privacidad; errores quedan en el historial",
            ],
        ],
    )
    add_para(
        doc,
        "Sobre criptografía aplicada: el hash Keccak-256 del contenido del diploma actúa como "
        "huella de integridad. Si el PDF se altera, el hash deja de coincidir. La autenticidad "
        "de la emisión se apoya en criptografía asimétrica: solo quien posee la llave privada "
        "del owner puede firmar emitirCertificado o invalidarCertificado en MetaMask. Las "
        "wallets (direcciones públicas) identifican al egresado sin revelar la llave privada.",
    )
    add_para(
        doc,
        "Respecto de la estructura de la cadena: Ethereum organiza el estado en bloques "
        "encadenados por hash; los árboles de Merkle permiten demostrar inclusión eficiente "
        "de transacciones. A diferencia del modelo UTXO de Bitcoin, Ethereum usa un modelo "
        "de cuentas y estado: el mapping certificados[wallet] es precisamente un fragmento "
        "de ese estado global. La inmutabilidad no impide cambiar el flag activo: impide "
        "borrar el hecho histórico de que alguna vez se emitió o se revocó.",
    )

    add_heading_custom(doc, "B. Implementación de la tecnología", 2)
    add_para(
        doc,
        "El contrato AcademicCertificates define un struct Certificado (idCertificado, "
        "nombreGraduado, hashContenido, activo), un mapping público wallet → certificado y "
        "tres operaciones: emitirCertificado (solo owner, con nonReentrant), "
        "invalidarCertificado (solo owner) y verificarCertificado (view pública). Las "
        "validaciones implementadas impiden emitir a la dirección cero, duplicar "
        "certificados por wallet, registrar hashes vacíos, revocar lo inexistente o "
        "inactivo, y consultar wallets sin credencial vigente. Los eventos "
        "CertificadoEmitido y CertificadoInvalidado alimentan la pista de auditoría del frontend.",
    )
    add_para(
        doc,
        "El frontend React expone cinco vistas: verificar (sin wallet), emitir, invalidar, "
        "mi credencial y actividad. Al verificar un título revocado, la interfaz distingue "
        "ese caso del de “nunca emitido” leyendo el mapping histórico, aunque la función "
        "pública de verificación revierta. El despliegue local se realizó con Hardhat; la "
        "cuenta #0 del nodo actúa como institución y otras cuentas como egresados.",
        first_line=True,
    )

    add_heading_custom(doc, "Evidencias de despliegue y entorno", 3)
    add_image(
        doc,
        EVID / "11_despliegue_contrato.png",
        14.0,
        "Figura 1. Despliegue exitoso del contrato AcademicCertificates en Hardhat Localhost "
        "(dirección 0x5FbDB2315678afecb367f032d93F642f64180aa3; owner 0xf39F…2266).",
    )
    add_image(
        doc,
        EVID / "10_nodo_llamada_owner.png",
        14.0,
        "Figura 2. Nodo Hardhat procesando el despliegue (gas 707.163) y llamadas al contrato, "
        "incluida AcademicCertificates#owner.",
    )
    add_image(
        doc,
        EVID / "14_metamask_institucion_localhost.png",
        11.0,
        "Figura 3. MetaMask configurada en la red Hardhat Localhost con la cuenta de la institución "
        "y saldo de prueba.",
    )
    add_image(
        doc,
        EVID / "01-02_contrato_detectado_y_rol_institucion.jpg",
        14.0,
        "Figura 4. DApp con el contrato detectado, owner on-chain y rol Institución conectado.",
    )
    add_image(
        doc,
        EVID / "15_rol_egresado.jpg",
        14.0,
        "Figura 5. Misma aplicación con la wallet del egresado (rol verificador/egresado). "
        "El cambio de rol corresponde al cambio de llave, no a un menú interno.",
    )

    add_heading_custom(doc, "Evidencias de emisión, verificación y auditoría", 3)
    add_image(
        doc,
        EVID / "03-04_emision_y_firma_ginger.png",
        14.0,
        "Figura 6. Emisión del folio 102 (Ginger araya Oro) y solicitud de firma en MetaMask "
        "por parte de la institución.",
    )
    add_image(
        doc,
        EVID / "13_verificacion_ginger_vigente.jpg",
        14.0,
        "Figura 7. Verificación pública del folio 102 en estado VIGENTE (antes de la revocación).",
    )
    add_image(
        doc,
        EVID / "05_verificacion_jaime_vigente.png",
        14.0,
        "Figura 8. Verificación pública del folio 101 (Jaime Luna Alarcón), certificado vigente.",
    )
    add_image(
        doc,
        EVID / "06_mi_credencial_jaime.jpg",
        14.0,
        "Figura 9. Vista «Mi credencial» del egresado: la wallet conectada consulta su propio título.",
    )
    add_image(
        doc,
        EVID / "07a_invalidacion_ginger_confirmada.png",
        14.0,
        "Figura 10. Invalidación del folio 102 confirmada on-chain "
        "(tx 0x41f2ae57365f572efd000b6ba387809d2300698cfe4109dd4ab568fe89017122).",
    )
    add_image(
        doc,
        EVID / "07_certificado_revocado_ginger.png",
        14.0,
        "Figura 11. Resultado de verificación tras la revocación: el historial permanece, "
        "pero el título ya no acredita vigencia.",
    )
    add_image(
        doc,
        EVID / "12_emision_duplicada_rechazada.png",
        14.0,
        "Figura 12. Intento de emitir un nuevo certificado a una wallet que ya posee registro: "
        "el contrato revierte con «Esta wallet ya posee un certificado registrado».",
    )
    add_image(
        doc,
        EVID / "08_actividad_eventos.png",
        14.0,
        "Figura 13. Pista de auditoría: eventos Emitido #101, Emitido #102 e Invalidado #102 "
        "con bloque y hash de transacción.",
    )
    add_image(
        doc,
        EVID / "09_tests_11_passing.png",
        14.0,
        "Figura 14. Suite Hardhat: 11 pruebas unitarias en verde (owner, emisión, "
        "restricción non-owner, validaciones, verificación y revocación).",
    )

    add_heading_custom(doc, "Registro de la demostración", 3)
    add_para(doc, "Resumen de los registros persistidos durante la demo:", first_line=False)
    add_table(
        doc,
        ["Folio", "Egresado", "Wallet", "Estado final"],
        [
            ["101", "Jaime Luna Alarcón", "0x7099…79C8", "Activo"],
            ["102", "Ginger araya Oro", "0x3C44…93BC", "Revocado"],
        ],
    )
    add_para(doc, "Costos de gas observados en la red local:", first_line=False)
    add_table(
        doc,
        ["Operación", "Bloque", "Gas usado (aprox.)"],
        [
            ["Despliegue del contrato", "1", "707.163"],
            ["Emisión folio 101", "2", "119.097"],
            ["Emisión folio 102", "3", "119.049"],
            ["Invalidación folio 102", "4", "30.472"],
        ],
    )

    add_heading_custom(doc, "C. Evaluación de la implementación", 2)
    add_para(
        doc,
        "La implementación cumplió el flujo completo: despliegue, emisión firmada, verificación "
        "sin gas, rechazo de duplicados, revocación lógica y lectura de eventos. Las pruebas "
        "automatizadas cubren tanto el camino feliz como los reverts esperados. A nivel de "
        "experiencia, se constató que la confusión entre dirección de wallet y dirección de "
        "contrato es el error más frecuente en usuarios nuevos; se mitigó en la DApp detectando "
        "código de contrato (getCode) y guiando el uso de la dirección correcta.",
    )
    add_para(
        doc,
        "Problemas encontrados y aprendizajes. (1) Mezclar la cuenta owner (0xf39F…) con la "
        "dirección del contrato (0x5FbD…) impedía cualquier llamada útil: son tipos distintos "
        "de direcciones. (2) MetaMask numera cuentas según el historial del usuario, no según "
        "Hardhat; la identificación fiable es por terminación de la dirección, no por el nombre "
        "«Account 1». (3) El error «could not coalesce» al conectar se resolvió solicitando "
        "cuentas y chainId directamente al proveedor de MetaMask, sin agrupar peticiones vía "
        "ethers en ese paso.",
    )
    add_para(
        doc,
        "Limitaciones reconocidas. El campo nombreGraduado aún se almacena en texto plano "
        "on-chain (herencia de la plantilla pedagógica); en un entorno productivo debería "
        "persistirse solo el hash de la combinación nombre+RUT+folio (u otra construcción), "
        "con los datos legibles off-chain, para alinear mejor el diseño con el derecho a la "
        "cancelación de datos personales. Tras una revocación, la misma wallet no puede recibir "
        "un nuevo certificado (el folio queda ocupado): la re-emisión real exigiría una wallet "
        "nueva o un rediseño del modelo. El owner es una sola llave; a escala país debería "
        "custodiarse con multisig. La red local es efímera: al reiniciar el nodo se pierde el "
        "estado (para persistencia pública se requiere Sepolia u otra red).",
    )
    add_para(
        doc,
        "Riesgos y oportunidades. Oportunidades: verificación en segundos, detección de "
        "diplomas alterados por mismatch de hash, auditoría pública vía eventos y costo "
        "marginal bajo en L2. Riesgos: compromiso de la llave owner (emisión fraudulenta "
        "«válida»), pérdida de la wallet del egresado (el registro sigue, pero hay que "
        "definir re-emisión), y la tensión ética entre inmutabilidad e error humano. No "
        "se introdujo un mercado de tokens precisamente para no crear incentivos de "
        "tráfico de credenciales.",
    )
    add_para(
        doc,
        "Marco normativo y ético (Chile). La Ley N° 19.628 sobre protección de la vida "
        "privada tensiona el derecho al olvido con la inmutabilidad de la cadena: por eso "
        "la estrategia correcta es minimizar datos personales on-chain y conservar el "
        "detalle off-chain, de modo que borrar lo off-chain deje el hash on-chain "
        "irreversible e inútil para reidentificar. La Ley N° 21.542 sobre infraestructura "
        "crítica de información implica que, si el sistema escalara a nivel nacional, la "
        "custodia de la llave emisora y la resiliencia de los nodos dejarían de ser un "
        "detalle de TI: exigirían controles reforzados (multisig, procedimientos de "
        "contingencia). Éticamente, el sistema reduce incentivos al fraude de títulos "
        "en papel, pero obliga a la institución a asumir que un error de digitación "
        "queda registrado para siempre —de ahí la importancia del flujo de revocación "
        "y de procesos humanos previos a firmar la transacción.",
    )

    # ========== 1.5 ==========
    add_heading_custom(doc, "1.5 Conclusión", 1)
    add_para(
        doc,
        "El equipo construyó y demostró un registro inmutable de títulos académicos "
        "funcional: contrato con validaciones, DApp de tres roles, pruebas unitarias y "
        "evidencia de emisión, verificación, rechazo de duplicados y revocación. La "
        "ruta de decisión priorizó verificabilidad pública y responsabilidad institucional "
        "por encima de patrones DeFi (tokens, DAO, oráculos) que no aportan al caso. Los "
        "principales hallazgos son: (a) la separación hash on-chain / datos off-chain es "
        "el punto de equilibrio entre transparencia y privacidad; (b) la firma con wallet "
        "es el mecanismo concreto de autenticidad de la institución; (c) la revocación "
        "lógica preserva el historial sin fingir borrado; y (d) los mayores riesgos no "
        "son de sintaxis Solidity, sino de custodia de llaves, diseño de datos personales "
        "y gobernanza operativa. Como trabajo futuro inmediato se propone migrar a "
        "solo-hash on-chain, desplegar en Sepolia/L2, adoptar multisig para el owner y "
        "evaluar un SBT intransferible sincronizado con el flag activo.",
    )

    # ========== 1.6 ==========
    add_heading_custom(doc, "1.6 Bibliografía", 1)
    refs = [
        "American Psychological Association. (2020). Publication manual of the American Psychological Association (7.ª ed.). https://apastyle.apa.org/",
        "Biblioteca del Congreso Nacional de Chile. (1999). Ley N° 19.628 sobre protección de la vida privada. https://www.bcn.cl/leychile/navegar?idNorma=141505",
        "Biblioteca del Congreso Nacional de Chile. (2023). Ley N° 21.542 que establece normas sobre infraestructura crítica de la información. https://www.bcn.cl/leychile/",
        "Ethereum Foundation. (s. f.). Ethereum development documentation. https://ethereum.org/developers/",
        "MetaMask. (s. f.). MetaMask documentation. https://docs.metamask.io/",
        "Nomic Foundation. (s. f.). Hardhat documentation. https://hardhat.org/docs",
        "OpenZeppelin. (s. f.). OpenZeppelin Contracts. https://docs.openzeppelin.com/contracts/",
        "Wood, G. (2014). Ethereum: A secure decentralised generalised transaction ledger (Yellow Paper). https://ethereum.github.io/yellowpaper/paper.pdf",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.25)
        p.paragraph_format.first_line_indent = Cm(-1.25)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        run = p.add_run(ref)
        set_run_font(run, size=10)

    # ========== 1.7 ==========
    add_heading_custom(doc, "1.7 Declaración de autoría", 1)
    add_para(
        doc,
        "Los/las autores/as declaran que el presente informe y el desarrollo asociado "
        "al proyecto fueron elaborados con al menos un 80 % de autoría humana. Se "
        "utilizaron herramientas de apoyo (incluido software de asistencia) para "
        "acelerar tareas mecánicas de redacción, maquetación y depuración, sin "
        "sustituir las decisiones técnicas, el análisis crítico, la experimentación "
        "en laboratorio ni la responsabilidad sobre el contenido entregado. El código "
        "del contrato, las pruebas, la interfaz y las evidencias adjuntas corresponden "
        "al trabajo del equipo sobre la plantilla base del curso.",
        first_line=True,
    )
    add_para(
        doc,
        "Declaración: el desarrollo del informe se considera válido en la medida en que "
        "cumple el criterio de autoría humana exigido por la evaluación.",
        first_line=True,
        italic=True,
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"OK → {OUT}")


if __name__ == "__main__":
    build()
