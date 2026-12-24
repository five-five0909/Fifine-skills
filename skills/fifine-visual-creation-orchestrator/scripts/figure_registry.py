#!/usr/bin/env python3
import argparse
import json
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

REGISTRY_PATH = Path(__file__).resolve().parent.parent / "references" / "figure-registry.json"
ROUTES = {"nature-figure", "academic-figure-skill", "scientific-figure-making", "tech-diagrams", "cad-mechanism-figure"}  # modules/ 下的模块名
BACKENDS = {"r", "r-complexheatmap", "python", "graphviz-svg", "cad-ezdxf", "either", "not_applicable"}
STYLES = {"ACCESSIBLE", "NMI_PASTEL", "NATURE_CLASSIC", "CNS_RESTRAINED", "NATURE_IMAGING", "NATURE_MATERIAL", "NATURE_CLINICAL", "NATURE_GENOMICS", "NATURE_SYSTEMS"}
REQUIRED_FIELDS = {"id", "category_id", "name", "aliases", "scientific_questions", "evidence_roles", "data_requirements", "statistical_requirements", "best_when", "avoid_when", "required_encodings", "panel_roles", "recommended_backend", "fallback_backend", "default_spec_owner", "style_profiles", "integrity_checks", "output_formats", "related_figure_ids"}


# 请求 available_data 的键 -> registry data_requirements 的布尔字段
DATA_KEYS = {
    "probabilities": "probabilities", "labels": "labels", "embeddings": "embeddings", "gradients": "gradients",
    "images": "images", "timestamps": "timestamps", "pairing_ids": "pairing_required", "seeds_or_folds": "seeds_or_folds",
}
REQUEST_FIELDS = {
    "scientific_question": "必填，非空字符串",
    "evidence_roles": "可选，字符串数组",
    "available_data": "可选，对象，值只能是 true/false，不确定的键不要写",
    "target_venue": "可选，字符串",
}

