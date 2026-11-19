# 第 6 章与 OpenBench 仓库当前版本的核对报告

> **2026-11-04 更新：** 本文为历史审查记录。手册已改按 OpenBench 3.1.1 稳定版核对；该版不接受 `uncertainty` 顶层块，历史记录中的 b11 九块口径不适用于现行稳定版。以当前正文与附录为准。

> **已被 b11 修订取代（2026-08）：** 本报告对应 3.0.0b10。书中 `\OpenBenchVersion` 已更新为 3.0.0b11，且 `uncertainty` 顶层块已在 b11 开放（九块口径生效）；A1（uncertainty 块会报错）、C9（版本号更新到 b10）等版本相关结论不再有效。当前状态以 `CoLM.preamble.tex` 和最新编译 PDF 为准。

核对日期：2026-08-12
仓库：`github.com/zhongwangwei/OpenBench`，main 分支 `804de31`（2026-08-11），`__version__ = 3.0.0b10`
书中标注版本：`\OpenBenchVersion` = **3.0.0b8**（`CoLM.preamble.tex:18`）

核对范围：第 6 章正文，以及附录 A（安装与配置指南）、附录 B（openbench.yaml 完整配置模板）、附录 F（扩展 OpenBench 的方法与技巧）。按你的要求，**不确定性分析一节（§6.7.1）未纳入核对**。

结论：**大部分描述仍然准确**（详见末尾"已核对无误"清单），但有 13 处需要更新，其中 2 处会让读者按书操作直接失败。

---

## 甲级：读者照做会失败

### A1. 附录 B 的模板含 `uncertainty:` 顶层块，会让配置加载直接报错

| | |
|---|---|
| 书 | 附录 B 第 63–69 行模板中有完整 `uncertainty:` 块；第 84 行还指导"可将 `uncertainty.enabled` 设为 `false`，不必删除其余参数"；附录 A 第 157 行检查清单第 9 条同 |
| 仓库 | `src/openbench/config/loader.py:67-77` 的 `_TOP_LEVEL_KEYS` 只有 project、evaluation、reference、simulation、metrics、scores、comparison、statistics、options（`options` 是 `project` 的旧别名，会被自动迁移）。`loader.py:736` 一进 `_build_config` 就调用 `_reject_unknown_keys(raw, _TOP_LEVEL_KEYS)`，遇到 `uncertainty` 抛 `ConfigError: Unknown configuration key 'uncertainty'.` 全仓库无 `n_resamples`/`confidence_level`/`block_length` 的实现 |
| 影响 | 附录 B 的模板是给读者**直接复制运行**的，保留这个块会让最小骨架 100% 加载失败 |

你说不确定性那部分暂时不描述，所以第 6 章 §6.7.1 我没动。但**附录 B 的模板是可执行物**，性质不同。三个可选做法：

1. 把 `uncertainty:` 块整段注释掉，加一行"该顶层块在 3.0.0b10 尚未开放，待发布后取消注释"；
2. 直接删除，等功能发布再加回；
3. 保留但在附录 B 开头声明"模板按下一个发行版编写，当前版本需删去 `uncertainty` 块"。

我倾向 1（读者能跑通，同时保留你已经写好的字段设计）。**需要你定夺。**

### A2. `Portrait Plot` 不是有效名称，当前只有 `Portrait_Plot_seasonal`

| | |
|---|---|
| 书 | 第 6 章第 173 行"决定是否生成 Taylor 图、Target 图、HeatMap、Ridgeline Plot、**Portrait Plot** 等"；第 420 行"先确认现有 HeatMap、Taylor、Target、Ridgeline 或 **Portrait** 图不能回答问题"；附录 C 第 144 行同 |
| 仓库 | 合法 `comparison.items` 取自 `src/openbench/data/fignml/figlib.yaml`，第 15 行是 `Portrait_Plot_seasonal_source`，**无裸 `Portrait_Plot`**。`src/openbench/cli/check.py:94-99` 的 `_validate_names` 用 `name not in valid` 判断，**大小写与下划线完全敏感**。`init_cmd.py:35` 的 `COMPARISON_OPTIONS` 也是 `Portrait_Plot_seasonal` |
| 建议 | 正文改写为 `Portrait_Plot_seasonal`，并说明它按季节分面，不是通用 Portrait 图 |

