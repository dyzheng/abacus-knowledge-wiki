# 角色C: 知识维护者 — R1 调研笔记

## 搜索关键词
- wiki knowledge base maintenance automated testing validation workflow

## 调研发现

### 信息源1: Medium - "Karpathy's LLM Wiki"
- **关键发现**: "In about 30 minutes, I went from that one-page idea to a fully working personal knowledge base"
- **观点**: LLM Wiki 可以快速搭建，但维护自动化是核心挑战
- **启示**: Karpathy 的模式是 raw → wiki → lint 三层，测试应该围绕这三层

### 信息源2: Wikipedia - Test Automation
- **关键发现**: "Test automation supports testing... comparing actual outcome with predicted"
- **观点**: 自动化测试的本质是"实际结果 vs 预期结果"
- **启示**: Wiki 内容的正确性验证需要"实际Wiki vs 预期Wiki"

### 信息源3: SlideShare - Wiki-Based Automation Testing (FitNesse)
- **关键发现**: FitNesse 是 wiki-based 的自动化测试框架
- **观点**: Wiki 本身可以作为测试定义载体
- **启示**: LLM Wiki 的测试可以用 wiki 页面定义测试规范

### 信息源4: ITIL Service Validation
- **关键发现**: "ensure that deployed Releases and the resulting services meet customer expectations"
- **观点**: 服务验证的核心是"用户期望"
- **启示**: Wiki 测试应该验证"知识是否符合用户期望"

### 信息源5: Reddit - Knowledge Base Hell
- **关键发现**: "Automate from Tickets... flag tickets as 'worthy of KB'"
- **观点**: KB 更新应该与日常工作流集成
- **启示**: Wiki 测试应该与 ingest 操作联动，而非独立运行

## 调研结论
- **核心发现**: Wiki 维护的核心痛点是"日常操作被打断"
- **对五层的判断**: 分层测试可以按触发频率设计——快速测试（L1-L2）每次 ingest 时运行，慢速测试（L3-L5）定期运行
- **倾向**: 支持五层，但需要明确每层触发时机，避免阻塞日常操作