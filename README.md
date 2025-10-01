# Parcial-iot-etl-2025
## Guía de Operación

### Despliegue de los servicios

Para iniciar todos los servicios (ETL, base de datos y visualización web), ejecuta:

```bash
docker compose up -d --build
```

Esto levantará:

* **Servicio ETL:** encargado de extraer, transformar y cargar datos desde la API pública del SIATA hacia la base de datos PostgreSQL.
* **Servicio Web (Flask + Leaflet):** expone la API `/api/pm25` y la página de visualización interactiva.
* **Base de Datos (PostgreSQL):** almacena los datos transformados de calidad del aire.

### Acceso a la aplicación web

Una vez desplegado, puedes abrir en tu navegador el siguiente enlace:

👉 [http://localhost:8080](http://localhost:8080)

Ahí encontrarás el **mapa interactivo** con la visualización de los datos de calidad del aire.

### Nota importante

Después de iniciar los contenedores, es necesario **esperar entre 3 y 5 minutos** antes de acceder al mapa.
Esto se debe a que el servicio ETL necesita realizar al menos un ciclo completo de **extracción y transformación** para llenar la base de datos con datos recientes.

Si accedes antes de ese tiempo, la página puede mostrarse sin información o con datos incompletos.
