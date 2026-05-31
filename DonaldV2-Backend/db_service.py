import pyodbc
from config import DB_SERVER, DB_NAME, DB_USER, DB_PASSWORD, DB_TRUSTED


def get_connection():
    if DB_TRUSTED:
        conn_str = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={DB_SERVER};"
            f"DATABASE={DB_NAME};"
            f"Trusted_Connection=yes;"
        )
    else:
        conn_str = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={DB_SERVER};"
            f"DATABASE={DB_NAME};"
            f"UID={DB_USER};"
            f"PWD={DB_PASSWORD};"
        )

    return pyodbc.connect(conn_str, timeout=15)


def execute_query(sql: str) -> dict:
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(sql)

        columns = [desc[0] for desc in cursor.description]

        raw_rows = cursor.fetchall()
        rows = []
        for row in raw_rows:
            serialized_row = []
            for val in row:
                if val is None:
                    serialized_row.append(None)
                elif hasattr(val, 'isoformat'):
                    serialized_row.append(val.isoformat())
                elif isinstance(val, (int, float, str, bool)):
                    serialized_row.append(val)
                else:
                    serialized_row.append(float(val))
            rows.append(serialized_row)

        return {
            "success": True,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows)
        }

    except pyodbc.Error as e:
        sql_state = e.args[0] if e.args else "Unknown"
        message   = e.args[1] if len(e.args) > 1 else str(e)
        return {
            "success": False,
            "error": f"Error en SQL Server [{sql_state}]: {message}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Error inesperado en base de datos: {str(e)}"
        }
    finally:
        if conn:
            conn.close()


def test_connection() -> dict:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DB_NAME() AS db, GETDATE() AS fecha")
        row = cursor.fetchone()
        conn.close()
        return {
            "success": True,
            "database": row[0],
            "server_time": str(row[1])
        }
    except Exception as e:
        return {"success": False, "error": str(e)}