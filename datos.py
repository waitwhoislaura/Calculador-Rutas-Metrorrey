# PLANO METRO DE MONTERREY: Pares línea-lista de estaciones
LINEAS = {
    "L1": ["Talleres", "San Bernabé", "Unidad Modelo", "Aztlán", "Penitenciaría",
           "Alfonso Reyes", "Mitras", "Simón Bolívar", "Hospital", "Edison",
           "Central", "Cuauhtémoc", "Del Golfo", "Félix U. Gómez",
           "Parque Fundidora", "Y Griega", "Eloy Cavazos", "Lerdo de Tejada",
           "Exposición"],
    "L2": ["Sendero", "Santiago Tapia", "San Nicolás", "Anáhuac", "Universidad",
           "Niños Héroes", "Regina", "General Anaya", "Cuauhtémoc", "Alameda",
           "Fundadores", "Padre Mier", "General I. Zaragoza"],
    "L3": ["General I. Zaragoza", "Santa Lucía", "Colonia Obrera",
           "Félix U. Gómez", "Metalúrgicos", "Colonia Moderna", "Ruiz Cortines",
           "Los Ángeles", "Hospital Metropolitano"],
}

# LISTA DE ESTACIONES: Pares estación-coordenadas (latitud, longitud)
ESTACIONES = {
    # --- Linea 1 ---
    "Talleres": {"lat": 25.7538, "lon": -100.3664},
    "San Bernabé": {"lat": 25.7483, "lon": -100.3592},
    "Unidad Modelo": {"lat": 25.7397, "lon": -100.3547},
    "Aztlán": {"lat": 25.7325, "lon": -100.3475},
    "Penitenciaría": {"lat": 25.7247, "lon": -100.3422},
    "Alfonso Reyes": {"lat": 25.7169, "lon": -100.3369},
    "Mitras": {"lat": 25.7111, "lon": -100.3342},
    "Simón Bolívar": {"lat": 25.7039, "lon": -100.3411},
    "Hospital": {"lat": 25.6897, "lon": -100.3431},
    "Edison": {"lat": 25.6875, "lon": -100.3328},
    "Central": {"lat": 25.6864, "lon": -100.3225},
    "Cuauhtémoc": {"lat": 25.6861, "lon": -100.3133},  # transbordo L1-L2
    "Del Golfo": {"lat": 25.6856, "lon": -100.3022},
    "Félix U. Gómez": {"lat": 25.6853, "lon": -100.2917},  # transbordo L1-L3
    "Parque Fundidora": {"lat": 25.6850, "lon": -100.2825},
    "Y Griega": {"lat": 25.6844, "lon": -100.2736},
    "Eloy Cavazos": {"lat": 25.6806, "lon": -100.2617},
    "Lerdo de Tejada": {"lat": 25.6797, "lon": -100.2494},
    "Exposición": {"lat": 25.6778, "lon": -100.2436},

    # --- Línea 2 ---
    "Sendero": {"lat": 25.7686, "lon": -100.2989},
    "Santiago Tapia": {"lat": 25.7600, "lon": -100.2986},
    "San Nicolás": {"lat": 25.7517, "lon": -100.2983},
    "Anáhuac": {"lat": 25.7400, "lon": -100.2994},
    "Universidad": {"lat": 25.7247, "lon": -100.3039},
    "Niños Héroes": {"lat": 25.7136, "lon": -100.3094},
    "Regina": {"lat": 25.7061, "lon": -100.3117},
    "General Anaya": {"lat": 25.6961, "lon": -100.3131},
    "Alameda": {"lat": 25.6769, "lon": -100.3131},
    "Fundadores": {"lat": 25.6719, "lon": -100.3131},
    "Padre Mier": {"lat": 25.6672, "lon": -100.3114},
    "General I. Zaragoza": {"lat": 25.6664, "lon": -100.3083},  # transbordo L2-L3

    # --- Línea 3 ---
    "Santa Lucía": {"lat": 25.67140, "lon": -100.29850},
    "Colonia Obrera": {"lat": 25.67818, "lon": -100.29758},
    "Metalúrgicos": {"lat": 25.68982, "lon": -100.29597},
    "Colonia Moderna": {"lat": 25.6942, "lon": -100.2894},
    "Ruiz Cortines": {"lat": 25.7019, "lon": -100.2858},
    "Los Ángeles": {"lat": 25.7114, "lon": -100.2844},
    "Hospital Metropolitano": {"lat": 25.7197, "lon": -100.2842},
}

