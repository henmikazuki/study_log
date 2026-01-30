from flask import flash
import re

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
    """新しく登録する勉強ログの形式チェック
    
    :param new_study_content: 登録する勉強ログ
    :return: チェック結果。正常ならTrue、異常ならFalse
    """
    result = True
    for value, study_content in new_study_contents.items():
        if study_content == '':
            flash(f"{value}を入力してください。")
            result = False
    
    return result
