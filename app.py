import streamlit as st
import base64
from Ganaderia import *
from reportes import *
import os
import time
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from supabase import create_client
import streamlit.components.v1 as components
import calendar
import fitz
#objetos
buscar = Buscador()
nacimientos = Agregar_Eliminar()
generar_informe=Informes()
from acasalamiento import mostrar_acasalamiento

#estilo para los subheader
st.markdown("""
<style>
    /* Aplica a cualquier subheader (h3) dentro de la app */
    [data-testid="stAppViewContainer"] h3,
    [data-testid="stAppViewContainer"] h3 span,
    [data-testid="stAppViewContainer"] h3 p {
        color: #f0f0f0 !important;
        text-shadow: 2px 2px 4px #000000 !important;
    }
</style>
""", unsafe_allow_html=True)
#estilo para los metric
st.html("""
<style>
[data-testid="stMetricLabel"] {
    font-size: 22px !important;
    font-weight: bold !important;
    text-shadow: 5px 5px 5px rgba(0, 0, 0, 0.9);
}
</style>
""")
#direccion web 
st.set_page_config(
    page_title="Ganadería Vanguardia",
    page_icon="logo_sitio_web.jpeg",
    
)

 
#logo
with open("logo.png", "rb") as image_file:
        logo = base64.b64encode(image_file.read()).decode()

st.markdown("""
<style>
div[data-testid="stDateInput"] input {
    background-color: #1E1E1E !important;
    color: #F2E8D0 !important;
    border: 1px solid #806A35 !important;
    border-radius: 12px !important;
    min-height: 48px !important;
    font-size: 16px !important;
}

/* Color del contenedor */
div[data-testid="stDateInput"] > div > div {
    background-color: #1E1E1E !important;
    border-radius: 12px !important;
}
</style>
""", unsafe_allow_html=True)


st.markdown(f"""
<style>
.titulo-ganaderia {{
   
    color: white;
    text-align: ijust;
    display: flex;
    align-items: ijust;
    justify-content: center;
    gap: 5px;
    padding: 0px;
    border-radius: 2px;
    font-family: sans-serif;
    font-weight: bold;
    font-size: 1px;
    margin-bottom: -150px;

}}

.logo {{
    width: 1100px;      /* Cambia el tamaño del logo */
    height: 400px;
}}
</style>
<div class="titulo-ganaderia">
    <img class="logo" src="data:image/png;base64,{logo}">
</div>

""", unsafe_allow_html=True)
 
