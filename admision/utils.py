"""
Utilidades para generación de reportes PDF y Excel
RF-G11 (Reportes PDF) y RF-G12 (Reportes Excel)
CRM Admisión 360 - IES Público Chancay
"""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO
from datetime import datetime


# ============================================================
# CONSTANTES DE DISEÑO
# ============================================================

ANCHO, ALTO = A4
MARGEN_IZQ = 1 * inch
MARGEN_DER = ANCHO - 1 * inch
MARGEN_SUP = ALTO - 1 * inch
MARGEN_INF = 0.8 * inch
ANCHO_UTIL = MARGEN_DER - MARGEN_IZQ

COLOR_PRIMARIO = colors.HexColor('#1a5490')
COLOR_FONDO_PAR = colors.HexColor('#f0f4f8')


# ============================================================
# FUNCIONES AUXILIARES PARA EL PDF
# ============================================================

def dibujar_encabezado_pagina(c, titulo, numero_pagina, total_registros):
    """Dibuja el encabezado corporativo en CADA página"""
    # Título principal
    c.setFont("Helvetica-Bold", 16)
    c.setFillColor(COLOR_PRIMARIO)
    c.drawString(MARGEN_IZQ, MARGEN_SUP, "CRM Admisión 360")
    
    # Subtítulo
    c.setFont("Helvetica-Bold", 12)
    c.drawString(MARGEN_IZQ, MARGEN_SUP - 20, titulo)
    
    # Fecha y total (solo en primera página)
    if numero_pagina == 1:
        c.setFont("Helvetica", 9)
        c.setFillColor(colors.grey)
        c.drawString(MARGEN_IZQ, MARGEN_SUP - 40, 
                     f"Generado el: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        c.drawString(MARGEN_IZQ, MARGEN_SUP - 52, 
                     f"Total de registros: {total_registros}")
    
    # Línea separadora
    c.setStrokeColor(COLOR_PRIMARIO)
    c.setLineWidth(1.5)
    c.line(MARGEN_IZQ, MARGEN_SUP - 60, MARGEN_DER, MARGEN_SUP - 60)
    
    # Pie de página
    c.setFont("Helvetica-Oblique", 7)
    c.setFillColor(colors.grey)
    c.drawString(MARGEN_IZQ, 0.5 * inch, "IES Público Chancay - CRM Admisión 360")
    c.drawRightString(MARGEN_DER, 0.5 * inch, f"Página {numero_pagina}")
    
    # Reset de colores para el contenido
    c.setFillColor(colors.black)


def dibujar_encabezado_tabla(c, columnas, y_actual, alto_fila=18):
    """Dibuja el encabezado de la tabla con fondo azul"""
    # Fondo del encabezado
    c.setFillColor(COLOR_PRIMARIO)
    c.rect(MARGEN_IZQ, y_actual - 5, ANCHO_UTIL, alto_fila, fill=1, stroke=0)
    
    # Texto del encabezado
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(colors.white)
    
    x = MARGEN_IZQ + 10
    for col in columnas:
        c.drawString(x, y_actual, col['titulo'])
        x += col['ancho']
    
    # Reset
    c.setFillColor(colors.black)
    return y_actual - alto_fila - 5


# ============================================================
# FUNCIÓN PRINCIPAL PDF (CORREGIDA)
# ============================================================

