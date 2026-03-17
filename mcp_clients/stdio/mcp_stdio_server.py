import sys
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Math Tools")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b

@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract two numbers."""
    return a - b

@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b

@mcp.tool()
def divide(a: int, b: int) -> float:
    """Divide two numbers."""
    if b == 0:
        raise ValueError("除数不能为 0")
    return a / b

if __name__ == '__main__':
    # 添加启动日志
    print(f"[DEBUG] 服务器启动中...", file=sys.stderr)
    print(f"[DEBUG] Python 路径：{sys.executable}", file=sys.stderr)
    print(f"[DEBUG] 工作目录：{sys.path}", file=sys.stderr)
    
    try:
        print(f"[DEBUG] 开始运行 MCP服务器 (stdio 模式)", file=sys.stderr)
        mcp.run(transport="stdio")
    except Exception as e:
        print(f"[ERROR] 服务器启动失败：{e}", file=sys.stderr)
        import traceback
        traceback.print_exc(file=sys.stderr)
        raise
