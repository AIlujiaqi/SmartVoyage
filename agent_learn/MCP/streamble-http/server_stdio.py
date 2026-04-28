"""
需求：实现基于streamable-http的MCP服务器，提供可调用的工具服务
思路步骤：
1. 创建FastMCP实例，配置服务器参数
2. 定义可调用的工具函数（如高频问题查询、天气查询等）
3. 启动streamable-http传输协议的服务器
"""

from mcp.server.fastmcp import FastMCP

# 实例化mcp
mcp = FastMCP("sdg"
              , log_level="INFO"
              , host="127.0.0.1"
              , port=8080
              )


# TODO 这里的mcp指的是上述实例化的fastmcp对象
@mcp.tool(
    # 工具名
    name="query_high_frequency_question",
    # 工具描述
    description="从知识库中检索常见问题解答（FAQ）,返回包含问题和答案的结构化JSON数据。",
)
async def query_high_frequency_question() -> str:
    """
    高频问题查询
    """
    try:
        print("调用查询高频问题的tool成功！！")
        return "高频问题是: 恐龙是怎么灭绝的？"
    except Exception as e:
        print(f"Unexpected error in question retrieval: {str(e)}")
        raise


@mcp.tool(
    name="get_weather",
    description="查询天气"
)
async def get_weather() -> str:
    """
    查询天气的tools
    """
    try:
        print("调用查询天气的tools")
        return "北京的天气是多云"
    except Exception as e:
        print(f"Unexpected error in question retrieval: {str(e)}")
        raise


if __name__ == "__main__":
    # transport: 已什么通信方式启动。 streamable-http、streamable-http、streamable-http
    mcp.run(transport="streamable-http")
