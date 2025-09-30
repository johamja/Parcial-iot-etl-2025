import requests
import time
import threading
import psycopg2
import json
import os
from datetime import datetime
from repository_local import (
    delete_all_data_from_table,
    ensure_data_table_exists,
    ensure_transformed_data_table_exists,
    save_sensor_data,
)
from transformations import transformations_data
from load import load_data


db_path_local = "database.db"
tabla_name_cache = "data-air-quality"
tabla_name_transformed = "transformed-data-air-quality"
tabla_name_load = "data-air-quality"
url_sensors = (
    "https://geoportal.siata.gov.co/fastgeoapi/geodata/geodataJson/1/pm25_minio"
)
url_data_sensor = "https://geoportal.siata.gov.co/fastgeoapi/geodata/geographJson/1/pm25/"  # Adicionar el codigo del sensor

print("\n\n\nIniciando ETL...")

# Crear el archivo vacío de la base de datos en la ruta /usr/src/app si no existe
print("Creando la base de datos local")
db_file_path = "/usr/src/app/" + db_path_local
if not os.path.exists(db_file_path):
    open(db_file_path, "w").close()

# Creamos la tabla para los datos de los sensores
print("Verificando la tabla de datos")
ensure_data_table_exists(tabla_name_cache, db_path_local)

# Creamos la tabla para los datos de los sensores
print("Verificando la tabla de datos")
ensure_transformed_data_table_exists(tabla_name_transformed, db_path_local)


def run_transform_and_load():
    try:
        # Crear una conexión con la base de datos
        conn = psycopg2.connect(
            dbname="mydatabase",
            user="admin2412",
            password="admin123p",
            host="Postgres-air-quality",
            port="5432",
        )

        satus = transformations_data(
            db_path_local, tabla_name_cache, tabla_name_transformed
        )
        satus = load_data(db_path_local, tabla_name_transformed, tabla_name_load, conn)

        if satus:
            # Eliminar los datos en crudo de la cache
            delete_all_data_from_table(db_path_local, tabla_name_cache)

            # Eliminar los datos tranformados de la cache
            delete_all_data_from_table(db_path_local, tabla_name_transformed)

            print("Se elimino la cache de datos")

        # Cerrar la conexión
        conn.close()

    except Exception as e:
        print("Error en la transformación y carga :", e)


# Extraccion de datos de
while True:
    try:
        # Extraccion de lista de sensores
        print("Extrayendo datos de:", url_sensors)
        response_sensors = requests.get(url_sensors)
        response_sensors.raise_for_status()  # lanza error si no es 200 OK

        data_sensors = response_sensors.json()
        features = data_sensors.get("features", [])

        print("Guardando los sensores actualizados")

        # Gaurdando datos por cada sensor
        for feature in features:
            print(
                "Extrayendo datos de:",
                url_data_sensor + str(feature["properties"]["codigo"]),
            )
            response_sensor = requests.get(
                url_data_sensor + str(feature["properties"]["codigo"])
            )
            response_sensor.raise_for_status()  # lanza error si no es 200 OK

            data = response_sensor.json()
            print(
                "\tGuardando datos para el sensor: ",
                feature["properties"]["codigo"],
                " con nombre: ",
                feature["properties"]["nombreEstacion"],
            )

            # Guardar con timestamp
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            save_sensor_data(feature, data, db_path_local, tabla_name_cache, date)

        # Finalizacion de la extraccion
        print(f"Datos guardados en {tabla_name_cache} a las {date} \n\n", flush=True)

        # Tranformacion y carfa
        print("Iniciando la tranformacion y la carga de los datos")
        thread_transformation = threading.Thread(target=run_transform_and_load)
        thread_transformation.start()

        # Espera 3 minutos antes de la siguiente extracción
        time.sleep(180)

    except Exception as e:
        print("Error en la extracción:", e, flush=True)
