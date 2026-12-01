"""Gráficas de apoyo para las conclusiones de la reunión (una por conclusión) y mini-presentación."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from extend import *
import build_pptx as BP

OUTD = '/projects/sandbox/analisis-cuatro-u/resultados/graficas_reunion'
os.makedirs(OUTD, exist_ok=True)
NAVY, ORANGE, GREY, RED, GREEN = '#1F3864', '#C55A11', '#A5A5A5', '#C00000', '#548235'
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 160})
F = df[df['Grupo'] == 'Financiado']


def save(fig, name, src):
    fig.text(0.01, 0.005, src, fontsize=7, color='#595959')
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    p = os.path.join(OUTD, name + '.png')
    fig.savefig(p, bbox_inches='tight')
    plt.close(fig)
    return p


def hbars(ax, labels, vals, colors, fmt='{:.0f} %', xmax=100):
    y = np.arange(len(vals))
    ax.barh(y, vals, color=colors)
    for yi, v in zip(y, vals):
        ax.text(v + xmax * 0.01, yi, fmt.format(v), va='center', fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlim(0, xmax * 1.12)


def pc(mask, base):
    return 100 * mask.sum() / base.sum()


def c01_retro():
    post = df[df['Grupo'] != 'No postuló']
    e6 = post[124].value_counts(normalize=True) * 100
    order = ['Sí, suficientemente detallada.', 'Sí, pero fue muy general.', 'No recibió retroalimentación.', 'No recuerda.']
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={'width_ratios': [1.3, 1]})
    hbars(axes[0], ['Detallada', 'Muy general', 'No recibió', 'No recuerda'], [e6.get(o, 0) for o in order], [GREEN, '#9DC3E6', RED, GREY])
    axes[0].set_title('¿Recibió retroalimentación? (postulantes, n=57)', fontsize=10)
    e7 = post[126].dropna()
    vals = [pc(e7 == 'Sí.', e7.notna()), pc(e7 == 'No.', e7.notna()), pc(e7 == 'No recuerda.', e7.notna())]
    hbars(axes[1], ['Sí', 'No', 'No recuerda'], vals, [GREEN, RED, GREY])
    axes[1].set_title(f'¿Pudo opinar sobre la convocatoria? (n={len(e7)})', fontsize=10)
    fig.suptitle('Solo 1 de cada 8 postulantes recibió retroalimentación detallada', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '01_retroalimentacion', 'Fuente: encuesta Alianza 4U, preguntas E6 y E7.')


def c02_procesos():
    j4 = df[df[list(range(295, 310))].notna().any(axis=1)]
    j5 = df[df[list(range(310, 321))].notna().any(axis=1)]
    items = [
        ('Los trámites facilitan trabajar con otras\ninstituciones (C3.5, favorable)', 100 * (df['C3_5'] >= 4).sum() / df['C3_5'].notna().sum(), RED),
        ('Claridad de los procedimientos administrativos\nde la convocatoria (E5.5, buena o muy buena)', 100 * (df['E5_5'] >= 4).sum() / df['E5_5'].notna().sum(), ORANGE),
        ('Más esfuerzo de coordinación que un proyecto\nde una sola universidad (F6, financiados)', pc(F[165].isin(['Mayor.', 'Mucho mayor.']), F[165].notna()), ORANGE),
        ('Barrera: procesos administrativos complejos (J4)', pc(j4[298].notna(), j4[298].notna() | True), NAVY),
        ('Prioridad: armonizar procedimientos (J5, todos)', pc(j5[314].notna(), j5[314].notna() | True), NAVY),
        ('Prioridad: armonizar procedimientos (J5, financiados)', pc(j5.loc[j5['Grupo'] == 'Financiado', 314].notna(), j5['Grupo'] == 'Financiado'), NAVY),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    hbars(ax, [i[0] for i in items], [i[1] for i in items], [i[2] for i in items])
    ax.set_xlabel('%')
    fig.suptitle('Los trámites son el obstáculo; quienes ya ejecutaron proyectos piden armonizarlos más', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '02_armonizar_procesos', 'Fuente: encuesta Alianza 4U, preguntas C3, E5, F6, J4, J5.')


def c03_perfil():
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
    vals = [
        ('Profesor de planta o\ntiempo completo', pc(df[35] == 'Profesor(a) de planta o tiempo completo.', df[35].notna()), 'Encuesta, n=102'),
        ('Más de 10 años\ninvestigando', pc(df[43].isin(['Entre 11 y 20 años.', 'Más de 20 años.']), df[43].notna()), 'Encuesta, n=102'),
        ('Con doctorado\n(aprobados)', 83.3, 'Presentación EAFIT, n=96'),
    ]
    for ax, (lab, v, src) in zip(axes, vals):
        ax.pie([v, 100 - v], colors=[NAVY, '#E7E6E6'], startangle=90, counterclock=False, wedgeprops={'width': .35})
        ax.text(0, 0, f'{v:.0f} %', ha='center', va='center', fontsize=20, fontweight='bold', color=NAVY)
        ax.set_title(lab, fontsize=11)
        ax.text(0, -1.35, src, ha='center', fontsize=8, color='#595959')
    fig.suptitle('Un perfil consolidado: planta, trayectoria larga y doctorado', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '03_perfil_consolidado', 'Fuentes: encuesta Alianza 4U (B6, B10); doctorado: presentación oficina de inteligencia en CTeI EAFIT (la encuesta no lo pregunta).')


def c04_areas():
    s = df[41].str.rstrip('.').replace({'Otra.¿Cuál?': 'Otra'}).value_counts()
    s = pd.concat([s, pd.Series({'Ciencias agrícolas': 0})])
    colors = [NAVY if k in ('Economía, administración y negocios', 'Ingeniería y tecnología') else RED if k in ('Artes y creación', 'Ciencias médicas y de la salud', 'Ciencias agrícolas') else GREY for k in s.index]
    fig, ax = plt.subplots(figsize=(11, 4.4))
    hbars(ax, s.index, s.values, colors, fmt='{:.0f}', xmax=s.max())
    ax.set_xlabel('Personas (n=102)')
    fig.suptitle('Economía e Ingeniería suman la mitad; Artes, Salud y Agrícolas son marginales', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '04_areas_conocimiento', 'Fuente: encuesta Alianza 4U, pregunta B9 (área elegida por cada persona).')


def c05_uninorte():
    m, cent = __import__('subtext').partner_matrix()
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    c = [ '#7030A0', '#2E75B6', RED, GREEN]
    axes[0].bar(cent['Universidad'], cent.iloc[:, 1], color=c)
    for i, v in enumerate(cent.iloc[:, 1]):
        axes[0].text(i, v + 1.5, f'{v:.0f} %', ha='center')
    axes[0].set_ylim(0, 80)
    axes[0].set_title('% de personas de OTRAS universidades\nque la nombran como socia', fontsize=10)
    nu = df[(df['Universidad'] != 'Uninorte') & (df['Vinculado_4U'] == 'Sí')]
    g = [g for g in G3]
    v = [100 * nu.loc[nu['Grupo'] == x, 84].notna().mean() for x in g]
    axes[1].bar(['Financiados', 'No financiados', 'No postularon'], v, color=[NAVY, ORANGE, GREY])
    for i, x in enumerate(v):
        axes[1].text(i, x + 1.5, f'{x:.0f} %', ha='center')
    axes[1].set_ylim(0, 115)
    axes[1].set_title('Colaboraron con Uninorte (personas de CESA,\nEAFIT e ICESI), por grupo', fontsize=10)
    fig.suptitle('Uninorte es el socio central de la red', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '05_uninorte_socio_central', 'Fuente: encuesta Alianza 4U, pregunta D5. Uninorte participa en los 23 proyectos según EAFIT.')


def c06_desarrollo():
    order = ['Artículos científicos.', 'Libros o capítulos.', 'Informes técnicos, documentos de trabajo o recomendaciones.', 'Bases de datos, software o recursos abiertos.',
             'Metodologías, protocolos, modelos o herramientas.', 'Productos de formación, tesis o materiales educativos.', 'Productos de divulgación o apropiación social.']
    cols = {item_label(c): c for c in range(184, 193)}
    rows = []
    for o in order:
        s = F[cols[o]].dropna()
        prev = s.isin(['Completado', 'En desarrollo', 'Previsto, pero no iniciado'])
        rows.append((o.rstrip('.').split(',')[0], 100 * (s[prev] == 'Completado').mean(), 100 * (s[prev] == 'En desarrollo').mean(), 100 * (s[prev] == 'Previsto, pero no iniciado').mean()))
    t = pd.DataFrame(rows, columns=['Producto', 'Completado', 'En desarrollo', 'No iniciado'])
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={'width_ratios': [1.6, 1]})
    ax = axes[0]
    y = np.arange(len(t)); left = np.zeros(len(t))
    for col, c in [('Completado', NAVY), ('En desarrollo', '#2E75B6'), ('No iniciado', '#BDD7EE')]:
        ax.barh(y, t[col], left=left, color=c, label=col)
        for yi, l, v in zip(y, left, t[col]):
            if v >= 8:
                ax.text(l + v / 2, yi, f'{v:.0f}', ha='center', va='center', color='white', fontsize=8)
        left += t[col]
    ax.set_yticks(y); ax.set_yticklabels(t['Producto'], fontsize=9); ax.invert_yaxis()
    ax.legend(fontsize=8, frameon=False, ncol=3, loc='upper center', bbox_to_anchor=(.5, -.08))
    ax.set_title('Estado de cada producto, cuando estaba previsto (%)', fontsize=10)
    f1 = F[143].dropna().value_counts()
    lab = {'Finalizó actividades, pero tiene productos en desarrollo.': 'Terminó con\npendientes', 'Está en ejecución.': 'En ejecución',
           'Finalizó y cerró formalmente.': 'Cerró\nformalmente', 'No conoce su estado actual.': 'No sabe'}
    axes[1].bar([lab[k] for k in f1.index], 100 * f1.values / f1.sum(), color=[ORANGE, '#2E75B6', NAVY, GREY])
    for i, v in enumerate(100 * f1.values / f1.sum()):
        axes[1].text(i, v + 1, f'{v:.0f} %', ha='center')
    axes[1].set_title('Estado del proyecto (n=43)', fontsize=10)
    axes[1].set_ylim(0, 55)
    fig.suptitle('Más de la mitad de los artículos siguen en desarrollo, aunque el proyecto terminó', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '06_productos_en_desarrollo', 'Fuente: encuesta Alianza 4U, financiados, preguntas H1 y F1.')


def c06b_tiempo():
    j4 = df[df[list(range(295, 310))].notna().any(axis=1)]
    labs = {295: 'Falta de tiempo o carga académica', 298: 'Procesos administrativos complejos', 304: 'Falta de financiación', 297: 'Dificultad para identificar socios',
            296: 'Falta de información', 300: 'Falta de incentivos o reconocimiento', 299: 'Diferencias de procedimientos', 305: 'Duración insuficiente'}
    v = [100 * j4[c].notna().mean() for c in labs]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), gridspec_kw={'width_ratios': [1.5, 1]})
    hbars(axes[0], list(labs.values()), v, [RED] + [GREY] * 7)
    axes[0].set_title('Principales barreras para participar (J4, n=98)', fontsize=10)
    c3 = df['C3_3'].dropna()
    vals = [100 * (c3 <= 2).mean(), 100 * (c3 == 3).mean(), 100 * (c3 >= 4).mean()]
    axes[1].bar(['Nada o poco', 'Moderado', 'En gran medida\no completamente'], vals, color=[RED, GREY, NAVY])
    for i, x in enumerate(vals):
        axes[1].text(i, x + 1, f'{x:.0f} %', ha='center')
    axes[1].set_ylim(0, 55)
    axes[1].set_title('"Mi carga de trabajo permite participar\nen proyectos interinstitucionales" (C3.3)', fontsize=10)
    fig.suptitle('El tiempo es la barrera dominante: 3 de cada 4 la mencionan', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '07_falta_de_tiempo', 'Fuente: encuesta Alianza 4U, preguntas J4 y C3.3.')


def c08_articulos():
    labels = ['Artículos', 'Divulgación', 'Informes técnicos', 'Formación / tesis', 'Metodologías', 'Bases de datos / software', 'Libros', 'Prototipos', 'Propiedad intelectual']
    cols = [184, 192, 186, 191, 188, 187, 185, 189, 190]
    prev = [100 * F[c].isin(['Completado', 'En desarrollo', 'Previsto, pero no iniciado']).sum() / F[c].notna().sum() for c in cols]
    j = F[F[list(range(193, 203))].notna().any(axis=1)]
    conj = [100 * j[c + 9].notna().mean() for c in cols]
    fig, ax = plt.subplots(figsize=(11, 4.4))
    y = np.arange(len(labels))
    ax.barh(y - .2, prev, .4, color=NAVY, label='Previsto en el proyecto (H1)')
    ax.barh(y + .2, conj, .4, color=ORANGE, label='Hecho con ≥2 universidades 4U (H2)')
    for yi, a, b in zip(y, prev, conj):
        ax.text(a + 1, yi - .2, f'{a:.0f}', va='center', fontsize=8)
        ax.text(b + 1, yi + .2, f'{b:.0f}', va='center', fontsize=8)
    ax.set_yticks(y); ax.set_yticklabels(labels); ax.invert_yaxis(); ax.set_xlim(0, 110)
    ax.legend(fontsize=9, frameon=False, loc='lower right')
    ax.set_xlabel('% de financiados')
    fig.suptitle('El artículo científico es el producto casi universal; prototipos y patentes, casi inexistentes', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '08_articulos_cientificos', 'Fuente: encuesta Alianza 4U, financiados (n=42), preguntas H1 y H2.')


def c09_movilizacion():
    labs = {207: 'Publicaciones académicas', 208: 'Congresos y eventos científicos', 214: 'Medios o redes sociales', 210: 'Talleres o formación',
            209: 'Informes o documentos de política', 211: 'Repositorios digitales', 213: 'Reuniones con usuarios potenciales', 212: 'Demostraciones o pilotos'}
    j = F[F[list(range(207, 217))].notna().any(axis=1)]
    v = [100 * j[c].notna().mean() for c in labs]
    col = [NAVY, NAVY] + [GREY] * 4 + [ORANGE, ORANGE]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    hbars(ax, list(labs.values()), v, col)
    ax.set_xlabel('% de financiados (n=42)')
    fig.suptitle('Los resultados se mueven por canales académicos; los dirigidos a usuarios son raros', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '09_movilizacion', 'Fuente: encuesta Alianza 4U, financiados, pregunta H4.')


def c10_actores():
    labs = ['Comunidad académica', 'Directivos universitarios', 'Comunidades', 'Organizaciones sociales', 'Empresas', 'Entidades públicas']
    cols = ['H5_1', 'H5_2', 'H5_6', 'H5_5', 'H5_4', 'H5_3']
    alg = [100 * (F[c] >= 1).sum() / F[c].notna().sum() for c in cols]
    act = [100 * (F[c] >= 3).sum() / F[c].notna().sum() for c in cols]
    uso = [100 * (F[c] == 4).sum() / F[c].notna().sum() for c in cols]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    y = np.arange(len(labs))
    for off, v, c, l in [(-.27, alg, '#BDD7EE', 'Alguna interacción'), (0, act, '#2E75B6', 'Participó en diseño o validación'), (.27, uso, NAVY, 'Usó un resultado')]:
        ax.barh(y + off, v, .27, color=c, label=l)
        for yi, x in zip(y, v):
            ax.text(x + 1, yi + off, f'{x:.0f}', va='center', fontsize=8)
    ax.set_yticks(y); ax.set_yticklabels(labs); ax.invert_yaxis(); ax.set_xlim(0, 110)
    ax.legend(fontsize=9, frameon=False, loc='lower right')
    ax.set_xlabel('% de financiados')
    fig.suptitle('Fuera de la academia casi nadie usa los resultados: 3 % en entidades públicas y empresas', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '10_actores_no_academicos', 'Fuente: encuesta Alianza 4U, financiados, pregunta H5.')


def c11_uso():
    labs = {232: 'Nuevas investigaciones', 233: 'Docencia o formación', 239: 'Nuevas propuestas o financiación', 234: 'Decisiones institucionales',
            236: 'Productos, servicios o tecnologías', 238: 'Organizaciones sociales o comunidades', 237: 'Políticas o regulaciones', 235: 'Cambios en procedimientos'}
    j = F[F[list(range(232, 242))].notna().any(axis=1)]
    v = [100 * j[c].notna().mean() for c in labs]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={'width_ratios': [1.5, 1]})
    hbars(axes[0], list(labs.values()), v, [NAVY, NAVY] + [GREY] * 6)
    axes[0].set_title('Ámbitos de uso del conocimiento (H7, n=42)', fontsize=10)
    i1 = [('Cambios en prácticas\no decisiones', 'I1_7'), ('Fortalecer organizaciones\no comunidades', 'I1_6'), ('Responder a una\nproblemática relevante', 'I1_8')]
    vv = [100 * (F[c] >= 4).sum() / F[c].notna().sum() for _, c in i1]
    axes[1].bar([a for a, _ in i1], vv, color=[RED, RED, GREY])
    for i, x in enumerate(vv):
        axes[1].text(i, x + 1, f'{x:.0f} %', ha='center')
    axes[1].set_ylim(0, 80)
    axes[1].tick_params(axis='x', labelsize=8)
    axes[1].set_title('Contribución alta o decisiva (I1)', fontsize=10)
    fig.suptitle('El conocimiento vuelve a la academia: investigar y enseñar', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '11_uso_del_conocimiento', 'Fuente: encuesta Alianza 4U, financiados, preguntas H7 e I1.')


def c12_impulsor():
    i5 = F[265].dropna()
    i4 = F[264].dropna()
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    a = {'No se habría\nrealizado': i5.eq('Probablemente el proyecto no se habría realizado.').mean(),
         'Menor alcance o\nalgunos resultados': i5.isin(['Se habrían producido con menor alcance o con menos instituciones.', 'Solo se habrían producido algunos de los resultados.']).mean(),
         'Más tarde': i5.eq('Se habrían producido, pero más tarde.').mean(),
         'Igual / no sabe': i5.isin(['Se habrían producido de manera similar, en el mismo tiempo y con un alcance semejante.', 'No tengo información suficiente.']).mean()}
    axes[0].bar(list(a), [100 * x for x in a.values()], color=[NAVY, '#2E75B6', '#9DC3E6', GREY])
    for i, x in enumerate(a.values()):
        axes[0].text(i, 100 * x + 1, f'{100 * x:.0f} %', ha='center')
    axes[0].set_ylim(0, 60); axes[0].tick_params(axis='x', labelsize=8)
    axes[0].set_title('Sin Alianza 4U, el proyecto... (I5)', fontsize=10)
    b = {'Probable o\nmuy probable': i4.isin(['Probable.', 'Muy probable.']).mean(), 'Ni lo uno\nni lo otro': i4.eq('Ni probable ni improbable.').mean(),
         'Improbable o\nmuy improbable': i4.isin(['Improbable.', 'Muy improbable.']).mean(), 'No sabe': i4.eq('No tengo información suficiente.').mean()}
    axes[1].bar(list(b), [100 * x for x in b.values()], color=[GREEN, GREY, RED, '#D9D9D9'])
    for i, x in enumerate(b.values()):
        axes[1].text(i, 100 * x + 1, f'{100 * x:.0f} %', ha='center')
    axes[1].set_ylim(0, 60); axes[1].tick_params(axis='x', labelsize=8)
    axes[1].set_title('¿Continuará sin nueva financiación? (I4)', fontsize=10)
    groups = [('No se habría\nrealizado (20)', i5.index[i5 == 'Probablemente el proyecto no se habría realizado.']),
              ('Habría ocurrido de\notra forma (22)', i5.index[i5 != 'Probablemente el proyecto no se habría realizado.'])]
    pv = [100 * F.loc[ix, 264].isin(['Probable.', 'Muy probable.']).mean() for _, ix in groups]
    iv = [100 * F.loc[ix, 264].isin(['Improbable.', 'Muy improbable.']).mean() for _, ix in groups]
    x = np.arange(2)
    axes[2].bar(x - .2, pv, .4, color=GREEN, label='Continuará')
    axes[2].bar(x + .2, iv, .4, color=RED, label='No continuará')
    for xi, p_, i_ in zip(x, pv, iv):
        axes[2].text(xi - .2, p_ + 1, f'{p_:.0f} %', ha='center', fontsize=9)
        axes[2].text(xi + .2, i_ + 1, f'{i_:.0f} %', ha='center', fontsize=9)
    axes[2].set_xticks(x); axes[2].set_xticklabels([g for g, _ in groups], fontsize=8)
    axes[2].set_ylim(0, 80); axes[2].legend(fontsize=8, frameon=False)
    axes[2].set_title('Continuidad según dependencia de la Alianza', fontsize=10)
    fig.suptitle('La Alianza enciende proyectos; no todos siguen solos', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '12_alianza_impulsora', 'Fuente: encuesta Alianza 4U, financiados (n=42), preguntas I4 e I5.')


def c13_que_aporta():
    labs = {270: 'Financiación del proyecto', 266: 'Conformación del equipo', 267: 'Integración de disciplinas', 271: 'Producción conjunta',
            269: 'Acceso a datos o infraestructura', 272: 'Relación con actores externos', 268: 'Conocimientos especializados',
            273: 'Movilización del conocimiento', 275: 'Continuidad de la red', 274: 'Financiación posterior'}
    j = F[F[list(range(266, 278))].notna().any(axis=1)]
    v = [100 * j[c].notna().mean() for c in labs]
    nf = df[df['Grupo'] == 'Postuló, no financiado']
    nfe = nf[nf[list(range(132, 142))].notna().any(axis=1)]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={'width_ratios': [1.6, 1]})
    hbars(axes[0], list(labs.values()), v, [NAVY] * 3 + [GREY] * 5 + [RED] * 2)
    axes[0].set_title('Qué fue posible gracias a la Alianza (I6, financiados)', fontsize=10)
    e9 = {'El equipo dejó\nde trabajar': 132, 'Idea en otro\nproyecto': 138, 'Buscaron otra\nfinanciación': 135, 'La consiguieron': 136}
    vv = [nfe[c].notna().sum() for c in e9.values()]
    axes[1].bar(list(e9), vv, color=[RED, GREY, GREY, GREEN])
    for i, x in enumerate(vv):
        axes[1].text(i, x + .1, str(x), ha='center')
    axes[1].set_ylim(0, 7); axes[1].tick_params(axis='x', labelsize=8)
    axes[1].set_title(f'Equipos NO financiados: qué pasó (E9, n={len(nfe)})', fontsize=10)
    fig.suptitle('La Alianza arranca equipos, pero no sostiene la red ni atrae nueva financiación', fontsize=13, fontweight='bold', color=NAVY)
    return save(fig, '13_que_aporta_la_alianza', 'Fuente: encuesta Alianza 4U, preguntas I6 y E9.')


SLIDES = [
    ('01_retroalimentacion', c01_retro, ['12 % recibió retroalimentación detallada; 32 % ninguna y 33 % no recuerda.', 'Solo 3 de 45 pudieron opinar sobre la convocatoria.', 'Los no financiados son quienes más piden mejorarla (36 %).']),
    ('02_armonizar_procesos', c02_procesos, ['Solo 33 % dice que los trámites facilitan colaborar.', '54 % de los financiados pide armonizar, frente a 33 % de los no postulantes: lo pide quien ya lo vivió.']),
    ('03_perfil_consolidado', c03_perfil, ['La Alianza llega a investigadores ya establecidos.', 'Pero 42 % no tenía proyectos interinstitucionales antes de 2021: la colaboración entre universidades sí es nueva para muchos.']),
    ('04_areas_conocimiento', c04_areas, ['Ojo: EAFIT, clasificando por título, encuentra 30 % de Ciencias sociales entre aprobados.', 'El patrón refleja quién respondió y cómo se autodefine.']),
    ('05_uninorte_socio_central', c05_uninorte, ['Es en parte estructural: Uninorte está en los 23 proyectos.', 'Entre no postulantes de las otras universidades, solo 30 % colaboró con Uninorte.']),
    ('06_productos_en_desarrollo', c06_desarrollo, ['55 % de los artículos previstos sigue en desarrollo.', '42 % de los proyectos terminó con productos pendientes.']),
    ('07_falta_de_tiempo', c06b_tiempo, ['77 % cita falta de tiempo, el doble que cualquier otra barrera.', 'Matiz: quienes tienen artículos terminados la citan igual (79 %) que quienes no (78 %): es estructural.']),
    ('08_articulos_cientificos', c08_articulos, ['98 % previó artículos; 90 % los escribe con otra universidad 4U.', 'Prototipos 17 %, propiedad intelectual 10 %.']),
    ('09_movilizacion', c09_movilizacion, ['Publicaciones 74 %, congresos 67 %.', 'Reuniones con usuarios 19 %, pilotos 7 %.']),
    ('10_actores_no_academicos', c10_actores, ['76 % no tuvo ninguna interacción con entidades públicas.', 'Las comunidades son la excepción relativa: 50 % tuvo alguna interacción.']),
    ('11_uso_del_conocimiento', c11_uso, ['74 % usa el conocimiento para nuevas investigaciones y 62 % en docencia.', 'Cambios en prácticas o decisiones: 32 %.']),
    ('12_alianza_impulsora', c12_impulsor, ['48 % dice que sin la Alianza no habría proyecto; 52 % cree que continuará solo.', 'Entre los proyectos que dependían de la Alianza, solo 40 % cree que seguirá.']),
    ('13_que_aporta_la_alianza', c13_que_aporta, ['La Alianza arranca: financiación 93 %, equipo 79 %.', 'No sostiene: continuidad de la red 17 %, financiación posterior 12 %.', '5 de 8 equipos no financiados se disolvieron.']),
]


def build():
    paths = [(n, fn(), b) for n, fn, b in SLIDES]
    D = BP.Deck()
    D.cover('Alianza 4U: conclusiones para la reunión', 'Cada conclusión con el dato que la sostiene', ['Encuesta a 102 docentes e investigadores · noviembre de 2026'])
    for n, p, b in paths:
        D.chart('', p, b, 'Fuente: encuesta Alianza 4U.', layout='bottom')
    D.save('/projects/sandbox/analisis-cuatro-u/resultados/Apoyo_reunion_Alianza_4U.pptx')
    print('ok', len(paths))


if __name__ == '__main__':
    build()
