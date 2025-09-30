from repository_local import get_all_data_as_dataframe, delete_all_data_from_table
from repository_postgres import ensure_postgres_table_exists, save_transformed_data_postgres

def load_data(db_path, tabla_name_transformed, tabla_name_load, conn):
    try:
        # Sacar los datos de la tabla tranformada
        data = get_all_data_as_dataframe(db_path, tabla_name_transformed)

        # Verificar la existencia de la tabla en la db externa
        ensure_postgres_table_exists(conn, tabla_name_load)

        # Guardar los datos
        save_transformed_data_postgres(data, conn, tabla_name_load)

        return True

    except Exception as e:
        print("Error en la carga: ", e)
        return False

