"""数据层：只负责把 data/grades.json 读进内存、写回磁盘。

录入、查询、统计三个页面都只依赖这里的两个函数，
将来真要换 CSV / SQLite，改这一个文件就够，蓝图一行都不用动。
"""

import json
import os

# core/storage.py 在二级目录，向上两级才是项目根
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "grades.json")


def load_records():
    """读取全部成绩记录；文件不存在或内容损坏时返回空列表，不让页面 500。"""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []
    return data.get("records", [])


def save_records(records):
    """整体写回。记录量小，整写最简单，也避免半截文件。"""
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"records": records}, f, ensure_ascii=False, indent=2)
