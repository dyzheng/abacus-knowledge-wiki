# 角色B: ABACUS 开发者 — R1 调研笔记

## 搜索关键词
- code documentation drift detection automated testing source truth
- documentation lies detecting drift between code reality

## 调研发现

### 信息源1: LinkedIn - Veridoc "Documentation doesn't talk to your API"
- **关键发现**: "Documentation doesn't talk to your API. It just sits there — confident, polished, wrong."
- **观点**: 文档不会自动更新，会"自信地、精致地、错误地"存在

### 信息源2: Reddit - "What if documentation drift was detected automatically"
- **关键发现**: "detects doc drift directly from code changes, so writers and engineers get feedback at PR time"
- **观点**: 文档漂移应该在 PR 阶段就被检测到，而不是事后

### 信息源3: HackerNoon - "When Documentation Lies"
- **关键发现**: "When Documentation Lies: Detecting Drift Between Code and Reality"
- **观点**: 代码和文档之间的漂移检测是真实存在的问题

### 信息源4: Infrastructure-as-Code drift detection
- **关键发现**: IaC 领域已经有成熟的漂移检测和修复方案
- **观点**: 代码-文档漂移检测可借鉴 IaC 领域的经验

## 调研结论
- **核心发现**: 文档漂移是普遍问题，多个领域都在做自动化检测
- **对五层的判断**: Drift 和 Traceability 两层是独立且有必要的——Drift 检测"源码变了Wiki没变"，Traceability 检测"Wiki的断言能否追溯到源码"
- **倾向**: 支持五层或至少四层（Structure + Consistency + Drift + Quality）