# 术语归一表：每行“规范词: 变体”，变体用空格分隔，变体内的 _ 匹配空格、连字符或直接相连。
# 图名、别名、说明和问题都用它归一，所以中英文互通；具体图名的叫法写在 registry 的 aliases 里，不写在这里。
GLOSSARY = """
ablation: 消融实验 消融 去掉 删除 移除 ablate ablated removing
module: 模块 组件 component
hyperparameter: 超参数 超参 hyper_parameter
parameter: 参数量 参数
sensitivity: 敏感性 敏感度 灵敏度 sensitive
baseline: 基线 基准模型 优于 更高 更好 更优 更强 超过 胜过 模型对比 模型比较 方法对比 方法比较 算法对比 算法比较 性能对比 性能比较 sota state_of_the_art outperform outperformed better superior model_comparison method_comparison performance_comparison
benchmark: 基准测试 基准 评测 主实验
rank: 排名 排行 排序 ranking ranked
compare: 比较 对比 相比 对照 comparison compared comparing
significance: 统计显著性 显著性 显著 假设检验 significant
confidence interval: 置信区间 confidence_band
confidence: 置信度 confident
interval: 区间
seed: 随机种子 种子
training: 训练 train trained
convergence: 收敛 converge converged converging
validation: 验证
test: 测试
overfitting: 过拟合 overfit
generalization: 泛化 generalize
learning rate: 学习率
gradient: 梯度
loss: 损失函数 损失
landscape: 地形
trajectory: 轨迹 路径 trace
optimizer: 优化器 优化算法
throughput: 吞吐量 吞吐率 吞吐
latency: 延迟 时延 延时 响应时间 耗时
memory: 显存占用 显存 内存 vram
concurrency: 并发数 并发 concurrent
batch: 批大小 批量大小 批次 batch_size
length: 长度
sequence: 序列
long: 长程
long context: 长上下文 长文本
long sequence: 长序列
longtail: 长尾 long_tail long_tailed
context: 上下文
scaling law: 缩放定律 规模定律 扩展定律 幂律 power_law
scaling: 扩展性 可扩展性 扩展效率 scalability
speedup: 加速比 加速 speed_up
tradeoff: 权衡 折中 折衷 取舍 trade_off
pareto: 帕累托
cost: 成本 代价
energy: 能量消耗 能耗 功耗 能量
speed: 速度
flops: 计算量
distribution: 分布情况 分布
histogram: 直方图
density: 概率密度 密度
scatter: 散点图 散点
bar: 柱状图 柱形图 条形图
curve: 曲线图 曲线 折线图 折线 line_chart line_plot
heatmap: 热力图 热图 heat_map
matrix: 矩阵图 矩阵 matrices
box: 箱线图 箱线 箱形图 箱型图 盒须图 boxplot
violin: 小提琴图 小提琴 violinplot
pipeline diagram: 流程图 flowchart flow_chart
pipeline: 流程 流水线 管线 workflow
timeline: 时间线 时间轴
diagram: 示意图 框图 图解 schematic
architecture: 架构图 架构 框架图 框架 网络结构 模型结构 framework
overall: 整体 总体 overview
encoder: 编码器
decoder: 解码器
cross attention: 交叉注意力 跨注意力
attention: 自注意力 注意力 self_attention
multiscale: 多尺度 multi_scale
feature map: 特征图
feature: 特征
saliency map: 显著图 显著性图
gradcam: grad_cam
importance: 重要性 重要程度 important matter
attribution: 归因 贡献度 贡献 contribution contribute
interpretability: 可解释性 可解释 解释 explanation explain explainability interpretable
counterfactual: 反事实
partial dependence: 部分依赖 偏依赖 pdp
embedding: 嵌入 表征空间 表征 表示学习 降维 representation dimensionality_reduction
pca: 主成分分析 主成分
tsne: t_sne
qq: q_q
cluster: 聚类 clustering
similarity: 相似度 相似性 相似 similar
layer: 各层 逐层 不同层 多层 层级 layerwise layer_wise
probing: 探针 可解码性 probe
neuron: 神经元
activation: 激活值 激活
patching: 修补 打补丁
calibration: 校准 calibrated calibrate
reliability: 可靠性图 可靠性 reliable
uncertainty: 不确定性 不确定度 uncertain
robustness: 鲁棒性 鲁棒 稳健性 稳健 robust
ood: 分布外 分布内外 out_of_distribution
perturbation: 扰动 腐蚀 corruption corrupted perturbed
severity: 强度 严重程度
attack: 对抗攻击 攻击 对抗 adversarial
jailbreak: 越狱 jailbreaking
subgroup: 子群 群体 亚组
fairness: 公平性 公平 偏见 bias
classification: 分类器 分类 classifier classify
confusion: 混淆 confused confuse 误分类 misclassification misclassified
class: 类别
imbalance: 类别不平衡 不平衡 不均衡 imbalanced
threshold: 阈值
precision: 精确率 查准率
recall: 召回率 召回 查全率
roc: auroc roc_auc 受试者工作特征
precision recall curve: pr_curve pr曲线 pr_曲线 auprc
accuracy: 准确率 正确率 精度 accurate
error: 误差 错误 mistake
residual: 残差
regression: 回归
truth: 真实值 真值 ground_truth
prediction: 预测值 预测结果 预测 predicted predict predicting
timeseries: 时间序列 时序 time_series
forecast: 时间序列预测 时序预测 预测序列 forecasting forecasted
horizon: 预测步长
decomposition: 分解 decompose
coverage: 覆盖率 覆盖
conformal: 共形 保形
autocorrelation: 自相关 acf pacf
spectral: 光谱 频谱 spectrum spectra
frequency: 频率
spectrogram: 时频图 时频 声谱图 语谱图
dataset: 数据集
split: 划分
distribution shift: 分布偏移 分布漂移 covariate_shift
shift: 偏移 漂移 drift
missing: 缺失值 缺失 missingness
label: 标签 标注
noise: 噪声 噪音 noisy
augmentation: 数据增强 增强 augmented
sample: 样本
qualitative: 定性
detection: 目标检测 检测 detector detect
bounding box: 边界框 检测框 bbox
segmentation: 分割 segment
mask: 掩码 掩膜
image: 图像 图片
reconstruction: 重建 reconstruct
latent: 潜在空间 潜空间 隐空间 latent_space
interpolation: 插值
diffusion: 扩散模型 扩散 diffusion_model
denoising: 去噪 denoise
crossmodal: 跨模态 图文 cross_modal
multimodal: 多模态 multi_modal
llm: 大语言模型 大模型 语言模型 large_language_model language_model
hallucination: 幻觉 hallucinate hallucinated
factuality: 事实性 事实 factual
refusal: 拒答 拒绝回答 refuse
preference: 偏好
win rate: 胜率 winrate
human: 人工 人类
judge: 裁判 自动评估
agreement: 一致性 一致 consistency
prompt: 提示词 提示
temperature: 温度
fewshot: 少样本 小样本 few_shot
needle haystack: 大海捞针 needle_in_a_haystack niah
position: 位置
atk: top_k
retrieval: 检索 retrieve retriever retrieved
rerank: 重排序 重排 reranking reranker
generation: 生成 generated generate
chunk: 分块 切块 切片 chunking
overlap: 重叠
citation: 引用 引文 cite
grounding: 溯源 grounded
agent: 智能体
tool: 工具
swimlane: 泳道图 泳道
decision: 决策 decide decides deciding
budget: 预算
step: 步数 步骤
gpu: 显卡
profiling: 性能剖析 性能分析 剖析 profile profiler
flame graph: 火焰图
tail latency: 尾延迟 尾时延
percentile: 分位数 百分位
utilization: 利用率 占用率 utilisation
resource: 资源
recovery: 恢复 recover
fault: 故障 failure
request: 请求
waterfall: 瀑布图 瀑布
ab: a_b测试 a_b实验 a_b_test a_b 线上实验
online: 在线 线上
inference: 推理
deployment: 部署 deploy
bottleneck: 瓶颈
interaction: 交互作用 交互效应 交互 相互影响
factor: 因素 因子
graph gnn: 图神经网络 graph_neural_network
node: 节点
topology: 拓扑结构 拓扑
datasize: 训练数据量 数据量 样本量 data_size dataset_size
model size: 模型规模 模型大小 模型越大 参数规模 larger_model bigger_model
time: 时间
model: 模型
performance: 性能 效果 表现
data: 数据
method: 方法 算法 algorithm approach
result: 结果
task: 任务
metric: 指标 score
experiment: 实验
analysis: 分析 analyze analyse
change: 变化 改变
effect: 影响 affect impact influence
different: 不同
relation: 关系 relationship
"""
# 泛词降权且不能单独构成命中；图形词只有在问题没有其他实词时才能单独构成命中。
WEAK = set("model performance data method result task metric experiment analysis change effect different relation compare accuracy time value number type".split())
FORMS = set("curve bar heatmap matrix map diagram scatter distribution histogram density timeline grid".split())
STOP_EN = set("""a an the of for to in on at by with without from into over under between across among per via and or not no as is are was were be been
being do does did done has have had can could should would will may might must how what which when where why who whether if than then that this these those
there it its we our us you your i my me they their each every several multiple all any some more most less least very much many few both such other same so also only just
up down out during after before while vs versus against about like want need help please use used using make making show shown showing display draw drawing
plot plotting chart figure fig visualize visualise visualization illustrate paper best good evidence claim evaluate evaluating evaluation final propose proposed study""".split())
STOP_ZH = """怎么画 怎么做 怎么样 怎么 怎样 如何 什么 哪种 哪些 哪个 哪张 为什么 是否 有没有 能不能 可不可以 可以 应该 需要 想要 希望 适合 合适 我们的 我们 你们 他们
我的 自己 这个 那个 这些 那些 评估 评价指标 容易 提出 最终 一个 一张 一幅 一下 一些 几个 两个 两种 多个 多种 各种 各个 每个 展示 呈现 显示 表示 说明 体现 证明 绘制 画图 作图 可视化 画 用来
论文 配图 图表 请问 帮我 之间 以及 并且 而且 但是 随着 情况 的 了 吗 呢 吧 啊 和 与 及 或 把 是 在 我 你 这 那""".split()
CJK = "\u4e00-\u9fff"
VARIANTS = {variant: canonical for canonical, _, variants in (line.partition(":") for line in GLOSSARY.strip().splitlines()) for variant in variants.split()}
VARIANTS.update(dict.fromkeys(STOP_ZH, ""))
CANONICAL = {variant.replace("_", ""): canonical for variant, canonical in VARIANTS.items()}


