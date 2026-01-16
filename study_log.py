from flask import Flask, render_template
import sqlite3

app = Flask(__name__)

def get_db_connection(db_path):
    """データベースの接続情報を取得する
    
    :param db_path: データベースファイルのパス
    """
    con = sqlite3.connect(db_path)
    return con


def culc_study_time(total_minutes):
    """勉強時間を時間と分に換算する
    
    :param total_minutes: 総勉強時間（分）
    :return: [時間, 分]のタプル
    """
    hours = 0
    minutes = 0
    if total_minutes > 60:
        hours = total_minutes // 60
        minutes = total_minutes % 60
    study_time = (hours, minutes)
    return study_time


@app.route('/')
def main():
    db = "sample_study_log.db"

    con = get_db_connection(db)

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

    sql = 'SELECT SUM(study_minutes) FROM study_logs WHERE substr(study_date, 1, 7) = strftime("%Y-%m", "now", "localtime")'
    csr.execute(sql)
    total_minutes = csr.fetchone()[0]
    study_time = culc_study_time(total_minutes)

    return render_template('index.html', table=table, study_time=study_time)


if __name__ == '__main__':
    app.run(debug=True)