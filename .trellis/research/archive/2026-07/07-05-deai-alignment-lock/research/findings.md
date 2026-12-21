# deai_check 三副本对齐锁 — 研究结论（2026-07-06）

探针脚本：`probe_alignment.py`（成员哈希总表）、`probe_diffs.py` / `probe_classify.py`（diff 与逻辑哈希）、输出存 `probe_classify_out.txt`。

## PRD 分歧判定结论

### burstiness.opening_token_count（EN=2 / zh=4 / typst=8）→ **有意分歧，登记不对齐**

不只是默认值不同，`opening_key` 实现本身按语言分叉：

- EN：`re.findall(r"[A-Za-z][A-Za-z'-]*", first_text)` 取前 **2 个英文词 token**；
- zh：`para[0][1][:4]` 取前 **4 个字符**（中文无空格分词，4 字 ≈ 2 词）；
- typst：`para[0][1].strip()[:8].lower()` 取前 **8 个字符**（双语 EN+CJK，8 字符 ≈ 2 英文词）。

单位不同（词 vs 字符），数值差正好等价灵敏度，是自洽设计。锁法：pin 三侧现值 + 注释，改动即红需重新判定。

### presents 时态信号（SH-1）→ 三副本一致 ✅

- DEFAULT 层：`DEFAULT_THRESHOLDS["tense"]` 三副本 repr 哈希完全一致（含 `\bpresents\b`，无 `presents?`）；
- YAML 层：三份 thresholds YAML 均含 `"\\bpresents\\b"`，grep 无 `presents?` 残留。
- 锁法：tense 子键进严格对齐表 + 专项回归测试扫 DEFAULT 与 YAML 两层。

### typst `_typst_ref_kw_re` / zh `_english_abstract_range` 系 → 有意分歧，登记为副本特化守卫

## 共享面分类（锁定依据）

**严格源码哈希一致（strict lock）**：
- 三副本：`_TIER_FACTORS`、`Checker._check_throat_clearing`、`Checker.calculate_density_score`、阈值子键 `overclaim`/`punctuation`/`sentence_length`/`tense`
- en+typst（zh 仅中文 docstring 差异）：`_apply_tier`、`TENSE_SECTIONS`（zh 无此常量，走摘要区域门控）、`Checker._dim_tag`、`Checker._find_pattern_in_section`、`Checker._tense_false_positive`、`Checker.analyze_document`、`Checker.generate_suggestions_json`

**逻辑哈希一致（AST 去 docstring，logic lock，把 zh 也锁进来）**：
`_apply_tier`、`Checker._check_overclaim`、`Checker._iter_section_paragraphs`、`Checker._iter_visible_lines`、`Checker._tense_false_positive`、`Checker._dim_tag` —— 六项三副本逻辑完全一致，差异全在 zh 的中文 docstring。

**结构不变量（关系锁，已核实今天全部成立）**：
- `DIMENSION_MAP`：共享键维度归属一致；en ⊆ zh、en ⊆ typst；zh == typst（zh/typst 多出 CJK 信号类别 command_template_opening/filler_connector/parallel_structure/vague_comparative）
- `TEACHING_NOTES`：三副本键集相同（D1–D5），文案按语言分叉
- `term_thresholds`：typst = EN 全量 ∪ zh 精选子集，共享词条配置逐项相等
- `throat_clearing`：en ⊆ typst；typst 的 CJK 增量 ⊆ zh
- `THRESHOLDS_FILENAME` 与 YAML 路径：en/zh=`references/deai/tone-thresholds.yaml`，typst=`references/AI_TONE_THRESHOLDS.yaml`（有意的目录布局分歧）；锁常量↔实际文件存在性

**有意分歧不锁（语言/语法驱动，登记于测试 docstring）**：
`_check_burstiness`、`_check_low_information_density`（typst 加 AI_FILLER_CONNECTORS + CJK 长度守卫）、`_check_punctuation`（CJK ——/！）、`_check_sentence_length_variance`（CJK 句读 + 语言中立计数）、`_check_tense`（typst @ref 守卫 / zh 摘要门控）、`_check_term_threshold`、`_get_instruction`（typst 超集）、`_is_false_positive`（typst 加中文否定/比较模式）、`check_section`（各自 checker 阵容）、`generate_report`（报告语言）、`_load_thresholds`（路径+提示差异）、`main`（各自 CLI）、副本特有方法（zh：_check_parallel_sentences/_english_abstract_range/_region_is_english/_loc/_span_to_lines；typst：_check_parallel_openings）
