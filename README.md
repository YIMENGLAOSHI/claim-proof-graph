# claim-proof-graph — 主张—证明双向可追图谱（research-os S9 · 编号 20）

> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

> 来源猜想：**C-003 主张—证明双向可追图谱**（research-os 登记册）·
> 上游：TOE-SYLVA `DEVELOPMENT_DIRECTIONS.md` 候选 2「papers↔Lean 血缘图谱」与方向五「命题—意图对齐」
> 状态：`RUNNING`（零硬件）· 2026-12-23
> 纪律：不申请专利、不持权益；覆盖率先样本级检验，不外推。

## 一句话

把「论文里说的主张」和「Lean/证明模块里证过的命题」绑成**双向可追的血缘图**：
主张→证明（是否被支撑）、证明→主张（支撑了谁），并用覆盖率机判 C-003 的 >80% / <50% 边界。

## C-003 检验口径（预注册）

| 项 | 阈值 | 结果含义 |
|---|---|---|
| 绑定覆盖率 | **> 80%** | 陈述成立（可做审计工具） |
| 绑定覆盖率 | **< 50%** | 证伪（静态解析不够用） |
| 主张边界可定位 | 必须可稳定定位 | 否则按 falsifier 判失败 |
| 50%–80% 区间 | `INCONCLUSIVE` | 不得宣称成立 |

覆盖率定义：`有有效证明指针的主张数 ÷ 台账主张总数`。
有效指针：目标节点存在且 `status ∈ {PROVED, PARTIAL}`。

## 一键复现

```bash
python tools/build_graph.py --nodes data/nodes_sample.csv --edges data/edges_sample.csv --out data/graph.json
python tools/validate_graph.py --nodes data/nodes_sample.csv --edges data/edges_sample.csv
python tools/export_mermaid.py --nodes data/nodes_sample.csv --edges data/edges_sample.csv --out docs/graph.mmd
python -m unittest discover tests
```

## 图模型（schema v0.1）

**节点**（`nodes.csv`）：

| 字段 | 含义 |
|---|---|
| id | 稳定标识（CLAIM-xxx / PROOF-xxx / AXIOM-xxx） |
| kind | claim / proof / axiom / definition |
| title | 标题 |
| source | 出处（文件或章节） |
| status | CLAIM / PROVED / PARTIAL / REFUTED / STALE / UNKNOWN |

**边**（`edges.csv`）：

| 字段 | 含义 |
|---|---|
| src / dst | 节点 id |
| rel | SUPPORTS（证明→主张）/ DERIVES_FROM（主张→证明）/ DEPENDS_ON / REFUTES |
| strength | hard / soft / conjecture |

双向可追：`SUPPORTS` 与 `DERIVES_FROM` 成对登记；校验器检查成对一致性。

## 目录

- `tools/build_graph.py` — 台账 → 图 JSON + 统计
- `tools/validate_graph.py` — 覆盖率 + 双向一致性 + 负对照（C-003 判定）
- `tools/export_mermaid.py` — 导出 mermaid 可视化
- `data/nodes_sample.csv` / `data/edges_sample.csv` — 样例血缘（TOE + FTS 真实主张混编）
- `docs/方法.md` / `docs/RESULTS.md`
- `tests/` — 单元测试（含悬空指针与单向边负对照）

## 边界

- 样例图 ~20 节点，是**结构验证**不是全库血缘；全库需静态解析器扫 TOE `.lean`/`.md`。
- 覆盖率数字限样本；C-003 全库判定仍 OPEN。
- 「SUPPORTED」指主张被证明模块支撑，不指物理主张为真。
