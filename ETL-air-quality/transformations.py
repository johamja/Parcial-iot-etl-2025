import pandas as pd
import unicodedata
import re
from repository_local import get_all_data_as_dataframe, save_transformed_data


def clean_text(text, max_len=500):
    if pd.isna(text):
        return None
    
    # 1. Eliminar espacios extras
    text = " ".join(text.strip().split())
    
    # 2. Normalizar tildes y caracteres especiales a forma estándar NFC
    text = unicodedata.normalize("NFC", text)
    
    # 3. Convertir a minusculas
    text = text.upper()
    
    # 4. Reemplazar abreviaturas comunes
    text = re.sub(r"\bI\.?E\.?\b", "INSTITUCION EDUCATIVA", text)
    text = re.sub(r"\bE\.?\s*U\.?\b", "ESCUELA URBANA", text)
    
    # 5. Unificación de sinónimos (ejemplo)
    sin_map = {
        "LA ESTRELLA": "ESTRELLA",
    }
    if text in sin_map:
        text = sin_map[text]
    
    # 6. Limitar longitud para futura inserción en SQL
    if len(text) > max_len:
        text = text[:max_len]
    
    # 7. Eliminar caracteres no deseados
    text = re.sub(r"[^A-Z0-9ÁÉÍÓÚÜÑ\s]", "", text)
    
    return text

def clean_duplicate_text(text):
    if pd.isna(text):
        return None
    
    # 7. Eliminar palabras de municipios
    municipios = [
        "CALDAS", "COPACABANA", "ESTRELLA", "ITAGÜÍ", "MEDELLIN", "GIRARDOTA", "MEDELLÍN", "BARBOSA", "BELLO"
    ]
    # Construir regex para ignorar tildes y mayúsculas
    patron = r"(" + "|".join([m.replace("Í", "[IÍ]").replace("Ü", "[UÜ]") for m in municipios]) + r")[\s\-]*"
    text = re.sub(patron, "", text, flags=re.IGNORECASE)
    
    return text


def transformations_data(db_path, source_table_name, target_table_name):
    try:
        data = get_all_data_as_dataframe(db_path, source_table_name)

        # Eliminar columnas irrelevantes
        data = data.drop(
            [
                "Id",
                "Estacion",
                "Icono",
                "PM25_24H_prom",
                "ICA_24H_prom",
                "FechaInicio",
                "FechaFin",
                "Color",
            ],
            axis=1,
        )

        # Sustitucion de valores menores al 0 para las medidad de PM25
        data[data["PM25"]<0] = None  # remplazando por nulo

        # Eliminar filas donde la columna 'PM25' es nula
        data = data.dropna(subset=["PM25"])

        # Aplicar tranformaciones de texto
        for col in ["NombreEstacion", "Municipio"]:
            data[col] = data[col].apply(clean_text)

        # Eliminar repeticion de nombres
        for col in ["NombreEstacion"]:
            data[col] = data[col].apply(clean_duplicate_text)

        # Cambiando el tipo de dato de las fechas
        data["HoraFin"] = pd.to_datetime(data["HoraFin"])
        data["ExtractionDate"] = pd.to_datetime(data["ExtractionDate"])

        # Guardando datos transformados
        for _, row in data.iterrows():
            save_transformed_data(row, db_path, target_table_name)
        return True
        
    except Exception as e:
        print("Error en la transformación: ", e)
        return False