# 层级化文档补充计划

> 分步骤补充 P0/P1/P2 层级知识

---

## 一、层级定义

| 层级 | 定义 | 示例 | 用户使用场景 |
|------|------|------|-------------|
| **P0** | 概览层：判断涉及哪些分支 | CI workflow 概览 | "开发前先看 P0，判断我要查什么" |
| **P1** | 分支层：某分支的宏依赖关系 | GPU 分支的宏定义 | "我要查 GPU，加载 P1 GPU 知识" |
| **P2** | 细节层：具体代码检查点 | __CUDA 需要 CPU fallback | "我要写 GPU 代码，加载 P2 检查点" |

---

## 二、当前状态

| 层级 | 已有文档 | 缺失文档 |
|------|---------|---------|
| **P0** | ci-workflow-compile-overview.md ✅ | module 索引、参数索引已有 |
| **P1** | build-options-test-coverage.md（部分） | GPU/DCU/DSP/MPI 分支详情页 |
| **P2** | mpi-debugging.md（部分） | 各分支代码检查清单 |

---

## 三、补充计划

### Phase 1: 补充 P1 分支详情页

| 文档 | 内容 | 来源 | 优先级 |
|------|------|------|--------|
| `compile-branch-mpi.md` | MPI 分支宏依赖、求解器选择 | build-options-test-coverage.md 约束 | P0 |
| `compile-branch-gpu.md` | CUDA/ROCm 宏、GPU 求解器 | hsolver-deep.md 求解器表 | P0 |
| `compile-branch-domestic.md` | DCU/DSP 宏、限制条件 | build-options-test-coverage.md 约束2-3 | P1 |

### Phase 2: 补充 P2 代码检查清单

| 文档 | 内容 | 来源 | 优先级 |
|------|------|------|--------|
| `code-check-mpi.md` | MPI 宏保护检查点 | mpi-debugging.md | P0 |
| `code-check-gpu.md` | GPU fallback 检查点 | hsolver-deep.md 求解器表 | P0 |
| `code-check-general.md` | 通用编译兼容检查 | coding-standards.md | P1 |

### Phase 3: 更新索引

| 更新项 | 内容 | 优先级 |
|-------|------|--------|
| wiki/index.md | 添加 P0/P1 分层导航 | P0 |
| wiki/synthesis/README.md | 分层级说明 | P1 |

---

## 四、执行步骤

### Step 1: 创建 P1 分支详情页（预计 1 天）

```bash
# 创建 MPI 分支页
wiki/synthesis/compile-branch-mpi.md
  内容: __MPI 宏依赖树、求解器选择逻辑
  来源: build-options-test-coverage.md + hsolver-deep.md

# 创建 GPU 分支页  
wiki/synthesis/compile-branch-gpu.md
  内容: __CUDA/__ROCM/__CUSOLVERMP 宏、求解器选择
  来源: hsolver-deep.md 求解器表
```

### Step 2: 创建 P2 检查清单（预计 1 天）

```bash
# 创建 MPI 检查清单
wiki/synthesis/code-check-mpi.md
  内容: 5-7 条精简检查点
  来源: mpi-debugging.md + coding-standards.md

# 创建 GPU 检查清单
wiki/synthesis/code-check-gpu.md
  内容: 5-7 条精简检查点
  来源: hsolver-deep.md 求解器表 + 约束条件
```

### Step 3: 更新索引（预计 0.5 天）

```bash
# 更新 wiki/index.md
  添加: P0/P1/P2 分层导航表
  
# 更新 wiki/synthesis/README.md
  添加: 层级使用说明
```

---

## 五、验收标准

| 标准 | 检查方法 |
|------|---------|
| **精简** | 每个文档 ≤ 50 行核心内容 |
| **精确** | 每条检查点有 source 引用 |
| **层级清晰** | P0 → P1 → P2 路径可追溯 |
| **可操作** | 用户能按层级快速定位知识 |

---

## 六、后续维护

```bash
# 新增编译配置时
1. 更新 P0 ci-workflow-compile-overview.md
2. 创建 P1 compile-branch-<new>.md
3. 创建 P2 code-check-<new>.md
4. 更新 index.md
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-10*
*Status: ✅ 已完成*
*Completed: 2026-04-10*
*Actual: 实时完成*