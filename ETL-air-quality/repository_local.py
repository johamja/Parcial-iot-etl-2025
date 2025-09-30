
def ensure_transformed_data_table_exists(table_name, db_path):
    """
    Crea la tabla calidad_aire con la estructura solicitada si no existe.
    Args:
        table_name (str): Nombre de la tabla a crear.
        db_path (str): Ruta al archivo de la base de datos SQLite.
    Returns:
        None
    """
    import sqlite3
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
    exists = cur.fetchone()
    if not exists:
        print("Creando tabla ", table_name)
        cur.execute(f'''
            CREATE TABLE "{table_name}" (
                NombreEstacion TEXT,
                Municipio TEXT,
                Codigo INTEGER,
                Longitude REAL,
                Latitude REAL,
                HoraFin TIMESTAMP,
                PM25 REAL,
                ExtractionDate TIMESTAMP
            )
        ''')
        con.commit()
    print("La tabla ya existe")
    con.close()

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
    pm25_last = pm25_72h[-1] if pm25_72h[-1] is not None else -9999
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
    

def save_transformed_data(row, db_path, table_name):
    """
    Inserta un registro transformado en la tabla calidad_aire.
    Args:
        row (dict or pandas.Series): Fila con los datos transformados.
        db_path (str): Ruta al archivo de la base de datos SQLite.
        table_name (str): Nombre de la tabla donde se insertan los datos.
    Returns:
        None
    """
    import sqlite3
    # Si es pandas.Series, convertir a dict
    if hasattr(row, 'to_dict'):
        row = row.to_dict()
    # Convertir pandas.Timestamp a string (para columnas TIMESTAMP)
    hora_fin = row.get('HoraFin')
    extraction_date = row.get('ExtractionDate')
    if hasattr(hora_fin, 'isoformat'):
        hora_fin = hora_fin.strftime('%Y-%m-%d %H:%M:%S')
    if hasattr(extraction_date, 'isoformat'):
        extraction_date = extraction_date.strftime('%Y-%m-%d %H:%M:%S')
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute(f'''
        INSERT INTO "{table_name}" (
            NombreEstacion, Municipio, Codigo, Longitude, Latitude, HoraFin, PM25, ExtractionDate
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        row.get('NombreEstacion'),
        row.get('Municipio'),
        row.get('Codigo'),
        row.get('Longitude'),
        row.get('Latitude'),
        hora_fin,
        row.get('PM25'),
        extraction_date
    ))
    con.commit()
    con.close()

# ---------------> Obtener todos los datos de una tabla <---------------

def get_all_data_as_dataframe(db_path, table_name):
    """
    Consulta todos los datos de la tabla y los devuelve como un DataFrame de pandas.
    Args:
        db_path (str): Ruta al archivo de la base de datos SQLite.
        table_name (str): Nombre de la tabla a consultar.
    Returns:
        pandas.DataFrame: DataFrame con todos los datos de la tabla.
    """
    import sqlite3
    import pandas as pd
    con = sqlite3.connect(db_path)
    df = pd.read_sql_query(f'SELECT * FROM "{table_name}"', con)
    con.close()
    return df

# ---------------> Eliminar todos los datos de una tabla <---------------

def delete_all_data_from_table(db_path, table_name):
    """
    Elimina todos los datos de la tabla especificada.
    Args:
        db_path (str): Ruta al archivo de la base de datos SQLite.
        table_name (str): Nombre de la tabla a limpiar.
    Returns:
        None
    """
    import sqlite3
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute(f'DELETE FROM "{table_name}"')
    con.commit()
    con.close()