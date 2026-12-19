#!/usr/bin/env python3
"""启动器：EVA 原后端 + native-live 新界面。

做法是在同一个进程里导入 Project-EVA 自带的 server 模块，把它的首页换成打包后的新界面，
其余接口原样保留。Project-EVA 目录里的任何文件都不需要修改。

用法：python3 native-live/serve.py [--port 8890] [--data ../local-data]
"""
import argparse
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
RUN = HERE.parent
sys.path.insert(0, str(RUN / "Project-EVA/apps/eva-server/integration"))
sys.path.insert(0, str(HERE))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8890)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--data", default=str(RUN / "local-data"))
    args = parser.parse_args()

    import build
    build.build()
    import server
    from starlette.responses import HTMLResponse
    from starlette.routing import Route
    import uvicorn

    data = pathlib.Path(args.data)
    if not (data / "eva.sqlite").exists():
        sys.exit(
            "数据目录尚未初始化：%s\n请先执行：\n"
            "  python3 Project-EVA/apps/eva-server/integration/server.py init --data %s\n"
            "（会提示设置一个至少 12 位的密码）" % (data, data)
        )
    app = server.build(str(data))
    page = (HERE / "dist/workspace.html").read_text(encoding="utf-8")

    async def home(request):
        return HTMLResponse(page)

    # 新首页插在最前面，原来的 0.2.0 页面仍然保留在后面，不影响项目自带测试
    app.router.routes.insert(0, Route("/", home))
    print("EVA 已启动：http://%s:%d/" % (args.host, args.port))
    uvicorn.run(app, host=args.host, port=args.port, workers=1, proxy_headers=False)


if __name__ == "__main__":
    main()