# PARÁMETROS: Constantes para el cálculo de costes y heurísticas
PARAMETROS = {
    "velocidad_media_kmh": 30,  # convierte la distancia en tiempo real g(n)
    "velocidad_maxima_kmh": 80,  #  estimacion h(n)
    "tiempo_parada_min": 0,      # g(n) , aqui no se que poner (según investigaciones la vmedia comercial ya incluye paradas)
    
    # se podria aumentar si tenemos en cuenta la ruta optima en hora punta
    "tiempo_transbordo_min": 2.5,   # g(n) , se podria estimar ? si,
}

CONEXIONES_TRANSMETRO = { 
    "Talleres" : ["Julio A. Roca","Transmetro No Reeleccion","Cabezada – La Alianza"],
    "Mitras" : ["Villas de San Francisco"],
    "Edison" : ["San Jerónimo"],
    "Cuauhtémoc": ["San Agustín – Gómez Morín"],
    "Félix U. Gómez": ["Monte Cristal"],
    "Y Griega": ["Dos Ríos","Torre Cívica"],
    "Exposición":["Av. México","Juárez – Valle del Roble","Col. Zaragoza – 21 de Enero"],
    "Universidad" : [ "Santo Domingo", "Fomerrey 9","Asarco"],
    "San Nicolás" : ["Las Puentes"],
    "Sendero" : ["San Nicolás – Apodaca","Monterreal","Casco – Pedregal"],
    "Alameda" : ["Ruta Alameda – Fundición"],
    "General I. Zaragoza" : ["Macroplaza – Distrito Tec"],
    "Hospital Metropolitano" : ["Diego Díaz de Berlanga","Casa Blanca","Rómulo Garza – Pueblo Nuevo","Anillo Eléctrico","López Mateos"],
    "Los Ángeles" : ["Ruta Churubusco", "Anillo Eléctrico"]
}

CONEXIONES_URBANO = {
    #LINEA 1
    "San Bernabé" : [ "R013","R031","R040","R171","R310","R314","R340" ],
    "Unidad Modelo": ["R031","R310","R314","R340"],
    "Aztlán" : ["R031","R207","R310","R314","R340"],
    "Penitenciaría" : ["R013","R031","R310","R314","R340"],
    "Alfonso Reyes" : ["R013","R031","R310","R314","R340"],
    "Mitras" : ["R201"],
    "Simón Bolívar" : ["R013","R201","R310"],
    "Hospital" : ["R013","R201"],
    "Edison" :["R002","R107","R113","R155","R314","R601"],
    "Central": ["R002","R042","R107","R155","R314","R601"],
    "Del Golfo":["R002","R068","R070","R099","R104","R108","R109","R111","R116","R131","R172","R185","R223","R225"],
    "Y Griega": [ "R002","R068","R070","R071","R099","R104","R108","R109","R111","R116","R131","R172","R185","R214","R223","R225","R228","R326"],
    "Eloy Cavazos": ["R002","R068","R070","R071","R099","R108","R131","R172","R185","R214","R223"],
    "Lerdo de Tejada": ["R002","R068","R070","R071","R099","R108","R131","R172","R185","R214","R223"],
    "Exposición": ["R002","R068","R070","R071","R099","R108","R131","R140","R150","R172","R185","R190","R214","R223","R403","R419","R420"],
    
    #LINEA 2
    "Santiago Tapia": ["R001","R002","R016","R047","R051","R053","R064","R088","R090","R161","R209","R213","R220","R221","R226","R232","R316","R317","R318","R356","R685"],
    "Anáhuac": ["R001","R016","R047","R051","R088","R101","R205","R209","R213","R220","R226","R229","R232","R240","R316","R317","R318","R356","R685"],
    "Universidad": ["R001","R016","R017","R051","R065","R088","R101","R209","R213","R220","R226","R227","R229","R232","R685"],
    "Niños Héroes": ["R001","R016","R017","R051","R065","R088","R101","R209","R220","R226","R227","R229","R232","R685"],
    "General Anaya": ["R001","R017","R051","R088","R101","R122","R220","R226","R227","R229"],
    "Alameda": ["R016","R017","R020","R050","R051","R071","R083","R088","R093","R107","R113","R114","R116","R117","R122","R134","R155","R206","R209","R213","R220","R222","R223","R226","R227","R232","R311","R601"],
    "Fundadores": ["R017","R020","R050","R083","R093","R095","R108","R113","R114","R116","R128","R206","R209","R223","R227"],
    "Padre Mier":["R004","R017","R065"],
    "General I. Zaragoza":["R004","R017"],
    
    #LINEA 3
    "Colonia Obrera": ["R001","R017","R051","R088","R101","R122","R220","R222","R226","R227","R229"],
    "Los Ángeles" : [ "R105","R117","R124","R211","R322","R325"],
    "Hospital Metropolitano" : ["R041","R105","R117","R124","R205","R211","R217","R240","R325"]
} 
