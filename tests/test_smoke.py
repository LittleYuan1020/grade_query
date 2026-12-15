"""骨架冒烟测试：证明「项目能跑」这件事可以复现，而不是靠肉眼。

运行（在项目根目录）：
    python -m unittest discover -s tests -v

测试期间数据写入临时文件，不会动 data/grades.json。
"""

import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import app as app_module  # noqa: E402
from core import storage  # noqa: E402


class SmokeTest(unittest.TestCase):
    def setUp(self):
        self._fd, self._tmp = tempfile.mkstemp(suffix=".json")
        os.close(self._fd)
        self._orig_data_file = storage.DATA_FILE
        storage.DATA_FILE = self._tmp
        self.client = app_module.app.test_client()

    def tearDown(self):
        storage.DATA_FILE = self._orig_data_file
        if os.path.exists(self._tmp):
            os.remove(self._tmp)

    def _post(self, **overrides):
        data = {"name": "张三", "student_id": "20261309111",
                "course": "高等数学", "score": "88"}
        data.update(overrides)
        return self.client.post("/add", data=data, follow_redirects=True).get_data(as_text=True)

    def _seed(self):
        """写入两条不同学生的记录，供查询页测试使用。"""
        storage.save_records([
            {"student_id": "20261309001", "name": "陈默", "course": "高等数学", "score": 92},
            {"student_id": "20261309002", "name": "李知遥", "course": "高等数学", "score": 78},
        ])

    def _query(self, **params):
        return self.client.get("/query", query_string=params).get_data(as_text=True)

    def test_index_renders(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("录入成绩", resp.get_data(as_text=True))

    def test_query_page_renders(self):
        self.assertEqual(self.client.get("/query").status_code, 200)

    def test_query_filters_by_student_id(self):
        self._seed()
        html = self._query(keyword="20261309001")
        self.assertIn("陈默", html)
        self.assertNotIn("李知遥", html)

    def test_query_filters_by_name(self):
        self._seed()
        html = self._query(keyword="李知遥")
        self.assertIn("李知遥", html)
        self.assertNotIn("陈默", html)

    def test_query_empty_keyword_shows_all(self):
        self._seed()
        html = self._query()
        self.assertIn("陈默", html)
        self.assertIn("李知遥", html)

    def test_query_no_result_hint(self):
        self._seed()
        html = self._query(keyword="999")
        self.assertIn("没有查到这位同学的成绩", html)

    def _stats(self):
        return self.client.get("/stats").get_data(as_text=True)

    def _stats_value(self, html, label):
        """从 /stats 表格里取出某一项的显示值（冒烟断言用）。"""
        pattern = label + r"</th>\s*<td>([^<]+)</td>"
        m = re.search(pattern, html)
        self.assertIsNotNone(m, "页面里找不到「%s」这一项" % label)
        return m.group(1)

    def test_stats_page_renders(self):
        self.assertEqual(self.client.get("/stats").status_code, 200)

    def test_stats_empty_shows_zero(self):
        html = self._stats()
        self.assertEqual(self._stats_value(html, "记录总数"), "0")
        self.assertEqual(self._stats_value(html, "平均分"), "0.0")
        self.assertEqual(self._stats_value(html, "及格率（≥60 分）"), "0.0%")

    def test_stats_with_sample_records(self):
        storage.save_records([
            {"student_id": "20261309001", "name": "陈默", "course": "高等数学", "score": 92},
            {"student_id": "20261309001", "name": "陈默", "course": "大学英语", "score": 85},
            {"student_id": "20261309002", "name": "李知遥", "course": "线性代数", "score": 78},
        ])
        html = self._stats()
        self.assertEqual(self._stats_value(html, "记录总数"), "3")
        self.assertEqual(self._stats_value(html, "平均分"), "85.0")
        self.assertEqual(self._stats_value(html, "最高分"), "92")
        self.assertEqual(self._stats_value(html, "及格率（≥60 分）"), "100.0%")

    def test_stats_pass_line_boundary(self):
        storage.save_records([
            {"student_id": "20261309001", "name": "甲", "course": "课", "score": 60},
            {"student_id": "20261309002", "name": "乙", "course": "课", "score": 59},
        ])
        html = self._stats()
        self.assertEqual(self._stats_value(html, "记录总数"), "2")
        self.assertEqual(self._stats_value(html, "平均分"), "59.5")
        self.assertEqual(self._stats_value(html, "及格率（≥60 分）"), "50.0%")

    def test_stats_pass_line_decimal_boundary(self):
        # 60 正好及格、59.9 略低于及格线，及格率应是 50%
        storage.save_records([
            {"student_id": "20261309001", "name": "甲", "course": "课", "score": 60},
            {"student_id": "20261309002", "name": "乙", "course": "课", "score": 59.9},
        ])
        html = self._stats()
        self.assertEqual(self._stats_value(html, "记录总数"), "2")
        self.assertEqual(self._stats_value(html, "及格率（≥60 分）"), "50.0%")

    def test_add_rejects_short_student_id(self):
        self.assertIn("学号应为 11 位数字", self._post(student_id="2026"))
        self.assertEqual(len(storage.load_records()), 0)

    def test_add_rejects_empty_field(self):
        # 四个字段共用同一条非空校验，逐个清空确认都拦得住
        for field in ("name", "student_id", "course"):
            with self.subTest(field=field):
                self.assertIn("都不能为空", self._post(**{field: "  "}))
                self.assertEqual(len(storage.load_records()), 0)

    def test_add_rejects_non_numeric_score(self):
        self.assertIn("分数必须是数字", self._post(score="abc"))
        self.assertEqual(len(storage.load_records()), 0)

    def test_index_empty_state(self):
        """一条记录都没有时，页面给提示而不是空表格。"""
        html = self.client.get("/").get_data(as_text=True)
        self.assertIn("还没有任何记录", html)

    def test_add_rejects_score_out_of_range(self):
        # 上边界 100 合法，100.5 越界；下边界 0 合法，-1 越界
        for score in ("120", "100.5", "-1"):
            with self.subTest(score=score):
                self.assertIn("分数必须在 0 到 100 之间", self._post(score=score))
                self.assertEqual(len(storage.load_records()), 0)

    def test_add_accepts_boundary_scores(self):
        # 0 与 100 是两个合法边界，应能正常入库
        for score, student_id in (("0", "20261309110"), ("100", "20261309111")):
            with self.subTest(score=score):
                before = len(storage.load_records())
                html = self._post(score=score, student_id=student_id)
                self.assertIn("已录入", html)
                records = storage.load_records()
                self.assertEqual(len(records), before + 1)
                self.assertEqual(records[-1]["score"], int(score))

    def test_add_accepts_and_persists(self):
        html = self._post()
        self.assertIn("已录入", html)
        records = storage.load_records()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["student_id"], "20261309111")

    def test_duplicate_is_blocked(self):
        self._post()
        self.assertIn("成绩已经录入过了", self._post())
        self.assertEqual(len(storage.load_records()), 1)

    def test_404_page(self):
        resp = self.client.get("/nope")
        self.assertEqual(resp.status_code, 404)
        self.assertIn("走丢了", resp.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
