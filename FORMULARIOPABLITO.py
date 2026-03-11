"""
FORMULARIOPABLITO.py
====================
Formulario interactivo de diagnóstico operativo para negocios de reparación técnica (servicios de PC).
Genera un PDF profesional con recomendaciones personalizadas.

Dependencias:
    pip install streamlit fpdf2

Uso:
    streamlit run FORMULARIOPABLITO.py
"""

import io
from datetime import date
import streamlit as st
from fpdf import FPDF

# ─────────────────────────────────────────────
# UTILIDAD: LIMPIEZA DE TEXTO PARA PDF
# ─────────────────────────────────────────────
def safe(text: str) -> str:
    """
    Convierte caracteres especiales/Unicode a equivalentes ASCII
    compatibles con la fuente Helvetica de fpdf2.
    """
    replacements = {
        "\u2013": "-",   # en dash  –
        "\u2014": "-",   # em dash  —
        "\u2018": "'",   # comilla izq '
        "\u2019": "'",   # comilla der '
        "\u201c": '"',   # comilla doble izq "
        "\u201d": '"',   # comilla doble der "
        "\u2022": "-",   # bullet   •
        "\u00e9": "e",   # é
        "\u00f3": "o",   # ó
        "\u00fa": "u",   # ú
        "\u00ed": "i",   # í
        "\u00e1": "a",   # á
        "\u00f1": "n",   # ñ
        "\u00fc": "u",   # ü
        "\u00e0": "a",   # à
        "\u00e8": "e",   # è
        "\u00ec": "i",   # ì
        "\u00f2": "o",   # ò
        "\u00f9": "u",   # ù
        "\u00c9": "E",   # É
        "\u00d3": "O",   # Ó
        "\u00da": "U",   # Ú
        "\u00cd": "I",   # Í
        "\u00c1": "A",   # Á
        "\u00d1": "N",   # Ñ
        "\u00dc": "U",   # Ü
        "\u00bf": "?",   # ¿
        "\u00a1": "!",   # ¡
        "\u00b0": " grados",  # °
        "\u2026": "...", # ellipsis …
        "\u00b7": "-",   # middle dot ·
        "\u2212": "-",   # minus sign −
        "\u00d7": "x",   # multiplication ×
        "\u00f7": "/",   # division ÷
        "\u20ac": "EUR", # €
        "\u00a9": "(c)", # ©
        "\u00ae": "(R)", # ®
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    # Fallback: eliminar cualquier caracter fuera del rango latin-1 básico
    return text.encode("latin-1", errors="replace").decode("latin-1")


# ─────────────────────────────────────────────
# CONFIGURACIÓN DE PÁGINA
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Diagnóstico Operativo | TechRepair Consulting",
    page_icon="🔧",
    layout="centered",
)


