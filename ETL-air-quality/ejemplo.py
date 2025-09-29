from flask import Flask, request
import sqlite3

db_path = 'database.db'

app = Flask(__name__)

@app.route('/')
def home():
    return 'pagina principal'
@app.route('/borrardb')
def borrardb():
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS data")
    cur.execute("CREATE TABLE data (idsensor NUMERIC, timestamp DATETIME, temperatura NUMERIC, latitud NUMERIC, longitud NUMERIC, altura NUMERIC, luz NUMERIC, humedad NUMERIC)")
    con.commit()
    con.close()
    return 'base de datos reinicializada'
@app.route('/send_data', methods=['POST'])
def sensor_send():
    values = request.data
    print(values)
    id_t = '000017091'
    temperatura_t = '23.4'
    latitud_t = '6.24'
    longitud_t = '-75.64'
    altura_t = '1465'
    luz_t = '1553'
    humedad_t = '65.4'
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("INSERT INTO data VALUES(" + id_t + "," + "datetime('now')," + temperatura_t + "," + latitud_t + "," + longitud_t + "," + altura_t + "," + luz_t + ","+ humedad_t + ")")
    con.commit()
    con.close()
    return "ok",201

if __name__ == '__main__':
        app.run(debug=True,host='0.0.0.0',port=80)
