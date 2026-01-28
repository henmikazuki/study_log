from sqlite3 import connect

def init_db(db_path):
    """データベースの初期化を行う
    
    :param db_path: データベースファイルのパス
    """
    con = connect(db_path)
    csr = con.cursor()

    sql = 'CREATE TABLE study_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, study_date TEXT NOT NULL, content TEXT NOT NULL, study_minutes INTEGER NOT NULL, created_at TEXT NOT NULL)'
    csr.execute(sql)
    con.commit()

    con.close()
