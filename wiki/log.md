# ABACUS Knowledge Wiki 操作日志

> 所有 Ingest、Query、Lint 操作的记录

---

## [2026-04-06] init | 项目初始化

**操作**: 创建知识库骨架

**内容**:
- 创建三层目录结构
- 创建 wiki/index.md 索引
- 创建本日志文件
- 创建 schema/AGENTS.md 配置

**影响页面**:
- README.md (新建)
- wiki/index.md (新建)
- wiki/log.md (新建)
- schema/AGENTS.md (新建)

**来源**: 无

**状态**: ✅ 完成

---

## [2026-04-06] pending | 添加 ABACUS 源码

**操作**: 添加 ABACUS 源码为 git submodule

**命令**:
```bash
cd raw
git submodule add https://github.com/deepmodeling/abacus.git abacus-source
```

**状态**: ⏳ 待执行

---

## [2026-04-06] pending | 摄入核心参数

**操作**: 摄入 ABACUS INPUT 核心参数

**优先级**:
1. ecutwfc - 截断能
2. kpoints - k点采样
3. scf-niter - SCF 迭代次数
4. mixing-beta - 混合参数

**状态**: ⏳ 待执行

---

## [2026-04-06] pending | 摄入常用元素

**操作**: 摄入常用元素特性

**优先级**:
1. Fe - 铁（磁性）
2. Si - 硅（半导体）
3. Cu - 铜（金属）
4. O - 氧（阴离子）

**状态**: ⏳ 待执行

---

## [2026-04-06] pending | 摄入常见失败模式

**操作**: 摄入常见失败模式

**优先级**:
1. SCF 不收敛
2. 力过大
3. 能量异常

**状态**: ⏳ 待执行

---

*Last updated: 2026-04-06*