def alternation(ascii_start):
    variants = sorted((variant for variant in VARIANTS if variant[0].isascii() == ascii_start), key=len, reverse=True)
    return "|".join(r"[\s_/-]*".join(map(re.escape, variant.split("_"))) for variant in variants)


# 最长的变体优先；英文变体要求整词，允许复数词尾。
VARIANT_RE = re.compile(rf"(?<![a-z0-9])({alternation(True)})(?:e?s)?(?![a-z0-9])|({alternation(False)})")


def canonicalize(match):
    return " " + CANONICAL[re.sub(r"[\s_/-]+", "", match[1] or match[2])] + " "


class InputError(ValueError):
    def __init__(self, message, **details):
        super().__init__(message)
        self.details = details


def read_json(source, label):
    try:
        raw = sys.stdin.buffer.read() if source == "-" else Path(source).read_bytes()
        return json.loads(raw.decode("utf-8-sig"))
    except OSError as error:
        raise InputError(f"无法读取{label} {source}：{error.strerror}") from None
    except UnicodeDecodeError:
        raise InputError(f"{label}必须是 UTF-8 编码") from None
    except json.JSONDecodeError as error:
        raise InputError(f"{label}不是合法 JSON：第 {error.lineno} 行第 {error.colno} 列，{error.msg}") from None


