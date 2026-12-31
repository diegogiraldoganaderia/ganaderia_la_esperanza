"""
Evaluacion de acasalamientos por pedigri (hasta bisabuelos) para bovinos.

Uso dentro de tu app.py:

    from acasalamiento import mostrar_acasalamiento
    mostrar_acasalamiento(df_catalogo_vacas, df_catalogo_toros)

Prueba rapida con datos de ejemplo:

    streamlit run acasalamiento.py

Metodo: coeficiente de endogamia aproximado de la cria por la formula de Wright,
sumando para cada ancestro comun (y cada camino) (1/2)^(n1 + n2 + 1), donde n1 y n2
son las generaciones que separan al toro y a la vaca de ese ancestro.
No incluye la endogamia propia de los ancestros comunes, y solo ve hasta bisabuelos.
"""


from collections import defaultdict
from html import escape
from io import BytesIO

import pandas as pd
import streamlit as st
import unicodedata
from PIL import Image, ImageDraw, ImageFont

# dentro de la función o la opción del menú de acasalamientos,
# después de crear las listas





def texto_registro(texto):
    st.markdown(f"""
        <p style="
            color: #f0f0f0;
            font-size: 12px;
            font-weight: bold;
            text-shadow: 2px 2px 4px #000000;
            margin-bottom: 2px;
        ">
            {texto}
        </p>
    """, unsafe_allow_html=True)
# ---------------------------------------------------------------------------
# Configuracion
# ---------------------------------------------------------------------------
COL_ID = "ID"

# columna -> generacion (1 = padres, 2 = abuelos, 3 = bisabuelos)
POSICIONES = {
    "PADRE": 1,
    "MADRE": 1,
    "ABUELO_PATERNO": 2, 
    "ABUELO_MATERNO": 2,
    "ABUELA_PATERNA": 2,
    "ABUELA_MATERNA": 2,
    "PADRE_ABUELO_PATERNO": 3,
    "MADRE_ABUELO_PATERNO": 3,
    "PADRE_ABUELA_PATERNA": 3,
    "MADRE_ABUELA_PATERNA": 3,
    "PADRE_ABUELO_MATERNO": 3,
    "MADRE_ABUELO_MATERNO": 3,
    "PADRE_ABUELA_MATERNA": 3,
    "MADRE_ABUELA_MATERNA": 3,

    


}

VALORES_VACIOS = {"", "0", "N/A", "NA", "NAN", "NONE", "NULL", "DESCONOCIDO", "S/D", "SD", "-"}

COLORES_ESTADO = {
    "Aceptable": "#d4edda",
    "Precaucion": "#fff3cd",
    "Evitar": "#f8d7da",
}

PALETA_ANCESTROS = [
    "#cfe8ff", "#ffe0b3", "#d9f2d0", "#f3d1f5",
    "#fff2a8", "#ffd1d1", "#d1f0f0", "#e3dcc8",
]


# ---------------------------------------------------------------------------
# Utilidades de datos
# ---------------------------------------------------------------------------
def normalizar_id(valor):
    """Devuelve el ID como texto limpio en mayusculas, o None si esta vacio."""
    if valor is None or (not isinstance(valor, str) and pd.isna(valor)):
        return None
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    texto = " ".join(str(valor).split()).upper()
    if texto in VALORES_VACIOS:
        return None
    return texto

#filtro de razas
def filtro_raza(df,RAZA):
    filtro=df["RAZA"].isin(RAZA)
    df=df[filtro]
    return df

def etiqueta(col):
    """Nombre legible de una posicion del pedigri."""
    if col == COL_ID:
        return "Animal evaluado"
    if POSICIONES[col] < 3:
        return col.replace("_", " ").capitalize()
    quien, resto = col.split("_", 1)
    resto = resto.replace("_", " ").lower()
    articulo = "de la" if resto.startswith("abuela") else "del"
    return f"{quien.capitalize()} {articulo} {resto}"


