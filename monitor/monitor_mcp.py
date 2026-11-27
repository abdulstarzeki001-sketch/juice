from mcp.server.fastmcp import FastMCP
from urllib.request import build_opener, ProxyHandler
import json

mcp = FastMCP("star-local-monitor")
opener = build_opener(ProxyHandler({}))

@mcp.tool()
def local_health() -> dict:
    """Read only: check local API liveness and monitor availability."""
    result = {}
    for name, url in (
        ("api", "http://127.0.0.1:8888/health"),
        ("monitor", "http://127.0.0.1:8890/"),
    ):
        try:
            with opener.open(url, timeout=3) as response:
                status = response.status
                if name == "api":
                    data = json.loads(response.read(256))
                    result[name] = {"http": status, "ok": status == 200 and data == {"status": "ok"}}
                else:
                    result[name] = {"http": status, "ok": status == 200}
        except Exception:
            result[name] = {"ok": False}
    return result

if __name__ == "__main__":
    mcp.run(transport="stdio")
