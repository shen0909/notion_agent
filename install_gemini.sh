#!/bin/bash

# Notion AI Agent - Gemini 快速安装脚本
# 此脚本将安装所有必要的 Python 依赖

echo "======================================"
echo "  Notion AI Agent - Gemini 版本"
echo "  快速安装脚本"
echo "======================================"
echo ""

# 检查 Python 版本
echo "检查 Python 版本..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "当前 Python 版本: $python_version"

# 检查是否满足最低版本要求 (3.10)
required_version="3.10"
if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ 错误: 需要 Python 3.10 或更高版本"
    echo "   当前版本: $python_version"
    exit 1
fi

echo "✅ Python 版本满足要求"
echo ""

# 询问用户使用哪种方式安装
echo "请选择安装方式:"
echo "1) 使用 pip (推荐用于快速开始)"
echo "2) 使用 Poetry (推荐用于开发)"
read -p "请输入选择 [1/2]: " choice

if [ "$choice" == "2" ]; then
    echo ""
    echo "使用 Poetry 安装..."

    # 检查 Poetry 是否已安装
    if ! command -v poetry &> /dev/null; then
        echo "Poetry 未安装。正在安装 Poetry..."
        curl -sSL https://install.python-poetry.org | python3 -
        export PATH="$HOME/.local/bin:$PATH"
    fi

    echo "安装项目依赖..."
    poetry install

    echo ""
    echo "✅ 安装完成！"
    echo ""
    echo "下一步："
    echo "1. 编辑 .env 文件，填入你的 API Keys"
    echo "2. 运行: poetry run python -m src.main"

else
    echo ""
    echo "使用 pip 安装..."

    # 安装核心依赖
    echo "安装核心依赖包..."
    pip3 install -q langchain langchain-google-genai google-generativeai notion-client pydantic pydantic-settings python-dotenv

    echo ""
    echo "✅ 安装完成！"
    echo ""
    echo "下一步："
    echo "1. 编辑 .env 文件，填入你的 API Keys"
    echo "2. 运行: python3 -m src.main"
fi

echo ""
echo "======================================"
echo "  API Keys 配置提示"
echo "======================================"
echo ""
echo "📝 你需要配置以下 API Keys:"
echo ""
echo "1. Google API Key:"
echo "   - 访问: https://aistudio.google.com/"
echo "   - 点击 'Get API key'"
echo "   - 复制并粘贴到 .env 文件的 GOOGLE_API_KEY"
echo ""
echo "2. Notion Integration Token:"
echo "   - 访问: https://www.notion.so/my-integrations"
echo "   - 创建新的 Integration"
echo "   - 复制 Token 到 .env 文件的 NOTION_API_KEY"
echo "   - 在 Notion 页面中连接你的 Integration"
echo ""
echo "详细说明请查看: GEMINI_SETUP.md"
echo ""