---

## 乙级：事实已变，会误导判断

### B1. `run_manifest.json` 现在是平台自动产物，书里三处明确否认

| | |
|---|---|
| 书 | 第 38 行"该补充归档不应误解为当前版本自动生成的固定文件"；第 299 行"当前版本并不保证自动生成固定路径的来源与处理过程记录清单"；第 316 行表格"不将推荐文件误写为平台自动产物" |
| 仓库 | `src/openbench/runner/orchestration.py:24-68` 的 `_write_run_manifest()` 每次 run 都写出 `output/<project_name>/run_manifest.json`，含 `schema_version`、`generated_at`、`canonical_config`（完整解析后配置）、`resolved_runtime`，以及每个任务的 `variable/simulation/reference/cache_key/config_hash/hash_payload`。调用点 `orchestration.py:180`，写失败只记 warning 不中断 |
| 建议 | 改成："平台每次运行会自动生成 `output/<project_name>/run_manifest.json`，记录解析后配置快照与每个评估任务的缓存键、配置哈希及哈希证据。但它不含原始数据 DOI、模式版本、外部处理步骤和输入校验值，项目仍需在其之外补充完整来源链。"并把 `run_manifest.json` 列入归档必存项 |

这条比较关键——原来的表述是"平台不给，你得自己做"，现在应该是"平台给了一半，你补另一半"。

### B2. `Overall_Score` 的组分和权重是硬编码的，不由 `scores` 列表决定

| | |
|---|---|
| 书 | 第 189 行表格"Overall Score 由哪些 score 组成，是否存在重复惩罚"——暗示可配 |
| 仓库 | `src/openbench/core/scores.py:200-236`，`Overall_Score` 内部固定调用 nBiasScore/nRMSEScore/nPhaseScore/nIavScore/nSpatialScore，权重固定 **1.0 / 2.0 / 1.0 / 1.0 / 1.0**，按逐格点有效分量归一化。配置里的 `scores` 列表只决定哪些分量**另外单独输出成文件**（`config/adapter.py:722-725`），不影响综合分构成 |
| 建议 | 改为事实描述：当前版本组分与权重固定为 nBiasScore:1、nRMSEScore:2、nPhaseScore:1、nIavScore:1、nSpatialScore:1，`scores` 列表不改变权重，只决定哪些分量单独落盘；需要其他权重必须改 `core/scores.py` |

这比现在的"检查由哪些 score 组成"更可执行，也正好呼应第 4 章反复强调的"综合评分的权重是设计选择"。

### B3. `project.timezone` 当前未接入时间处理

| | |
|---|---|
| 书 | 附录 B 第 16 行模板里 `timezone: 0`，无任何说明 |
| 仓库 | 该值只被搬运不被消费——`config/adapter.py:711` 转成 `compare_tzone`，`runner/hashing.py:376`、`runner/context.py:18` 把它纳入缓存哈希键，但时间处理模块里没有任何时区平移消费者。仓库自己的 `CHANGELOG.md:130` 写明"`timezone` flagged as not-yet-implemented" |
| 建议 | 模板里加注释："当前版本未实现时区平移，仅参与缓存签名；跨时区站点数据需在数据准备阶段自行对齐" |

这条对站点通量评估影响很大——读者可能以为设了 `timezone` 平台就会替他对齐。

### B4. 注册表落盘在 `~/.openbench/`（可用 `OPENBENCH_HOME` 重定向），书里完全没写

| | |
|---|---|
| 书 | 第 6 章 §Reference Registry 与 Model Profiles（144–169 行）与附录 C 相应节只讲命令，从不说注册结果写到哪里；归档清单也没有注册表 overlay |
| 仓库 | `config/user_settings.py:13-28`：`USER_CONFIG_DIR_NAME = ".openbench"`，`resolve_home_dir()` 优先读环境变量 `OPENBENCH_HOME`。`data/registry/manager.py:73-104`：写入 `~/.openbench/models/model_catalog.yaml` 和 `~/.openbench/references/`。另有 `registry diff`（比较用户 overlay 与内置目录）和 `registry prune`，`cli/main.py:64-70` 每次启动都做 overlay 审计提示 |
| 建议 | 两处注册章节各加一句落盘位置和 `OPENBENCH_HOME` 用法（集群上参照数据根只读时必用）；归档清单加"`~/.openbench/` 快照或 `openbench registry diff` 输出"——否则"参照数据名称来自 registry"这条验收项换机器后不可复现，因为同名条目可能被本地 overlay 改写 |