def load_registry(path=REGISTRY_PATH):
    data = read_json(path, "注册表")
    if not isinstance(data, dict) or not isinstance(data.get("figure_types"), list) or not isinstance(data.get("categories"), list):
        raise InputError("注册表必须包含 categories 和 figure_types 数组")
    return data


def singular(word):
    if len(word) <= 3 or word.endswith(("ss", "us", "is")) or not word.endswith("s"):
        return word
    if word.endswith("ies"):
        return word[:-3] + "y"
    return word[:-2] if word.endswith(("xes", "ches", "shes", "sses")) else word[:-1]


def tokens(text):
    """归一为词集合：英文按词（去停用词和复数），中文先查术语表，其余取二字词。"""
    text = re.sub(r"[‐-―−]", "-", unicodedata.normalize("NFKC", str(text)).lower())
    text = re.sub(r"@\s*(?:k|\d+)(?![a-z0-9])", " atk ", text)
    text = VARIANT_RE.sub(canonicalize, text)
    text = re.sub(r"(?<![a-z0-9])([a-z0-9])[-/]([a-z0-9]+)", r"\1\2", text)
    found = set()
    for word in re.findall(rf"[a-z0-9]+|[{CJK}]+", text):
        if word.isascii():
            if len(word) > 1 and word not in STOP_EN:
                found.add(singular(word))
        else:
            found |= {word[i:i + 2] for i in range(len(word) - 1) if word[i + 1] != "图"}
    return found


def question_tokens(question):
    found = tokens(question)
    # “比较几个模型的性能”全是泛词，但意图明确：当作与基线对比。
    if "compare" in found and found <= WEAK and found & {"model", "method", "performance", "accuracy", "result"}:
        found.add("baseline")
    return found


