# 角色E: LLM 成本审查 — R1 调研笔记

## 搜索关键词
- LLM API evaluation cost token usage optimization

## 调研发现

### 信息源1: SparkCo - LLM API Cost Optimization
- **关键发现**: "optimizing pricing models and token costs is pivotal for businesses aiming to leverage AI affordably"
- **关键发现**: "strategic planning and methodical execution... can result in substantial financial benefits"
- **观点**: LLM 成本优化需要战略性规划
- **启示**: L5 知识质量测试的成本需要提前规划

### 信息源2: Medium - Cost Optimization Strategies
- **关键发现**: "Every token costs money — and optimizing prompts can dramatically reduce API bills"
- **关键发现**: "optimizing the cost of LLM API calls is not a one-time fix but an ongoing process"
- **观点**: Token 是成本单位，prompt 优化可以大幅降低成本
- **启示**: L5 测试的 prompt 需要精简，避免冗余

### 信息源3: Grumatic - Key Metrics
- **关键发现**: "cost per token... request volume and frequency... model performance efficiency... token utilization rate... cost per business outcome"
- **观点**: 5 个关键指标监控 LLM 成本
- **启示**: L5 测试需要定义自己的成本指标

### 信息源4: Redis - Token Optimization
- **关键发现**: "semantic caching... stores LLM responses alongside vector embeddings... cache hits avoid the LLM inference call entirely"
- **观点**: 缓存可以完全避免 LLM 调用
- **启示**: L5 测试结果可以缓存，相同断言不重复评估

### 信息源5: arxiv - Optimizing LLM Usage Costs
- **关键发现**: 数学优化问题：给定预算 B，选择最优模型分配
- **观点**: LLM 使用可以建模为优化问题
- **启示**: L5 测试可以建模为：给定 token 预算，最大化测试覆盖率

## 调研结论
- **核心发现**: LLM 成本可控，关键在于缓存 + prompt 优化 + 模型选择
- **对五层的判断**: L5 是唯一消耗 token 的层，成本可控如果：
  1. 只在每周/Release 触发
  2. 使用低成本模型（gpt-4o-mini）
  3. 随机抽样而非全量检查
  4. 结果缓存
- **成本估算**: 每周运行 L5，如果抽样 5 页 × 10 断言 × 500 token = 25000 token ≈ $0.05（gpt-4o-mini）
- **倾向**: 支持五层，但 L5 需要严格成本控制