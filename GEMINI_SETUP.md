# 使用 Google Gemini 设置 Notion AI Agent

本指南将帮助你使用 Google Gemini 来运行 Notion AI Agent。

## 📋 前置要求

1. Python 3.10 或更高版本
2. Google AI Studio API Key
3. Notion Integration Token

## 🚀 快速开始

### 1. 获取 Google API Key

1. 访问 [Google AI Studio](https://aistudio.google.com/)
2. 点击 "Get API key"
3. 创建或选择一个 Google Cloud 项目
4. 复制生成的 API Key

![Google AI Studio 界面示例](https://aistudio.google.com/)

### 2. 获取 Notion Integration Token

1. 访问 [Notion Integrations](https://www.notion.so/my-integrations)
2. 点击 "+ New integration"
3. 给集成命名（如 "Gemini AI Agent"）
4. 复制 "Internal Integration Token"
5. 在 Notion 中，打开要访问的页面/数据库
6. 点击右上角 "..." → "Add connections" → 选择你的集成

### 3. 安装依赖

使用 pip 快速安装：

```bash
pip install langchain langchain-google-genai google-generativeai notion-client pydantic pydantic-settings python-dotenv
```

或使用 Poetry（推荐）：

```bash
poetry install
```

### 4. 配置环境变量

编辑 `.env` 文件（已经为你预配置）：

```env
# Notion API Configuration
NOTION_API_KEY=你的_Notion_Integration_Token

# Google Gemini Configuration
LLM_PROVIDER=google
GOOGLE_API_KEY=你的_Google_API_Key
LLM_MODEL=gemini-2.5-flash

# Optional Settings
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000
```

**重要**: 替换上面的占位符为你的实际 API Keys！

### 5. 运行 Agent

```bash
python -m src.main
```

或使用 Poetry：

```bash
poetry run python -m src.main
```

## 🎯 可用的 Gemini 模型

你可以在 `.env` 文件中更改 `LLM_MODEL` 来使用不同的模型：

| 模型名称 | 特点 | 推荐用途 |
|---------|------|---------|
| `gemini-2.5-flash` | 最新 2.5 版本，速度快且智能 | 日常使用（默认） |
| `gemini-2.0-flash-exp` | 2.0 实验版本 | 尝鲜使用 |
| `gemini-1.5-pro` | 更强大的推理能力 | 复杂任务 |
| `gemini-1.5-flash` | 速度最快，成本低 | 简单任务 |
| `gemini-pro` | 稳定版本 | 生产环境 |

### 修改模型示例：

```env
# 使用 Gemini 1.5 Pro（更强大）
LLM_MODEL=gemini-1.5-pro

# 或使用 Gemini 1.5 Flash（更快速）
LLM_MODEL=gemini-1.5-flash
```

## 💡 使用示例

启动后，你可以用中文或英文与 Agent 交互：

```
🤖 You: 搜索我的项目计划
✅ Agent: 找到了以下页面：...

🤖 You: 在任务数据库中创建一个新任务"完成报告"，状态为"待办"
✅ Agent: ✅ 成功创建新任务！

🤖 You: 显示所有进行中的任务
✅ Agent: 找到 3 个进行中的任务：...
```

## 🔧 故障排除

### 问题 1: "GOOGLE_API_KEY is not set"

**解决方案**:
1. 确保你的 `.env` 文件中有 `GOOGLE_API_KEY=你的密钥`
2. 密钥中不要有多余的空格或引号
3. 确保 `LLM_PROVIDER=google`

### 问题 2: "API key not valid"

**解决方案**:
1. 检查 API Key 是否正确复制（无空格）
2. 确认 API Key 在 Google AI Studio 中是激活状态
3. 如果刚创建，等待几分钟后重试

### 问题 3: "Rate limit exceeded"

**解决方案**:
1. Gemini 有免费额度限制
2. 等待几分钟后重试
3. 考虑降低请求频率
4. 或升级到付费计划

### 问题 4: "Permission denied" (Notion)

**解决方案**:
1. 确保 Notion Integration 已连接到目标页面/数据库
2. 在 Notion 页面中：右上角 "..." → "Add connections" → 选择你的集成

## 📊 Gemini 的优势

- ✅ **免费额度**: Gemini 提供慷慨的免费使用额度
- ✅ **速度快**: 特别是 flash 系列模型
- ✅ **多语言支持**: 优秀的中文理解能力
- ✅ **最新技术**: Google 的最新 AI 技术
- ✅ **长上下文**: 支持更长的对话历史

## 🔄 切换到其他 LLM（可选）

如果你想切换到 OpenAI 或 Anthropic，只需修改 `.env`:

### 切换到 OpenAI:
```env
LLM_PROVIDER=openai
LLM_API_KEY=sk-your-openai-key
LLM_MODEL=gpt-4
```

### 切换到 Anthropic Claude:
```env
LLM_PROVIDER=anthropic
LLM_API_KEY=sk-ant-your-anthropic-key
LLM_MODEL=claude-3-opus-20240229
```

## 📚 更多资源

- [Google AI Studio](https://aistudio.google.com/)
- [Gemini API 文档](https://ai.google.dev/docs)
- [Notion API 文档](https://developers.notion.com/)
- [LangChain 文档](https://python.langchain.com/)

## ❓ 需要帮助？

如遇问题，请检查：
1. API Keys 是否正确配置
2. 依赖是否完全安装
3. Python 版本是否 >= 3.10
4. 网络连接是否正常

祝使用愉快！🎉
