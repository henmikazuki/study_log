from flask import Flask, render_template, redirect, flash, url_for, request
from datetime import datetime
from dateutil.relativedelta import relativedelta
from validate import *
import sqlite3

app = Flask(__name__)
app.secret_key = 'secret_key'

def get_db_connection(db_path):
    """データベースの接続情報を取得する
    
    :param db_path: データベースファイルのパス
    """
    con = sqlite3.connect(db_path)
    return con


def db_connection():
    """データベースに接続する

    :return: データベースの接続情報、カーソル
    """
    db = "sample_study_log.db"

    con = get_db_connection(db)

    csr = con.cursor()

    return con, csr


def fetch_study_logs(csr, year_month):
    """ 学習ログの一覧を取得する

    :param csr: カーソル
    :param year_month: 対象年月
    :return: 実行結果
    """
    sql = 'SELECT study_date, content, study_minutes FROM study_logs WHERE substr(study_date, 1, 7) = ? ORDER BY study_date'
    csr.execute(sql, (year_month, ))
    return csr.fetchall()


def fetch_monthly_total(csr, year_month):
    """ 対象月の学習時間を取得する

    :param csr: カーソル
    :param year_month: 対象年月
    :return: 実行結果
    """
    sql = 'SELECT SUM(study_minutes) FROM study_logs WHERE substr(study_date, 1, 7) = ?'
    csr.execute(sql, (year_month, ))
    return csr.fetchone()[0] or 0


def insert_new_study_log(csr, study_date, content, study_minutes, created_at):
    """ 新しい学習ログを登録する

    :param csr: カーソル
    :param study_date: 学習日
    :param content: 学習内容
    :param study_minutes: 学習時間
    :param created_at: 登録日
    """
    sql = 'INSERT INTO study_logs (study_date, content, study_minutes, created_at) ' \
    'VALUES (?, ?, ?, ?)'
    csr.execute(sql, (study_date, content, study_minutes, created_at))


def culc_year_month(date_str):
    """前月と翌月の年月を計算する
    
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


def processing_study_logs(study_logs):
    """学習ログの中身を加工する
    
    :param study_logs: 加工対象の学習ログ（タプル型）
    :return: 加工済みの学習ログ（辞書型内包リスト）
    """
    processed_study_logs = []
    for study_date, content, study_minutes in study_logs:
        study_times = culc_study_time(study_minutes)
        processed_study_logs.append({'study_date': study_date, 'content': content, 'study_times': study_times})
    return processed_study_logs


def create_empty_form():
    return {
        'study_date': {'value': '', 'error': False},
        'content': {'value': '', 'error': False},
        'study_minutes': {'value': '', 'error': False}
    }

@app.route('/')
@app.route('/<year_month>')
def main(year_month=None):
    con, csr = db_connection()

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

    plane_study_logs = fetch_study_logs(csr, year_month)
    study_logs = processing_study_logs(plane_study_logs)

    total_minutes = fetch_monthly_total(csr, year_month)
    study_time = culc_study_time(total_minutes)

    con.close()

    return render_template(
        'index.html',
        study_logs=study_logs,
        study_time=study_time,
        current_date=current_date,
        prev_month=prev_month,
        next_month=next_month
        )


@app.route('/regist_study_log')
def regist_study_log():
    study_contents = create_empty_form()
    return render_template('regist_study_log.html', study_date=study_contents['study_date'], content=study_contents['content'], study_minutes=study_contents['study_minutes'])


@app.route('/get_study_log', methods=['POST'])
def get_study_log():
    con, csr = db_connection()

    study_date = {'lavel': '学習日', 'value': request.form['study_date'], 'error': False}
    content = {'lavel': '学習内容', 'value': request.form['content'], 'error': False}
    study_minutes = {'lavel': '学習時間', 'value': request.form['study_minutes'], 'error': False}

    study_contents = {'study_date': study_date,
                      'content': content,
                      'study_minutes': study_minutes
                      }
    
    all_valid = True

    for key, study_content in study_contents.items():
        checked, is_valid= check_required(study_content)
        print(key, study_content)
        study_content[key] = checked
        if not is_valid:
            all_valid = False
    if all_valid == False:
        return render_template('regist_study_log.html', study_date=study_date, content=content, study_minutes=study_minutes)

    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    insert_new_study_log(csr, study_contents['study_date']['value'], study_contents['content']['value'], study_contents['study_minutes']['value'], created_at)
    con.commit()

    con.close()

    flash('勉強ログを登録しました。')
    return redirect(url_for('main'))


if __name__ == '__main__':
    app.run(debug=True)
