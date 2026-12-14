"""成绩统计页（任务卡 B，负责人 LittleYuan1020）。"""

from flask import Blueprint

bp = Blueprint("stats", __name__)


@bp.get("/stats")
def stats():
    """成绩统计页。

    TODO(组长 LittleYuan1020)：
      1. 新建 templates/stats/index.html，继承 base.html
      2. 算：记录总数、平均分、最高分、及格率（>=60）
      3. 记录为空时平均分/及格率要显示 0，不能除零
    """
    return "统计页待实现 —— 任务卡见 docs/分工说明.md", 501