class Matcher:
    """按 IDF 给问题与图类型的相关度打分；图名和别名 > 单图说明 > 类别。"""

    def __init__(self, data):
        figures = data["figure_types"]
        categories = {item["id"]: tokens(" ".join([item["id"].replace("_", " "), item["name"], item["description"], *item.get("aliases", [])])) for item in data["categories"]}
        sentences = Counter(text for figure in figures for text in {*figure["best_when"], *figure["scientific_questions"]})
        self.fields = {}
        for figure in figures:
            variants = [found for found in map(tokens, [figure["name"], figure["id"], *figure["aliases"]]) if found]
            # 在多个图里原样重复的句子是模板套话，不参与匹配；avoid_when 是反面条件，也不参与。
            specific = {text for text in [*figure["best_when"], *figure["scientific_questions"]] if sentences[text] < 4}
            self.fields[figure["id"]] = (variants, set().union(*variants), tokens(" ; ".join(specific)), categories.get(figure["category_id"], set()))
        frequency = Counter(token for _, names, text, category in self.fields.values() for token in names | text | category)
        self.idf = {token: math.log(len(figures) / count) for token, count in frequency.items()}

    def weight(self, token):
        return self.idf.get(token, 0) * (0.2 if token in WEAK else 0.5 if token in FORMS else 1)

    def total(self, found):
        return sum(map(self.weight, found))

    def score(self, query, figure):
        """返回 (分数, 命中词)；只命中泛词时返回 (0, [])。"""
        variants, names, text, category = self.fields[figure["id"]]
        hits = query & (names | text | category)
        content = query - WEAK - FORMS
        if not hits & (content or query - WEAK) or not self.total(hits):
            return 0, []
        score = sum(self.weight(token) * (3 if token in names else 1.5 if token in text else 1) for token in hits)
        # 图名或某个别名被问题完整覆盖时加分最多。
        score += max((3 * self.total(query & variant) ** 3 / self.total(variant) ** 2 for variant in variants if self.total(variant)), default=0)
        # 问题里的词命中得越全越靠前；注册表里没有的词不计入。
        return round(score * (1 + self.total(hits) / self.total(query)) / 2, 2), sorted(hits)


def soft_requirement_errors(figure):
    soft = soft_requirements(figure)
    if not isinstance(soft, list) or not all(isinstance(key, str) for key in soft):
        return ["soft_requirements must be a list of strings"]
    problems = []
    if set(soft) - set(DATA_KEYS):
        problems.append(f"has unknown soft_requirements {sorted(set(soft) - set(DATA_KEYS))}; allowed: {list(DATA_KEYS)}")
    if len(set(soft)) != len(soft):
        problems.append("has duplicate soft_requirements")
    overlap = sorted(set(soft) & set(hard_requirements(figure)))
    if overlap:
        problems.append(f"lists {overlap} as both hard and soft requirements")
    return problems


