"""Presentación de apoyo a la reunión con gráficos NATIVOS de PowerPoint (editables)."""
import numpy as np
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from extend import *
import subtext as ST

OUT = '/projects/sandbox/analisis-cuatro-u/resultados/Apoyo_reunion_Alianza_4U.pptx'
HEX = {'navy': '1F3864', 'blue': '2E75B6', 'light': 'BDD7EE', 'sky': '9DC3E6', 'orange': 'C55A11', 'grey': 'A5A5A5',
       'lgrey': 'D9D9D9', 'red': 'C00000', 'green': '548235', 'purple': '7030A0', 'e7': 'E7E6E6'}
C = {k: RGBColor.from_string(v) for k, v in HEX.items()}
F = df[df['Grupo'] == 'Financiado']
W, H = Inches(13.333), Inches(7.5)


def pc(mask, base=None):
    m = pd.Series(mask)
    return round(100 * m.sum() / (len(m) if base is None else base), 1)


# ------------------------------------------------------------------ helpers de gráficos nativos
def bar(slide, x, y, w, h, cats, series, title=None, horizontal=True, stacked=False, pct=True, vmax=None,
        legend=None, font=11, label_color=None, gap=60, overlap=None):
    """series: lista de (nombre, valores, color o lista de colores por punto)."""
    cd = CategoryChartData()
    cd.categories = [c.replace('\n', ' ') for c in cats]
    for name, vals, _ in series:
        cd.add_series(name, [float(v) for v in vals])
    if horizontal:
        ct = XL_CHART_TYPE.BAR_STACKED if stacked else XL_CHART_TYPE.BAR_CLUSTERED
    else:
        ct = XL_CHART_TYPE.COLUMN_STACKED if stacked else XL_CHART_TYPE.COLUMN_CLUSTERED
    gf = slide.shapes.add_chart(ct, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.font.size = Pt(font)
    ch.font.name = 'Calibri'
    if title:
        ch.has_title = True
        ch.chart_title.text_frame.text = title
        p = ch.chart_title.text_frame.paragraphs[0]
        p.runs[0].font.size = Pt(font + 1)
        p.runs[0].font.bold = True
    else:
        ch.has_title = False
    plot = ch.plots[0]
    plot.gap_width = gap
    if overlap is not None:
        plot.overlap = overlap
    elif stacked:
        plot.overlap = 100
    fmt = '0"%"' if pct else '0'
    for s, (name, vals, col) in zip(plot.series, series):
        s.format.fill.solid()
        if isinstance(col, list):
            s.format.fill.fore_color.rgb = C[col[0]]
            for i, cc in enumerate(col):
                pt = s.points[i]
                pt.format.fill.solid()
                pt.format.fill.fore_color.rgb = C[cc]
        else:
            s.format.fill.fore_color.rgb = C[col]
        s.has_data_labels = True if not stacked else True
        dl = s.data_labels
        dl.number_format = fmt
        dl.number_format_is_linked = False
        dl.font.size = Pt(font - 1)
        if stacked:
            dl.position = XL_LABEL_POSITION.CENTER
            dl.font.color.rgb = RGBColor(255, 255, 255)
        else:
            dl.position = XL_LABEL_POSITION.OUTSIDE_END
    va = ch.value_axis
    va.has_major_gridlines = False
    va.visible = False if not stacked else True
    va.minimum_scale = 0
    if vmax:
        va.maximum_scale = vmax
    va.tick_labels.number_format = fmt
    va.tick_labels.number_format_is_linked = False
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(font)
    ca.format.line.color.rgb = C['grey']
    if horizontal:
        ca.reverse_order = True
    if legend or len(series) > 1:
        ch.has_legend = True
        ch.legend.position = legend or XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(font - 1)
    else:
        ch.has_legend = False
    return ch


def doughnut(slide, x, y, w, h, value, title, sub):
    cd = CategoryChartData()
    cd.categories = ['Sí', 'No']
    cd.add_series(title, [value, 100 - value])
    gf = slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = True
    ch.chart_title.text_frame.text = title
    ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
    s = ch.plots[0].series[0]
    for i, col in enumerate(['navy', 'e7']):
        s.points[i].format.fill.solid()
        s.points[i].format.fill.fore_color.rgb = C[col]
    text(slide, f'{value:.0f} %', x, y + h / 2 - 0.2, w, 0.7, size=28, bold=True, color=C['navy'], align=PP_ALIGN.CENTER)
    text(slide, sub, x, y + h - 0.1, w, 0.4, size=10, color=C['grey'], align=PP_ALIGN.CENTER)


def text(slide, t, x, y, w, h, size=14, bold=False, color=None, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, ln in enumerate(t if isinstance(t, list) else [t]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = 'Calibri'
        if color is not None:
            r.font.color.rgb = color
        p.space_after = Pt(4)
    return tb


class Deck:
    def __init__(self):
        self.p = Presentation()
        self.p.slide_width, self.p.slide_height = W, H
        self.n = 0

    def slide(self, title, bullets, src):
        s = self.p.slides.add_slide(self.p.slide_layouts[6])
        r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(0.12))
        r.fill.solid(); r.fill.fore_color.rgb = C['navy']; r.line.fill.background()
        text(s, title, 0.5, 0.3, 12.3, 0.9, size=24, bold=True, color=C['navy'])
        if bullets:
            text(s, ['• ' + b for b in bullets], 0.6, 5.85, 12.1, 1.15, size=13, color=RGBColor(0x26, 0x26, 0x26))
        self.n += 1
        text(s, src, 0.5, 7.05, 10.5, 0.35, size=9, color=C['grey'])
        text(s, str(self.n), 12.3, 7.05, 0.6, 0.35, size=9, color=C['grey'], align=PP_ALIGN.RIGHT)
        return s

    def cover(self):
        s = self.p.slides.add_slide(self.p.slide_layouts[6])
        bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
        bg.fill.solid(); bg.fill.fore_color.rgb = C['navy']; bg.line.fill.background()
        text(s, 'Alianza 4U: conclusiones para la reunión', 0.8, 2.4, 11.7, 1.2, size=38, bold=True, color=RGBColor(255, 255, 255))
        text(s, 'Cada conclusión con el dato que la sostiene · gráficos editables', 0.8, 3.6, 11.7, 0.8, size=20, color=C['sky'])
        text(s, 'Encuesta a 102 docentes e investigadores · noviembre de 2026', 0.8, 5.3, 11.7, 0.6, size=14, color=RGBColor(255, 255, 255))
        self.n += 1


TOP = 1.25
CH_H = 4.5


# ------------------------------------------------------------------ diapositivas
def s01(D):
    post = df[df['Grupo'] != 'No postuló']
    e6 = post[124].dropna()
    e7 = post[126].dropna()
    s = D.slide('Solo 1 de cada 8 postulantes recibió retroalimentación detallada',
                ['12 % recibió retroalimentación detallada; 32 % ninguna y 33 % no recuerda.',
                 'Solo 3 de 45 pudieron opinar sobre la convocatoria. Los no financiados son quienes más piden mejorarla (36 %).'],
                'Fuente: encuesta Alianza 4U, postulantes, preguntas E6 y E7.')
    bar(s, 0.4, TOP, 7, CH_H, ['Detallada', 'Muy general', 'No recibió', 'No recuerda'],
        [('%', [pc(e6 == v) for v in ['Sí, suficientemente detallada.', 'Sí, pero fue muy general.', 'No recibió retroalimentación.', 'No recuerda.']],
          ['green', 'sky', 'red', 'grey'])], title=f'¿Recibió retroalimentación? (n={len(e6)})', vmax=45)
    bar(s, 7.6, TOP, 5.3, CH_H, ['Sí', 'No', 'No recuerda'],
        [('%', [pc(e7 == v) for v in ['Sí.', 'No.', 'No recuerda.']], ['green', 'red', 'grey'])],
        title=f'¿Pudo opinar sobre la convocatoria? (n={len(e7)})', vmax=65)


def s02(D):
    j4 = df[df[list(range(295, 310))].notna().any(axis=1)]
    j5 = df[df[list(range(310, 321))].notna().any(axis=1)]
    vals = [pc(df['C3_5'].dropna() >= 4), pc(df['E5_5'].dropna() >= 4), pc(F[165].dropna().isin(['Mayor.', 'Mucho mayor.'])),
            pc(j4[298].notna()), pc(j5[314].notna()), pc(j5.loc[j5['Grupo'] == 'Financiado', 314].notna()),
            pc(j5.loc[j5['Grupo'] == 'No postuló', 314].notna())]
    cats = ['Los trámites facilitan trabajar con otras instituciones (C3.5)', 'Claridad de procedimientos de la convocatoria (E5.5)',
            'Más esfuerzo de coordinación que un proyecto propio (F6, financiados)', 'Barrera: procesos administrativos complejos (J4)',
            'Prioridad: armonizar procedimientos (J5, todos)', 'Prioridad: armonizar procedimientos (J5, financiados)',
            'Prioridad: armonizar procedimientos (J5, no postularon)']
    s = D.slide('Los trámites son el obstáculo; quienes ya ejecutaron proyectos piden armonizarlos más',
                ['Solo 33 % dice que los trámites facilitan colaborar.',
                 '54 % de los financiados pide armonizar procedimientos, frente a 33 % de quienes no se postularon: lo pide quien ya lo vivió.'],
                'Fuente: encuesta Alianza 4U, preguntas C3, E5, F6, J4 y J5.')
    bar(s, 0.4, TOP, 12.5, CH_H, cats, [('%', vals, ['red', 'orange', 'orange', 'navy', 'navy', 'navy', 'grey'])], vmax=70, font=12)


def s03(D):
    s = D.slide('Un perfil consolidado: planta, trayectoria larga y doctorado',
                ['La Alianza llega a investigadores ya establecidos.',
                 'Pero 42 % no tenía proyectos interinstitucionales antes de 2021: colaborar entre universidades sí era nuevo para muchos.'],
                'Fuentes: encuesta Alianza 4U (B6, B10, D8). Doctorado: presentación de la oficina de inteligencia en CTeI de EAFIT (la encuesta no lo pregunta).')
    vals = [('Profesor de planta o tiempo completo', pc(df[35].dropna() == 'Profesor(a) de planta o tiempo completo.'), 'Encuesta, n=102'),
            ('Más de 10 años investigando', pc(df[43].dropna().isin(['Entre 11 y 20 años.', 'Más de 20 años.'])), 'Encuesta, n=102'),
            ('Con doctorado (aprobados)', 83.3, 'Presentación EAFIT, n=96'),
            ('Sin proyectos interinstitucionales antes de 2021', pc(df[104].dropna() == 'Ninguno.'), 'Encuesta, n=101')]
    for i, (t, v, sub) in enumerate(vals):
        doughnut(s, 0.4 + i * 3.15, TOP + 0.1, 3.0, 4.2, v, t, sub)


def s04(D):
    sr = df[41].str.rstrip('.').replace({'Otra.¿Cuál?': 'Otra'}).value_counts()
    sr = pd.concat([sr, pd.Series({'Ciencias agrícolas': 0})])
    cols = ['navy' if k in ('Economía, administración y negocios', 'Ingeniería y tecnología') else
            'red' if k in ('Artes y creación', 'Ciencias médicas y de la salud', 'Ciencias agrícolas') else 'grey' for k in sr.index]
    s = D.slide('Economía e Ingeniería suman la mitad; Artes, Salud y Agrícolas son marginales',
                ['26 personas en Economía y 24 en Ingeniería; 2 en Artes, 3 en Salud y ninguna en Ciencias agrícolas.',
                 'Ojo: es el área que cada persona eligió. EAFIT, clasificando por título, encuentra 30 % de Ciencias sociales entre los aprobados.'],
                'Fuente: encuesta Alianza 4U, pregunta B9 (n=102).')
    bar(s, 0.4, TOP, 12.5, CH_H, list(sr.index), [('Personas', list(sr.values), cols)], pct=False, vmax=30, font=12)


def s05(D):
    m, cent = ST.partner_matrix()
    nu = df[(df['Universidad'] != 'Uninorte') & (df['Vinculado_4U'] == 'Sí')]
    v = [round(100 * nu.loc[nu['Grupo'] == g, 84].notna().mean(), 1) for g in G3]
    s = D.slide('Uninorte es el socio central de la red',
                ['63 % de las personas de otras universidades nombra a Uninorte como socia; a CESA, 11 %.',
                 'Es en parte estructural: Uninorte participa en los 23 proyectos (EAFIT). Entre quienes no se postularon, solo 30 % colaboró con ella.'],
                'Fuente: encuesta Alianza 4U, pregunta D5.')
    bar(s, 0.4, TOP, 6.2, CH_H, list(cent['Universidad']), [('%', list(cent.iloc[:, 1]), ['purple', 'blue', 'red', 'green'])],
        title='Nombrada como socia por personas de otras universidades', horizontal=False, vmax=80)
    bar(s, 6.8, TOP, 6.1, CH_H, ['Financiados', 'No financiados', 'No postularon'], [('%', v, ['navy', 'orange', 'grey'])],
        title='Colaboraron con Uninorte (CESA, EAFIT, ICESI)', horizontal=False, vmax=115)


def s06(D):
    order = [(184, 'Artículos'), (185, 'Libros o capítulos'), (186, 'Informes técnicos'), (187, 'Bases de datos / software'),
             (188, 'Metodologías'), (191, 'Formación / tesis'), (192, 'Divulgación')]
    comp, dev, ni = [], [], []
    for c, _ in order:
        x = F[c].dropna()
        x = x[x.isin(['Completado', 'En desarrollo', 'Previsto, pero no iniciado'])]
        comp.append(pc(x == 'Completado')); dev.append(pc(x == 'En desarrollo')); ni.append(pc(x == 'Previsto, pero no iniciado'))
    f1 = F[143].dropna()
    s = D.slide('Más de la mitad de los artículos sigue en desarrollo, aunque el proyecto terminó',
                ['56 % de los artículos previstos sigue en desarrollo y 39 % está completado.', '42 % de los proyectos terminó actividades con productos pendientes.'],
                'Fuente: encuesta Alianza 4U, financiados, preguntas H1 y F1.')
    ch = bar(s, 0.4, TOP, 7.8, CH_H, [o[1] for o in order],
             [('Completado', comp, 'navy'), ('En desarrollo', dev, 'blue'), ('Previsto, no iniciado', ni, 'light')],
             title='Estado de cada producto, cuando estaba previsto', stacked=True, vmax=100, gap=50)
    ch.value_axis.visible = False
    lab = [('Finalizó actividades, pero tiene productos en desarrollo.', 'Terminó con pendientes'), ('Está en ejecución.', 'En ejecución'),
           ('Finalizó y cerró formalmente.', 'Cerró formalmente'), ('No conoce su estado actual.', 'No sabe')]
    bar(s, 8.4, TOP, 4.5, CH_H, [b for _, b in lab], [('%', [pc(f1 == a) for a, _ in lab], ['orange', 'blue', 'navy', 'grey'])],
        title=f'Estado del proyecto (n={len(f1)})', horizontal=False, vmax=55, font=10)


def s07(D):
    j4 = df[df[list(range(295, 310))].notna().any(axis=1)]
    labs = {295: 'Falta de tiempo o carga académica', 298: 'Procesos administrativos complejos', 304: 'Falta de financiación',
            297: 'Dificultad para identificar socios', 296: 'Falta de información', 300: 'Falta de incentivos o reconocimiento',
            299: 'Diferencias de procedimientos', 305: 'Duración insuficiente'}
    c3 = df['C3_3'].dropna()
    s = D.slide('El tiempo es la barrera dominante: 3 de cada 4 la mencionan',
                ['77 % cita falta de tiempo, el doble que cualquier otra barrera. Solo 26 % dice que su carga le permite participar.',
                 'Matiz: quienes tienen artículos terminados la citan igual (79 %) que quienes no (78 %). Es un problema general, no solo de los proyectos atrasados.'],
                'Fuente: encuesta Alianza 4U, preguntas J4 (n=98) y C3.3 (n=99).')
    bar(s, 0.4, TOP, 7.6, CH_H, list(labs.values()), [('%', [pc(j4[c].notna()) for c in labs], ['red'] + ['grey'] * 7)],
        title='Principales barreras para participar (J4)', vmax=90)
    bar(s, 8.2, TOP, 4.7, CH_H, ['Nada o poco', 'Moderado', 'En gran medida o completamente'],
        [('%', [pc(c3 <= 2), pc(c3 == 3), pc(c3 >= 4)], ['red', 'grey', 'navy'])],
        title='"Mi carga permite participar" (C3.3)', horizontal=False, vmax=50, font=10)


def s08(D):
    items = [(184, 'Artículos'), (192, 'Divulgación'), (186, 'Informes técnicos'), (191, 'Formación / tesis'), (188, 'Metodologías'),
             (187, 'Bases de datos / software'), (185, 'Libros'), (189, 'Prototipos'), (190, 'Propiedad intelectual')]
    j = F[F[list(range(193, 203))].notna().any(axis=1)]
    prev = [pc(F[c].dropna().isin(['Completado', 'En desarrollo', 'Previsto, pero no iniciado'])) for c, _ in items]
    conj = [pc(j[c + 9].notna()) for c, _ in items]
    s = D.slide('El artículo científico es el producto casi universal; prototipos y patentes, casi inexistentes',
                ['98 % previó artículos y 90 % los escribe con otra universidad 4U.',
                 'Prototipos 17 % y propiedad intelectual 10 %. El modelo de medición de MinCiencias premia los artículos indexados.'],
                'Fuente: encuesta Alianza 4U, financiados (n=42), preguntas H1 y H2.')
    bar(s, 0.4, TOP, 12.5, CH_H, [b for _, b in items],
        [('Previsto en el proyecto (H1)', prev, 'navy'), ('Hecho con ≥2 universidades 4U (H2)', conj, 'orange')], vmax=110, font=11, gap=40)


def s09(D):
    labs = {207: 'Publicaciones académicas', 208: 'Congresos y eventos científicos', 214: 'Medios o redes sociales', 210: 'Talleres o formación',
            209: 'Informes o documentos de política', 211: 'Repositorios digitales', 213: 'Reuniones con usuarios potenciales', 212: 'Demostraciones o pilotos'}
    j = F[F[list(range(207, 217))].notna().any(axis=1)]
    s = D.slide('Los resultados se mueven por canales académicos; los dirigidos a usuarios son raros',
                ['Publicaciones 74 % y congresos 67 %.', 'Reuniones con usuarios potenciales 19 % y demostraciones o pilotos 7 %.'],
                'Fuente: encuesta Alianza 4U, financiados (n=42), pregunta H4.')
    bar(s, 0.4, TOP, 12.5, CH_H, list(labs.values()), [('%', [pc(j[c].notna()) for c in labs], ['navy', 'navy'] + ['grey'] * 4 + ['orange', 'orange'])],
        vmax=85, font=12)


def s10(D):
    labs = ['Comunidad académica', 'Directivos universitarios', 'Comunidades', 'Organizaciones sociales', 'Empresas', 'Entidades públicas']
    cols = ['H5_1', 'H5_2', 'H5_6', 'H5_5', 'H5_4', 'H5_3']
    g = lambda c, k: round(100 * k(F[c].dropna()).mean(), 1)
    s = D.slide('Fuera de la academia casi nadie usa los resultados: 3 % en entidades públicas y empresas',
                ['76 % no tuvo ninguna interacción con entidades públicas.', 'Las comunidades son la excepción relativa: 50 % tuvo alguna interacción, 6 % usó resultados.'],
                'Fuente: encuesta Alianza 4U, financiados, pregunta H5.')
    bar(s, 0.4, TOP, 12.5, CH_H, labs,
        [('Alguna interacción', [g(c, lambda x: x >= 1) for c in cols], 'light'),
         ('Participó en diseño o validación', [g(c, lambda x: x >= 3) for c in cols], 'blue'),
         ('Usó un resultado', [g(c, lambda x: x == 4) for c in cols], 'navy')], vmax=110, font=11, gap=40)


def s11(D):
    labs = {232: 'Nuevas investigaciones', 233: 'Docencia o formación', 239: 'Nuevas propuestas o financiación', 234: 'Decisiones institucionales',
            236: 'Productos, servicios o tecnologías', 238: 'Organizaciones o comunidades', 237: 'Políticas o regulaciones', 235: 'Cambios en procedimientos'}
    j = F[F[list(range(232, 242))].notna().any(axis=1)]
    i1 = [('Cambios en prácticas o decisiones', 'I1_7'), ('Fortalecer organizaciones o comunidades', 'I1_6'), ('Responder a una problemática relevante', 'I1_8')]
    s = D.slide('El conocimiento vuelve a la academia: investigar y enseñar',
                ['74 % usa el conocimiento para nuevas investigaciones y 62 % en docencia; 17 % en políticas.',
                 'Cambios en prácticas o decisiones: solo 32 % lo califica como contribución alta o decisiva.'],
                'Fuente: encuesta Alianza 4U, financiados, preguntas H7 (n=42) e I1.')
    bar(s, 0.4, TOP, 7.6, CH_H, list(labs.values()), [('%', [pc(j[c].notna()) for c in labs], ['navy', 'navy'] + ['grey'] * 6)],
        title='Ámbitos de uso del conocimiento (H7)', vmax=85)
    bar(s, 8.2, TOP, 4.7, CH_H, [a for a, _ in i1], [('%', [pc(F[c].dropna() >= 4) for _, c in i1], ['red', 'red', 'grey'])],
        title='Contribución alta o decisiva (I1)', horizontal=False, vmax=75, font=10)


def s12(D):
    i5 = F[265].dropna()
    i4 = F[264].dropna()
    a = [('No se habría realizado', pc(i5 == 'Probablemente el proyecto no se habría realizado.')),
         ('Menor alcance o algunos resultados', pc(i5.isin(['Se habrían producido con menor alcance o con menos instituciones.', 'Solo se habrían producido algunos de los resultados.']))),
         ('Más tarde', pc(i5 == 'Se habrían producido, pero más tarde.')),
         ('Igual / no sabe', pc(i5.isin(['Se habrían producido de manera similar, en el mismo tiempo y con un alcance semejante.', 'No tengo información suficiente.'])))]
    b = [('Probable o muy probable', pc(i4.isin(['Probable.', 'Muy probable.']))), ('Ni lo uno ni lo otro', pc(i4 == 'Ni probable ni improbable.')),
         ('Improbable o muy improbable', pc(i4.isin(['Improbable.', 'Muy improbable.']))), ('No sabe', pc(i4 == 'No tengo información suficiente.'))]
    dep = i5 == 'Probablemente el proyecto no se habría realizado.'
    grp = [('No se habría realizado (20)', i5.index[dep]), ('Habría ocurrido de otra forma (22)', i5.index[~dep])]
    cont = [pc(F.loc[ix, 264].isin(['Probable.', 'Muy probable.'])) for _, ix in grp]
    nocont = [pc(F.loc[ix, 264].isin(['Improbable.', 'Muy improbable.'])) for _, ix in grp]
    s = D.slide('La Alianza enciende proyectos; no todos siguen solos',
                ['48 % dice que sin la Alianza no habría proyecto; 52 % cree que continuará sin nueva financiación.',
                 'Pero entre los proyectos que dependían de la Alianza, solo 40 % cree que seguirá (frente a 64 % de los demás).'],
                'Fuente: encuesta Alianza 4U, financiados (n=42), preguntas I4 e I5.')
    bar(s, 0.3, TOP, 4.3, CH_H, [x for x, _ in a], [('%', [v for _, v in a], ['navy', 'blue', 'sky', 'grey'])],
        title='Sin Alianza 4U, el proyecto… (I5)', horizontal=False, vmax=60, font=10)
    bar(s, 4.6, TOP, 4.3, CH_H, [x for x, _ in b], [('%', [v for _, v in b], ['green', 'grey', 'red', 'lgrey'])],
        title='¿Continuará sin nueva financiación? (I4)', horizontal=False, vmax=60, font=10)
    bar(s, 8.9, TOP, 4.2, CH_H, [g for g, _ in grp], [('Continuará', cont, 'green'), ('No continuará', nocont, 'red')],
        title='Continuidad según dependencia de la Alianza', horizontal=False, vmax=80, font=10)


def s13(D):
    labs = {270: 'Financiación del proyecto', 266: 'Conformación del equipo', 267: 'Integración de disciplinas', 271: 'Producción conjunta',
            269: 'Acceso a datos o infraestructura', 272: 'Relación con actores externos', 268: 'Conocimientos especializados',
            273: 'Movilización del conocimiento', 275: 'Continuidad de la red', 274: 'Financiación posterior'}
    j = F[F[list(range(266, 278))].notna().any(axis=1)]
    nf = df[df['Grupo'] == 'Postuló, no financiado']
    nfe = nf[nf[list(range(132, 142))].notna().any(axis=1)]
    e9 = [('El equipo dejó de trabajar', 132), ('La idea pasó a otro proyecto', 138), ('Buscaron otra financiación', 135), ('La consiguieron', 136)]
    s = D.slide('La Alianza arranca equipos, pero no sostiene la red ni atrae nueva financiación',
                ['Lo que más se atribuye a la Alianza: financiación 93 % y equipo 79 %. Lo que menos: continuidad de la red 17 % y financiación posterior 12 %.',
                 'Sin la Alianza, la colaboración no arranca: 5 de 8 equipos no financiados se disolvieron.'],
                'Fuente: encuesta Alianza 4U, preguntas I6 (financiados, n=42) y E9 (no financiados, n=8).')
    bar(s, 0.4, TOP, 7.8, CH_H, list(labs.values()), [('%', [pc(j[c].notna()) for c in labs], ['navy'] * 3 + ['grey'] * 5 + ['red'] * 2)],
        title='Qué fue posible gracias a la Alianza (I6)', vmax=110)
    bar(s, 8.4, TOP, 4.5, CH_H, [a for a, _ in e9], [('Equipos', [int(nfe[c].notna().sum()) for _, c in e9], ['red', 'grey', 'grey', 'green'])],
        title=f'Equipos no financiados: qué pasó (n={len(nfe)})', horizontal=False, pct=False, vmax=7, font=10)


def build():
    D = Deck()
    D.cover()
    for f in [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13]:
        f(D)
    D.p.save(OUT)
    print('ok', D.n)


if __name__ == '__main__':
    build()