# ─────────────────────────────────────────────
# GENERADOR DE PDF
# ─────────────────────────────────────────────
class DiagnosticoPDF(FPDF):
    """Clase PDF con cabecera y pie de página corporativos."""

    BRAND_COLOR = (26, 82, 160)      # Azul corporativo
    ACCENT_COLOR = (230, 126, 34)    # Naranja acento
    LIGHT_GRAY = (245, 245, 245)
    DARK_GRAY = (80, 80, 80)

    def header(self):
        # Banda superior de color
        self.set_fill_color(*self.BRAND_COLOR)
        self.rect(0, 0, 210, 18, "F")
        # Título en banda
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 13)
        self.set_xy(10, 4)
        self.cell(0, 10, safe("TechRepair Consulting  |  Diagnostico Operativo"), ln=False)
        self.ln(20)

    def footer(self):
        self.set_y(-14)
        self.set_fill_color(*self.BRAND_COLOR)
        self.rect(0, self.get_y(), 210, 14, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "I", 8)
        self.set_y(-11)
        self.cell(0, 6, safe(f"Pagina {self.page_no()}  |  Documento confidencial  |  {date.today().strftime('%d/%m/%Y')}"), align="C")

    # ── Utilidades de layout ─────────────────

    def section_title(self, title: str) -> None:
        """Renderiza un titulo de seccion con fondo de acento."""
        self.ln(4)
        self.set_fill_color(*self.ACCENT_COLOR)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 11)
        self.cell(0, 8, safe(f"  {title}"), ln=True, fill=True)
        self.ln(2)
        self.set_text_color(*self.DARK_GRAY)

    def field_row(self, label: str, value: str) -> None:
        """Renderiza una etiqueta y su valor."""
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*self.BRAND_COLOR)
        self.cell(60, 6, safe(label + ":"), ln=False)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(*self.DARK_GRAY)
        self.multi_cell(0, 6, safe(value if value.strip() else "-"))
        self.set_xy(10, self.get_y())

    def bullet_item(self, text: str) -> None:
        """Renderiza un item de lista con vineta."""
        self.set_font("Helvetica", "", 9)
        self.set_text_color(*self.DARK_GRAY)
        self.set_x(14)
        self.cell(6, 6, "-", ln=False)
        self.multi_cell(0, 6, safe(text))
        self.set_x(10)

    def cover_block(self, negocio: str, responsable: str, fecha: str) -> None:
        """Bloque de portada con datos del cliente."""
        self.ln(6)
        self.set_fill_color(*self.LIGHT_GRAY)
        self.set_draw_color(*self.BRAND_COLOR)
        self.rect(10, self.get_y(), 190, 28, "DF")
        self.set_xy(14, self.get_y() + 4)
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(*self.BRAND_COLOR)
        self.cell(0, 8, safe(negocio), ln=True)
        self.set_x(14)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*self.DARK_GRAY)
        self.cell(0, 6, safe(f"Responsable: {responsable}   |   Fecha: {fecha}"), ln=True)
        self.ln(8)


# ─────────────────────────────────────────────
# FUNCIÓN PRINCIPAL: construye el PDF en memoria
# ─────────────────────────────────────────────
def generar_pdf(datos: dict) -> bytes:
    """
    Recibe el diccionario de respuestas del formulario y devuelve
    los bytes del PDF generado.
    """
    pdf = DiagnosticoPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    # ── PORTADA ──────────────────────────────
    pdf.cover_block(
        negocio=datos["negocio"] or "Sin nombre",
        responsable=datos["responsable"] or "No especificado",
        fecha=date.today().strftime("%d de %B de %Y"),
    )

    # ── SECCIÓN 1: Ciclo de vida del servicio ─
    pdf.section_title("1. Ciclo de Vida del Servicio")
    estados_sel = datos["estados_servicio"]
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*DiagnosticoPDF.DARK_GRAY)
    pdf.multi_cell(0, 6, safe("Estados activos en el flujo actual:"))
    for estado in estados_sel:
        pdf.bullet_item(estado)
    pdf.ln(2)
    pdf.field_row("Tiempo promedio de reparación", datos["tiempo_reparacion"])
    pdf.field_row("Herramienta de seguimiento actual", datos["herramienta_seguimiento"])

    # ── SECCIÓN 2: Puntos de dolor operativos ─
    pdf.section_title("2. Puntos de Dolor Operativos")
    dolores_sel = datos["puntos_dolor"]
    for dolor in dolores_sel:
        pdf.bullet_item(dolor)
    if datos["otros_dolores"].strip():
        pdf.bullet_item(f"Otros: {datos['otros_dolores']}")
    pdf.ln(2)
    pdf.field_row("Frecuencia de incidencias", datos["frecuencia_incidencias"])

    # ── SECCIÓN 3: Gestión de inventario ──────
    pdf.section_title("3. Gestión de Inventario")
    pdf.field_row("Sistema de inventario actual", datos["sistema_inventario"])
    pdf.field_row("Piezas con mayor rotación", datos["piezas_rotacion"])
    pdf.field_row("Problema principal de stock", datos["problema_stock"])

    # ── SECCIÓN 4: Comunicación con clientes ──
    pdf.section_title("4. Metas de Comunicación con Clientes")
    canales_sel = datos["canales_comunicacion"]
    pdf.multi_cell(0, 6, safe("Canales utilizados actualmente:"))
    for canal in canales_sel:
        pdf.bullet_item(canal)
    pdf.ln(2)
    pdf.field_row("Frecuencia de actualizaciones al cliente", datos["frecuencia_actualizaciones"])
    pdf.field_row("Meta de comunicación principal", datos["meta_comunicacion"])

    # ── SECCIÓN 5: Recomendaciones ─────────────
    pdf.add_page()
    pdf.section_title("5. Recomendaciones Técnicas Sugeridas")

    recomendaciones = _generar_recomendaciones(datos)
    for i, rec in enumerate(recomendaciones, 1):
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*DiagnosticoPDF.BRAND_COLOR)
        pdf.cell(0, 6, safe(f"  Rec. {i}"), ln=True)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(*DiagnosticoPDF.DARK_GRAY)
        pdf.set_x(16)
        pdf.multi_cell(0, 6, safe(rec))
        pdf.ln(1)

    # ── CIERRE ────────────────────────────────
    pdf.ln(6)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(150, 150, 150)
    pdf.multi_cell(0, 5, safe("Este diagnostico fue generado automaticamente con base en las respuestas proporcionadas. "
                         "Para un analisis personalizado en profundidad, contacte a un consultor certificado."))

    return bytes(pdf.output())