def validate_registry(data):
    errors = []
    categories = data.get("categories", [])
    figures = data.get("figure_types", [])
    if data.get("category_count") != 18 or len(categories) != 18:
        errors.append("registry must contain exactly 18 categories")
    if data.get("figure_type_count") != 180 or len(figures) != 180:
        errors.append("registry must contain exactly 180 figure types")
    category_ids = [item.get("id") for item in categories]
    figure_ids = [item.get("id") for item in figures]
    if len(set(category_ids)) != len(category_ids):
        errors.append("category IDs must be unique")
    if len(set(figure_ids)) != len(figure_ids):
        errors.append("figure IDs must be unique")
    category_set = set(category_ids)
    figure_set = set(figure_ids)
    repeated = Counter(text.strip() for figure in figures for text in set(figure.get("avoid_when", [])))
    for text, count in repeated.items():
        if count > 5:
            errors.append(f"avoid_when repeated in {count} figures: {text}")
    for category in categories:
        missing = {"id", "name", "description", "figure_type_ids"} - set(category)
        if missing:
            errors.append(f"category {category.get('id')} missing {sorted(missing)}")
        for figure_id in category.get("figure_type_ids", []):
            if figure_id not in figure_set:
                errors.append(f"category {category.get('id')} references unknown {figure_id}")
    for figure in figures:
        figure_id = figure.get("id", "<unknown>")
        missing = REQUIRED_FIELDS - set(figure)
        if missing:
            errors.append(f"{figure_id} missing {sorted(missing)}")
        if figure.get("category_id") not in category_set:
            errors.append(f"{figure_id} references unknown category")
        if figure.get("default_spec_owner") not in ROUTES:
            errors.append(f"{figure_id} has invalid spec owner")
        if figure.get("recommended_backend") not in BACKENDS or figure.get("fallback_backend") not in BACKENDS:
            errors.append(f"{figure_id} has invalid backend")
        if not set(figure.get("style_profiles", [])).issubset(STYLES):
            errors.append(f"{figure_id} has invalid style profile")
        if not figure.get("best_when") or not figure.get("avoid_when"):
            errors.append(f"{figure_id} requires best_when and avoid_when")
        aliases = figure.get("aliases")
        if not isinstance(aliases, list) or not aliases or not all(isinstance(alias, str) and alias.strip() for alias in aliases):
            errors.append(f"{figure_id} requires a non-empty list of aliases")
        elif not re.search(f"[{CJK}]", "".join(aliases)):
            errors.append(f"{figure_id} requires at least one Chinese alias")
        errors.extend(f"{figure_id} {problem}" for problem in soft_requirement_errors(figure))
        if not figure.get("integrity_checks"):
            errors.append(f"{figure_id} requires integrity checks")
        for related in figure.get("related_figure_ids", []):
            if related not in figure_set:
                errors.append(f"{figure_id} references unknown related figure {related}")
        serialized = json.dumps(figure, ensure_ascii=False).lower()
        if "magpie-image" in serialized and any(word in serialized for word in ("command", "endpoint", "payload", "model_id")):
            errors.append(f"{figure_id} must not define a magpie-image API schema")
    return errors


def soft_requirements(figure):
    return figure.get("data_requirements", {}).get("soft_requirements", [])


def hard_requirements(figure):
    return [key for key, field in DATA_KEYS.items() if figure.get("data_requirements", {}).get(field)]


def uses_data(figure, feature):
    return bool(figure["data_requirements"].get(DATA_KEYS.get(feature, feature))) or feature in soft_requirements(figure)


def has_role(figure, role):
    return role in figure["evidence_roles"] or role == figure["category_id"]


def known_roles(data):
    return {figure["category_id"] for figure in data["figure_types"]} | {role for figure in data["figure_types"] for role in figure["evidence_roles"]}


def drop_tail(items, key):
    """去掉相关度远低于第一名的结果，避免凑数。"""
    top = max(map(key, items), default=0)
    return [item for item in items if key(item) >= top * 0.25]


def no_match(message):
    return {"status": "no_match", "message": message, "suggestion": "换用更具体的词（图名、证据类型或要比较的量，中英文均可），或运行 categories 查看类别后用 search --category <id> 浏览"}


def search_figures(data, query=None, category=None, evidence_role=None, data_feature=None, route=None, backend=None, limit=20):
    if query is None and not any((category, evidence_role, data_feature, route, backend)):
        raise InputError("search 至少需要 --question 或一个过滤条件")
    features = {field for figure in data["figure_types"] for field, value in figure["data_requirements"].items() if isinstance(value, bool)} | set(DATA_KEYS)
    for option, value, allowed in (("--category", category, {item["id"] for item in data["categories"]}), ("--evidence-role", evidence_role, known_roles(data)), ("--data-feature", data_feature, features)):
        if value and value not in allowed:
            raise InputError(f"{option} 的值未知：{value}", allowed=sorted(allowed))
    figures = [
        figure for figure in data["figure_types"]
        if (not category or figure["category_id"] == category)
        and (not evidence_role or has_role(figure, evidence_role))
        and (not data_feature or uses_data(figure, data_feature))
        and (not route or figure["default_spec_owner"] == route)
        and (not backend or backend in (figure["recommended_backend"], figure["fallback_backend"]))
    ]
    results = [figure | {"search_score": 0} for figure in figures]
    if query is not None:
        matcher, question = Matcher(data), question_tokens(query)
        scored = [(figure, *matcher.score(question, figure)) for figure in figures]
        scored = drop_tail([item for item in scored if item[1] > 0], key=lambda item: item[1])
        scored.sort(key=lambda item: (-item[1], item[0]["id"]))
        results = [figure | {"search_score": score, "matched_terms": hits} for figure, score, hits in scored]
    if not results:
        return no_match("没有符合条件的图类型") | {"results": []}
    return {"status": "ok", "match_count": len(results), "results": results[:limit]}


