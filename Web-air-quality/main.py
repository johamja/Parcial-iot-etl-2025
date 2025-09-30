# app.py
from flask import Flask, jsonify, render_template
import psycopg2
import os
from datetime import datetime, date
from decimal import Decimal

app = Flask(__name__, template_folder="templates")

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "mydatabase"),
        user=os.getenv("DB_USER", "admin"),
        password=os.getenv("DB_PASS", "admin"),
        port=os.getenv("DB_PORT", 5432)
    )

@app.route("/")
def index():
    # Renderiza el HTML del mapa (templates/index.html)
    return render_template("index.html")

@app.route("/api/pm25")
def get_pm25_data():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        WITH ranked AS (
            SELECT 
                nombreestacion AS "NombreEstacion",
                municipio      AS "Municipio",
                codigo         AS "Codigo",
                longitude      AS "Longitude",
                latitude       AS "Latitude",
                horafin        AS "HoraFin",
                pm25           AS "PM25",
                extractiondate AS "ExtractionDate",
                ROW_NUMBER() OVER (
                    PARTITION BY codigo, date_trunc('hour', horafin)
                    ORDER BY pm25 DESC, horafin DESC
                ) AS rn
            FROM "data-air-quality"
            WHERE horafin >= NOW() - INTERVAL '24 hours'
        )
        SELECT 
            "NombreEstacion",
            "Municipio",
            "Codigo",
            "Longitude",
            "Latitude",
            date_trunc('hour', "HoraFin") AS "HoraFin",
            "PM25",
            "ExtractionDate"
        FROM ranked
        WHERE rn = 1
        ORDER BY "Codigo", date_trunc('hour', "HoraFin") ASC;
        """
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()

    columns = ["NombreEstacion", "Municipio", "Codigo", "Longitude",
               "Latitude", "HoraFin", "PM25", "ExtractionDate"]

    def _serialize(v):
        if isinstance(v, (datetime, date)):
            # ISO 8601 para que el frontend pueda parsear sin problemas
            return v.isoformat()
        if isinstance(v, Decimal):
            return float(v)
        return v

    data = [{k: _serialize(v) for k, v in zip(columns, row)} for row in rows]
    return jsonify(data)

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8080)