# ─────────────────────────────────────────────
# MOTOR DE RECOMENDACIONES AUTOMÁTICAS
# ─────────────────────────────────────────────
def _generar_recomendaciones(datos: dict) -> list[str]:
    """
    Genera una lista de recomendaciones basada en las respuestas
    detectadas en el formulario.
    """
    recs = []

    # Basadas en ciclo de vida
    estados = datos.get("estados_servicio", [])
    if "Diagnóstico inicial" not in estados:
        recs.append(
            "Incorporar una etapa formal de 'Diagnóstico inicial' al flujo de trabajo. "
            "Documentar el estado del equipo al ingreso reduce disputas con clientes y "
            "acelera la identificación del problema real."
        )
    if "Control de calidad" not in estados:
        recs.append(
            "Añadir un punto de 'Control de calidad' antes de la entrega. "
            "Una verificación de 5 minutos evita re-trabajos y mejora la satisfacción del cliente."
        )

    # Basadas en herramienta de seguimiento
    herramienta = datos.get("herramienta_seguimiento", "").lower()
    if any(kw in herramienta for kw in ["papel", "cuaderno", "ninguna", "manual", ""]):
        recs.append(
            "Migrar el registro de órdenes de servicio a un sistema digital (Google Sheets, Notion o "
            "un CRM liviano). Esto facilita búsquedas, estadísticas y comunicación con el cliente."
        )

    # Basadas en puntos de dolor
    dolores = datos.get("puntos_dolor", [])
    if "Falta de trazabilidad de equipos" in dolores:
        recs.append(
            "Implementar etiquetas físicas (código QR o número de serie interno) en cada equipo recibido. "
            "Vinculadas a una hoja de cálculo o sistema, eliminan la pérdida de equipos y mejoran la trazabilidad."
        )
    if "Demoras en diagnóstico" in dolores:
        recs.append(
            "Crear una checklist de diagnóstico estandarizada para los problemas más frecuentes "
            "(pantalla, batería, arranque lento). Reduce el tiempo de evaluación hasta un 40 %."
        )
    if "Dificultad para cotizar rápido" in dolores:
        recs.append(
            "Desarrollar una tabla de precios base actualizable para los servicios más solicitados. "
            "Con ella, el 80 % de las cotizaciones se pueden entregar al instante."
        )
    if "Pérdida de clientes sin seguimiento" in dolores:
        recs.append(
            "Establecer un protocolo de seguimiento post-servicio: enviar un mensaje de WhatsApp "
            "48 h después de la entrega mejora la fidelización y genera reseñas positivas."
        )

    # Basadas en inventario
    sistema_inv = datos.get("sistema_inventario", "").lower()
    if any(kw in sistema_inv for kw in ["ninguno", "manual", "papel", ""]):
        recs.append(
            "Registrar el inventario de piezas en una hoja de cálculo con alertas de stock mínimo. "
            "Evita compras urgentes a sobre-precio y quiebres de stock en piezas críticas."
        )
    if datos.get("problema_stock", "").strip():
        recs.append(
            f"Respecto al problema de stock detectado ({datos['problema_stock']}): considerar "
            "establecer un proveedor de respaldo y un punto de reorden automático para las piezas "
            "de mayor rotación."
        )

    # Basadas en comunicación
    canales = datos.get("canales_comunicacion", [])
    if len(canales) < 2:
        recs.append(
            "Diversificar los canales de contacto con el cliente. Combinar WhatsApp (urgencias) "
            "con un canal secundario (correo o Instagram) mejora la alcanzabilidad y la percepción profesional."
        )
    if datos.get("frecuencia_actualizaciones", "").lower() in ["nunca", "rara vez", ""]:
        recs.append(
            "Enviar actualizaciones proactivas de estado al menos en dos hitos clave: "
            "al recibir el equipo y al obtener el diagnóstico. Reduce llamadas entrantes y genera confianza."
        )

    # Recomendación universal de métricas
    recs.append(
        "Registrar semanalmente al menos 3 métricas básicas: número de órdenes ingresadas, "
        "tiempo promedio de resolución y tasa de re-trabajo. En 30 días tendrá datos accionables "
        "para mejorar la eficiencia operativa."
    )

    return recs


