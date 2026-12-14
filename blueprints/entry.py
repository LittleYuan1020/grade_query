"""录入链路（iLLuSioNHS）：GET / 显示表单与最近 5 条，POST /add 处理提交。"""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from core.storage import load_records, save_records

bp = Blueprint("entry", __name__)

# 课程下拉框的选项，后续要加课只改这一行
COURSES = ["高等数学", "大学英语", "程序设计基础", "数据结构"]


@bp.get("/")
def index():
    """录入页：表单 + 最近 5 条记录（倒序）。"""
    records = load_records()
    return render_template(
        "entry/index.html",
        courses=COURSES,
        records=records[-5:][::-1],
        total=len(records),
    )


@bp.post("/add")
def add():
    """处理录入表单：四个字段逐个校验，任何一条不过就红字回显。"""
    name = request.form.get("name", "").strip()
    student_id = request.form.get("student_id", "").strip()
    course = request.form.get("course", "").strip()
    score_raw = request.form.get("score", "").strip()

    # ① 非空
    if not name or not student_id or not course or not score_raw:
        flash("姓名、学号、课程、分数都不能为空", "error")
        return redirect(url_for("entry.index"))

    # ② 学号必须是 11 位数字（演示用的假学号统一 11 位，真实学号不落库）
    if len(student_id) != 11 or not student_id.isdigit():
        flash("学号应为 11 位数字", "error")
        return redirect(url_for("entry.index"))

    # ③ 分数必须是 0-100 的数字
    try:
        score = float(score_raw)
    except ValueError:
        flash("分数必须是数字", "error")
        return redirect(url_for("entry.index"))
    if not 0 <= score <= 100:
        flash("分数必须在 0 到 100 之间", "error")
        return redirect(url_for("entry.index"))
    if score == int(score):
        score = int(score)

    # ④ 同一学号同一课程不允许重复录入
    records = load_records()
    for r in records:
        if r["student_id"] == student_id and r["course"] == course:
            flash(f"{name} 的「{course}」成绩已经录入过了", "error")
            return redirect(url_for("entry.index"))

    records.append(
        {"student_id": student_id, "name": name, "course": course, "score": score}
    )
    save_records(records)
    flash(f"已录入：{name} · {course} · {score} 分", "ok")
    return redirect(url_for("entry.index"))