def extraer_pedigri(fila):
    """Lista de (columna, generacion, id) incluyendo al propio animal (generacion 0)."""
    items = [(COL_ID, 0, normalizar_id(fila.get(COL_ID)))]
    for col, gen in POSICIONES.items():
        items.append((col, gen, normalizar_id(fila.get(col))))
    return items


def preparar_catalogo(df):
    """Diccionario {id_animal: pedigri}. Si hay IDs repetidos, queda el ultimo."""
    catalogo = {}
    for fila in df.to_dict("records"):
        items = extraer_pedigri(fila)
        if items[0][2] is not None:
            catalogo[items[0][2]] = items
    return catalogo


def completitud(items):
    """Fraccion de ancestros conocidos (de los 14 posibles)."""
    conocidos = sum(1 for _, _, aid in items[1:] if aid is not None)
    return conocidos / len(POSICIONES)


def ancestros_repetidos(items):
    """IDs que aparecen mas de una vez dentro del pedigri de un mismo animal."""
    conteo = defaultdict(int)
    for _, _, aid in items[1:]:
        if aid is not None:
            conteo[aid] += 1
    return sorted(a for a, n in conteo.items() if n > 1)


# ---------------------------------------------------------------------------
# Calculo
# ---------------------------------------------------------------------------
# Posiciones que hay que recorrer desde el animal ANTES de llegar a cada ancestro
CAMINOS = {
    COL_ID: [],
    "PADRE": [COL_ID],
    "MADRE": [COL_ID],
    "ABUELO_PATERNO": [COL_ID, "PADRE"],
    "ABUELA_PATERNA": [COL_ID, "PADRE"],
    "ABUELO_MATERNO": [COL_ID, "MADRE"],
    "ABUELA_MATERNA": [COL_ID, "MADRE"],
    "PADRE_ABUELO_PATERNO": [COL_ID, "PADRE", "ABUELO_PATERNO"],
    "MADRE_ABUELO_PATERNO": [COL_ID, "PADRE", "ABUELO_PATERNO"],
    "PADRE_ABUELA_PATERNA": [COL_ID, "PADRE", "ABUELA_PATERNA"],
    "MADRE_ABUELA_PATERNA": [COL_ID, "PADRE", "ABUELA_PATERNA"],
    "PADRE_ABUELO_MATERNO": [COL_ID, "MADRE", "ABUELO_MATERNO"],
    "MADRE_ABUELO_MATERNO": [COL_ID, "MADRE", "ABUELO_MATERNO"],
    "PADRE_ABUELA_MATERNA": [COL_ID, "MADRE", "ABUELA_MATERNA"],
    "MADRE_ABUELA_MATERNA": [COL_ID, "MADRE", "ABUELA_MATERNA"],
}


def calcular_pareja(items_toro, items_vaca):
    """Endogamia aproximada de la cria y detalle de los caminos que aportan.

    Regla de Wright: un camino solo cuenta si el lado del toro y el lado de la
    vaca no pasan por un mismo animal antes de llegar al ancestro comun.
    """
    ids_toro = {col: aid for col, _, aid in items_toro}
    ids_vaca = {col: aid for col, _, aid in items_vaca}

    por_id_vaca = defaultdict(list)
    for col, gen, aid in items_vaca:
        if aid is not None:
            por_id_vaca[aid].append((col, gen))

    detalle = []
    for col_t, gen_t, aid in items_toro:
        if aid is None:
            continue

        intermedios_t = {ids_toro[c] for c in CAMINOS[col_t]} - {None}

        for col_v, gen_v in por_id_vaca.get(aid, []):
            if col_t == COL_ID and col_v == COL_ID:
                continue

            intermedios_v = {ids_vaca[c] for c in CAMINOS[col_v]} - {None}

            # Si ambos caminos comparten un animal, este ancestro ya esta
            # incluido en el calculo de ese animal mas cercano
            if intermedios_t & intermedios_v:
                continue

            detalle.append({
                "Ancestro": aid,
                "Posicion en el toro": etiqueta(col_t),
                "Gen. toro": gen_t,
                "Posicion en la vaca": etiqueta(col_v),
                "Gen. vaca": gen_v,
                "Aporte": 0.5 ** (gen_t + gen_v + 1),
            })

    f = sum(d["Aporte"] for d in detalle)
    return f, detalle


