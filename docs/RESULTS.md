# RESULTS — 样本级主张—证明血缘（2026-12-23）

> 数据：`data/nodes_sample.csv`（27 节点）+ `data/edges_sample.csv`（26 边）。
> 复现：`python tools/validate_graph.py --nodes data/nodes_sample.csv --edges data/edges_sample.csv`

## 1. C-003 样本级判定

| 项 | 结果 |
|---|---|
| 主张数 | 15 |
| 有效绑定 | 13 |
| **覆盖率** | **0.8667** |
| 阈值 | >0.80 → SUPPORTED；<0.50 → REFUTED |
| **判定** | **SUPPORTED（样本级）** |
| 主张边界可定位 | 是（CLAIM- 前缀稳定标识） |
| 悬空指针 | 0 |
| 单向边警告 | 1（CLAIM-001→PROOF-002 缺反向配对，刻意保留为告警样例） |

## 2. 样例血缘来源

- 流动拓扑存储：CLAIM-001~005 ↔ PROOF-001~003（C-9c/C-9b/C-7，含 REFUTES）
- axiom-debt-dashboard：CLAIM-006 ↔ PROOF-004（C-002 样本 SUPPORTED）
- TOE-SYLVA：CLAIM-008/009/010（137 占位 / 口径废止 / 批量平凡定理）
- 跨项目审计：eVTOL / 绿氢 / 低轨 / hopto / cavewire 的证伪主张全部双向登记

## 3. 机制验证点

1. **双向可追**：SUPPORTS/REFUTES 与 DERIVES_FROM 成对；单向边被 warning 捕获（非静默）。
2. **REFUTES 也是绑定**：被证伪主张（CLAIM-004/005/011/012/014/015）有硬证明指针，覆盖率不奖励“存活主张”。
3. **conjecture 边不计入绑定**：AXIOM-001 →CLAIM-008（DEPENDS_ON, conjecture）不撑覆盖率——137 不得当推导结果的边界在图里是结构性的。
4. **负对照三件**：悬空指针（returncode 2）、单向边（warning）、低覆盖率（REFUTED）均有测试锁死。

## 4. 局限

- 样本 15 条主张是**结构验证**，不是 TOE 全库血缘；全库需静态解析 `.lean`/`.md`。
- 覆盖率 86.67% 限样本；C-003 全库判定仍 OPEN。
- 「绑定」只表示有证明指针，不表示物理主张为真（真值由各项目判定书管）。

## 5. 下一步

- 静态解析器：扫 TOE papers/与 Lean 模块，批量生成节点/边；
- 与 axiom-debt-dashboard 对接：清偿动作（A-xxx CLEARED）自动产生 PROOF 节点；
- C-003 回写 research-os：`sample-level SUPPORTED`。