---

## 丙级：补全与订正

### C1. `scores` 清单漏了 4 个已注册评分，其中 3 个正是 Overall Score 的分量

书（第 85 行、附录 B 58–61 行）只列 `nBiasScore`、`nRMSEScore`、`Overall_Score`。仓库 `core/scores.py` 实际注册 8 个：`index_agreement`、`nBiasScore`、`nRMSEScore`、`nPhaseScore`、`nIavScore`、`nSpatialScore`、`Overall_Score`、`nSeasonalityScore`。

建议模板补上 `nPhaseScore`、`nIavScore`、`nSpatialScore`——否则读者按 B2 的要求去核对 Overall Score 的分量时拿不到分量表。

### C2. MFM 的三个分量本身就是可配置指标，书里没说

`core/metrics.py` 里 `MFM_omega`（:859 精确性/相位）、`MFM_varphi`（:930 变异性/SUSE）、`MFM_eta`（:1022 分布相似性/PHI）与 `MFM`（:1084）并列注册。建议在第 175 行或附录 B 加一句：直接把这三个名字列进 `metrics` 即可得到分量表，不必另写脚本。这与第 4 章图 4.4 的分量诊断直接对应。

### C3. `_provenance` 字段列举漏了 `data_groupby`，也没说三档置信度

书第 301 行列了"时间分辨率、空间分辨率、数据类型、时区和覆盖年份"五项。仓库 `config/provenance.py:5` 是 6 项，多一个 `data_groupby`（文件分组方式，直接影响能否正确读到数据）。来源标记分三档（`config/resolver.py:269-271`）：`profile|existing|nc`（高）、`scan`（中，目录结构推断）、`default`（低，未确认默认值），只有低档会在 `check` 报警，开 `strict_reference` 后升为错误。

### C4. 附录 B 模板缺几个当前有效且重要的 `project` 字段

模板有 15 项，`loader.py:78-103` 的 `_PROJECT_KEYS` 有 25 项。缺的里面两组值得补：

- `strict_reference`（默认 `False`）：把参照数据低置信度 provenance 从警告升级为错误，正对应 C3
- `IGBP_groupby` / `PFT_groupby` / `climate_zone_groupby`：正是第 191 行"排名是否随区域、季节、土地覆盖或流域分组改变"这条检查项的落地开关

另缺 `min_year_threshold`、`io`、`dask`、`debug_mode`、`only_drawing`、`force`。建议至少补前五个，并在附录 A 检查清单加一条"论文级评估建议开 `strict_reference: true`"。

### C5. 输出目录结构和 `--dump-config` 落点书里没给具体路径

仓库 `runner/orchestration.py:138-139` 创建的子目录：`data/`、`metrics/`、`scores/`、`figures/`、`comparisons/`、`reports/`、`scratch/`、`tmp/`，加 `run.log`、`run_manifest.json`、`.openbench_cache.json`。`--dump-config` 写到 `output/<project_name>/debug/`，固定 5 个文件：`runner_config.yaml`、`main_nl.yaml`、`ref_nml.yaml`、`sim_nml.yaml`、`fig_nml.yaml`。

建议补一棵目录树。归档章节要求保存"`--dump-config` 输出"，不给文件名读者无法执行。

### C6. 附录 A 目录示例里的 `FLUXCOM/` 不是当前 registry 名

`reference_catalog.yaml` 里有 `FLUXCOM_LowRes`（:1063）、`FLUXCOM-X-BASE_LowRes`（:974）、`FLUXCOM-X-BASE_MidRes`（:1021），**没有**裸 `FLUXCOM`。而这段示例的用意恰恰是教读者"优先使用 registry 名称"。改成 `FLUXCOM_LowRes/`。

### C7. 附录 A 项目布局里的 `logs/` 目录 OpenBench 不生成

