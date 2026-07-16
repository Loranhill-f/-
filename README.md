# 小黑盒写作助手

一个面向游戏内容创作场景的多 Agent 写作项目，用于自动生成符合社区风格的游戏文章。项目将原有工作流拆分为本地可运行的 Python 模块，串联了资料检索、提纲生成、正文写作、标题生成、标签生成和内容审稿等环节。

## 项目简介

这个仓库主要包含两部分：

- `game-writing-agent/`：本地 Python 实现的写作流水线
- `小黑盒工作流.yml`：对应的工作流导出文件，可用于对照或迁移

项目输入游戏名、文章类型、目标字数和额外要求后，会自动完成整篇文章的生成流程，并输出 Markdown 格式结果。

## 功能特性

- 基于 OpenAI 兼容接口调用大模型
- 支持通过 Tavily 检索游戏相关资料，增强文章时效性
- 将写作流程拆分为多个独立 Agent，便于维护和扩展
- 自动生成文章提纲、正文、标题和标签
- 内置审稿环节，用于检查内容完整性、事实一致性和表达质量
- 最终输出为适合继续加工或发布的 Markdown 内容

## 工作流程

完整流程如下：

1. 根据游戏名进行资料检索
2. 基于输入信息和检索结果生成文章提纲
3. 按提纲生成正文
4. 并行生成标题、标签和审稿意见
5. 格式化为最终 Markdown 文章

## 目录结构

```text
.
├── README.md
├── 小黑盒工作流.yml
└── game-writing-agent/
    ├── main.py
    ├── agents/
    │   ├── outline_agent.py
    │   ├── writer_agent.py
    │   ├── headline_agent.py
    │   ├── tag_agent.py
    │   └── reviewer_agent.py
    ├── config/
    │   └── settings.py
    ├── models/
    │   └── llm.py
    ├── prompts/
    │   ├── outline_prompt.txt
    │   ├── writer_prompt.txt
    │   ├── headline_prompt.txt
    │   ├── tags_prompt.txt
    │   └── reviewer_prompt.txt
    ├── tools/
    │   └── search_tool.py
    └── workflow/
        ├── pipeline.py
        └── formatter.py
```

## 运行环境

- Python 3.10 及以上
- 一个可用的 OpenAI 兼容模型接口
- 可选的 Tavily API Key，用于联网检索

建议先创建虚拟环境后再安装依赖。

## 安装依赖

当前仓库中还没有单独的 `requirements.txt`，按现有代码至少需要安装以下依赖：

```bash
pip install openai python-dotenv
```

如果你准备启用联网检索，还需要准备 Tavily 的 API Key，但检索本身使用的是标准库 `urllib`，不需要额外安装 Tavily SDK。

## 环境变量

在项目根目录创建 `.env` 文件，示例：

```env
API_KEY=your_api_key
BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4o-mini
TAVILY_API_KEY=your_tavily_api_key
```

说明：

- `API_KEY`：必填，大模型接口密钥
- `BASE_URL`：可选，默认是 OpenAI 接口地址；如果你使用兼容网关，可改成自己的地址
- `MODEL_NAME`：可选，默认是 `gpt-4o-mini`
- `TAVILY_API_KEY`：可选，不填时会跳过联网检索

## 使用方式

### 方式一：命令行传参

```bash
python game-writing-agent/main.py --gaeme_name "黑神话：悟空" --article_type "评测" --word 1200 --requirements "突出战斗体验和关卡设计"
```

### 方式二：交互式输入

```bash
python game-writing-agent/main.py
```

程序会依次提示输入：

- 游戏名称
- 文章类型
- 目标字数
- 额外要求

## 输出结果

程序最终会在控制台输出一篇 Markdown 文章，结构大致包括：

- 标题
- 正文
- 标签

审稿结果会在流程中生成，但当前默认格式化输出中没有单独展示。

## 设计说明

这个项目的核心思路是把“写一篇游戏社区文章”拆成多个职责明确的步骤：

- `OutlineAgent` 负责规划文章结构
- `WriterAgent` 负责根据提纲完成正文
- `HeadlineAgent` 负责生成候选标题
- `TagAgent` 负责生成社区标签
- `ReviewerAgent` 负责质量检查
- `WorkflowPipeline` 负责把所有步骤串起来

这种设计相比单次提示词直出更容易：

- 控制输出结构
- 复用不同阶段的提示词
- 单独替换某个环节
- 后续接入 Web 界面、API 服务或更多工具

## 与工作流文件的关系

仓库中的 `小黑盒工作流.yml` 保存了原始工作流配置，其中包括：

- 输入字段定义
- 检索节点
- 提纲生成节点
- 正文生成节点
- 标题与标签生成节点
- 审稿节点
- 最终模板拼接节点

`game-writing-agent/` 则是对这套流程的本地代码化实现，便于在 GitHub 上版本管理、二次开发和独立运行。

## 后续可改进方向

- 补充 `requirements.txt`
- 增加 `.env.example`
- 增加文章结果保存到文件的能力
- 将审稿意见一并输出或作为二次改写输入
- 增加测试用例和异常处理
- 封装为 Web 服务或桌面工具

## 许可说明

如果你准备公开发布到 GitHub，建议补充 `LICENSE` 文件，并根据你的使用需求选择合适的开源协议。
