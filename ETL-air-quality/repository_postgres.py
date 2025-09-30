import psycopg2

def ensure_postgres_table_exists(conn, table_name):
    with conn.cursor() as cur:
        cur.execute(f"""
            CREATE TABLE IF NOT EXISTS "{table_name}" (
                NombreEstacion TEXT,
                Municipio TEXT,
                Codigo INTEGER,
                Longitude DOUBLE PRECISION,
                Latitude DOUBLE PRECISION,
                HoraFin TIMESTAMP,
                PM25 DOUBLE PRECISION,
                ExtractionDate TIMESTAMP
            );
        """)
        conn.commit()

def save_transformed_data_postgres(df, conn, table_name):
    with conn.cursor() as cur:
        for _, row in df.iterrows():
            cur.execute(
                f"""INSERT INTO "{table_name}"
                (NombreEstacion, Municipio, Codigo, Longitude, Latitude, HoraFin, PM25, ExtractionDate)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (
                    row['NombreEstacion'],
                    row['Municipio'],
                    row['Codigo'],
                    row['Longitude'],
                    row['Latitude'],
                    row['HoraFin'],
                    row['PM25'],
                    row['ExtractionDate']
                )
            )
        conn.commit()