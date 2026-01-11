import sqlite3

db = "sample_study_log.db"

con = sqlite3.connect(db)

csr = con.cursor()

sql = 'CREATE TABLE study_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, study_date TEXT NOT NULL, content TEXT NOT NULL, study_minutes INTEGER NOT NULL, created_at TEXT NOT NULL)'
csr.execute(sql)

con.commit()

con.close()