def check_request(data, request):
    def fail(message, **details):
        raise InputError(message, allowed_fields=REQUEST_FIELDS, **details)

    if not isinstance(request, dict):
        fail("请求必须是 JSON 对象")
    unknown = sorted(set(request) - set(REQUEST_FIELDS))
    if unknown:
        fail(f"未知字段：{', '.join(unknown)}")
    question = request.get("scientific_question")
    if question is None:
        fail("缺少必填字段 scientific_question")
    if not isinstance(question, str) or not question.strip():
        fail("scientific_question 必须是非空字符串")
    roles = request.get("evidence_roles", [])
    if not isinstance(roles, list) or not all(isinstance(role, str) for role in roles):
        fail("evidence_roles 必须是字符串数组")
    if set(roles) - known_roles(data):
        fail(f"未知 evidence_roles：{', '.join(sorted(set(roles) - known_roles(data)))}", allowed_evidence_roles=sorted(known_roles(data)))
    available = request.get("available_data", {})
    if not isinstance(available, dict):
        fail("available_data 必须是对象", allowed_available_data=list(DATA_KEYS))
    if set(available) - set(DATA_KEYS):
        fail(f"未知 available_data 键：{', '.join(sorted(set(available) - set(DATA_KEYS)))}", allowed_available_data=list(DATA_KEYS))
    wrong = sorted(key for key, value in available.items() if not isinstance(value, bool))
    if wrong:
        fail(f"available_data 的值只能是 true 或 false：{', '.join(wrong)}")
    if not isinstance(request.get("target_venue", ""), str):
        fail("target_venue 必须是字符串")
    return question, set(roles), available, request.get("target_venue", "")


