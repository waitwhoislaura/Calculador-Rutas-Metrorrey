import networkx as nx
from datos import LINEAS, ESTACIONES, PARAMETROS
from haversine import haversine

MAPA = nx.Graph()  # grafo del metro

def create_graph():
    """Asigna los nodos (estaciones) y aristas (lineas) al grafo del metro
    """
    for estacion in ESTACIONES.keys():
        MAPA.add_node(estacion)
    
    for linea, estaciones in LINEAS.items():
        for i in range(len(estaciones) - 1):
            origen = estaciones[i]
            destino = estaciones[i + 1]
            coste = coste_viaje(origen, destino)
            MAPA.add_edge(origen, destino, weight=coste)

def calculo_ruta(origen, destino):
    """Calcula la ruta más corta entre dos estaciones usando el algoritmo A*

    Args:
        origen (str): Nombre de la estación de origen 
        destino (str): Nombre de la estación de destino
    Returns:
        list: Lista de estaciones en la ruta más corta
    """
    ruta = nx.astar_path(MAPA, origen, destino, heuristic=heuristica, weight='weight')
    return ruta

def calculo_tiempo(ruta):
    """Calcula el tiempo (peso) total del camino generado

    Args:
        ruta (list): Lista de estaciones en la ruta calculada

    Returns:
        float: Tiempo total del camino generado
    """
    tiempo = nx.path_weight(MAPA, ruta, weight='weight')
    for i in range(1, len(ruta) - 1):
        anterior = ruta[i - 1]
        actual = ruta[i]
        siguiente = ruta[i + 1]
        lineas_actual = [linea for linea, estaciones in LINEAS.items() if actual in estaciones]
        if len(lineas_actual) > 1:
            sigue_en_la_misma = any(anterior in LINEAS[l] and siguiente in LINEAS[l] for l in lineas_actual)
            if not sigue_en_la_misma:
                tiempo += PARAMETROS["tiempo_transbordo_min"]

    return tiempo

def haversine_km(lat1, lon1, lat2, lon2):
    """Calcula las distancias entre estaciones

    Args:
        lat1 (float): Latitud de la primera estación
        lon1 (float): Longitud de la primera estación
        lat2 (float): Latitud de la segunda estación
        lon2 (float): Longitud de la segunda estación

    Returns:
        float: Distancia en km entre las dos estaciones
    """
    return haversine((lat1, lon1), (lat2, lon2)) 

def coste_viaje(origen, destino):
    """Calcula el tiempo real, en mins, entre dos ESTACIONES VECINAS (EN LINEA RECTA)

    Args:
        origen (str): Nombre de la estación de origen
        destino (str): Nombre de la estación de destino

    Returns:
        float: Tiempo real en mins entre las dos estaciones
    """
    estacionOrigen  =  ESTACIONES[origen]
    estacionDestino = ESTACIONES[destino]
    costeKM = haversine_km(estacionOrigen["lat"], estacionOrigen["lon"], estacionDestino["lat"], estacionDestino["lon"])
    return costeKM / PARAMETROS["velocidad_media_kmh"] * 60 + PARAMETROS["tiempo_parada_min"]

def heuristica(origen, destino):
    """Calculo de la heurística h(n)
    
        Args:
            origen (str): Nombre de la estación de origen
            destino (str): Nombre de la estación de destino
    
        Returns:
            float: Heurística h(n) para la ruta entre las dos estaciones
        """
    estacionOrigen = ESTACIONES[origen]
    estacionDestino = ESTACIONES[destino]
    km_hn = haversine_km(estacionOrigen["lat"], estacionOrigen["lon"], estacionDestino["lat"], estacionDestino["lon"])
    return km_hn / PARAMETROS["velocidad_maxima_kmh"] * 60