def generar_reporte_pdf(queryset, titulo):
    """
    Genera reporte PDF profesional con encabezados en cada página.
    RF-G11
    """
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    
    # Definir columnas según el tipo de reporte
    if titulo == 'Reporte de Postulaciones':
        columnas = [
            {'titulo': 'Código', 'ancho': 90},
            {'titulo': 'Postulante', 'ancho': 160},
            {'titulo': 'Programa', 'ancho': 130},
            {'titulo': 'Estado', 'ancho': 120},
        ]
    else:  # Reporte de Evaluaciones
        columnas = [
            {'titulo': 'ID', 'ancho': 50},
            {'titulo': 'Postulante', 'ancho': 150},
            {'titulo': 'Tipo', 'ancho': 130},
            {'titulo': 'Puntaje', 'ancho': 100},
        ]
    
    # Posición Y inicial (después del encabezado)
    y = MARGEN_SUP - 75
    numero_pagina = 1
    fila_idx = 0
    alto_fila = 16
    
    # Dibujar encabezado de la primera página
    dibujar_encabezado_pagina(c, titulo, numero_pagina, queryset.count())
    
    # Dibujar encabezado de tabla
    y = dibujar_encabezado_tabla(c, columnas, y)
    
    # Dibujar datos
    c.setFont("Helvetica", 8)
    c.setFillColor(colors.black)
    
    for item in queryset[:200]:  # Limitar a 200 registros
        # Verificar si necesitamos nueva página
        if y < MARGEN_INF + 20:
            c.showPage()
            numero_pagina += 1
            y = MARGEN_SUP - 75
            # ✅ CLAVE: Redibujar encabezado de página y tabla
            dibujar_encabezado_pagina(c, titulo, numero_pagina, queryset.count())
            y = dibujar_encabezado_tabla(c, columnas, y)
            # ✅ CLAVE: Restaurar fuente para datos
            c.setFont("Helvetica", 8)
            c.setFillColor(colors.black)
        
        # Fondo alternado para mejor lectura
        if fila_idx % 2 == 0:
            c.setFillColor(COLOR_FONDO_PAR)
            c.rect(MARGEN_IZQ, y - 3, ANCHO_UTIL, alto_fila, fill=1, stroke=0)
            c.setFillColor(colors.black)
        
        # Dibujar celdas según el tipo de reporte
        x = MARGEN_IZQ + 10
        if titulo == 'Reporte de Postulaciones':
            valores = [
                str(item.codigo_postulacion),
                str(item.persona.nombre_completo)[:35],
                str(item.vacante.programa.nombre)[:25] if item.vacante else 'N/A',
                str(item.get_estado_display()),
            ]
        else:
            valores = [
                str(item.pk),
                str(item.postulacion.persona.nombre_completo)[:35],
                str(item.get_tipo_evaluacion_display()),
                f"{item.puntaje_obtenido}/{item.puntaje_maximo}",
            ]
        
        for col, valor in zip(columnas, valores):
            c.drawString(x, y, valor)
            x += col['ancho']
        
        y -= alto_fila
        fila_idx += 1
    
    # Guardar PDF
    c.save()
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    nombre_archivo = f"{titulo.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{nombre_archivo}"'
    return response


# ============================================================
# FUNCIONES EXCEL (Sin cambios - ya están bien)
# ============================================================

def generar_excel_personas(queryset):
    """Genera archivo Excel con lista de personas - RF-G12"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Interesados"
    
    # Estilos
    header_font = Font(bold=True, color="FFFFFF", size=12)
    header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Encabezados
    headers = ['ID', 'DNI', 'Nombres', 'Apellido Paterno', 'Apellido Materno', 
               'Correo', 'Teléfono', 'Estado', 'Canal', 'Programa', 'Fecha Registro']
    ws.append(headers)
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    # Datos
    for p in queryset:
        ws.append([
            p.pk,
            p.numero_documento,
            p.nombres,
            p.apellido_paterno,
            p.apellido_materno,
            p.correo,
            p.telefono,
            p.get_estado_display(),
            p.get_canal_display(),
            p.programa_interes.nombre if p.programa_interes else 'N/A',
            p.fecha_registro.strftime('%d/%m/%Y %H:%M') if p.fecha_registro else ''
        ])
    
    # Ajustar ancho de columnas
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 30)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Auto-filtro
    ws.auto_filter.ref = ws.dimensions
    
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="interesados_{datetime.now().strftime("%Y%m%d")}.xlsx"'
    wb.save(response)
    return response


def generar_excel_postulaciones(queryset):
    """Genera archivo Excel con lista de postulaciones - RF-G12"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Postulaciones"
    
    # Estilos
    header_font = Font(bold=True, color="FFFFFF", size=12)
    header_fill = PatternFill(start_color="2E75B6", end_color="2E75B6", fill_type="solid")
    
    # Encabezados
    headers = ['Código', 'Postulante', 'DNI', 'Programa', 'Convocatoria', 
               'Modalidad', 'Estado', 'Puntaje', 'Fecha']
    ws.append(headers)
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.font = header_font
        cell.fill = header_fill
    
    # Datos
    for p in queryset:
        ws.append([
            p.codigo_postulacion,
            p.persona.nombre_completo,
            p.persona.numero_documento,
            p.vacante.programa.nombre if p.vacante else 'N/A',
            p.vacante.convocatoria.nombre if p.vacante else 'N/A',
            p.modalidad.nombre if p.modalidad else 'N/A',
            p.get_estado_display(),
            float(p.puntaje_final) if p.puntaje_final else 0,
            p.fecha_postulacion.strftime('%d/%m/%Y %H:%M') if p.fecha_postulacion else ''
        ])
    
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="postulaciones_{datetime.now().strftime("%Y%m%d")}.xlsx"'
    wb.save(response)
    return response