import sqlite3

db = "sample_study_log.db"

con = sqlite3.connect(db)

csr = con.cursor()

sql = 'INSERT INTO study_logs (study_date, content, study_minutes, created_at)' \
' VALUES ("2026-01-01", "Sample Study Content", 60, "2026-01-01 10:00:00")'
csr.execute(sql)

sql = 'SELECT * FROM study_logs'
csr.execute(sql)
print(csr.fetchall())

con.commit()

con.close()