#fondo
def set_local_bg(image_path):
    with open(image_path, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode()
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-position: center;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
#fondo
set_local_bg(r"fondo.png")
#logo
#menú
st.subheader("MENÚ")


#FORMULARIOS GENERALES CERRADOS
if "informes" not in st.session_state:
    st.session_state.informes = False

if "reportes" not in st.session_state:
    st.session_state.reportes = False

if "reproduccion_produccion" not in st.session_state:
    st.session_state.reproduccion_produccion = False
if "registros" not in st.session_state:
    st.session_state.registros = False

#FORMULARIOS CERRADOS
if "buscar_registros" not in st.session_state:
    st.session_state.buscar_registros = False

if "registro_nacimientos" not in st.session_state:
    st.session_state.registro_nacimientos = False

if "informe_nacimientos" not in st.session_state:
    st.session_state.informe_nacimientos = False

if "informe_vacas" not in st.session_state:
    st.session_state.informe_vacas = False
if "informe_toros" not in st.session_state:
    st.session_state.informe_toros = False

if "modificar_df" not in st.session_state:
    st.session_state.modificar_df = False

if "subir_pdf_registro" not in st.session_state:
    st.session_state.subir_pdf_registro=False

if "informe_embriones" not in st.session_state:
    st.session_state.informe_embriones=False

if "informe_ganado_puro" not in st.session_state:  
    st.session_state.informe_ganado_puro=False

if "graficos" not in st.session_state:
    st.session_state.graficos=False

if "tiempo_inseminacion" not in st.session_state:
    st.session_state.tiempo_inseminacion=False

if "palpacion" not in st.session_state:
    st.session_state.palpacion=False

if "informe_receptoras" not in st.session_state:
    st.session_state.informe_receptoras=False

if "informe_inseminacion" not in st.session_state:

    st.session_state.informe_inseminacion=False

if "agregar_datos_embriones" not in st.session_state:

    st.session_state.agregar_datos_embriones=False

if "agregar_datos_servicios" not in st.session_state:

    st.session_state.agregar_datos_servicios=False

if "reporte_nacimientos" not in st.session_state:
    st.session_state.reporte_nacimientos=False
if "reporte_embriones" not in st.session_state:
    st.session_state.reporte_embriones=False
if "ultimo_parto" not in st.session_state:
    st.session_state.ultimo_parto=False
if "vacas_prennadas" not in st.session_state:
    st.session_state.vacas_prennadas=False

if "acasalamiento" not in st.session_state:
    st.session_state.acasalamiento=False

def cerrar(x):
   
    if x==1:
        st.session_state.informes = True
    else:
        st.session_state.informes = False

    if x==2:
        st.session_state.informes = False
        st.session_state.informe_nacimientos = True
    else:
        st.session_state.informe_nacimientos = False
    if x==3:
        st.session_state.informes = False
        st.session_state.informe_vacas = True
    else:
        st.session_state.informe_vacas= False

    if x==4:
        st.session_state.informes = False
        st.session_state.informe_toros = True
    else:
        st.session_state.informe_toros= False
    if x==5:
        st.session_state.informes = False
        st.session_state.informe_embriones=True
    else:
        st.session_state.informe_embriones=False  
   
    if x==6:
        st.session_state.informes = False
        st.session_state.informe_ganado_puro = True
    else:
        st.session_state.informe_ganado_puro= False
   

    if x==7:
        st.session_state.reproduccion_produccion = True
    else:
        st.session_state.reproduccion_produccion = False

    if x==8:
        st.session_state.registro_nacimientos=True
    else:
        st.session_state.registro_nacimientos=False

    if x==9:
        st.session_state.tiempo_inseminacion=True
    else:
        st.session_state.tiempo_inseminacion=False

    if x==10:
        st.session_state.palpacion=True
    else:
        st.session_state.palpacion=False
    if x==11:
        st.session_state.registros=True
    else:
        st.session_state.registros=False
    if x==12:
        st.session_state.subir_pdf_registro=True
    else:
        st.session_state.subir_pdf_registro=False

    if x==13:
        st.session_state.buscar_registros=True
    else:
        st.session_state.buscar_registros=False

    if x==14:
        st.session_state.modificar_df = True
    else:
        st.session_state.modificar_df = False

    if x==15:
        st.session_state.graficos=True
    else:
        st.session_state.graficos=False

    if x==16:
        st.session_state.informes = False
        st.session_state.informe_receptoras=True
    else:
        st.session_state.informe_receptoras=False
    if x==17:
        st.session_state.reportes=True
    else:
        st.session_state.reportes=False
    if x==18:
        st.session_state.reporte_nacimientos=True
    else:
        st.session_state.reporte_nacimientos=False
    if x==19:
        st.session_state.reporte_embriones=True
    else:
        st.session_state.reporte_embriones=False

    if x==20:
        st.session_state.ultimo_parto=True
    else:
        st.session_state.ultimo_parto=False

    if x==21:
        st.session_state.informes = False
        st.session_state.informe_inseminacion=True
    else:
        st.session_state.informe_inseminacion=False

    if x==22:
        st.session_state.informes = False
        st.session_state.vacas_prennadas=True
    else:
        st.session_state.vacas_prennadas=False

    if x==23:
        st.session_state.agregar_datos_embriones=True
    else:
       st.session_state.agregar_datos_embriones=False

    if x==24:
        st.session_state.agregar_datos_servicios=True
    else:
        st.session_state.agregar_datos_servicios=False

    if x==25:
        st.session_state.acasalamiento=True
    else:
        st.session_state.acasalamiento=False

        
    st.rerun()


#Botones
st.html("""
<style>

/* =========================
   ESTILO 1 - PRINCIPAL
   ========================= */

button[kind="primary"] {
    width: 100%;
    height: 72px !important;

    background: linear-gradient(
        50deg,
        #f08881 0%,
        #441413 8%,
        #2b2426 100%
    ) !important;

    color: #F2E8D0 !important;

    border: 2px solid white !important;
    border-radius: 14px !important;
    
    font-size: 20px !important;
    font-weight: 1000 !important;
    letter-spacing: 0.8px;

    box-shadow: 0 12px 12px rgba(1,1,1,0.8);
}


/* =========================
   ESTILO 2 - SECUNDARIO
   ========================= */

button[kind="secondary"] {
    width: 100%;
    height: 72px !important;

    background: linear-gradient(
        50deg,
        #f08881 0%,
        #441413 8%,
        #2b2426 100%
    ) !important;

    color: #F2E8D0 !important;

    border: 2px solid #441413 !important;
    border-radius: 14px !important;
    
    font-size: 20px !important;
    font-weight: 1000 !important;
    letter-spacing: 0.8px;

    box-shadow: 0 12px 12px rgba(1,1,1,0.8);
}
button[kind="tertiary"] {
    width: 100%;
    height: 72px !important;

    background: linear-gradient(
        50deg,
        #f08881 0%,
        #441413 8%,
        #2b2426 100%
    ) !important;

    color: #F2E8D0 !important;

    border: 2px solid #f08881 !important;
    border-radius: 14px !important;
    
    font-size: 20px !important;
    font-weight: 1000 !important;
    letter-spacing: 0.8px;

    box-shadow: 0 12px 12px rgba(1,1,1,0.8);
}

</style>
""")

if st.button("🚀  INICIO",use_container_width=True,type="primary"):
    st.cache_data.clear()
    st.cache_resource.clear()
    
    cerrar(0)
    st.rerun()
   
#INICIO INFORMES
if st.button("📋HISTORIAL DATOS",use_container_width=True,type="primary"):
    cerrar(1)
    
if st.session_state.informes:

    col1, col2, col3= st.columns(3)
    with col1:
        if st.button("NACIMIENTOS",use_container_width=True):
            cerrar(2)    
    with col2:
        if st.button("VACAS",use_container_width=True):
            cerrar(3)
    with col3:
        if st.button("TOROS",use_container_width=True):
            cerrar(4)

    with col2:
        if  st.button("EMBRIONES",use_container_width=True):
            cerrar(5)
    with col3:
        if  st.button("GANADO PURO",use_container_width=True):
            cerrar(6)
    with col1:
        if  st.button("RECEPTORAS",use_container_width=True):
            cerrar(16)
    with col1:
            if st.button("ULTIMO PARTO",use_container_width=True):
                cerrar(20)
    with col2:
        if st.button("INSEMINACIÓN",use_container_width=True):
            cerrar(21)
    with col3:
        if st.button("VACAS PREÑADAS",use_container_width=True):
            cerrar(22)

if st.session_state.informe_nacimientos:  
    st.markdown(
    "<h2 style='text-align: center;color:#f0f0f0; text-shadow: 2px 2px 4px #000000;'>HISTORIAL DE NACIMIENTOS</h2>",
    unsafe_allow_html=True
)
   
    st.markdown(
                   "<h9 style='text-align: left;'>A PARTIR DE QUE FECHA DESEA EL INFORME</h9>",unsafe_allow_html=True
               )
    col1, col2, col3 = st.columns(3)

    with col1:
        
        anio = st.selectbox(
            "AÑO",pd.to_datetime(df_cria["FECHA_NACIMIENTO"]).dt.year.unique())
    with col2:
        mes = st.selectbox(
            "MES",
            options=range(1, 13),
            format_func=lambda m: calendar.month_name[m]
        )

    with col3:
        dias_mes = calendar.monthrange(anio, mes)[1]

        dia = st.selectbox(
            "DÍA",
            options=range(1, dias_mes + 1)
        )

    fecha =str(anio)+"-"+str( mes).zfill(2)+"-"+str(dia).zfill(2)
    

   
    fincas=[]
    finca = st.pills(
        "SELECCIONE LA FINCA",[elemento.upper() for elemento in df_fincas["ID"].tolist()],
        selection_mode="multi",
    
        width="stretch"
    
    )
    finca=[elemento.lower() for elemento in finca]#convierto las fincas a minusculas para filtrarlas

    ta= st.pills(
            "TIPO DE ANIMAL",["PURO","COMERCIAL"] ,
            selection_mode="multi",
        
            width="stretch"
        )
    ta_dic={"PURO":["TE_P_V","TE_P_C","TE_F1_V","TE_F1_C","IA_P_V","CN_F1_V","CN_P_V","IA_F1_V"],"COMERCIAL":["CN_C_V","CN_C_C","IA_C_V"]}
    l = [j for i in ta for j in ta_dic[i]]
    #fecha=pd.to_datetime(fecha,format="%d/%m/%Y")
    solo_numeros= st.radio(
                "DATOS:",["SOLO NÚMEROS","TODOS LOS DATOS"] ,
                horizontal=True
            )

    
    if st.button("GENERAR INFORME",use_container_width=True,type="tertiary"):
    
        informe=buscar.numeros(df_cria,df_ganado_puro)
        #filtro la fecha
        informe=informe[pd.to_datetime(informe["FECHA_NACIMIENTO"])>fecha]
        
        #filtro tc
        filtro_tc=informe["TC_GG_O"].isin(l)
        informe=informe[filtro_tc]
        #filtro_finca
        
        if len(finca) == 1:
            txt = " en la finca " + finca[0]
        else:
            txt = " en las fincas " + ", ".join(finca[:-1]) + " y " + finca[-1]
        
        filtro_finca=informe["FINCA"].isin(finca)
        informe=informe[filtro_finca]
        
        texto=[("En este informe se muestran todas las crias nacidas"+
        txt+" a partir de la fecha: "+fecha+"\n"+ "cantidad de animales: "+str(len(informe))
        + ", cantidad de hembras: "+str(len(informe[informe["SEXO"]=="hembra"]))
        + ", cantidad de machos: "+str(len(informe[informe["SEXO"]=="macho"])))]
        nombre_pdf = ("Informe_Nacimientos")
        informe=buscar.corregir_ID(df_correccion,informe)
        if solo_numeros=="TODOS LOS DATOS":
            generar_informe.generar_pdf_multiple( texto,[informe],nombre_pdf)
        elif solo_numeros=="SOLO NÚMEROS":
            informe=informe.iloc[:,[0,3,7,1,6]]
            generar_informe.generar_pdf_multiple( texto,[informe],nombre_pdf)

        with open(nombre_pdf + ".pdf", "rb") as file:pdf_bytes = file.read()
        st.pdf(pdf_bytes)
    
        if st.download_button("Descargar PDF",pdf_bytes,file_name=nombre_pdf + ".pdf",mime="application/pdf",use_container_width=True,type="tertiary"):     
            st.rerun()
if st.session_state.informe_vacas:
    st.markdown(
    "<h2 style='text-align: center;'>HISTORIAL DE LAS VACAS</h2>",
    unsafe_allow_html=True)
   
    id_vacas = st.multiselect("SELECCIONE UNA VACA",df_animal["ID"].unique())
 
    completo_resumido=st.radio(
                    "DATOS:",["RESUMIDO","COMPLETO"] ,
                    horizontal=True)

    



    if st.button("GENERAR INFORME",use_container_width=True,type="tertiary"):
        df_resumido=pd.DataFrame(columns=["VACA","FECHA PROCESO","RESULTADO"])
 
        if completo_resumido=="RESUMIDO":

            partos_resumido=df_cria.iloc[:,[2,3,5]]
            partos_resumido["PROCESO"]="Parto"
            partos_resumido = partos_resumido.rename(
                            columns={
                            
                            "FECHA_NACIMIENTO": "FECHA PROCESO",
                            "SEXO": "RESULTADO",
                        }
                    )

            embriones_resumido=df_embriones.iloc[:,[4,3,9]]
            embriones_resumido["PROCESO"]="Transferencia de embrión"
            embriones_resumido = embriones_resumido.rename(
                                            columns={
                                            "RECEPTORA": "VACA",
                                            "FECHA_TRANSFERENCIA": "FECHA PROCESO",
                                            "X1": "RESULTADO",
                                        }
                                    )

            servicos_resumido=df_servicios.iloc[:,[0,2,4]]
            servicos_resumido["PROCESO"]="Servicio toro"

            servicos_resumido= servicos_resumido.rename(
                                                            columns={
                                                            
                                                            "FECHA_SERVICIO": "FECHA PROCESO",
                                                            "ESTADO": "RESULTADO",
                                                        }
                                                    )
            
            inseminacion_resumido=df_inseminacion.iloc[:,[1,0,4]]
            inseminacion_resumido["PROCESO"]="Inseminación"

            inseminacion_resumido= inseminacion_resumido.rename(
                    columns={
                    "ID": "VACA",
                    
                    "FECHA": "FECHA PROCESO",
                    "CONFIRMACION": "RESULTADO",
                }
            )

            df_resumido = pd.concat([partos_resumido,embriones_resumido,servicos_resumido,inseminacion_resumido], ignore_index=True)
            col_1 = df_resumido.columns[0]
            col_2 = df_resumido.columns[1]

            df_resumido= df_resumido.sort_values(by=[col_1, col_2], ascending=[True, True]).reset_index(drop=True)
            filtro_vaca=df_resumido["VACA"].isin(id_vacas)
            df_resumido=df_resumido[filtro_vaca]

            columnas = df_resumido.columns.drop("VACA")

            lista = []

            for vaca, grupo in df_resumido.groupby("VACA", sort=False):
                # Encabezado de cada vaca
                encabezado = pd.DataFrame( [["------------->","Datos de la vaca: " +vaca, "<--------------------------------"]],columns=columnas )
                # Agregar encabezado y registros
                lista.append(encabezado)
                lista.append(grupo[columnas])
            # Unir todos los bloques
            if len(lista)>0:
                df_resumido = pd.concat(lista, ignore_index=True)
            nombre_pdf=("Historial_Vacas_Resumido")
            generar_informe.generar_pdf_multiple(["Historial de vacas resumido"],[df_resumido],nombre_pdf)
                                                   

        else:
            
            nombre_pdf = ("Informe_Vaca")
            textos_final=[]
            informes_final=[]
            informacion_partos_vacas=buscar.numeros(df_cria,df_ganado_puro)
            df_ultimo_parto=buscar.ultimo_parto(df_cria)
            #se crea el dataframe de los resumidos
        
            for id_vaca in id_vacas:
                
                
                if id_vaca in df_ultimo_parto["VACA"].values:
                    ultimo_parto=df_ultimo_parto[df_ultimo_parto["VACA"]==id_vaca].values[0,3]
                else:
                    ultimo_parto="no tiene partos registrados"
                #informacion de los partos
                informacion_partos=informacion_partos_vacas[informacion_partos_vacas["VACA"]==id_vaca]

                
                #se agrega solo los resumidos
                
                df_vaca_embriones=df_embriones[df_embriones["RECEPTORA"]==id_vaca]

                df_vaca_servicios=df_servicios[df_servicios["VACA"]==id_vaca]

                df_vaca_inseminacion=df_inseminacion[df_inseminacion["ID"]==id_vaca]    
                informacion_vaca = df_animal[df_animal["ID"] == id_vaca].iloc[0]
                texto_vaca = ( "La Vaca identificada " + str(id_vaca) +
                        " de la raza " + str(informacion_vaca["RAZA"]) + " " +
                        buscar.calcular_edad(informacion_vaca["FECHA_NACIMIENTO"])
                        +", su ultimo parto fue hace "+ultimo_parto)
        
                informacion_partos=informacion_partos[informacion_partos["VACA"]==id_vaca]
            
                if len(df_vaca_embriones)>0:
                    prenez_embriones=len(df_vaca_embriones[df_vaca_embriones["X1"]=="p+"])
                    protocolos=len(df_vaca_embriones)
                    
                else:
                    prenez_embriones=0
                    protocolos=0
                numero_prenez=(prenez_embriones
                            +len(df_vaca_inseminacion[df_vaca_inseminacion["CONFIRMACION"]=="p+"])+
                            len(df_vaca_servicios[df_vaca_servicios["ESTADO"]=="p+"]))
                numero_intentos_prenez=(protocolos+len(df_vaca_inseminacion)
                                                +len(df_vaca_servicios))
                        
                
                if numero_prenez>0:
                    texto_preñez=". Se requieren "+str(round(numero_intentos_prenez/numero_prenez))+" intentos para lograr una preñez"
                else:
                    texto_preñez=". No se tienen datos suficientes para determinar cuantos intentos se necesitan para lograr una preñez"

                #ARREGLO DF PARTOS
                informacion_partos=informacion_partos.rename(columns={"FECHA_NACIMIENTO": "FECHA_PARTO"})
                informacion_partos=informacion_partos.rename(columns={"EDAD": "TIEMPO_ENTRE_PARTOS"})
                informacion_partos = informacion_partos.reset_index(drop=True)

                for tiempo in range(len(informacion_partos)):

                    if tiempo > 0:
                        fecha2 = pd.to_datetime(informacion_partos.iloc[tiempo, 4])
                        fecha1 = pd.to_datetime(informacion_partos.iloc[tiempo-1, 4])
                        

                        edad = relativedelta(fecha2, fecha1)

                        informacion_partos.at[tiempo, 'TIEMPO_ENTRE_PARTOS'] = (
                            f"{edad.years} años, {edad.months} meses y {edad.days} días"
                        )

                    else:
                        informacion_partos.at[tiempo, 'TIEMPO_ENTRE_PARTOS'] = "No aplica"
                
                df_resumido=informacion_partos.iloc[:,[0,1]]
                informes_final.append(informacion_partos.iloc[:,[0,1,2,4,5,6]])
                
                informes_final.append(df_vaca_embriones.iloc[:,[0,1,2,3,8,9,10]])
                informes_final.append(df_vaca_inseminacion.drop(columns=["ID"]))
                informes_final.append(df_vaca_servicios.iloc[:, 1:])
                textos_final.append(texto_vaca+texto_preñez+"\nHistorial de partos")
                textos_final.append("Resumen de procesos de embrion")
                textos_final.append("Historial inseminación")
                textos_final.append("Historial de servicios")
            
            generar_informe.generar_pdf_multiple(textos_final,informes_final,nombre_pdf)
        with open(nombre_pdf + ".pdf", "rb") as file:pdf_bytes = file.read()
        
        if pdf_bytes:
            st.pdf(pdf_bytes, height=700)
                            

        if st.download_button("Descargar PDF",pdf_bytes,file_name=nombre_pdf + ".pdf",mime="application/pdf",use_container_width=True,type="tertiary"):
            st.rerun()
            
            
if st.session_state.informe_toros:
    st.markdown(
        "<h2 style='text-align: center;'>HISTORIAL DE LOS TOROS</h2>",
        unsafe_allow_html=True
    )
    filtro_toro=st.multiselect("TORO",df_toros)
    df_crias_toro=pd.DataFrame(columns=["TOROS","CANTIDAD DE CRÍAS","MACHOS","HEMBRAS","AÑO"])
    contar=0
    ano=pd.to_datetime(df_cria["FECHA_NACIMIENTO"]).dt.year.unique()
    filtro_ano=st.multiselect("AÑO",ano)
    if  not filtro_toro:    
        filtro_toro=df_toros["ID"].to_list()
    for i in (filtro_toro): 
                for j in (filtro_ano):
                    df_crias_toro.loc[contar]=[i.upper(),
                          len(df_cria[(df_cria["TORO"]==i)&(pd.to_datetime(df_cria["FECHA_NACIMIENTO"]).dt.year==j)]),
                          len(df_cria[(df_cria["TORO"]==i)&(pd.to_datetime(df_cria["FECHA_NACIMIENTO"]).dt.year==j)&(df_cria["SEXO"]=="macho")]),
                          len(df_cria[(df_cria["TORO"]==i)&(pd.to_datetime(df_cria["FECHA_NACIMIENTO"]).dt.year==j)&(df_cria["SEXO"]=="hembra")])
                          ,str(j)]
                    contar+=1
  
    if st.button("GENERAR INFORME",use_container_width=True,type="tertiary"):
        
        nombre_pdf = ("Informe_Toros")
        texto1="En este informe se muestan las crias del toro"
        texto2="En este informe se muestan las crias de los toros,"
        texto3="en el año"
        texto4="en los años"
        texto_toros=""
        contador_toros=1
        
        if len(filtro_toro)>1:  
            for i in filtro_toro:
                if contador_toros-len(filtro_toro)==-1:
                    texto_toros+=i+" y "
                elif contador_toros==len(filtro_toro):
                                        texto_toros+=i
                else:
                    texto_toros+=i+", "
                contador_toros+=1
                
            
            textof=texto2
        else:
            texto_toros=filtro_toro[0]
            textof=texto1
        texto_ano=""
        contador_ano=1
        if len(filtro_ano)>1:
            for j in filtro_ano:
                if contador_ano-len(filtro_ano)==-1:
                    texto_ano+=str(j)+" y "
                elif contador_ano==len(filtro_ano):
                    texto_ano+=str(j)
                else:
                    texto_ano+=str(j)+", "
                contador_ano+=1
            textos=texto4
        else:
            texto_ano=str(filtro_ano[0])
            textos=texto3
        texto=[textof+" "+texto_toros+" "+textos+" "+texto_ano]
        generar_informe.generar_pdf_multiple(texto,[df_crias_toro],nombre_pdf)
            
        with open(nombre_pdf + ".pdf", "rb") as file:pdf_bytes = file.read()
        st.pdf(pdf_bytes)
        
        if st.download_button("Descargar PDF",pdf_bytes,file_name=nombre_pdf + ".pdf",mime="application/pdf",use_container_width=True,type="tertiary"):
            st.rerun()
if st.session_state.informe_ganado_puro:
    st.markdown(
        "<h2 style='text-align: center;'>HISTORIAL DE LOS ANIMALES CON REGISTRO</h2>",
        unsafe_allow_html=True
    )

    st.markdown(
                   "<h9 style='text-align: left;'>A PARTIR DE QUE FECHA DESEA EL INFORME</h9>",unsafe_allow_html=True
               )
    col1, col2, col3 = st.columns(3)

    with col1:
        
        anio = st.selectbox(
            "AÑO",pd.to_datetime(df_ganado_puro["FECHA_NACIMIENTO"]).dt.year.unique())
    with col2:
        mes = st.selectbox(
            "MES",
            options=range(1, 13),
            format_func=lambda m: calendar.month_name[m]
        )

    with col3:
        dias_mes = calendar.monthrange(anio, mes)[1]

        dia = st.selectbox(
            "DÍA",
            options=range(1, dias_mes + 1)
        )
    fecha =str(anio)+"-"+str( mes).zfill(2)+"-"+str(dia).zfill(2)
    
    df=df_ganado_puro
   
    
    finca = st.pills(
        "SELECCIONE LA FINCA",[elemento.upper() for elemento in df["FINCA"].unique().tolist()],
        selection_mode="multi",
    
        width="stretch"
    )
    finca=[elemento.lower() for elemento in finca]#convierto las fincas a minusculas para filtrarlas
    filtro_finca=df["FINCA"].isin(finca)
    df=df[filtro_finca]

    raza = st.pills(
            "SELECCIONE LA RAZA",[elemento.upper() for elemento in df["RAZA"].unique().tolist()],
            selection_mode="multi",
        
            width="stretch"
        )
    raza=[elemento.lower() for elemento in raza]#convierto las fincas a minusculas para filtrarlas
    filtro_raza=df["RAZA"].isin(raza)
    df=df[filtro_raza]   
  
    if st.button("GENERAR INFORME",use_container_width=True,type="tertiary"):
        df=df[pd.to_datetime(df["FECHA_NACIMIENTO"])>=fecha]        
        df=[df.sort_values(by="ID").reset_index(drop=True)]
        texto=[("En este informe se muestran todos los animales puros nacidos apartir de la fecha: "+fecha
        +", total de animales "+str(len(df)))]
        nombre_pdf = ("Informe_Ganado_Puro")
        generar_informe.generar_pdf_multiple(texto,df,nombre_pdf)
        with open(nombre_pdf + ".pdf", "rb") as file:pdf_bytes = file.read()
        st.pdf(pdf_bytes)
        if st.download_button("Descargar PDF",pdf_bytes,file_name=nombre_pdf + ".pdf",mime="application/pdf",use_container_width=True,type="tertiary"):
            st.rerun() 
if st.session_state.informe_embriones:
    st.markdown(
        "<h2 style='text-align: center;'>HISTORIAL DE EMBRIONES</h2>",
        unsafe_allow_html=True
    )
    df_embriones=df_embriones.sort_values(by="FECHA_SINCRONIZACION").reset_index(drop=True)
    
    fechas=st.multiselect("FECHA SINCRONIZACIÓN Y PROVEEDOR",
                       (df_embriones["FECHA_SINCRONIZACION"]+" // "+
                        df_embriones["PROVEEDOR"].astype(str).str.upper()).unique())
    
    fecha = [fecha[:10] for fecha in fechas]
    filtro_fecha=df_embriones["FECHA_SINCRONIZACION"].isin(fecha)
    df=df_embriones[filtro_fecha]
    
    finca = st.pills(
            "SELECCIONE LA FINCA",[elemento.upper() for elemento in df["FINCA"].unique().tolist()],
            selection_mode="multi",
        
            width="stretch"
        )
    finca=[elemento.lower() for elemento in finca]#convierto las fincas a minusculas para filtrarlas
    

    if st.button("GENERAR INFORME",use_container_width=True,type="tertiary"):
    
        informe=buscar.informe_embriones(df,fecha,finca)

        informedf=[informe[0].sort_values(by="X1").reset_index(drop=True),informe[9],informe[10]]
        texto=[("En este informe se muestran todos los procesos de embrion en las fechas selecionadas, se sincronizaron "+informe[1]+" vacas de las cuales hubo un total de "+informe[2]+" vacas preñadas "+
                "equivalente al "+informe[3]+"%, un total de "+informe[4]+" vacas vacias equivalente al " 
                +informe[5]+"%, un total de "+informe[6]+" rechazaron el protocolo, equivalente al "+informe[7]+"%,"+" tasa de concepción "+informe[8]+"%"),"Tabla resumen donadoras","Tabla resumen reproductores"]

        nombre_pdf = ("Informe_Embriones")
        generar_informe.generar_pdf_multiple(texto,informedf,nombre_pdf)
        with open(nombre_pdf + ".pdf", "rb") as file:pdf_bytes = file.read()
        st.pdf(pdf_bytes)
        
        if st.download_button("Descargar PDF",pdf_bytes,file_name=nombre_pdf + ".pdf",mime="application/pdf",use_container_width=True,type="tertiary"):
            cerrar(0)
                 
if st.session_state.informe_receptoras:
    st.markdown(
        "<h2 style='text-align: center;'>HISTORIAL DE RECEPTORAS DE EMBRION</h2>",
        unsafe_allow_html=True
    )
    df=df_embriones
    finca = st.pills(
        "SELECCIONE LA FINCA",[elemento.upper() for elemento in df_fincas["ID"].tolist()],
        selection_mode="multi",
    
        width="stretch"
    )
    finca=[elemento.lower() for elemento in finca]#convierto las fincas a minusculas para filtrarlas
    
    #finca = [texto.lower() for texto in finca] #se convirten los datos  aminuscula
    filtro_finca=df["FINCA"].isin(finca)
    df=df[filtro_finca]
    receptora=st.multiselect("RECEPTORA",df["RECEPTORA"].unique())

    if st.button("GENERAR INFORME",use_container_width=True,type="tertiary"):
        st.session_state.informe_receptoras=False
        st.session_state.informes = False
        informe=buscar.informe_receptoras(df)
        filtro_finca=informe["FINCA"].isin(finca)
        informe=informe[filtro_finca]
        if not receptora:
            informe=informe
        else:
            filtro_receptora=informe["RECEPTORA"].isin(receptora)
            informe=informe[filtro_receptora]
        
        texto=[("Se muestran todas las receptoras que hay en la ganadería"
                +"\np+: Preñada, v: Vacia, rp: No respondío al protocolo"
        )]
        nombre_pdf=("informe_receptoras")
        generar_informe.generar_pdf_multiple(texto,[informe],nombre_pdf)
        
        with open(nombre_pdf + ".pdf", "rb") as file:pdf_bytes = file.read()
        st.pdf(pdf_bytes)
    
        if st.download_button("DESCARGAR PDF",pdf_bytes,file_name=nombre_pdf + ".pdf",mime="application/pdf",use_container_width=True,type="tertiary"):
            st.rerun()           
if st.session_state.ultimo_parto:
    st.markdown(
        "<h2 style='text-align: center;'>HISTORIAL ULTIMO PARTO DE LAS VACAS</h2>",
        unsafe_allow_html=True
    )
    finca = st.pills(
            "SELECCIONE LA FINCA",[elemento.upper() for elemento in df_fincas["ID"].tolist()],
            selection_mode="multi",
        
            width="stretch"
        )
    finca=[elemento.lower() for elemento in finca]#convierto las fincas a minusculas para filtrarlas
    tiempo_en_meses=st.selectbox("MESES TRASCURRIDOS",[0,1,2,3,4,5,6,7,8,9,10,11,12])
    hoy = datetime.today()
    mes_desde_el_parto=hoy - relativedelta(months=tiempo_en_meses)
   
    if st.button("GENERAR INFORME",use_container_width=True,type="tertiary"):
        informe=buscar.ultimo_parto(df_cria)
        texto=[("En este reporte se muestra el tiempo trasncurrido desde el ultimo parto, para todas las vacas que tienen más de "
        +str(tiempo_en_meses)+" meses de parida")]

        nombre_pdf=("ultimo_parto")
        filtro_finca=informe["FINCA"].isin(finca)
        informe=informe[filtro_finca]
        informe=informe[pd.to_datetime(informe["ULTIMO_PARTO"])<=mes_desde_el_parto]
        
        generar_informe.generar_pdf_multiple(texto,[informe],nombre_pdf)
        
        with open(nombre_pdf + ".pdf", "rb") as file:pdf_bytes = file.read()
        st.pdf(pdf_bytes)
        
        if st.download_button("DESCARGAR PDF",pdf_bytes,file_name=nombre_pdf + ".pdf",mime="application/pdf",use_container_width=True,type="tertiary"):
            st.rerun() 
if st.session_state.informe_inseminacion:
    st.markdown(
        "<h2 style='text-align: center;'>HISTORIAL DE INSEMINACION</h2>",
        unsafe_allow_html=True
    )
    df=df_inseminacion
    df["#PROTOCOLOS"] = df.groupby("ID").cumcount() + 1
    
    finca = st.pills(
                "SELECCIONE LA FINCA",[elemento.upper() for elemento in df["FINCA"].unique().tolist()],
                selection_mode="multi",
            
                width="stretch"
            )
    finca=[elemento.lower() for elemento in finca]#convierto las fincas a minusculas para filtrarlas
    filtro_finca=df["FINCA"].isin(finca)
    df=df[filtro_finca]
    fecha = st.multiselect("FECHA DE LA INSEMINACION",df["FECHA"].unique())
    if len(fecha)>0:
        filtro_fecha=df["FECHA"].isin(fecha)
        df=df[filtro_fecha]
    
    
    
    N_protocolos=st.multiselect("#INSEMINACIONES",df["#PROTOCOLOS"].unique())
    filtro_N_protocolos=df["#PROTOCOLOS"].isin(N_protocolos)
    df=df[filtro_N_protocolos]

    
    confirmacion = st.multiselect("ESTADO DE LA CONFIRMACIÓN",df["CONFIRMACION"].unique())
    filtro_confirmacion=df["CONFIRMACION"].isin(confirmacion)
    df=df[filtro_confirmacion]
    
    df=df.sort_values(by=["#PROTOCOLOS","FECHA"])

                

    if st.button("GENERAR INFORME",use_container_width=True,type="tertiary"):
        
        
        cantidad=len(df["ID"].unique())
        cantidad_procesos=len(df)
        cantidad_pendiente=len(df[df["CONFIRMACION"]=="pendiente"])
        cantidad_positiva=len(df[df["CONFIRMACION"]=="p+"])
        porcentaje=round(cantidad_positiva*100/(cantidad))
        
        textos=[("En este informe se muestra el historial de inseminación, cantidad de vacas "+str(cantidad)
                    +" cantidad de procesos "+str(cantidad_procesos)
                    +" porcentaje de efectividad "+str(porcentaje)+"% "
        +"animales pendientes por palpación "+str(cantidad_pendiente)
        +"\neste informe fue generado en la fecha: "+str(datetime.today().date()))]
        
        nombre_pdf="informe_inseminacion"
        
        
        generar_informe.generar_pdf_multiple(textos,[df],nombre_pdf)
        with open(nombre_pdf + ".pdf", "rb") as file:pdf_bytes = file.read()
        st.pdf(pdf_bytes)
       
        if st.download_button("Descargar PDF",pdf_bytes,file_name=nombre_pdf + ".pdf",mime="application/pdf",use_container_width=True,type="tertiary"):
            st.rerun()
if st.session_state.vacas_prennadas:
    st.markdown(
        "<h2 style='text-align: center;'>VACAS PREÑADAS</h2>",
        unsafe_allow_html=True
    )
    finca = st.pills(
    "SELECCIONE LA FINCA",df_fincas["ID"].tolist() ,
    selection_mode="multi",

    width="stretch"
)



  
    hoy = datetime.now().date()
    fin_de_ano = datetime(hoy.year, 12, 31).date()
    dias_faltantes = (fin_de_ano - hoy).days
    if st.button("GENERAR INFORME",use_container_width=True,type="tertiary"):
        
        df=buscar.prennez(df_cria,df_embriones,df_inseminacion,df_servicios,df_palpacion)
        filtro_finca=df["FINCA"].isin(finca)
        df=df[filtro_finca]
        cantidad=len(df)
        cantidad_este_anno=len(df[df["DIAS_DE_PREÑADA"]+dias_faltantes>295])
        revision=len(df[df["DIAS_DE_PREÑADA"]>280])
        textos=["Hay una cantidad de "+str(cantidad)+" vacas preñadas, de las cuales se"
        " espera que "+str(cantidad_este_anno)+" tengan su parto antes de finalizar\nel año, "
        +str(revision)+" deben llevarse al potrero de parato para estar bajo revisión diaria"]
        nombre_pdf="informe_vacas_preñadas"
    
        generar_informe.generar_pdf_multiple(textos,[df],nombre_pdf)
        with open(nombre_pdf + ".pdf", "rb") as file:pdf_bytes = file.read()
        st.pdf(pdf_bytes)
    
        if st.download_button("DESCARGAR PDF",pdf_bytes,file_name=nombre_pdf + ".pdf",mime="application/pdf",use_container_width=True,type="tertiary"):
            st.rerun()

#INICIO REPORTES
if st.button("REPORTES",use_container_width=True,type="primary"):
    cerrar(17)

if st.session_state.reportes:
    col1, col2, col3= st.columns(3)
    with col1:
        if st.button("NACIMIENTOS",use_container_width=True):
            cerrar(18)

    with col2:
        if st.button("EMBRIONES",use_container_width=True):
            cerrar(19)


if st.session_state.reporte_nacimientos:
  
    Data=generar_reporte_nacimiento_html(df_cria)
    
    if st.button("NAVEGAR",use_container_width=True,type="tertiary"):
        components.html(Data, height=1500, scrolling=True)

    if st.download_button("DESCARGAR REPORTE (solo pc)",
            data=Data,
            file_name="reporte_crias.html",
            mime="text/html",use_container_width=True,type="tertiary"
                            ):
        cerrar(0)
        st.rerun()
if st.session_state.reporte_embriones:
    Data=generar_reporte_embriones_html(df_embriones)
    
    if st.button("NAVEGAR",use_container_width=True,type="tertiary"):
        components.html(Data, height=1500, scrolling=True)

    if st.download_button("DESCARGAR REPORTE (solo pc)",
            data=Data,
            file_name="reporte_embriones.html",
            mime="text/html",use_container_width=True,type="tertiary"
                            ):
        cerrar(0)
        st.rerun()


#FINAL REPORTES
#-------------------------------------------------------------------------
#INICIO REPRODUCCIÓN Y PRODUCIÓN

if st.button("🤰🐄 REPRODUCCIÓN",use_container_width=True,type="primary"): 
    cerrar(7)
if st.session_state.reproduccion_produccion:
    password = st.text_input(
    "INGRESE LA CONTRASEÑA",
    type="password")

    col1, col2, col3= st.columns(3)
    with col1:
        if st.button("AGREGAR NACIMIENTO",use_container_width=True) and password=="h": 
           cerrar(8)
    with col2:
        if st.button("AGREGAR INSEMINACION",use_container_width=True) and password=="h":
            cerrar(9)
    with col3:
        if st.button("AGREGAR PALPACION",use_container_width=True) and password=="h":
            cerrar(10)
    with col1:
        if st.button("AGREGAR EMBRIONES",use_container_width=True) and password=="h":
            cerrar(23)
    with col2:
        if st.button("AGREGAR SERVICIOS",use_container_width=True) and password=="h":
            cerrar(24)
    with col3:
        if st.button("ACASALAMIENTO",use_container_width=True):
            cerrar(25)
if st.session_state.registro_nacimientos: 
    vaca = st.text_input("ID de la vaca").lower()
    fn = st.date_input("Fecha nacimiento")
    fn=pd.to_datetime(fn,format="%d/%m/%Y")
    sexo = st.selectbox("Sexo",["macho", "hembra"])
    fincas=[]
    for i in range(len(df_fincas)):
        fincas.append(df_fincas.iloc[i,0]) 
    finca = st.selectbox("Finca",fincas)
    toros=[]
    for i in range(len(df_toros)):
        toros.append(df_toros.iloc[i,0])
    toro = st.selectbox("Toro",toros)
   
    observaciones = st.text_area("Observaciones")
    
    if st.button("Guardar",use_container_width=True):
        registro_cria=nacimientos.nacimiento(buscar,vaca,fn,sexo,finca,observaciones,toro)
        nacimientos.guardar(registro_cria)
        if st.success("Guardado"):
            cerrar(0)
            st.rerun()
if st.session_state.tiempo_inseminacion:
    archivo = st.file_uploader("SUBE EXCEL DE INSEINACION", type=["xlsx"])
    if archivo is not None:# espera que haya archivo
        df_excel_inseminacion=pd.read_excel(archivo)
        df_excel_inseminacion["FECHA"] = df_excel_inseminacion["FECHA"].dt.strftime("%Y-%m-%d").astype("string")
        df_excel_inseminacion=df_excel_inseminacion.fillna("pendiente")#convierte los nulos en "-"
        df_inseminacion=pd.concat([df_inseminacion,df_excel_inseminacion],ignore_index=True)
        
        dataframes_guardar=[]
        dataframes_guardar.append(("INSEMINACION",df_inseminacion))
        st.write(df_inseminacion)
        
        if st.button("GUARDAR",use_container_width=True):
            nacimientos.guardar(dataframes_guardar)
            if st.success("GUARDADO"):
                cerrar(0)
                st.rerun()
if st.session_state.palpacion:
    archivo = st.file_uploader("SUBE EXCEL DE PALPACION", type=["xlsx"])
    if archivo is not None:# espera que haya archivo
        df_excel_palpacion=pd.read_excel(archivo)
        df_excel_palpacion["FECHA"] = df_excel_palpacion["FECHA"].dt.strftime("%Y-%m-%d").astype("string")
        df_excel_palpacion=df_excel_palpacion.fillna("NA")#convierte los nulos en "-"
        df_palpacion=pd.concat([df_palpacion,df_excel_palpacion],ignore_index=True)
        st.write(df_palpacion)
        
        dataframes_guardar=[]
        dataframes_guardar.append(("PALPACION",df_palpacion))
        
        
        if st.button("GUARDAR",use_container_width=True):
            nacimientos.guardar(dataframes_guardar)
            if st.success("GUARDADO"):
                cerrar(0)
                st.rerun()
if st.session_state.agregar_datos_embriones:
    archivo = st.file_uploader("SUBE EXCEL DE EMBRIONES", type=["xlsx"])
    if archivo is not None:# espera que haya archivo
        df_excel_embriones=pd.read_excel(archivo)
        df_excel_embriones["FECHA_TRANSFERENCIA"] = df_excel_embriones["FECHA_TRANSFERENCIA"].dt.strftime("%Y-%m-%d").astype("string")
        df_excel_embriones["FECHA_SINCRONIZACION"] = df_excel_embriones["FECHA_SINCRONIZACION"].dt.strftime("%Y-%m-%d").astype("string")
        df_excel_embriones=df_excel_embriones.fillna("rp")#convierte los nulos en "-"
        df_embriones=pd.concat([df_embriones,df_excel_embriones],ignore_index=True)
        st.write(df_embriones)
        
        dataframes_guardar=[]
        dataframes_guardar.append(("EMBRIONES",df_embriones))
        if st.button("GUARDAR",use_container_width=True):
            nacimientos.guardar(dataframes_guardar)
            if st.success("GUARDADO"):
                cerrar(0)
                st.rerun()
if st.session_state.agregar_datos_servicios:
    vaca = st.text_input("ID VACA").lower()
    fecha_servicio= st.date_input("FECHA DEL SERVICIO")
    fecha_servicio=pd.to_datetime(fecha_servicio,format="%d/%m/%Y")
   
    fincas=[]
    for i in range(len(df_fincas)):
        fincas.append(df_fincas.iloc[i,0]) 
    finca = st.selectbox("FINCA",fincas)
    toros=[]
    for i in range(len(df_toros)):
        toros.append(df_toros.iloc[i,0])
    toro = st.selectbox("TORO",toros)
    estado=st.selectbox("ESTADO DE LA PREÑEZ",["pendiente","p+"])
    if st.button("GUARDAR",use_container_width=True):
        registro_servicio=nacimientos.servicios(vaca,toro,fecha_servicio,finca,estado)
        st.write(registro_servicio)
        nacimientos.guardar(registro_servicio)
        if st.success("Guardado"):
            cerrar(0)
            st.rerun()
if st.session_state.acasalamiento:
    df_catalogo_vacas=pd.DataFrame(supabase.table("CATALOGO_VACAS").select("*").execute().data)
    df_catalogo_vacas=df_catalogo_vacas.drop(columns=["index"])
    df_catalogo_toros=pd.DataFrame(supabase.table("CATALOGO_TOROS").select("*").execute().data)
    df_catalogo_toros=df_catalogo_toros.drop(columns=["index"])

    archivo = st.file_uploader("SUBE EL REGISTRO DEL ANIMAL", type=["pdf"])
    if archivo is not None:# espera que haya archivo
        doc = fitz.open(stream=archivo, filetype="pdf")
        # Leemos solo la primera página (índice 0)
        primera_pagina = doc[0]
        texto = primera_pagina.get_text("text")
        # Dividimos en filas
        filas = texto.splitlines()
        
       
        df_catalogo=pd.DataFrame(columns=["ID",
        "PADRE",
        "MADRE",
        "ABUELO_PATERNO",
        "ABUELA_PATERNA",
        "ABUELO_MATERNO",
        "ABUELA_MATERNA",
        "PADRE_ABUELO_PATERNO",
        "MADRE_ABUELO_PATERNO",
        "PADRE_ABUELA_PATERNA",
        "MADRE_ABUELA_PATERNA",
        "PADRE_ABUELO_MATERNO",
        "MADRE_ABUELO_MATERNO",
        "PADRE_ABUELA_MATERNA",
        "MADRE_ABUELA_MATERNA"                                
                        ])
        for n_fila in range(len(filas)):
            if "Fh Genomica:" in filas[n_fila]:
                break

        for n_filaname in range(len(filas)):
            if "Nombre" in filas[n_filaname]:
                break
        for n_number in range(len(filas)):
            if "Número" in filas[n_number]:
                        break
                        
        df_catalogo.loc[0]=[filas[n_filaname-1]+" "+filas[n_number+1]+" "+filas[2],
        filas[n_fila+1],filas[n_fila+2],filas[n_fila+5],filas[n_fila+6],filas[n_fila+7],
        filas[n_fila+8],filas[n_fila+9],filas[n_fila+10],filas[n_fila+11],
        filas[n_fila+12],filas[n_fila+13],filas[n_fila+14],filas[n_fila+15],
        filas[n_fila+16]]
   
    
    
 
   

        tipo_animal= st.pills(
                    "TIPO DE ANIMAL",["VACA","TORO"] ,
                
                    width="stretch"
                )
        if tipo_animal=="VACA":
            
            df_catalogo_vacas=pd.concat([df_catalogo_vacas,df_catalogo],ignore_index=True)
            st.write(df_catalogo_vacas)
            dataframes_guardar=[]
            dataframes_guardar.append(("CATALOGO_VACAS",df_catalogo_vacas))
        elif tipo_animal=="TORO":
        
            df_catalogo_toros=pd.concat([df_catalogo_toros,df_catalogo],ignore_index=True)
            st.write(df_catalogo_toros)
            dataframes_guardar=[]
            dataframes_guardar.append(("CATALOGO_TOROS",df_catalogo_toros))

        if st.button("GUARDAR",use_container_width=True):
            nacimientos.guardar(dataframes_guardar)
            if st.success("GUARDADO"):
                cerrar(0)
                st.rerun()


    mostrar_acasalamiento(df_catalogo_vacas, df_catalogo_toros)
            
#FINAL REPRODUCCIÓN Y PRODUCCIÓN
#-------------------------------------------------------------------------
#INICIO REGISTROS

if st.button("🧬🐂  REGISTRO DE ANIMALES",use_container_width=True,type="primary"):
    cerrar(11)

if st.session_state.registros:  
    col1, col2= st.columns(2)
    with col1:
        if st.button("AÑADIR REGISTROS",use_container_width=True):
            cerrar(12)
    with col2:
        if st.button("BUSCAR REGISTROS",use_container_width=True):
            cerrar(13)
if st.session_state.subir_pdf_registro:
    st.write(key[:20])
    st.title("Subir PDF a carpeta")
    archivo = st.file_uploader("Sube PDF", type=["pdf"])
    if archivo is not None:
        supabase.storage.from_("REGISTROS").upload(
        path=archivo.name,  # nombre del archivo
        file=archivo.getvalue(),  # bytes del uploader
        file_options={
            "content-type": "application/pdf",
            "upsert": "true"})
        if st.success("Guardado correctamente"):
            st.session_state.subir_pdf_registro=False
            st.rerun()
if st.session_state.buscar_registros:
    df_ganado_puro=df_ganado_puro[df_ganado_puro.iloc[:,3]!="pendiente"]
    registro=[]
    for i in df_ganado_puro.iloc[:,0]:
        registro.append(i)
    filtro = st.selectbox("Animal",registro)
    posicion=registro.index(filtro)
    filtrado=df_ganado_puro.iloc[posicion]["REGISTRO"]
    
    if st.button("BUSCAR REGISTRO",use_container_width=True):
        st.session_state.buscar_registros=False
        nombre_bucket ="REGISTROS"
        ruta_en_storage =filtrado.upper()+".pdf"
        pdf_bytes=supabase.storage.from_(nombre_bucket).download(ruta_en_storage)
        with open(ruta_en_storage, "wb") as f:
            f.write(pdf_bytes)
        if st.download_button("Descargar PDF",pdf_bytes,file_name=ruta_en_storage,mime="application/pdf",use_container_width=True):
            st.rerun()  

#FINAL REGISTROS
#------------------------------------------------------------------------
#INICIO MODIFICAR BASE DE DATOS

if st.button("🗃️ MODIFICAR BASE DATOS",use_container_width=True,type="primary"):
    
    cerrar(14)   
if st.session_state.modificar_df:
    (df_animal,df_partos,df_cria,df_embriones,df_inseminacion,df_fincas,df_toros,df_razas,df_ganado_puro,
df_servicios,df_protocolo,df_informe_crias,df_informe_vaca,df_palpacion,df_correccion,df_donadoras)=actualizar_datos()

    
    password = st.text_input( "INGRESE LA CONTRASEÑA", type="password")
    dataframes_guardar = []
    dato=st.selectbox("Base_Datos",["ANIMAL","PARTOS","CRIAS","EMBRIONES"
    ,"INSEMINACION","FINCAS","RAZAS","GANADO PURO"
    ,"REPORTE SERVICIOS","PROTOCOLO REPRODUCCION"])
    if dato == "ANIMAL" and password=="h":
        df_animal = st.data_editor(
        df_animal,
        num_rows="dynamic",
        key="editor_animal")
        dataframes_guardar.append(("ANIMAL", df_animal))

    elif dato == "PARTOS" and password=="h":
        df_partos = st.data_editor(
            df_partos,
            num_rows="dynamic",
            key="editor_partos"
        )
        dataframes_guardar.append(("PARTOS", df_partos))

    elif dato == "CRIAS" and password=="h":
        df_cria = st.data_editor(
            df_cria,
            num_rows="dynamic",
            key="editor_cria"
        )
        dataframes_guardar.append(("CRIA", df_cria))

    elif dato == "EMBRIONES" and password=="h":
        df_embriones = st.data_editor(
            df_embriones,
            num_rows="dynamic",
            key="editor_embriones"
        )
        dataframes_guardar.append(("EMBRIONES", df_embriones))

    elif dato == "INSEMINACION" and password=="h":
        df_inseminacion = st.data_editor(
            df_inseminacion,
            num_rows="dynamic",
            key="editor_inseminacion"
        )
        dataframes_guardar.append(("INSEMINACION", df_inseminacion))

    elif dato == "FINCAS" and password=="h":
        df_fincas = st.data_editor(
            df_fincas,
            num_rows="dynamic",
            key="editor_fincas"
        )
        dataframes_guardar.append(("FINCAS", df_fincas))

    elif dato == "RAZAS" and password=="h":
        df_razas = st.data_editor(
            df_razas,
            num_rows="dynamic",
            key="editor_razas"
        )
        dataframes_guardar.append(("RAZAS", df_razas))

    elif dato == "GANADO PURO" and password=="h":
        df_ganado_puro = st.data_editor(
            df_ganado_puro,
            num_rows="dynamic",
            key="editor_ganado_puro"
        )
        dataframes_guardar.append(("GANADO_PURO", df_ganado_puro))

    elif dato == "REPORTE SERVICIOS" and password=="h":
        df_servicios = st.data_editor(
            df_servicios,
            num_rows="dynamic",
            key="editor_servicios"
        )
        dataframes_guardar.append(("SERVICIO", df_servicios))

    elif dato == "PROTOCOLO REPRODUCCION" and password=="h":
        df_protocolo = st.data_editor(
            df_protocolo,
            num_rows="dynamic",
            key="editor_protocolo"
        )
        dataframes_guardar.append(("PROTOCOLO", df_protocolo))
    if st.button("GUARDAR CAMBIOS", use_container_width=True):

        if dataframes_guardar:

            nacimientos.guardar(dataframes_guardar)


            if st.success("Guardado correctamente"):
                cerrar(0)
                st.rerun()

            

        #FINAL MODIFICAR BASE DE DATOS
#------------------------------------------------------------------------
#INICO GRACIFICOS
if st.button("📊   GRÁFICOS",use_container_width=True,type="primary"):
    cerrar(15)
if st.session_state.graficos:
    st.markdown(
    """
    <style>
    .titulo-ganaderia {
        background-color: rgba(0, 0, 0, 0.5); /* Fondo negro 80% opacidad */
        color: white;                        /* Texto blanco */
        text-align: center;                  /* Centra el texto */
        font-family: sans-serif;             /* Letra moderna de Streamlit */
        font-weight: bold;                   /* Texto en negrita */
        padding: 20px;                       /* Espacio interno */
        border-radius: 8px;                  /* Bordes redondeados */
        font-size: 30px;                     /* Tamaño del título */
    
     margin-bottom: 40px;
     }
    </style>
    <div class='titulo-ganaderia'>SEXO DE LAS CRIAS</div>
    """,
    unsafe_allow_html=True)
    #st.markdown("<br>", unsafe_allow_html=True)  
    dfg1=df_cria
    filtro_finca=st.multiselect("FINCA",df_fincas)    
    ano=pd.to_datetime(dfg1["FECHA_NACIMIENTO"]).dt.year.unique()
    filtro_año=st.multiselect("AÑO",ano)
    dfg=df_cria
    l1=[]
    for i in range(len(filtro_año)):
        l1.append(dfg[pd.to_datetime(dfg["FECHA_NACIMIENTO"]).dt.year==filtro_año[i]])
    if l1:   
        dfg=pd.concat(l1)
    l2=[]
    for i in range(len(filtro_finca)):
        l2.append(dfg[dfg["FINCA"]==filtro_finca[i]])
    if l2:
        dfg=pd.concat(l2)
    
    sexo=px.pie(dfg,values=dfg["SEXO"].replace({"macho":1,"hembra":1}),
                names="SEXO",title="HAY UN TOTAL DE "+str(len(dfg))+" ANIMALES",hole=0.3,color_discrete_sequence=px.colors.qualitative.Set1)
    sexo.update_traces(texttemplate="<br>%{value}<br>%{percent:.0%}", textfont_size=25,
                  marker=dict( line=dict(color="#FFFFFF", width=2)),textfont=dict(color="white")) 
    sexo.update_layout(legend=dict(font=dict(size=25)))
    sexo.update_layout(title={"x":0.38,"xanchor":"center"})
    st.plotly_chart(sexo,use_container_width=True,config={"displayModeBar": False,"staticPlot": True})

# grafico de barras
    meses_espanol={1:"ENERO",2:"FEBRERO",3:"MARZO",4:"ABRIL",
                   5:"MAYO",6:"JUNIO",7:"JULIO",8:"AGOSTO",
                   9:"SEPTIEMBRE",10:"OCTUBRE",11:"NOVIEMBRE",12:"DICIEMBRE"}
    dfg3=pd.DataFrame(columns=["MES","CANTIDAD","AÑO"])
    contar=0
    for i in (pd.to_datetime(df_cria["FECHA_NACIMIENTO"]).dt.month.unique()): 
        for j in (pd.to_datetime(df_cria["FECHA_NACIMIENTO"]).dt.year.unique()):
            dfg3.loc[contar]=[meses_espanol[i],
                  len(df_cria[(pd.to_datetime(df_cria["FECHA_NACIMIENTO"]).dt.month==i)&(pd.to_datetime(df_cria["FECHA_NACIMIENTO"]).dt.year==j)])
                  ,str(j)]
            contar+=1  
   
    nacimientos = px.bar(dfg3,x="MES",y="CANTIDAD",color="AÑO",title="HISTORIAL NACIMIENTOS",color_discrete_sequence=px.colors.qualitative.Set1)
    nacimientos.update_layout(title={"x":0.5,"xanchor":"center"})
    nacimientos.update_traces(texttemplate="%{value}",textangle=0,marker=dict(line=dict(color="#FFFFFF", width=2)),textfont=dict(color="white",size=25), insidetextanchor="middle")
    nacimientos.update_layout(uniformtext_minsize=15, height=600,uniformtext_mode='show')
    nacimientos.update_layout(legend=dict(font=dict(size=15)))
    nacimientos.update_layout(xaxis=dict(tickfont=dict(size=15)))
    nacimientos.update_yaxes( title_font=dict(size=15),showticklabels=False,showgrid=True,visible=True)
    st.plotly_chart(nacimientos, use_container_width=True,config={"displayModeBar": False,"staticPlot": True})

#  recuento nacimientos
    
    contar=0
    mes_filtrado=st.multiselect("MES",dfg3["MES"].unique())
    meses_a_numeros = {
    'ENERO': 1, 'FEBRERO': 2, 'MARZO': 3, 'ABRIL': 4,
    'MAYO': 5, 'JUNIO': 6, 'JULIO': 7, 'AGOSTO': 8,
    'SEPTIEMBRE': 9, 'OCTUBRE': 10, 'NOVIEMBRE': 11, 'DICIEMBRE': 12
}
    numeros = [meses_a_numeros[mes] for mes in mes_filtrado]
    dfg4=df_cria
    l3=[]
    for i in range(len(mes_filtrado)):
        l3.append(dfg4[pd.to_datetime(dfg4["FECHA_NACIMIENTO"]).dt.month==numeros[i]])
    if l3:
        dfg4=pd.concat(l3)

    dfg5=pd.DataFrame(columns=["FINCA","CANTIDAD","AÑO"])
    for i in (dfg4["FINCA"].unique()):
        for j in (pd.to_datetime(dfg4["FECHA_NACIMIENTO"]).dt.year.unique()):
            dfg5.loc[contar]=[i.upper(),
                  len(dfg4[(dfg4["FINCA"]==i)&(pd.to_datetime(dfg4["FECHA_NACIMIENTO"]).dt.year==j)])
                  ,str(j)]
            contar+=1
   
    
    recuento_nacimientos = px.bar(dfg5,x="FINCA",y="CANTIDAD",color="AÑO",barmode="group",title="RECUENTO NACIMIENTOS POR MES",color_discrete_sequence=px.colors.qualitative.Set1)
    recuento_nacimientos.update_layout(title={"x":0.5,"xanchor":"center"})
    recuento_nacimientos.update_traces(texttemplate="%{value}",textangle=0,marker=dict(line=dict(color="#FFFFFF", width=2)),textfont=dict(color="white",size=25), insidetextanchor="middle")
    recuento_nacimientos.update_layout(uniformtext_minsize=15,uniformtext_mode='show')
    recuento_nacimientos.update_layout(legend=dict(font=dict(size=15)))
    recuento_nacimientos.update_layout(xaxis=dict(tickfont=dict(size=15)))
    recuento_nacimientos.update_yaxes( title_font=dict(size=15),showticklabels=False,showgrid=True,visible=True)
    st.plotly_chart(recuento_nacimientos, use_container_width=True,config={"displayModeBar": False,"staticPlot": True})

    #crias por toro
    
    #filtro_finca=st.multiselect("FINCA",df_fincas)
    #filtro_ano_crias_toro=st.multiselect("AÑO ",ano)
    filtro_toro=st.multiselect("TORO",df_toros)
    df_crias_toro=pd.DataFrame(columns=["TOROS","CANTIDAD DE CRÍAS","AÑO"])
    contar=0
    if  not filtro_toro:
        
        filtro_toro=df_toros["ID"].to_list()
    for i in (filtro_toro): 
            for j in (ano):
                df_crias_toro.loc[contar]=[i.upper(),
                      len(df_cria[(df_cria["TORO"]==i)&(pd.to_datetime(df_cria["FECHA_NACIMIENTO"]).dt.year==j)])
                      ,str(j)]
                contar+=1

    #grfico de crias por toro
    recuento_crias_toro= px.bar(df_crias_toro,x="TOROS",y="CANTIDAD DE CRÍAS",color="AÑO",barmode="group",title="RECUENTO CRIAS POR TORO",color_discrete_sequence=px.colors.qualitative.Set1)
    recuento_crias_toro.update_layout(title={"x":0.5,"xanchor":"center"})
    recuento_crias_toro.update_traces(texttemplate="%{value}",textangle=0,marker=dict(line=dict(color="#FFFFFF", width=2)),textfont=dict(color="white",size=25), insidetextanchor="middle")
    recuento_crias_toro.update_layout(uniformtext_minsize=15,uniformtext_mode='show')
    recuento_crias_toro.update_layout(legend=dict(font=dict(size=15)))
    recuento_crias_toro.update_layout(xaxis=dict(tickfont=dict(size=15)))
    recuento_crias_toro.update_yaxes( title_font=dict(size=15),showticklabels=False,showgrid=True,visible=True)
    st.plotly_chart(recuento_crias_toro, use_container_width=True,config={"displayModeBar": False,"staticPlot": True})    
    
#FINAL GRAFICOS 
    
# FINAL DEL CÓDIGO
#------------------------------------------------------------------------

#   py -3.12 -m streamlit run app.py
 


          
