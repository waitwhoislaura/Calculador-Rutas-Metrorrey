from datos import CONEXIONES_TRANSMETRO,CONEXIONES_URBANO 

def estaciones_transmetro(estacion):
    """Obtiene las rutas de transmetro que conectan con la estación (lista vacía si no hay).

    Args:
        estacion (str): Nombre de la estación actual

    Returns:
        list: Lista de estaciones de Transmetro conectadas
    """
    return CONEXIONES_TRANSMETRO.get(estacion, [])
    
def estaciones_bus(estacion):
    """Obtiene las rutas de bus urbano que conectan con la estación (lista vacía si no hay).

    Args:
        estacion (str): Nombre de la estación actual

    Returns:
        list: Lista de estaciones de Bus Urbano conectadas
    """
    return CONEXIONES_URBANO.get(estacion, [])

