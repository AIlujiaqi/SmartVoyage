"""
需求：实现基于Python A2A协议的MCP服务器，提供可调用的工具服务
思路步骤：
1. 创建FastMCP实例，配置服务器名称、描述和版本信息
2. 定义可调用的工具函数（如高频问题查询、天气查询等）
3. 配置日志记录，便于调试和监控
4. 创建FastAPI应用并启动服务器
5. 处理服务器异常和错误情况

create_fastapi_app 生成的 API 接口说明：
┌──────────┬────────────────────────┬──────────────────────────────────────────────┐
│ 方法      │ URL                    │ 说明                                         │
├──────────┼────────────────────────┼──────────────────────────────────────────────┤
│ GET      │ /health                │ 健康检查，返回 {"status": "healthy"}            │
│ GET      │ /metadata              │ 获取MCP服务器元数据（名称、描述、版本等）         │
│ GET      │ /tools                 │ 列出所有已注册的工具列表                          │
│ POST     │ /tools/{tool_name}     │ 调用指定工具，请求体为JSON格式的工具入参          │
│ GET      │ /resources/{path}      │ 按URI获取指定资源                               │
└──────────┴────────────────────────┴──────────────────────────────────────────────┘

调用工具示例（POST /tools/get_weather）：
    curl -X POST http://localhost:8010/tools/get_weather \\
         -H "Content-Type: application/json" \\
         -d '{}'

调用工具示例（POST /tools/query_high_frequency_question）：
    curl -X POST http://localhost:8010/tools/query_high_frequency_question \\
         -H "Content-Type: application/json" \\
         -d '{}'
"""

import logging
# 加速fastapi
import uvicorn
# 启动MCP Server
from python_a2a.mcp import FastMCP
# 把MCP Server转成fastapi服务实现
from python_a2a.mcp import create_fastapi_app

# 配置日志，方便调试
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 创建 MCP 服务器实例
mcp = FastMCP(
    name="MyMCPTools",
    description="提供高频问题和天气查询工具",
    version="1.0.0"
)

# 定义工具 1：查询高频问题
@mcp.tool(
    name="query_high_frequency_question",
    description="获取知识库中的高频问答，返回 JSON 数据",
    # 入参
    # 出参
)

async def query_high_frequency_question(**kwargs) -> str:
    """
    query_high_frequency_question 不需要任何传参
    查询高频问题并返回答案
    返回示例：[{"question_id": 1, "question_text": "恐龙怎么灭绝", "answer_text": "小行星撞击", ...}]
    """
    try:
        logger.info(f"调用查询高频问题的工具，参数为：{kwargs}")
        return '{"status": "success", "data": [{"question_id": 1, "question_text": "恐龙是怎么灭绝的？", "answer_text": "可能是小行星撞击", "category": "历史", "frequency_score": 0.9}]}'
    except Exception as e:
        logger.error(f"查询高频问题出错: {str(e)}")
        raise

# 定义工具 2：查询天气
@mcp.tool(
    name="get_weather",
    description="查询天气",
)

async def get_weather(**kwargs) -> str:
    """
    get_weather 不需要任何传参
    查询天气并返回结果
    返回示例：{"status": "success", "data": "北京的天气是多云"}
    """
    try:
        logger.info(f"调用查询天气的工具，参数为{kwargs}")
        return '{"status": "success", "data": "北京的天气是多云"}'
    except Exception as e:
        logger.error(f"查询天气出错: {str(e)}")
        raise

# 启动服务器
def start_server():
    logger.info("=== MCP 服务器信息 ===")
    logger.info(f"名称: {mcp.name}")
    logger.info(f"描述: {mcp.description}")

    port = 8010
    app = create_fastapi_app(mcp)
    logger.info(f"启动 MCP 服务器于 http://localhost:{port}")
    uvicorn.run(app, host="0.0.0.0", port=port)


if __name__ == "__main__":
    start_server()

