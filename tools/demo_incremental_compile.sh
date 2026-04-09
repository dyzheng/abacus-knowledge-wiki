#!/bin/bash
# 增量编译案例演示

# 设置颜色
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=== 增量编译流程案例 ===${NC}\n"

# ============================================
# Step 1: 检测变更
# ============================================
echo -e "${GREEN}Step 1: 检测变更${NC}"
echo "计算文件哈希并对比上次编译状态...\n"

# 示例：模拟文件变更
echo "假设源码文件被修改:"
echo "  文件: raw/abacus-develop/source/module_io/read_input_item.cpp"
echo "  变更: 添加新参数 'new_param'\n"

# ============================================
# Step 2: 分类变更
# ============================================
echo -e "${GREEN}Step 2: 分类变更类型${NC}"
echo "根据文件路径和内容判断变更类型:\n"

cat << 'EOF'
| 文件路径模式 | 分类 | 处理方式 |
|-------------|------|---------|
| **input.cpp / parameter** | parameter | 提取参数定义 |
| **module_xxx/** | source | 提取模块知识 |
| **.md / .rst** | documentation | 提取最佳实践 |

本次变更分类: parameter (参数定义)
EOF

echo ""

# ============================================
# Step 3: 调用 LLM 提取知识
# ============================================
echo -e "${GREEN}Step 3: 调用 LLM 提取知识${NC}"
echo "OpenClaw 根据 AGENTS.md 规范提取知识:\n"

cat << 'EOF'
用户指令: "摄入 read_input_item.cpp"

OpenClaw 执行:
1. 读取源码内容
2. 识别新增参数: new_param
3. 提取参数属性:
   - 类型: double
   - 默认值: 0.5
   - 物理意义: (从注释提取)
   - 推荐值: (从经验推断)
4. 建立 Cross-references
EOF

echo ""

# ============================================
# Step 4: 更新 Wiki
# ============================================
echo -e "${GREEN}Step 4: 更新 Wiki${NC}"
echo "根据提取的知识更新 wiki:\n"

cat << 'EOF'
创建的页面:
  wiki/concepts/parameters/new_param.md
  
更新的页面:
  wiki/sources/abacus-source-read-input-item.md
  wiki/index.md (添加新页面索引)
  wiki/log.md (记录操作)
EOF

echo ""

# ============================================
# Step 5: 保存状态
# ============================================
echo -e "${GREEN}Step 5: 保存编译状态${NC}"
echo "更新 .compile_state.json:\n"

cat << 'EOF'
{
  "file_hashes": {
    "raw/abacus-develop/source/module_io/read_input_item.cpp": "x9y8z7w6..."
  },
  "last_compile": "2026-04-07T21:12:00",
  "pages_by_file": {
    "raw/.../read_input_item.cpp": [
      "concepts/parameters/new_param.md",
      "sources/abacus-source-read-input-item.md"
    ]
  }
}
EOF

echo ""

# ============================================
# 完整命令演示
# ============================================
echo -e "${GREEN}完整命令演示${NC}\n"

cat << 'EOF'
# 查看编译状态
$ python3 tools/incremental_compiler.py . --status

# 检测变更（不实际编译）
$ python3 tools/incremental_compiler.py . --dry-run

# 执行增量编译
$ python3 tools/incremental_compiler.py .

# 运行 Lint 检查
$ python3 tools/wiki_linter.py .

# 构建预编译索引
$ python3 tools/index_builder.py .
EOF

echo ""

# ============================================
# Agent 使用流程
# ============================================
echo -e "${GREEN}Agent 高效加载流程${NC}\n"

cat << 'EOF'
from tools.wiki_loader import WikiLoader

# 1. 加载预编译索引（~50ms）
wiki = WikiLoader('/path/to/wiki')

# 2. 查询（~10ms）
pages = wiki.query("SCF 不收敛")

# 3. 获取页面内容
content = wiki.get_page(pages[0].path)

# 4. 获取相关页面
related = wiki.get_related(pages[0].path)
EOF

echo -e "\n${BLUE}=== 案例结束 ===${NC}"