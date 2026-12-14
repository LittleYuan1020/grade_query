# 成绩查询系统

2131030295 程序设计与系统开发（Python）· 实验四综合实战（选题③：录入 + 查询 + 统计）

Flask + Jinja2 + JSON，不依赖数据库。

## 运行

```bash
pip install -r requirements.txt
python app.py
# 打开 http://127.0.0.1:5000/

# 冒烟测试（15 条，不碰 data/grades.json）
python -m unittest discover -s tests -v
```

## 目录

```
app.py                         入口：建 app、注册蓝图、404 处理、启动
core/storage.py                JSON 读写（load_records / save_records）
blueprints/entry.py            录入 / 与 /add（已完成）
blueprints/query.py            查询 /query（已完成，PR #3）
blueprints/stats.py            统计 /stats（已完成，feat/stats）
templates/base.html            导航与共用样式
templates/entry/index.html     录入页（已完成）
templates/query/index.html     查询页（已完成）
templates/stats/index.html     统计页（已完成）
templates/404.html             自定义 404
data/grades.json               成绩数据
tests/test_smoke.py            冒烟测试
docs/分工说明.md                分工、任务卡、提交计划
```

按功能分文件夹，一个页面 = 一个蓝图 + 一个模板目录，两个人各改各的文件，避免同一个 `app.py` 被同时改。

## 功能

| 页面 | 路由 | 状态 |
|---|---|---|
| 录入 | `GET /` `POST /add` | 完成（学号 11 位、分数 0–100、重复拦截） |
| 查询 | `GET /query` | 完成（按学号/姓名筛选，PR #3） |
| 统计 | `GET /stats` | 完成（总数 / 平均分 / 最高分 / 及格率，空记录显示 0） |

## 协作约定

<!-- 冲突演练：两人在这一行下面各加一句自己的话 -->

- 分支命名：`feat/xxx`、`fix/xxx`；提交信息以 `feat:` / `fix:` / `docs:` 开头
- 不直接改 main，一律 PR + 对方审查后合并

详细任务分配见 [docs/分工说明.md](docs/分工说明.md)。
