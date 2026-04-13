# 角色A: CI/CD 工程师 — R1 调研笔记

## 搜索关键词
- documentation CI pipeline maintenance overhead too many test stages
- CI pipeline hidden costs developer productivity loss

## 调研发现

### 信息源1: Medium - "Why Your CI Pipeline Is Slow"
- **关键发现**: "A documentation typo forces your entire test suite to run" — 文档小改动触发全量测试
- **观点**: 测试应该按变更类型选择性运行，非全量执行

### 信息源2: Jeevi Academy - Hidden Costs
- **关键发现**: "CI/CD pipelines require continuous maintenance but this is often underestimated"
- **关键发现**: "treat pipelines as living systems that need monitoring, feedback, and iteration"
- **观点**: 每多一层测试 = 多一套维护负担，pipeline 不是 "set it and forget it"

### 信息源3: LinkedIn - Phin Pope
- **关键发现**: "32% of orgs use two different CI/CD tools; 9% use three or more"
- **观点**: 工具泛滥是实际问题，加更多测试层会加剧

### 信息源4: Harness - Unit Testing in CI/CD
- **关键发现**: "If a test fails, the pipeline stops deployment" — 快速反馈的价值
- **观点**: 测试应该快停快反馈，分层太多意味着开发者等太久

## 调研结论
- **核心发现**: 测试层数与维护成本成正比，CI 管道越复杂越容易出问题
- **对五层的初步判断**: 如果五层都要跑，CI 时间可能超过 10 分钟，违背"快速反馈"原则
- **倾向**: 支持三层，但需要按触发事件选择性运行
