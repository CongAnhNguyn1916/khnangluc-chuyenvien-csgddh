# 数据字典（Data Dictionary）

## 数据说明

本数据集为**基于公开统计区间校准的合成数据**（非真实个体数据），生成代码开源
（`code/generate_data.py`，固定随机种子 42，完全可复现）。校准依据：

- 五域素养结构对应 DigCompEdu 2.2 五个域（信息与数据素养、沟通与协作、数字内容
  创作、数字安全、问题解决），并参照教育部《教师数字素养》教育行业标准
  (JY/T 0646—2022) 的能力域划分；
- 教师年龄/职称分布区间参照教育部《全国教育事业发展统计公报》中普通高校专任
  教师结构（助教/讲师/副教授/教授 ≈ 24%/46%/22%/8%，年龄 25–58 岁）；
- 基线素养均值（48–62 分）参照教师数字素养测评公开报告的中等区间；
- 培训项目成本区间（4000–22000 元）参照高校教师发展培训项目公开经费区间；
- **字段设计风格参考开放数据集 OULAD (https://analyse.kmi.open.ac.uk/open_dataset)**，
  采用"实体表 + 属性列"的扁平 CSV 组织方式，便于复现与扩展。

## 文件清单

| 文件 | 说明 |
|---|---|
| `teachers.csv` | N=120 名英语教师属性与五域素养基线 |
| `programs.csv` | M=24 个数字素养培训项目（成本/容量/五域增益） |
| `universities.csv` | 8 所应用型本科高校及最低保障名额 |
| `dataset_meta.json` | 预算 B、饱和尺度等全局参数 |
| `teachers_n60.csv` 等 | 效率实验用规模数据集（N=60/240/480，同法生成） |

## teachers.csv 字段

| 字段 | 类型 | 含义 | 生成区间/分布 |
|---|---|---|---|
| teacher_id | str | 教师编号 T0001–T0120 | - |
| university_id | str | 所属高校 U1–U8 | 各校 12–18 人 |
| age | int | 年龄 | 职称相关区间 25–58 |
| years_teaching | int | 教龄 | age − 入职年龄(22–25) |
| title | str | 职称 | 助教24%/讲师46%/副教授22%/教授8% |
| literacy_information_data | float | 信息与数据素养基线(0–100) | N(58, 9²)+职称/年龄修正，截断[15,95] |
| literacy_communication_collaboration | float | 沟通与协作基线 | N(62, 9²)+修正 |
| literacy_digital_content_creation | float | 数字内容创作基线 | N(50, 9²)+修正 |
| literacy_safety | float | 数字安全基线 | N(55, 9²)+修正 |
| literacy_problem_solving | float | 问题解决基线 | N(48, 9²)+修正 |

职称修正：助教+1.5 / 讲师0 / 副教授+2.5 / 教授+4.0；年龄修正：−0.22×(age−40)。

## programs.csv 字段

| 字段 | 类型 | 含义 | 生成区间 |
|---|---|---|---|
| program_id | str | 项目编号 P01–P24 | - |
| program_name | str | 项目名称 | {主域}_训练营k |
| primary_domain | str | 主培训域（五域之一） | 5/5/5/4/5 分布 |
| gain_* (5列) | float | 各域增益分 | 主域 U(9,16)，1–2 个次级域 U(1,5) |
| cost_yuan | float | 项目成本（元/人） | 2500+550×总增益+噪声，截断[4000,22000] |
| capacity | int | 项目容量（人） | U[10,25] |
| duration_hours | int | 培训学时 | ≈总增益×(2.0–3.2) |
| level | str | 难度等级 | 初级/中级/高级（按总增益） |
| provider | str | 提供方 | 校内教师发展中心/省级平台/校企基地 |

## universities.csv 字段

| 字段 | 含义 |
|---|---|
| university_id / university_name / region | 高校编号/名称/地区 |
| n_teachers | 教师数（合计=120） |
| min_quota_slots | 最低保障名额（=教师数，即每教师至少 1 个项目） |

## dataset_meta.json

| 参数 | 值 | 含义 |
|---|---|---|
| budget_yuan | 1,850,000 | 总预算 B（≈"人均2项目"全配成本的65%） |
| saturation_scale | 20.0 | 素养增益边际递减饱和尺度 S |
| min/max_projects_per_teacher | 1 / 3 | 每教师项目数上下限 |

## 编码说明

算法侧采用随机键（random-key）实数编码：基因 p_ij∈[0,1] 为匹配优先级，解码时
每名教师按优先级取前 k_i 个项目（k_i=clip(#{p_ij>0.5},1,3)），再由修复算子保证
下述全部约束（详见 code/problem.py 与 code/README.md）。

## 目标与约束定义（见 code/problem.py）

- f1 = − mean_i Σ_d (100−L_id)·(1−exp(−raw_id/S))（最大化素养期望增益，边际递减）
- f2 = Σ x_ij·cost_j / 10⁴（总成本，万元）
- f3 = Gini(gain_1..gain_N)（增益不均衡）
- 约束：总成本≤B；每教师 1–3 项目；项目容量；每校最低名额（由每教师下限自动满足）。
