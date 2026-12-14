"""成绩查询系统 —— Flask 小项目骨架

分工：
  - iLLuSioNHS：骨架、数据读写、录入页与表单校验（已完成）
  - LittleYuan1020：查询页 /query、统计页 /stats（见 docs/分工说明.md 的任务卡）

运行：
  python app.py      然后浏览器打开 http://127.0.0.1:5000/
"""

import json
import os

from flask import Flask, flash, redirect, render_template, request, url_for

# ---------------------------------------------------------------- 基础配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "grades.json")

# 课程下拉框的选项，后续要加课只改这一行
COURSES = ["高等数学", "大学英语", "程序设计基础", "数据结构"]

app = Flask(__name__)
app.secret_key = "grade-query-demo-secret"  # 只用于 flash 提示，作业项目够用


# ---------------------------------------------------------------- 数据读写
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


# ---------------------------------------------------------------- 录入（iLLuSioNHS）
@app.get("/")
def index():
    """录入页：表单 + 最近 5 条记录。"""
    records = load_records()
    return render_template(
        "index.html",
        courses=COURSES,
        records=records[-5:][::-1],
        total=len(records),
    )


@app.post("/add")
def add():
    """处理录入表单：四个字段逐个校验，任何一条不过就红字回显。"""
    name = request.form.get("name", "").strip()
    student_id = request.form.get("student_id", "").strip()
    course = request.form.get("course", "").strip()
    score_raw = request.form.get("score", "").strip()

    # ① 非空
    if not name or not student_id or not course or not score_raw:
        flash("姓名、学号、课程、分数都不能为空", "error")
        return redirect(url_for("index"))

    # ② 学号必须是 11 位数字（演示用的假学号统一 11 位，真实学号不落库）
    if len(student_id) != 11 or not student_id.isdigit():
        flash("学号应为 11 位数字", "error")
        return redirect(url_for("index"))

    # ③ 分数必须是 0-100 的数字
    try:
        score = float(score_raw)
    except ValueError:
        flash("分数必须是数字", "error")
        return redirect(url_for("index"))
    if not 0 <= score <= 100:
        flash("分数必须在 0 到 100 之间", "error")
        return redirect(url_for("index"))
    if score == int(score):
        score = int(score)

    # ④ 同一学号同一课程不允许重复录入
    records = load_records()
    for r in records:
        if r["student_id"] == student_id and r["course"] == course:
            flash(f"{name} 的「{course}」成绩已经录入过了", "error")
            return redirect(url_for("index"))

    records.append(
        {"student_id": student_id, "name": name, "course": course, "score": score}
    )
    save_records(records)
    flash(f"已录入：{name} · {course} · {score} 分", "ok")
    return redirect(url_for("index"))


# ---------------------------------------------------------------- 查询（待实现）
@app.get("/query")
def query():
    """成绩查询页。

    TODO(组长 LittleYuan1020)：
      1. 新建 templates/query.html，继承 base.html
      2. 读 request.args.get("student_id")，按学号过滤 load_records()
      3. 把 return 这行换成 render_template("query.html", records=..., keyword=...)
      4. 查不到时在页面上给一句「没有查到这位同学的成绩」
    """
    return "查询页待实现 —— 任务卡见 docs/分工说明.md", 501


# ---------------------------------------------------------------- 统计（待实现）
@app.get("/stats")
def stats():
    """成绩统计页。

    TODO(组长 LittleYuan1020)：
      1. 新建 templates/stats.html，继承 base.html
      2. 算：记录总数、平均分、最高分、及格率（>=60）
      3. 记录为空时平均分/及格率要显示 0，不能除零
    """
    return "统计页待实现 —— 任务卡见 docs/分工说明.md", 501


if __name__ == "__main__":
    app.run(debug=True)
