from io import BytesIO
from xml.sax.saxutils import escape
from collections import Counter
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                                Table, TableStyle, Image, KeepTogether)
from reportlab.lib.utils import ImageReader
from modelos import FichaEjercicios
from conversor_matematico_pdf import agregar_texto_matematico
from generador import verificar_ficha
from cuadricula_ficha import obtener_filas_cuadricula
from estilos_ficha import (RUTA_LOGOTIPO, COLORES, ESTILOS_NIVELES, ORDEN_NIVELES,
    CONFIGURACION_PAGINA, CONFIGURACION_CUADRICULA, TIPOGRAFIA,
    TITULO_FICHA, TITULO_SOLUCIONARIO, INSTRUCCION_GENERAL, NOTA_VERIFICACION, PIE_PAGINA)


def color(valor):
    return colors.HexColor('#' + valor.lstrip('#'))


def exportar_pdf(ficha: FichaEjercicios, modo='completo',
                 modo_cuadricula='automatico', filas_personalizadas=8) -> bytes:
    if modo not in ('ejercicios', 'solucionario', 'completo'):
        raise ValueError('Modo de exportación no válido.')
    buffer = BytesIO()
    pagina = CONFIGURACION_PAGINA
    documento = SimpleDocTemplate(buffer,
        pagesize=(pagina['ancho_cm']*cm, pagina['alto_cm']*cm),
        leftMargin=pagina['margen_izquierdo_cm']*cm,
        rightMargin=pagina['margen_derecho_cm']*cm,
        topMargin=1.2*cm, bottomMargin=1.2*cm,
        title=ficha.titulo, author='GenEjec-IA')
    ancho = documento.width - 12
    elementos = []
    normal = ParagraphStyle('Texto', fontName='Helvetica', fontSize=10,
        leading=12, textColor=color(COLORES['texto']), spaceAfter=2)
    pequeno = ParagraphStyle('Nota', parent=normal, fontSize=8, leading=10,
        textColor=color(COLORES['texto_secundario']))
    titulo = ParagraphStyle('Titulo', parent=normal, fontName='Helvetica-Bold',
        fontSize=14, leading=17, alignment=1, textColor=color(COLORES['principal']))

    def texto(s, estilo=normal):
        return Paragraph(escape(str(s)), estilo)

    def caja(contenido, borde, fondo):
        tabla = Table([[contenido]], colWidths=[ancho])
        tabla.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,-1),color(fondo)),
            ('BOX',(0,0),(-1,-1),0.7,color(borde)),
            ('VALIGN',(0,0),(-1,-1),'TOP'),
            ('TOPPADDING',(0,0),(-1,-1),4),
            ('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        return tabla

    def encabezado(nombre):
        bloque = []
        if RUTA_LOGOTIPO.exists():
            w,h = ImageReader(str(RUTA_LOGOTIPO)).getSize()
            imagen = Image(str(RUTA_LOGOTIPO), width=3.5*cm, height=3.5*cm*h/w)
            imagen.hAlign = 'CENTER'
            bloque.append(imagen)
        else:
            bloque.append(texto('GenEjec-IA', titulo))
        bloque.append(texto(nombre, titulo))
        bloque.append(caja([texto('Grado: '+ficha.grado), texto('Tema: '+ficha.tema)],
                           COLORES['borde'], '#F1F5F9'))
        bloque.append(Spacer(1,5))
        elementos.append(KeepTogether(bloque))

    def cuadricula(filas):
        lado = CONFIGURACION_CUADRICULA['tamano_celda_cm']*cm
        columnas = max(1,int(ancho/lado))
        tabla = Table([['']*columnas for _ in range(filas)],
                      colWidths=[lado]*columnas, rowHeights=[lado]*filas, hAlign='LEFT')
        tabla.setStyle(TableStyle([
            ('GRID',(0,0),(-1,-1),max(.25,CONFIGURACION_CUADRICULA['grosor_linea']),color(COLORES['cuadricula'])),
            ('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0)]))
        return tabla

    def cabecera_nivel(ejercicio, solucion=False):
        estilo = ESTILOS_NIVELES[ejercicio.nivel]
        formato = ParagraphStyle('Nivel', parent=normal, fontName='Helvetica-Bold',
                                 textColor=color(estilo['color']))
        nombre = (f'Ejercicio {ejercicio.numero} | Nivel {ejercicio.nivel}' if solucion
                  else f'{ejercicio.numero:02d} / NIVEL {ejercicio.nivel.upper()}')
        return estilo, [texto(nombre, formato)]

    if modo in ('ejercicios','completo'):
        encabezado(TITULO_FICHA)
        elementos.extend([texto('Apellidos y nombres: ________________________________________'),
                          texto('Sección: ____________     Fecha: ____ / ____ / ______'),
                          texto(INSTRUCCION_GENERAL, pequeno)])
        for nivel in ORDEN_NIVELES:
            for ejercicio in ficha.ejercicios:
                if ejercicio.nivel != nivel:
                    continue
                estilo, contenido = cabecera_nivel(ejercicio)
                agregar_texto_matematico(contenido, ejercicio.enunciado, normal)
                bloque = [caja(contenido, estilo['color'], estilo['fondo'])]
                filas = obtener_filas_cuadricula(nivel, modo_cuadricula, filas_personalizadas)
                if filas:
                    bloque.extend([texto('Desarrollo:', pequeno), cuadricula(filas)])
                bloque.append(Spacer(1,4))
                elementos.append(KeepTogether(bloque))

    if modo == 'completo':
        elementos.append(PageBreak())

    if modo in ('solucionario','completo'):
        encabezado(TITULO_SOLUCIONARIO)
        resultados = verificar_ficha(ficha)
        estados = {r['numero']:r['estado'] for r in resultados}
        colores_estado = {'Correcto':COLORES['correcto'], 'Incorrecto':COLORES['incorrecto'],
                          'No verificable':COLORES['no_verificable']}
        for ejercicio in ficha.ejercicios:
            estilo, contenido = cabecera_nivel(ejercicio, True)
            for paso in ejercicio.procedimiento:
                agregar_texto_matematico(contenido, '• '+paso, normal)
            agregar_texto_matematico(contenido, 'Respuesta: '+ejercicio.respuesta_final, normal)
            estado = estados[ejercicio.numero]
            formato = ParagraphStyle('Estado', parent=normal, fontName='Helvetica-Bold',
                                     fontSize=9, textColor=color(colores_estado[estado]))
            contenido.append(texto('Verificación matemática: '+estado, formato))
            elementos.extend([caja(contenido, estilo['color'], estilo['fondo']), Spacer(1,4)])
        resumen = Counter(estados.values())
        datos = [('Total de ejercicios',len(resultados),COLORES['principal'],'#F1F5F9'),
                 ('Correctos',resumen['Correcto'],COLORES['correcto'],'#F0FDF4'),
                 ('Incorrectos',resumen['Incorrecto'],COLORES['incorrecto'],'#FEF2F2'),
                 ('No verificables',resumen['No verificable'],COLORES['no_verificable'],'#FFFBEB')]
        celdas = []
        reglas = [('GRID',(0,0),(-1,-1),.5,color(COLORES['borde']))]
        for i,(nombre,cantidad,tinta,fondo) in enumerate(datos):
            etiqueta = ParagraphStyle('Etiqueta',parent=normal,alignment=1,textColor=color(tinta),fontSize=9)
            numero = ParagraphStyle('Cantidad',parent=etiqueta,fontName='Helvetica-Bold',fontSize=16,leading=18)
            celdas.append([texto(nombre,etiqueta),texto(cantidad,numero)])
            reglas.append(('BACKGROUND',(i%2,i//2),(i%2,i//2),color(fondo)))
        tabla = Table([celdas[:2],celdas[2:]],colWidths=[ancho/2]*2)
        tabla.setStyle(TableStyle(reglas))
        bloque = [texto('Resumen de verificación matemática', ParagraphStyle('Resumen',parent=normal,
                    fontName='Helvetica-Bold',textColor=color(COLORES['principal']))),tabla]
        if resumen['Incorrecto']:
            bloque.append(texto('Advertencia: Existen respuestas incorrectas que requieren revisión docente.',pequeno))
        if resumen['No verificable']:
            bloque.append(texto('Nota: Algunos ejercicios requieren verificación manual.',pequeno))
        bloque.append(texto(NOTA_VERIFICACION,pequeno))
        elementos.append(KeepTogether(bloque))

    def pie(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica',8)
        canvas.setFillColor(color(COLORES['texto_secundario']))
        canvas.drawCentredString(doc.pagesize[0]/2,.65*cm,f'{PIE_PAGINA} | Página {doc.page}')
        canvas.restoreState()

    documento.build(elementos,onFirstPage=pie,onLaterPages=pie)
    return buffer.getvalue()