def parientes_comunes(items_toro, items_vaca):
    """Todos los animales que aparecen en ambos pedigries, aporten o no al calculo."""
    ids_vaca = {aid for _, _, aid in items_vaca if aid is not None}
    comunes = set()
    for col_t, _, aid in items_toro:
        if aid not in ids_vaca:
            continue
        # No marcar el caso en que toro y vaca evaluados tienen el mismo ID
        if any(a == aid and not (col_t == COL_ID and c == COL_ID) for c, _, a in items_vaca):
            comunes.add(aid)
    return sorted(comunes)


def clasificar(f, umbral_precaucion, umbral_evitar):
    if f >= umbral_evitar:
        return "Evitar"
    if f >= umbral_precaucion:
        return "Precaucion"
    return "Aceptable"


# ---------------------------------------------------------------------------
# Presentacion
# ---------------------------------------------------------------------------
def _mostrar_tabla(obj, **kwargs):
    try:
        st.dataframe(obj, width="stretch", hide_index=True, **kwargs)
    except Exception:
        st.dataframe(obj, use_container_width=True, hide_index=True, **kwargs)


def _estilo_estado(serie):
    return [
        f"background-color: {COLORES_ESTADO.get(v, '')}; color: #1a1a1a; font-weight: 600"
        for v in serie
    ]


def _tabla_pedigri_unida(items_toro, items_vaca, colores):
    """Una sola tabla: cada fila es una posicion del pedigri, con el toro y la vaca lado a lado."""
    filas = []
    # Ambas listas tienen el mismo orden de posiciones (ver extraer_pedigri)
    for (col, gen, aid_t), (_, _, aid_v) in zip(items_toro, items_vaca):
        filas.append(
            {
                "Gen.": gen,
                "Posicion": etiqueta(col),
                "Toro": aid_t if aid_t else "Desconocido",
                "Vaca": aid_v if aid_v else "Desconocido",
            }
        )
    df = pd.DataFrame(filas)

    
    
    

    def pintar(serie):
        estilos = []
        for v in serie:
            if v in colores:
                estilos.append(f"background-color: {colores[v]}; color: #1a1a1a; font-weight: 600")
            elif v == "Desconocido":
                estilos.append("color: #888888")
            else:
                estilos.append("")
        return estilos

    return df.style.apply(pintar, subset=["Toro", "Vaca"]),df


def _verificar_columnas(df, nombre):
    requeridas = [COL_ID, *POSICIONES]
    faltantes = [c for c in requeridas if c not in df.columns]
    if faltantes:
        st.error(f"Al dataframe de {nombre} le faltan columnas: {', '.join(faltantes)}")
        return False
    return True


# ---------------------------------------------------------------------------
# Arbol genealogico con lineas
# ---------------------------------------------------------------------------
CSS_ARBOL = """
<style>
.arbol { overflow-x:auto; padding:8px 0; --linea:#1fa01f; }
.rama  { position:relative; width:max-content; }
.nodo  { padding:3px 0; white-space:nowrap; }
.nodo span { display:inline-block; border-radius:6px; padding:2px 10px; font-size:13px;
             font-weight:600; background:#d4edda; color:#1a1a1a; }
.sup, .inf { --sangria: clamp(32px, 7vw, 360px); margin-left:var(--sangria); }
.sup::before, .inf::before {
    content:""; position:absolute; height:50%;
    left:calc(12px - var(--sangria));
    width:calc(var(--sangria) - 16px);
    border-left:2px solid var(--linea);
}
.sup::before { top:50%; border-top:2px solid var(--linea); border-top-left-radius:6px; }
.inf::before { top:0; border-bottom:2px solid var(--linea); border-bottom-left-radius:6px; }
</style>
"""

