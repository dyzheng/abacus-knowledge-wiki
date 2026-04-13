# ABACUS 开发规范 (V0.2)

> **来源**: `_ABACUS_Developer_V0p2.pdf` Chapter 5.1, Pages 328-385
> **提取日期**: 2026-04-13

---

## 章节结构

| 章节 | 页面 | 内容 |
|------|------|------|
| 5.1.1 | 325-330 | Github仓库Issues处理流程 |
| 5.1.2 | 331-340 | 开源项目C++代码规范 |
| 5.1.3 | 341-353 | 注释规范：Doxygen入门 |
| 5.1.4 | 354 | 线上文档输入参数撰写规范 |
| 5.1.5 | 355-358 | 代码存放规范 |
| 5.1.6 | 359-360 | 新增输入参数（截至v3.5.3） |
| 5.1.7 | 361-368 | 新增输入参数（v3.7.0后） |
| 5.1.8 | 369-377 | 异构计算 |
| 5.1.9 | 378-381 | BACUS formatter-2.0 |
| 5.1.10 | 382-385 | clang-format使用 |

---

## Github Issues处理流程 (Pages 325-330)

### Issue分类
- Bug报告
- 功能请求
- 文档改进
- 性能优化

### 处理流程
1. 接收Issue
2. 分类和标记
3. 分配负责人
4. 开发和测试
5. 合并到主分支
6. 关闭Issue

## C++代码规范 (Pages 331-340)

### 命名规范
- 类名: PascalCase (如 `ElectronStructure`)
- 函数名: snake_case (如 `calculate_energy()`)
- 变量名: snake_case (如 `total_energy`)
- 常量名: UPPER_SNAKE_CASE (如 `MAX_ITER`)

### 代码风格
- 使用clang-format格式化
- 缩进: 2空格
- 行宽: 120字符

## Doxygen注释规范 (Pages 341-353)

### 文件头注释
```cpp
/**
 * @file filename.cpp
 * @brief 文件简要描述
 * @details 文件详细描述
 * @author 作者
 * @date 日期
 */
```

### 函数注释
```cpp
/**
 * @brief 函数简要描述
 * @param param1 参数1描述
 * @param param2 参数2描述
 * @return 返回值描述
 */
```

### 类注释
```cpp
/**
 * @brief 类简要描述
 * @details 类详细描述
 */
class ClassName {
    // ...
};
```

## 新增输入参数 (Pages 359-368)

### v3.7.0后新增参数流程
1. 在参数定义文件中添加参数
2. 更新文档
3. 添加测试用例
4. 提交PR

## 异构计算 (Pages 369-377)

### 支持的异构架构
- CPU + GPU (Nvidia)
- CPU + GPU (AMD)
- CPU + DCU (曙光)

### 编译选项
```bash
cmake -DENABLE_CUDA=ON ..
cmake -DENABLE_ROCM=ON ..
```

## 代码格式化 (Pages 378-385)

### BACUS formatter-2.0
- 统一的代码格式化工具
- 确保代码风格一致

### clang-format
```bash
# 格式化单个文件
clang-format -i source_file.cpp

# 格式化目录
find src -name "*.cpp" -exec clang-format -i {} \;
```

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 5.1, Pages 328-385*


## 来源

> **置信度**: GUIDE
> **分类**: 通用

---
