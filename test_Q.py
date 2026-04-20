import molaridad
import pandas as pd

q_tab = {
    3:0.970,
    4:0.829,
    5:0.710,
    6:0.625,
    7:0.568,
    8:0.526,
    9:0.493,
    10:0.466
}

def test_q(valores):

    valores = sorted(valores)
    n = len(valores)
    
    # Necesitamos al menos 3 valores para aplicar el test Q
    if n < 3 or n > 10:
        return valores, []
    
    q_tab_valor = q_tab.get(n, 0)
    
    detalles_analisis = []
    
    mientras_cambios = True
    while mientras_cambios:
        mientras_cambios = False
        valores = sorted(valores)
        n = len(valores)
        
        if n < 3 or n > 10:
            break
        
        # Diferencia entre los 2 primeros valores
        diff_primeros = valores[1] - valores[0]
        
        # Diferencia entre los 2 últimos valores
        diff_ultimos = valores[-1] - valores[-2]
        
        # Rango (W)
        w = valores[-1] - valores[0]
        
        # Determinar cual es el extremo y calcular Q_exp
        #Se indica cual es el primero y cual es el ultimo en los extremos para que en caso de que el qexp de mayor al q_tab 
        #saber que dato eliminar
        if diff_ultimos > diff_primeros:
            # El valor extremo es el último
            q_exp = diff_ultimos / w if w != 0 else 0
            valor_extremo = valores[-1]
        else:
            # El valor extremo es el primero
            q_exp = diff_primeros / w if w != 0 else 0
            valor_extremo = valores[0]
        
        q_tab_valor = q_tab.get(n, 0)
        
        # Guardar detalles del análisis
        detalles_analisis.append({
            "n_valores": n,
            "w": w,
            "q_exp": q_exp,
            "q_tab": q_tab_valor,
            "valor_extremo": valor_extremo,
            "descartado": q_exp > q_tab_valor
        })
        
        # Si Q_exp > Q_tab, descartar el valor extremo
        if q_exp > q_tab_valor:
            valores.remove(valor_extremo)
            mientras_cambios = True
    
    return valores, detalles_analisis


def aplicar_test_q_todos():
    """
    Aplica el test Q a todos los analistas
    """
    # Agrupar por analista
    analistas = molaridad.df.groupby("Analista")
    
    datos_resumen = []
    valores_descartados = []
    datos_detallados = []
    datos_qexp = []
    
    for analista, grupo in analistas:
        valores = grupo["M_calculada"].tolist()
        valores_validos, detalles = test_q(valores)
        
        # Detectar cuales fueron descartados
        descartados = [v for v in valores if v not in valores_validos]
        
        datos_resumen.append({
            "Analista": analista,
            "Valores Originales": len(valores),
            "Valores Válidos": len(valores_validos),
            "Descartados": len(descartados)
        })
        
        for val in descartados:
            valores_descartados.append((analista, val))
        
        # Datos detallados por analista
        for val in valores:
            estado = "Descartado" if val in descartados else "Válido"
            datos_detallados.append({
                "Analista": analista,
                "Molaridad": round(val, 6),
                "Estado Test Q": estado
            })
        
        # Datos de Qexp y W
        for detalle in detalles:
            datos_qexp.append({
                "Analista": analista,
                "n": detalle["n_valores"],
                "W": round(detalle["w"], 6),
                "Qexp": round(detalle["q_exp"], 6),
                "Qtab": round(detalle["q_tab"], 6),
                "Valor Extremo": round(detalle["valor_extremo"], 6),
                "Descartado": "Sí" if detalle["descartado"] else "No"
            })
    
    # Tabla de resumen
    print("\n=== RESUMEN TEST Q POR ANALISTA ===\n")
    df_resumen = pd.DataFrame(datos_resumen)
    print(df_resumen.to_string(index=False))
    
    # Tabla detallada con molaridad y resultado del test Q
    print("\n\n=== DATOS DE MOLARIDAD POR ANALISTA CON TEST Q ===\n")
    df_detallados = pd.DataFrame(datos_detallados)
    print(df_detallados.to_string(index=False))
    
    # Tabla de Qexp, W y detalles
    print("\n\n=== DETALLES DEL ANÁLISIS (W, QEXP, QTAB) ===\n")
    df_qexp = pd.DataFrame(datos_qexp)
    print(df_qexp.to_string(index=False))
    
    # Mostrar datos originales
    print("\n\n=== DATOS ORIGINALES (SIN APLICAR TEST Q) ===\n")
    print(molaridad.df[["Analista", "M_calculada"]].to_string(index=False))
    
    # Tabla de valores descartados
    if valores_descartados:
        print("\n\n=== VALORES DESCARTADOS ===\n")
        df_descartados = pd.DataFrame(valores_descartados, columns=["Analista", "Valor Descartado"])
        print(df_descartados.to_string(index=False))
    
    return valores_descartados