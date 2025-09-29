import requests
import time
import json
from datetime import datetime
from repository_local import ensure_data_table_exists, save_sensor_data


db_path = 'database.db'
tabla_name = 'data-air-quality'
url_sensors = "https://geoportal.siata.gov.co/fastgeoapi/geodata/geodataJson/1/pm25_minio"  
url_data_sensor = "https://geoportal.siata.gov.co/fastgeoapi/geodata/geographJson/1/pm25/"   # Adicionar el codigo del sensor

print("\n\n\nIniciando ETL...")


# Creamos la tabla para los datos de los sensores 
print("Verificando la tabla de datos")
ensure_data_table_exists(tabla_name, db_path)

# Extraccion de datos de 
while True:
    try:
        # Extraccion de lista de sensores
        print("Extrayendo datos de:", url_sensors)
        response_sensors = requests.get(url_sensors)
        response_sensors.raise_for_status()  # lanza error si no es 200 OK

        data_sensors = response_sensors.json()
        features = data_sensors.get("features", [])

        # Guardar con timestamp
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print("Guardando los sensores actualizados")

        # Gaurdando datos por cada sensor
        for feature in features:
            print("Extrayendo datos de:", url_data_sensor +str(feature["properties"]["codigo"]))
            response_sensor = requests.get(url_data_sensor +str(feature["properties"]["codigo"]))
            response_sensor.raise_for_status()  # lanza error si no es 200 OK

            data = response_sensor.json()
            print("\tGuardando datos para el sensor: ", feature["properties"]["codigo"] ," con nombre: ",feature["properties"]["nombreEstacion"] )

            # Guardar con timestamp
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            save_sensor_data(feature, data, db_path, tabla_name, date)
        

        print(f"Datos guardados en {tabla_name} a las {date} \n\n", flush=True)

    except Exception as e:
        print("Error en la extracción:", e, flush=True)

    # Espera 3 minutos antes de la siguiente extracción
    time.sleep(180)




