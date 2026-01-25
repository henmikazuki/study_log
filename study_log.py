from flask import Flask, render_template, redirect
from datetime import datetime
from dateutil.relativedelta import relativedelta
import sqlite3

app = Flask(__name__)

def get_db_connection(db_path):
    """データベースの接続情報を取得する
    
    :param db_path: データベースファイルのパス
    """
    con = sqlite3.connect(db_path)
    return con


def culc_year_month(date_str):
    """
    前月と翌月の年月を計算する
    
    :param date_str: 対象年月（'YYYY-mm'形式）
    :return: 前月、翌月の年月（'YYYY-mm'形式）
    """
    current = datetime.strptime(date_str, '%Y-%m')
    today = datetime.today().strftime('%Y-%m')
    prev_month = (current - relativedelta(months=1)).strftime('%Y-%m')
    next_month = (current + relativedelta(months=1)).strftime('%Y-%m')

    if next_month > today:
        next_month = None
    
    return prev_month, next_month


def culc_study_time(total_minutes):
    """勉強時間を時間と分に換算する
    
    :param total_minutes: 総勉強時間（分）
    :return: [時間, 分]のタプル
    """
    hours = 0
    minutes = 0
    if total_minutes >= 60:
        hours = total_minutes // 60
        minutes = total_minutes % 60
    else:
        minutes = total_minutes
    study_time = (hours, minutes)
    return study_time


@app.route('/')
@app.route('/<year_month>')
def main(year_month=None):
    db = "sample_study_log.db"

    con = get_db_connection(db)

    csr = con.cursor()

    # TODO: 関数化を検討。
    if year_month is None:
        year_month = datetime.today().strftime("%Y-%m")
    elif year_month[-2:] > "12" or year_month[-2:] == "00":
        return redirect('/')
        year_month = datetime.today().strftime("%Y-%m")

    # 表示用に年月を分割['YYYY', 'mm']
    current_date = year_month.split('-')
    prev_month, next_month = culc_year_month(year_month)
    
    # 動作確認用ダミーデータ挿入
#     sql = 'INSERT INTO study_logs (study_date, content, study_minutes, created_at)' \
# ' VALUES ("2025-12-01", "Sample Study Content", 60, "2026-01-01 10:00:00")'
#     csr.execute(sql)
#     csr.execute(sql)
#     csr.execute(sql)
#     con.commit()


    sql = 'SELECT study_date, content, study_minutes FROM study_logs WHERE substr(study_date, 1, 7) = ? ORDER BY study_date'
    csr.execute(sql, (year_month, ))
    table = csr.fetchall()

    sql = 'SELECT SUM(study_minutes) FROM study_logs WHERE substr(study_date, 1, 7) = ?'
    csr.execute(sql, (year_month, ))
    total_minutes = csr.fetchone()[0] or 0
    study_time = culc_study_time(total_minutes)

    con.close()

    return render_template(
        'index.html',
        table=table,
        study_time=study_time,
        current_date=current_date,
        prev_month=prev_month,
        next_month=next_month
        )


if __name__ == '__main__':
    app.run(debug=True)