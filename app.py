"""成绩查询系统 —— 应用入口：建 app、注册蓝图、启动。

目录约定（两人并行开发，各改各的文件）：
  blueprints/entry.py   录入 / 与 /add   —— iLLuSioNHS
  blueprints/query.py   查询 /query      —— LittleYuan1020（任务卡 A）
  blueprints/stats.py   统计 /stats      —— LittleYuan1020（任务卡 B）
  core/storage.py       JSON 读写，三个蓝图共用
  templates/base.html   导航与共用样式
  templates/entry/      录入页模板（查询、统计各自建 templates/query、templates/stats）
  data/grades.json      成绩数据

运行：
  python app.py      然后浏览器打开 http://127.0.0.1:5000/
"""

from flask import Flask, render_template

from blueprints import entry, query, stats

app = Flask(__name__)
app.secret_key = "grade-query-demo-secret"  # 只用于 flash 提示，作业项目够用

app.register_blueprint(entry.bp)
app.register_blueprint(query.bp)
app.register_blueprint(stats.bp)


@app.errorhandler(404)
def page_not_found(error):
    """未知地址统一走自定义 404 页，而不是 Flask 默认的英文页面。"""
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