日志固定写到 `output/<project_name>/run.log`（`cli/run.py:364-367`），仓库没有在项目根创建 `logs/` 的代码。删掉，或注明是用户自建的作业脚本日志目录。

### C8. CLI 子命令清单漏了 `migrate` 和 `version`

书第 101 行列了 `ref`、`sim`、`model`、`registry`、`cache`、`gui`。`cli/main.py:16-27` 的 `COMMAND_MAP` 还有 `migrate`（旧配置迁移）和 `version`。`migrate` 对从旧版本升级的读者有用，值得提一句。

### C9. 版本号需要从 3.0.0b8 更新到 3.0.0b10

`CoLM.preamble.tex:18` 的 `\OpenBenchVersion` 改为 `3.0.0b10`。这个宏被第 6 章、第 7 章和附录 A/B/C/E/F 共 8 处引用，改一处即可全书同步。

b9 与 b10 的变化（`CHANGELOG.md`）：站点 fulllist 改存到 `OPENBENCH_HOME`（对应 B4）；扩充了内置 model/reference 元数据；非 Streamflow 站点参照不再误入 CaMA 专用的 `station_matching` 引擎；`legacy_processors.py` 更名为 `runtime_info.py`。这些都不影响正文既有描述，只需改版本号。

---

## 已核对无误（不展开）

- **安装与依赖**（附录 A）：Python `>=3.10`、`pip install colm-openbench`、可选组 `[gui]`/`[remote]`/`[report]`/`[all]`/`[dev]`、基础安装已含统计与绘图、conda-forge 尚未发布故推荐 mamba 装底层依赖再 pip——全部与 `pyproject.toml:66-142`、`README.md:129-158` 一致
- **CLI 命令与选项**：`ref list/show/path/scan/register/register-profile/generate-station-list`、`model list/show/status/validate/register`、`sim scan`、`cache status|clear --regrid` 的全部拼写与参数一致；附录 C 的 `model register` 示例与 `model.py:558-570` 的 docstring 逐字相同
- **`openbench run` 的四个选项**：`--force`、`--cores`、`--comparison-only`、`--dump-config` 均有效（另有书未提的 `--dry-run`、`--variable`、`--output-dir`，以及标注未实现的 `--remote`）
- **registry 条目名**：`GLEAM_v4.2a_LowRes`、`ET_Xu_etal_2025_LowRes` 存在于 `reference_catalog.yaml`（共 126 条）；`CoLM2024`、`CLM5`、`NoahMP5`、`VIC5` 存在于 `model_catalog.yaml`（共 28 条）
- **statistics 方法**：`Mann_Kendall_Trend_Test`、`Correlation`、`Three_Cornered_Hat`、`Hellinger_Distance`、`Functional_Response` 全在 `figlib.yaml` 的 `statistic_nml` 段
- **配置模板其余字段**：`simulation._defaults`、`data_groupby: Month`、`weight: area`、`regrid_backend: openbench_conservative`、`time_alignment: intersection`、`!include`、多参照/多模式写法，以及 metrics/scores 已列名称的大小写，全部通过 loader 校验
- **缓存与断点续算**：`.openbench_cache.json` 位置、按"配置 + 算法版本 + 输入文件签名"判定复用、重网格权重跨运行复用，与 `runner/cache.py:101`、`hashing.py:341-443` 一致
- **GUI 与集群**：`pip install "colm-openbench[gui]"` + `openbench gui`、`[remote]` 用于 GUI 内 SSH 远程运行、CLI `--remote` 未实现、集群推荐直接装 OpenBench 跑作业脚本——与 `cli/gui.py`、`gui/remote_runner.py`、`remote/` 一致
- **四阶段流水线**（Preprocess/Evaluate/Compare/Report）与 `project.unified_mask`：均有效
- **附录 F 代码扩展入口**：`core/metrics.py`、`core/scores.py`、`core/statistics/stat_*.py`、`visualization/Fig_*.py`、`data/custom/` 路径全部存在且职责相符

---

## 建议的处理顺序

1. **A1、A2** 先改——这两条让读者按书操作直接失败。A1 需要你先定夺处理方式。
2. **C9** 版本号，一行。
3. **B1、B2** 是事实已变、会误导判断的，改动量各约一段。
4. **B3、B4、C1–C8** 是补全，可一次做完。
