# 机械制造工艺与专用夹具课程设计 Skill

基于《机械制造工艺及专用夹具设计指导（第2版）》（孙丽媛 主编，冶金工业出版社，2010，ISBN 978-7-5024-5127-1）整理的课程设计 **Agent Skill**。覆盖课程设计的完整链路：

> 选题读图 → 零件工艺分析 → 工艺路线 → 加工余量 / 工序尺寸 / 公差 → 切削用量 / 时间定额 → 专用夹具设计（定位、误差、夹紧力）→ 夹具结构图例 → 图样规范 / 技术要求 / 说明书 / 常见错误。

入口是 [`SKILL.md`](SKILL.md)。

## 安装 / 使用

把整个 `machining-process-fixture-design/` 目录放进客户端的 skills 目录即可（SKILL.md 必须在目录根部）：

| 客户端 | 位置 |
|---|---|
| DeepSeek Harness (DSH) | `~/.dsh/skills/machining-process-fixture-design/` |
| Antigravity | `~/.gemini/config/skills/machining-process-fixture-design/` |
| 其它支持 Agent Skills 的客户端 | 其 skills 目录，或项目级 `.agents/skills/machining-process-fixture-design/` |

触发示例：

- “用课程设计 skill，帮我做图 5-13 尾座体的机械加工工艺规程和指定工序的专用夹具。”
- “查一下铣、刨床夹具的技术要求有哪些，给出处。”
- “粗车 M60×1 端面的切削速度公式和代入值在哪页？”

Agent 读完 `SKILL.md` 后，会按任务打开 `modules/M1`–`M7`，再到 `indexes/` 查公式、表、图，并用 `extracted/` 的批次原文核对。

## 目录结构

```
SKILL.md                     # 技能入口（YAML frontmatter: name + description）
modules/
  M1_设计任务步骤与生产类型.md
  M2_零件工艺分析与工艺路线.md
  M3_加工余量工序尺寸与公差.md
  M4_切削用量与时间定额.md
  M5_专用夹具设计.md
  M6_夹具典型结构图例.md
  M7_图样规范技术要求与说明书.md
  Ch5_课程设计题目选编.md      # 图 5-1 ~ 5-26 题目库 + 参考文献
indexes/
  tables_all.json / .csv     # 60 条表记录（含跨页续表）
  formulas_all.json / .csv   # 100 条公式（含符号、单位、适用条件、页码）
  figures_all.json / .csv    # 164 个图条目（含表内示意图、工序简图）
tables_csv/                  # 60 张单表 CSV（UTF-8-SIG）
extracted/                   # B00–B25 原始批次：md + tables/formulas/figures JSON
00_目录与页码映射.md          # 原书目录 54 条 + 书页↔PDF 页↔模块↔文件
00_目录_原书目录转录.md/.json
module_index.md              # 656 个带模块标签的标题级索引
module_sources/              # 按 [M#] 标签切分、带页锚点的原文汇编
VALIDATION_REPORT.md         # 提取阶段校验报告 + 26 处「无法识别，需人工核对」清单
ASSEMBLY_REPORT.md           # 组装报告（覆盖、同号公式、疑点）
batch_plan.json              # B00–B25 的 PDF 页范围
scripts/check_batch.py       # 验收提取：--all → 25/25 OK
scripts/check_module.py      # 验收模块：M1 … Ch5 → 8/8 OK
```

## 数据与引用约定

- **规模**：B00–B25 共 26 批，覆盖 PDF 144 页（正文 130 页）；60 条表记录、100 条公式、164 个图条目、656 个带模块标签的标题。
- **出处格式**：每条具体规则 / 数值 / 公差 / 标准号后面都带 `（批次 / PDF p.N / 书 p.N）`，例如 `（B07 / PDF p.49 / 书 p.39）`。
- **公式**：`formulas_all.json` 的条目 = `formula_id + batch_id + pdf_page` 联合唯一（有同号跨页，引用时三项一起用）；含 LaTeX/plain、符号定义、单位、适用条件、页码。
- **表格**：`tables_all.json` 保留原值、上下偏差、表注、续表标记；原精度不改写。机器取值用 JSON（CSV 里表内换行用 HTML 换行表示）。
- **插图**：每条含 定位元件 / 夹紧方式 / 导向对刀件 / 夹具体与连接件 / 适用工序 / 关键标注。
- **看不清的地方**：保留原文「无法识别，需人工核对」，不许猜。全库里 26 处，清单见 `VALIDATION_REPORT.md`；`ASSEMBLY_REPORT.md` 还汇总了原书自身疑点（同号公式、原书印错等）。
- **图条目没有 modules 字段的那部分**：组装时按图号/工序/标题补入主题，源标签未改（见 ASSEMBLY_REPORT）。

## 验证

```powershell
python scripts\check_batch.py --all                          # 25/25 batches OK
python scripts\check_module.py M1 M2 M3 M4 M5 M6 M7 Ch5      # 8/8 module docs OK
```

本包内 1606 个 Markdown 相对链接已全部校验可解析。

## 声明

- 原书文字、图表、公式的著作权归原作者与出版社所有。本库是对该书的结构化学习笔记/检索层，含大量原文摘录；公开分发前请自行判断版权与合理使用范围。
- 内容来自扫描件的逐页 **视觉转录**，不是出版社官方电子版。数值可能有识别误差：重要数据请按标注的页码回查原书；带「无法识别，需人工核对」的条目不要直接用于定值。
- 教材引述的旧国标 / 行业标准按原版照录，未验证现行有效性。
