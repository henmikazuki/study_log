from flask import Flask, render_template, redirect, flash, url_for, request
from datetime import datetime
from dateutil.relativedelta import relativedelta
import sqlite3
import re

app = Flask(__name__)
app.secret_key = 'secret_key'

def get_db_connection(db_path):
    """データベースの接続情報を取得する
    
    :param db_path: データベースファイルのパス
    """
    con = sqlite3.connect(db_path)
    return con


def validate_year_month(year_month):
    """日付が正しい形式か確認する
    
    :param year_month: 対象年月（'YYYY-mm形式'）
    :return: 0: 正しい形式、 1: 月が不正な値、 2: その他不正な値
    """
    if re.match(r'[0-9]{4}-((0[1-9])|(1[0-2]))$', year_month):
        return 0
    else:
        try:
            int(year_month[-2:])
            return 1
        except ValueError:
            return 2


def check_validate_new_study_log(new_study_contents):
    """
    新しく登録する勉強ログの形式チェック
    
    :param new_study_content: 登録する勉強ログ
    :return: チェック結果。正常ならTrue、異常ならFalse
    """
    result = True
    for value, study_content in new_study_contents.items():
        if study_content == '':
            flash(f"{value}を入力してください。")
            result = False
    
    return result
    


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

    validate_flag = 0

    # バリデーションチェック
    # 初回アクセス時など、year_monthがNoneのときはアクセス時の年月を入れて処理
    if year_month is None:
        year_month = datetime.today().strftime("%Y-%m")
    else:
        validate_flag = validate_year_month(year_month)
        if validate_flag == 1:
            return redirect('/')
        elif validate_flag == 2:
            return render_template('404.html'), 404

    # 表示用に年月を分割['YYYY', 'mm']
    current_date = year_month.split('-')
    prev_month, next_month = culc_year_month(year_month)
    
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


@app.route('/regist_study_log')
def regist_study_log():
    return render_template('regist_study_log.html')


@app.route('/get_study_log', methods=['POST'])
def get_study_log():
    db = "sample_study_log.db"

    con = get_db_connection(db)

    csr = con.cursor()

    study_date = request.form['study_date']
    content = request.form['content']
    study_minutes = request.form['study_minutes']

    new_study_contents = {'学習日': study_date,
                         '学習内容': content,
                         '学習時間': study_minutes}
    
    result = check_validate_new_study_log(new_study_contents)    
    if result == False:
        return redirect(url_for('regist_study_log'))

    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    sql = 'INSERT INTO study_logs (study_date, content, study_minutes, created_at) ' \
    'VALUES (?, ?, ?, ?)'
    csr.execute(sql, (study_date, content, study_minutes, created_at))
    con.commit()

    con.close()

    flash('勉強ログを登録しました。')
    return redirect(url_for('main'))


if __name__ == '__main__':
    app.run(debug=True)
