from flask import Flask, render_template
import sqlite3

app = Flask(__name__)

@app.route('/')

def main():
    data = []
    db = "sample_study_log.db"

    con = sqlite3.connect(db)

    csr = con.cursor()
    
    #TODO: 今後別関数などに切り出すことも検討する
#     sql = 'CREATE TABLE study_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, study_date TEXT NOT NULL, content TEXT NOT NULL, study_minutes INTEGER NOT NULL, created_at TEXT NOT NULL)'
#     csr.execute(sql)

#     sql = 'INSERT INTO study_logs (study_date, content, study_minutes, created_at)' \
# ' VALUES ("2026-01-01", "Sample Study Content", 60, "2026-01-01 10:00:00")'
#     csr.execute(sql)

    sql = 'SELECT study_date, content, study_minutes FROM study_logs'
    csr.execute(sql)
    table = csr.fetchall()

    # con.commit()

    # con.close()

    return render_template('index.html', table=table)


if __name__ == '__main__':
    app.run(debug=True)