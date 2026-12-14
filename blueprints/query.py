"""成绩查询页（任务卡 A，负责人 LittleYuan1020）。

现在返回 501 占位，属于「骨架先跑起来、功能留给队友」的约定。
"""

from flask import Blueprint

bp = Blueprint("query", __name__)


@bp.get("/query")
def query():
    """成绩查询页。

    TODO(组长 LittleYuan1020)：
      1. 新建 templates/query/index.html，继承 base.html
      2. 读 request.args.get("keyword")，按学号或姓名过滤 load_records()
      3. 把 return 这行换成 render_template("query/index.html", records=..., keyword=...)
      4. 查不到时在页面上给一句「没有查到这位同学的成绩」
    """
    return "查询页待实现 —— 任务卡见 docs/分工说明.md", 501
