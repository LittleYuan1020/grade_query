"""成绩查询页（任务卡 A，负责人 LittleYuan1020）。"""

from flask import Blueprint, render_template, request

from core.storage import load_records

bp = Blueprint("query", __name__)


@bp.get("/query")
def query():
    """成绩查询页：按学号或姓名筛选；关键词为空时显示全部记录。"""
    keyword = request.args.get("keyword", "").strip()
    records = load_records()

    if keyword:
        # 用「包含」而不是「等于」，只记得学号片段或姓氏也能查到
        records = [
            r
            for r in records
            if keyword in r.get("student_id", "") or keyword in r.get("name", "")
        ]

    return render_template(
        "query/index.html",
        records=records,
        keyword=keyword,
        total=len(records),
    )