def recommend(data, request, limit=3):
    question, roles, available, venue = check_request(data, request)
    matcher, query, figures = Matcher(data), question_tokens(question), data["figure_types"]
    # 证据角色按稀有度计分；半数以上的图都有的角色（如 quantitative_evidence）没有区分度，不计分。
    role_count = {role: sum(has_role(figure, role) for figure in figures) for role in roles}
    role_weight = {role: 1.5 * math.log(len(figures) / count) for role, count in role_count.items() if count * 2 < len(figures)}
    # Nature Machine Intelligence 与 ML/AI 会议用 NMI_PASTEL，其余 Nature 系列用 NATURE_*。
    nature = "nature" in venue.lower() and "machine intelligence" not in venue.lower()
    candidates = []
    for figure in figures:
        question_match, hits = matcher.score(query, figure)
        role_match = round(sum(weight for role, weight in role_weight.items() if has_role(figure, role)), 2)
        if question_match or role_match:
            candidates.append((question_match + role_match, question_match, role_match, hits, figure))
    ranked, rejected = [], []
    for relevance, question_match, role_match, hits, figure in drop_tail(candidates, key=lambda item: item[0]):
        hard, soft = hard_requirements(figure), soft_requirements(figure)
        absent = [key for key in hard if available.get(key) is False]
        if absent:
            rejected.append((relevance, {"id": figure["id"], "name": figure["name"], "reasons": [f"requires {key}" for key in absent]}))
            continue
        unconfirmed = [key for key in hard if key not in available]
        data_match = 0.5 * sum(available.get(key, False) for key in {*hard, *soft})
        score = round((relevance + data_match) * 0.9 ** len(unconfirmed), 1)
        style_fit = bool(venue) and any(style.startswith("NATURE_") if nature else style == "NMI_PASTEL" for style in figure["style_profiles"])
        tie_breakers = {"venue_style_fit": int(style_fit), "r_preference": int(figure["recommended_backend"].startswith("r"))}
        ranked.append((-score, -sum(tie_breakers.values()), figure["id"], {
            "id": figure["id"], "name": figure["name"], "category_id": figure["category_id"],
            "score": score,
            "score_breakdown": {"question_match": question_match, "evidence_role_match": role_match, "data_match": data_match, "unconfirmed_data_factor": round(0.9 ** len(unconfirmed), 2)},
            "tie_breakers": tie_breakers,
            "matched_terms": hits,
            "scientific_justification": figure["best_when"][0],
            "data_to_confirm": unconfirmed,
            "optional_data_missing": [key for key in soft if not available.get(key)],
            "required_data": figure["data_requirements"],
            "avoid_when": figure["avoid_when"],
            "recommended_backend": figure["recommended_backend"],
            "fallback_backend": figure["fallback_backend"],
            "default_spec_owner": figure["default_spec_owner"],
            "style_profiles": figure["style_profiles"],
            "integrity_checks": figure["integrity_checks"],
        }))
    ranked.sort(key=lambda item: item[:3])
    rejected.sort(key=lambda item: (-item[0], item[1]["id"]))
    result = {"status": "ok"}
    if not ranked:
        result = no_match("相关的图都因明确缺少数据被拒绝，原因见 rejected_examples" if rejected else "问题和证据角色都没有命中任何图类型")
    elif not any(item[1] for item in candidates):
        result["note"] = "问题本身没有命中，以下仅按 evidence_roles 给出，请先核对是否切题"
    return result | {"recommendations": [item[3] for item in ranked[:limit]], "rejected_count": len(rejected), "rejected_examples": [item[1] for item in rejected[:10]]}


def print_json(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def positive_int(value):
    number = int(value)
    if number < 1:
        raise ValueError
    return number


def main(argv=None):
    try:
        return run(argv)
    except InputError as error:
        print_json({"status": "error", "error": str(error)} | error.details)
        return 2


def run(argv=None):
    parser = argparse.ArgumentParser(description="Validate and query the AI paper figure registry.")
    parser.add_argument("--registry", default=str(REGISTRY_PATH))
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("validate")
    subparsers.add_parser("categories")
    show = subparsers.add_parser("show")
    show.add_argument("figure_id")
    search = subparsers.add_parser("search")
    search.add_argument("--question", help="中文、英文或混合的问题；省略时只按过滤条件列出")
    search.add_argument("--category")
    search.add_argument("--evidence-role")
    search.add_argument("--data-feature")
    search.add_argument("--route", choices=sorted(ROUTES))
    search.add_argument("--backend", choices=sorted(BACKENDS))
    search.add_argument("--limit", type=positive_int, default=20)
    recommend_parser = subparsers.add_parser("recommend")
    recommend_parser.add_argument("--input-json", required=True, help="请求 JSON 文件路径，- 表示从 stdin 读取")
    recommend_parser.add_argument("--limit", type=positive_int, default=3)
    args = parser.parse_args(argv)
    data = load_registry(args.registry)
    if args.command == "validate":
        errors = validate_registry(data)
        if errors:
            print_json({"status": "failed", "errors": errors})
            return 1
        print_json({"status": "ok", "categories": len(data["categories"]), "figure_types": len(data["figure_types"])})
        return 0
    if args.command == "categories":
        print_json(data["categories"])
        return 0
    if args.command == "show":
        figure = next((item for item in data["figure_types"] if item["id"] == args.figure_id), None)
        if not figure:
            print_json({"error": f"unknown figure ID: {args.figure_id}"})
            return 2
        print_json(figure)
        return 0
    if args.command == "search":
        print_json(search_figures(data, args.question, args.category, args.evidence_role, args.data_feature, args.route, args.backend, args.limit))
        return 0
    print_json(recommend(data, read_json(args.input_json, "请求"), args.limit))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
