import pyodbc

def get_connection():
    possible_servers = [r'.\SQLEXPRESS', 'localhost\SQLEXPRESS', '.', 'localhost']
    
    last_error = None
    for server in possible_servers:
        try:
            return pyodbc.connect(
                f'DRIVER={{ODBC Driver 17 for SQL Server}};'
                f'SERVER={server};'
                'DATABASE=CreativeMediaHub;'
                'Trusted_Connection=yes;'
                'Timeout=2;' 
            )
        except Exception as e:
            last_error = e
            continue
            
    print(f"❌ Connection Error: {last_error}")
    return None

def execute_query(query, params=None, fetch=True):
    conn = get_connection()
    if not conn: return [] if fetch else False
    try:
        cursor = conn.cursor()
        if params:
            clean_params = [str(p).strip("()', ") if not isinstance(p, int) else p for p in params]
            cursor.execute(query, tuple(clean_params))
        else:
            cursor.execute(query)
        
        if fetch:
            return [list(row) for row in cursor.fetchall()]
        conn.commit()
        return True
    except Exception as e:
        print(f"❌ SQL Error: {e}")
        return [] if fetch else False
    finally:
        if conn:
            conn.close()