# ─────────────────────────────────────────────
# INTERFAZ STREAMLIT
# ─────────────────────────────────────────────
def main():
    # ── Encabezado ───────────────────────────
    st.markdown(
        "<h1 style='text-align:center; color:#1A52A0;'>🔧 Diagnóstico Operativo</h1>"
        "<p style='text-align:center; color:#555;'>Servicio de PC & Reparación Técnica</p>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.info(
        "Completá el formulario con la mayor precisión posible. "
        "Al finalizar, hacé clic en **Generar Diagnóstico** para obtener tu PDF personalizado."
    )

    # ── SECCIÓN 1: Datos del negocio ─────────
    st.subheader("📋 Datos del Negocio")
    col1, col2 = st.columns(2)
    with col1:
        negocio = st.text_input("Nombre del negocio *", placeholder="Ej: TechFix Soluciones")
    with col2:
        responsable = st.text_input("Responsable / Propietario *", placeholder="Ej: Pablo García")

    # ── SECCIÓN 2: Ciclo de vida ──────────────
    st.markdown("---")
    st.subheader("🔄 Ciclo de Vida del Servicio")

    ESTADOS_OPCIONES = [
        "Recepción del equipo",
        "Diagnóstico inicial",
        "Presupuesto enviado al cliente",
        "Reparación en curso",
        "Control de calidad",
        "Equipo listo para entrega",
        "Entregado / Cerrado",
    ]
    estados_servicio = st.multiselect(
        "¿Qué estados maneja tu flujo de trabajo actual? *",
        options=ESTADOS_OPCIONES,
        default=["Recepción del equipo", "Reparación en curso", "Entregado / Cerrado"],
    )

    col3, col4 = st.columns(2)
    with col3:
        tiempo_reparacion = st.selectbox(
            "Tiempo promedio de reparación",
            ["Menos de 1 dia", "1-2 dias", "3-5 dias", "Mas de 5 dias", "Variable"],
        )
    with col4:
        herramienta_seguimiento = st.text_input(
            "Herramienta actual de seguimiento",
            placeholder="Ej: Cuaderno, Google Sheets, ninguna…",
        )

    # ── SECCIÓN 3: Puntos de dolor ───────────
    st.markdown("---")
    st.subheader("⚠️ Puntos de Dolor Operativos")

    DOLORES_OPCIONES = [
        "Falta de trazabilidad de equipos",
        "Demoras en diagnóstico",
        "Dificultad para cotizar rápido",
        "Pérdida de clientes sin seguimiento",
        "Comunicación confusa con el cliente",
        "Desorganización del taller",
        "Falta de documentación interna",
    ]
    puntos_dolor = st.multiselect(
        "¿Cuáles son tus principales problemas operativos? *",
        options=DOLORES_OPCIONES,
    )
    otros_dolores = st.text_area(
        "Otros problemas no listados",
        placeholder="Describí brevemente cualquier otro inconveniente…",
        height=80,
    )
    frecuencia_incidencias = st.selectbox(
        "¿Con qué frecuencia surgen incidencias operativas?",
        ["Diariamente", "Varias veces por semana", "Una vez por semana", "Ocasionalmente"],
    )

    # ── SECCIÓN 4: Inventario ─────────────────
    st.markdown("---")
    st.subheader("📦 Gestión de Inventario")

    sistema_inventario = st.text_input(
        "¿Cómo gestionás tu inventario de piezas actualmente?",
        placeholder="Ej: Hoja de cálculo, sistema propio, ninguno…",
    )
    piezas_rotacion = st.text_area(
        "Piezas / insumos con mayor rotación",
        placeholder="Ej: pantallas LCD, baterías, pasta térmica, SSD…",
        height=80,
    )
    problema_stock = st.text_area(
        "Principal problema relacionado al stock",
        placeholder="Ej: quiebres frecuentes de pantallas, demora en proveedores…",
        height=80,
    )

    # ── SECCIÓN 5: Comunicación ───────────────
    st.markdown("---")
    st.subheader("📱 Comunicación con Clientes")

    CANALES_OPCIONES = ["WhatsApp", "Llamada telefónica", "Correo electrónico", "Instagram", "Presencial", "Otro"]
    canales_comunicacion = st.multiselect(
        "¿Qué canales usás para comunicarte con tus clientes? *",
        options=CANALES_OPCIONES,
        default=["WhatsApp"],
    )
    frecuencia_actualizaciones = st.selectbox(
        "¿Con qué frecuencia actualizás al cliente sobre su equipo?",
        ["Proactivamente en cada etapa", "Solo cuando el cliente pregunta", "Al finalizar la reparación", "Rara vez / Nunca"],
    )
    meta_comunicacion = st.text_area(
        "¿Cuál es tu principal meta de comunicación con clientes?",
        placeholder="Ej: reducir llamadas de consulta, mejorar la confianza, fidelizar…",
        height=80,
    )

    # ── VALIDACIÓN Y GENERACIÓN ───────────────
    st.markdown("---")

    if st.button("📄 Generar Diagnóstico", type="primary", use_container_width=True):

        # Validar campos obligatorios
        errores = []
        if not negocio.strip():
            errores.append("El **nombre del negocio** es obligatorio.")
        if not responsable.strip():
            errores.append("El **nombre del responsable** es obligatorio.")
        if not estados_servicio:
            errores.append("Seleccioná al menos un **estado del ciclo de vida**.")
        if not puntos_dolor and not otros_dolores.strip():
            errores.append("Indicá al menos un **punto de dolor operativo**.")
        if not canales_comunicacion:
            errores.append("Seleccioná al menos un **canal de comunicación**.")

        if errores:
            for e in errores:
                st.error(e)
        else:
            datos = {
                "negocio": negocio.strip(),
                "responsable": responsable.strip(),
                "estados_servicio": estados_servicio,
                "tiempo_reparacion": tiempo_reparacion,
                "herramienta_seguimiento": herramienta_seguimiento.strip(),
                "puntos_dolor": puntos_dolor,
                "otros_dolores": otros_dolores.strip(),
                "frecuencia_incidencias": frecuencia_incidencias,
                "sistema_inventario": sistema_inventario.strip(),
                "piezas_rotacion": piezas_rotacion.strip(),
                "problema_stock": problema_stock.strip(),
                "canales_comunicacion": canales_comunicacion,
                "frecuencia_actualizaciones": frecuencia_actualizaciones,
                "meta_comunicacion": meta_comunicacion.strip(),
            }

            with st.spinner("Generando tu diagnóstico en PDF…"):
                try:
                    pdf_bytes = generar_pdf(datos)
                    nombre_archivo = f"diagnostico_{negocio.replace(' ', '_').lower()}_{date.today()}.pdf"

                    st.success("✅ Diagnóstico generado correctamente. Hacé clic para descargar.")
                    st.download_button(
                        label="⬇️ Descargar PDF",
                        data=pdf_bytes,
                        file_name=nombre_archivo,
                        mime="application/pdf",
                        use_container_width=True,
                    )
                except Exception as exc:
                    st.error(f"Ocurrió un error al generar el PDF: {exc}")

    # ── Pie de formulario ─────────────────────
    st.markdown("---")
    st.caption("TechRepair Consulting  •  Diagnóstico Operativo v1.0  •  Documento confidencial")


# ─────────────────────────────────────────────
if __name__ == "__main__":
    main()
