
def ensure_data_table_exists(table_name, db_path):
    """
    Verifica si existe una tabla con el nombre dado en la base de datos SQLite.
    Si la tabla no existe, la crea con una estructura
    Args:
        table_name (str): Nombre de la tabla a verificar o crear.
        db_path (str): Ruta al archivo de la base de datos SQLite. Por defecto 'database.db'.
    Returns:
        None
    """
    import sqlite3
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    # Verifica si la tabla existe
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
    exists = cur.fetchone()
    if not exists:
        print("Creando tabla ", table_name)
        # Crea la tabla con la estructura adecuada para los datos de calidad de aire
        cur.execute(f'''
            CREATE TABLE "{table_name}" (
                Id INTEGER PRIMARY KEY AUTOINCREMENT,
                NombreEstacion TEXT,
                Estacion TEXT,
                Municipio TEXT,
                Codigo INTEGER,
                Icono TEXT,
                PM25_24H_prom REAL,
                ICA_24H_prom REAL,
                FechaInicio TEXT,
                FechaFin TEXT,
                Color TEXT,
                Longitude REAL,
                Latitude REAL,
                HoraFin TEXT,
                PM25 REAL,
                ExtractionDate TEXT
            )
        ''')
        con.commit()
    print("La tabla ya existe")
    con.close()

# ---------------> Guardado de los datos <---------------

def save_sensor_data(feature, data, db_path, table_name, date):
    """
    Inserta los datos de una estación en la tabla correspondiente.
    Args:
        feature_dict (dict): Diccionario con la estructura de 'Feature'.
        db_path (str): Ruta al archivo de la base de datos SQLite.
        table_name (str): Nombre de la tabla donde se insertan los datos.
    Returns:
        None
    """
    import sqlite3
    con = sqlite3.connect(db_path)
    cur = con.cursor()

    props = feature.get('properties', {})
    coords = feature.get('geometry', {}).get('coordinates', [None, None])
    info = data["info"]
    pm25_72h = info.get('PM25_72H', [])
    pm25_last = pm25_72h[-1] if pm25_72h[-1] is not None else 0
    cur.execute(f'''
        INSERT INTO "{table_name}" (
            NombreEstacion, Estacion, Municipio, Codigo, Icono, PM25_24H_prom, ICA_24H_prom, FechaInicio, FechaFin, Color, Longitude, Latitude, HoraFin, PM25 , ExtractionDate
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        props.get('nombreEstacion'),
        props.get('estacion'),
        props.get('Municipio'),
        props.get('codigo'),
        props.get('Icono'),
        props.get('PM25_24H_prom'),
        props.get('ICA_24H_prom'),
        props.get('fechaInicio'),
        props.get('fechaFin'),
        props.get('color'),
        coords[0],
        coords[1],
        info.get('Hora_fin'),
        pm25_last,
        date
    ))
    con.commit()
    con.close()
    