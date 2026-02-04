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


def check_required(content):
    """必須項目の形式チェック
    
    :param contents: 形式チェックする勉強ログ
    :return: チェック後の学習ログ, チェック結果。正常ならTrue、異常ならFalse
    """
    if content['value'] == '':
            content['error'] = True
            flash(f"{content['lavel']}を入力してください。")
            return content, False
    return content, True