# Posiciones en la lista (orden de POSICIONES) reorganizadas rama por rama:
# animal, rama del padre, rama de la madre
ORDEN_ARBOL = [0, 1, 3, 7, 8, 5, 9, 10, 2, 4, 11, 12, 6, 13, 14]


def _rama(lista, colores, clase=""):
    animal = str(lista[0])
    fondo = f' style="background:{colores[animal]}"' if animal in colores else ""
    nodo = f'<div class="nodo"><span{fondo}>{escape(animal)}</span></div>'
    arriba = abajo = ""
    if len(lista) > 1:
        mitad = (len(lista) - 1) // 2
        arriba = _rama(lista[1:1 + mitad], colores, "sup")
        abajo = _rama(lista[1 + mitad:], colores, "inf")
    return f'<div class="rama {clase}">{arriba}{nodo}{abajo}</div>'


def _fuente_y_texto(tamano):
    """Devuelve una fuente y la funcion para preparar el texto que se dibuja con ella."""
    for archivo in ("arial.ttf", "Arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(archivo, tamano), str
        except OSError:
            pass
    # La fuente de respaldo de Pillow no trae tildes ni enie: se quitan para no ver cuadros
    sin_tildes = lambda t: unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode()
    return ImageFont.load_default(size=tamano), sin_tildes


def arbol_a_png(titulo, subtitulo, datos, colores):
    """Dibuja el arbol (mismo orden y colores de pantalla) y devuelve los bytes de un PNG."""
    lista = list(datos)
    ordenada = [lista[i] for i in ORDEN_ARBOL]

    # Posicion de cada nodo: fila segun recorrido padre-animal-madre, columna segun generacion
    nodos, lineas = [], []

    def ubicar(rama, nivel, fila_inicial):
        mitad = (len(rama) - 1) // 2
        fila = fila_inicial + mitad
        nodos.append((str(rama[0]), nivel, fila))
        if mitad:
            for sub, inicio in ((rama[1:1 + mitad], fila_inicial), (rama[1 + mitad:], fila + 1)):
                fila_hijo = ubicar(sub, nivel + 1, inicio)
                lineas.append((nivel, fila, fila_hijo))
        return fila

    ubicar(ordenada, 0, 0)

    fuente, limpiar = _fuente_y_texto(26)
    fuente_titulo, _ = _fuente_y_texto(38)
    titulo, subtitulo = limpiar(titulo), limpiar(subtitulo)
    margen, sangria, alto_fila, alto_nodo, encabezado = 40, 220, 56, 42, 130
    ancho_texto = max(fuente.getlength(limpiar(n)) for n, _, _ in nodos)
    ancho = int(max(
        margen * 2 + 3 * sangria + ancho_texto + 28,
        margen * 2 + fuente_titulo.getlength(titulo),
        margen * 2 + fuente.getlength(subtitulo),
    ))
    alto = encabezado + len(nodos) * alto_fila + margen

    img = Image.new("RGB", (ancho, alto), "white")
    dib = ImageDraw.Draw(img)
    dib.text((margen, 30), titulo, font=fuente_titulo, fill="#1a1a1a")
    dib.text((margen, 85), subtitulo, font=fuente, fill="#555555")

    def centro_y(fila):
        return encabezado + fila * alto_fila + alto_fila // 2

    for nivel, fila_padre, fila_hijo in lineas:
        x = margen + nivel * sangria + 24
        x_hijo = margen + (nivel + 1) * sangria
        dib.line(
            [(x, centro_y(fila_padre)), (x, centro_y(fila_hijo)), (x_hijo, centro_y(fila_hijo))],
            fill="#1fa01f", width=3,
        )

    for nombre, nivel, fila in nodos:
        x, y = margen + nivel * sangria, centro_y(fila)
        texto = limpiar(nombre)
        dib.rounded_rectangle(
            [x, y - alto_nodo // 2, x + fuente.getlength(texto) + 28, y + alto_nodo // 2],
            radius=10, fill=colores.get(nombre, "#d4edda"),
        )
        dib.text((x + 14, y), texto, font=fuente, fill="#1a1a1a", anchor="lm")

    salida = BytesIO()
    img.save(salida, format="PNG")
    return salida.getvalue()


def png_a_pdf(png):
    """Convierte la imagen del arbol en un PDF de una pagina."""
    salida = BytesIO()
    Image.open(BytesIO(png)).convert("RGB").save(salida, format="PDF", resolution=150)
    return salida.getvalue()


def mostrar_arbol(titulo, datos, colores):
    lista = list(datos)
    ordenada = [lista[i] for i in ORDEN_ARBOL]
    st.subheader(titulo, divider="grey")
    st.markdown(
        f'{CSS_ARBOL}<div class="arbol">{_rama(ordenada, colores)}</div>'.replace("\n", " "),
        unsafe_allow_html=True,
    )
    html_arbol = f'{CSS_ARBOL}<div class="arbol">{_rama(ordenada, colores)}</div>'.replace("\n", " ")
    return html_arbol






def mostrar_acasalamiento(df_catalogo_vacas, df_catalogo_toros):
    st.subheader("Evaluacion de acasalamientos por pedigri",divider="grey")
   


    if not (
        _verificar_columnas(df_catalogo_vacas, "vacas")
        and _verificar_columnas(df_catalogo_toros, "toros")
    ):
        return
    
    RAZA=st.multiselect("FILTRO DE RAZAS ACASALAMIENTO",df_catalogo_toros["RAZA"].unique())
    df_catalogo_vacas=filtro_raza(df_catalogo_vacas,RAZA)
    ped_vacas = preparar_catalogo(df_catalogo_vacas)
   
    
    df_catalogo_toros=filtro_raza(df_catalogo_toros,RAZA)
    ped_toros = preparar_catalogo(df_catalogo_toros)



    
    if not ped_vacas or not ped_toros:
        st.info("No hay animales con ID valido en alguno de los catalogos.")
        return

    # --- Umbrales -----------------------------------------------------------
    with st.expander("Umbrales de clasificacion (editables)"):
        c1, c2 = st.columns(2)
        u_prec = c1.number_input(
            "Precaucion desde (% de endogamia)", 0.0, 100.0, 3.0, 0.25, key="acas_u_prec"
        )
        u_evit = c2.number_input(
            "Evitar desde (% de endogamia)", 0.0, 100.0, 6.25, 0.25, key="acas_u_evit"
        )
        st.caption(
            "Son valores iniciales de referencia, no una norma. Ajustelos segun la raza, "
            "la asociacion de criadores y su objetivo de seleccion."
        )
    u_prec_f, u_evit_f = u_prec / 100, u_evit / 100

    # --- Seleccion de la vaca ----------------------------------------------
    st.subheader("Seleccione una Vaca",divider="grey")
    #st.write(ped_vacas)
    vaca_id = st.selectbox("", sorted(ped_vacas), key="acas_vaca")
    #filtro_finca=informe["FINCA"].isin(finca)
            #informe=informe[filtro_finca]
    items_vaca = ped_vacas[vaca_id]


    # --- Tabla de todos los toros contra esa vaca ---------------------------
    filas = []
    for toro_id, items_toro in ped_toros.items():
        f, det = calcular_pareja(items_toro, items_vaca)
        filas.append(
            {
                "Toro": toro_id,
                "Endogamia aprox. (%)": f * 100,
                "Parentesco aprox. (%)": 2 * f * 100,
                "Ancestros comunes": len(parientes_comunes(items_toro, items_vaca)),
                "Pedigri del toro conocido (%)": completitud(items_toro) * 100,
                "Estado": clasificar(f, u_prec_f, u_evit_f),
            }
        )
    tabla = (
        pd.DataFrame(filas)
        .sort_values(["Endogamia aprox. (%)", "Pedigri del toro conocido (%)", "Toro"],
                     ascending=[True, False, True])
        .reset_index(drop=True)
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("**Pedigri de la vaca conocido**", f"{completitud(items_vaca) * 100:.0f}%", border=True)
    m2.metric("**Toros aceptables**", int((tabla["Estado"] == "Aceptable").sum()), border=True)
    m3.metric("**Toros con precaucion**", int((tabla["Estado"] == "Precaucion").sum()), border=True)
    m4.metric("**Toros a evitar**", int((tabla["Estado"] == "Evitar").sum()), border=True)

    st.subheader("Toros ordenados por endogamia esperada")
    estilo = tabla.style.apply(_estilo_estado, subset=["Estado"]).format(
        {
            "Endogamia aprox. (%)": "{:.2f}",
            "Parentesco aprox. (%)": "{:.2f}",
            "Pedigri del toro conocido (%)": "{:.0f}",
        }
    )
    _mostrar_tabla(estilo)

    # --- Detalle de un toro -------------------------------------------------
    st.subheader("Seleccione un Toro",divider="grey")
    
    #filtro_finca=informe["FINCA"].isin(finca)
                #informe=informe[filtro_finca]
    toro_id = st.selectbox("",sorted(ped_toros), key="acas_toro")
    #st.write(ped_toros)
    items_toro = ped_toros[toro_id]
    f, det = calcular_pareja(items_toro, items_vaca)

    d1, d2, d3, d4 = st.columns(4)
    d1.metric("**Endogamia aprox. de la cria**", f"{f * 100:.2f}%", border=True)
    d2.metric("**Parentesco aprox. toro-vaca**", f"{2 * f * 100:.2f}%", border=True)
    d3.metric("**Ancestros comunes**", len(parientes_comunes(items_toro, items_vaca)), border=True)
    d4.metric("**Estado**", clasificar(f, u_prec_f, u_evit_f), border=True)

    # Avisos de calidad de datos
    if toro_id == vaca_id:
        st.warning(
            "El toro y la vaca tienen el mismo ID. Si son animales distintos, "
            "los IDs deben ser unicos en toda la finca para que el calculo sea valido."
        )
    rep_t, rep_v = ancestros_repetidos(items_toro), ancestros_repetidos(items_vaca)
    if rep_t:
        st.warning(
            f"El toro tiene ancestros repetidos en su propio pedigri ({', '.join(rep_t)}). "
            "Su endogamia propia no esta incluida en el calculo."
        )
    if rep_v:
        st.warning(
            f"La vaca tiene ancestros repetidos en su propio pedigri ({', '.join(rep_v)}). "
            "Su endogamia propia no esta incluida en el calculo."
        )
    c_t, c_v = completitud(items_toro), completitud(items_vaca)
    if c_t < 1 or c_v < 1:
        st.info(
            f"Pedigri incompleto: toro {c_t * 100:.0f}% y vaca {c_v * 100:.0f}% de "
            f"{len(POSICIONES)} ancestros conocidos. Un valor bajo puede subestimar el riesgo real."
        )

    # Pedigries lado a lado con ancestros comunes resaltados
    comunes = parientes_comunes(items_toro, items_vaca)
    colores = {a: PALETA_ANCESTROS[i % len(PALETA_ANCESTROS)] for i, a in enumerate(comunes)}
    
  

    st.subheader("Pedigri del acasalamiento",divider="grey")
    st.subheader(f" Toro: {toro_id}")
    st.subheader(f" Vaca: {vaca_id}")
    tabla_unficada, arboles = _tabla_pedigri_unida(items_toro, items_vaca, colores)
    _mostrar_tabla(tabla_unficada)

    if det:
        st.subheader("Ancestros comunes (cada fila es un camino)")
        df_det = pd.DataFrame(det).sort_values("Aporte", ascending=False)
        df_det["Aporte a la endogamia (%)"] = df_det["Aporte"] * 100
        df_det = df_det.drop(columns="Aporte")
        _mostrar_tabla(df_det.style.format({"Aporte a la endogamia (%)": "{:.3f}"}))
    else:
        st.success("No se encontraron ancestros comunes hasta bisabuelos con los datos disponibles.")

    st.caption(
        "Calculo aproximado: solo considera hasta bisabuelos, no incluye la endogamia propia "
        "de los ancestros comunes y depende de que los IDs esten escritos de forma consistente."
    )
    
    arbol_cria=["ANIMAL EVALUADO",arboles["Toro"].loc[0],arboles["Vaca"].loc[0]
                ,arboles["Toro"].loc[1],arboles["Vaca"].loc[1]
                ,arboles["Toro"].loc[2],arboles["Vaca"].loc[2]
                ,arboles["Toro"].loc[3],arboles["Toro"].loc[5]
                ,arboles["Toro"].loc[4],arboles["Toro"].loc[6]
                ,arboles["Vaca"].loc[3],arboles["Vaca"].loc[5]
                ,arboles["Vaca"].loc[4],arboles["Vaca"].loc[6]
                ]
    mostrar_arbol("Árbol genealógico", arbol_cria, colores)
    nombre_archivo = "".join(
        c if c.isalnum() or c in "-_" else "_" for c in f"{toro_id}_x_{vaca_id}"
    )
    png_arbol = arbol_a_png("Árbol genealógico", f"Toro: {toro_id}   |   Vaca: {vaca_id}",
                            arbol_cria, colores)
    col_png, col_pdf = st.columns(2)
    col_png.download_button(
        "DESCARGAR ARBOL GENEALÓGICO PNG",
        data=png_arbol,
        file_name=f"arbol_genealogico_{nombre_archivo}.png",
        mime="image/png",
        key="acas_descargar_arbol_png",use_container_width=True
    )
    col_pdf.download_button(
        "DESCARGAR ARBOL GENEALÓGICO PDF",
        data=png_a_pdf(png_arbol),
        file_name=f"arbol_genealogico_{nombre_archivo}.pdf",
        mime="application/pdf",
        key="acas_descargar_arbol_pdf",
        use_container_width=True
    )
    mostrar_arbol(f"{toro_id}", arboles["Toro"], colores)
    mostrar_arbol(f"{vaca_id}", arboles["Vaca"], colores)
   

# ---------------------------------------------------------------------------
# Datos de ejemplo para probar el modulo solo
# ---------------------------------------------------------------------------
def _datos_demo():
    cols = [COL_ID, *POSICIONES]
    vacas = [
        ["V1", "T9", "T5", "T1", "V3", "V5", "T3", "V6", "V2", "T6", "T4", "V7", "V8", "T7", "V9"],
        ["V20", "T30", "T31", "T32", "V33", "V34", "T35", "V36", "V37", "T38", "T39", "V40", "V41", "T42", "V43"],
    ]
    toros = [
        ["T10", "T5", "T1", "T2", "V4", "V11", "T3", "V12", "V13", "T8", "T4", "V14", "V15", "T7", None],
        ["T11", "T50", "T51", "T52", "V51", "V52", "T53", "V53", "V54", "T54", "T55", "V55", "V56", "T56", "V57"],
        ["T12", "T9", None, None, None, None, None, None, "V2", None, None, None, None, None, None],
    ]
    return pd.DataFrame(vacas, columns=cols), pd.DataFrame(toros, columns=cols)


if __name__ == "__main__":
    st.set_page_config(page_title="Acasalamientos", layout="wide")
    st.caption("Datos de ejemplo. En tu app, pasa tus propios dataframes a mostrar_acasalamiento().")
    _vacas, _toros = _datos_demo()
    
    mostrar_acasalamiento(_vacas, _toros)
      
    
    