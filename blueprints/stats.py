"""成绩统计页（任务卡 B）：记录总数 / 平均分 / 最高分 / 及格率。"""

from flask import Blueprint, render_template

from core import storage

bp = Blueprint("stats", __name__)

PASS_LINE = 60


def _compute_stats(records):
    """把记录列表算成四个数字；空列表时全部为 0，不除零。"""
    scores = [float(r.get("score", 0)) for r in records]
    total = len(scores)
    if total == 0:
        return {"total": 0, "avg": 0.0, "top": 0, "pass_rate": 0.0}
    avg = round(sum(scores) / total, 1)
    top = max(scores)
    if top.is_integer():
        top = int(top)
    passed = sum(1 for s in scores if s >= PASS_LINE)
    pass_rate = round(passed / total * 100, 1)
    return {"total": total, "avg": avg, "top": top, "pass_rate": pass_rate}


@bp.get("/stats")
def stats():
    return render_template("stats/index.html", **_compute_stats(storage.load_records()))
