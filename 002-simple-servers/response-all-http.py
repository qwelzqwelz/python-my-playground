from http.server import BaseHTTPRequestHandler, HTTPServer
import argparse

# 自定义请求处理器：响应所有请求
class SimpleHandler(BaseHTTPRequestHandler):
    # 处理所有HTTP方法（GET/POST/PUT等）
    def do_ALL(self):
        # 设置响应状态码：200 OK
        self.send_response(200)
        # 设置响应头（指定内容类型为纯文本）
        self.send_header('Content-type', 'text/plain; charset=utf-8')
        self.end_headers()
        # 响应内容（包含端口信息）
        response = (
            f"已收到请求！\n"
            f"请求方法：{self.command}\n"
            f"请求路径：{self.path}\n"
            f"服务器绑定端口：{self.server.server_address[1]}"
        )
        # 发送响应体（需编码为bytes）
        self.wfile.write(response.encode('utf-8'))

    # 映射所有HTTP方法到do_ALL处理函数
    do_GET = do_ALL
    do_POST = do_ALL
    do_PUT = do_ALL
    do_DELETE = do_ALL
    do_HEAD = do_ALL

def main():
    # 1. 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='最简HTTP服务器，可指定绑定端口')
    # 2. 添加端口参数：-p/--port，类型为整数，默认值10019，帮助信息
    parser.add_argument(
        '-p', '--port',
        type=int,
        default=10019,
        help='服务器绑定的端口号（默认：10019）'
    )
    # 3. 解析命令行参数
    args = parser.parse_args()
    port = args.port

    # 校验端口合法性（可选，避免无效端口）
    if not (1 <= port <= 65535):
        print(f"错误：端口号 {port} 无效，需在 1-65535 范围内")
        return

    # 启动服务器
    try:
        # 绑定地址（'' 表示监听所有网卡）和指定端口
        server_address = ('', port)
        httpd = HTTPServer(server_address, SimpleHandler)
        print(f"服务器已启动，监听端口 {port}...")
        print(f"访问测试：http://localhost:{port} 或 curl http://localhost:{port}")
        # 持续运行服务器
        httpd.serve_forever()
    except KeyboardInterrupt:
        # 捕获Ctrl+C，优雅关闭服务器
        httpd.server_close()
        print(f"\n端口 {port} 的服务器已停止")
    except OSError as e:
        # 处理端口占用、权限不足等异常
        print(f"启动失败：{e}")

if __name__ == '__main__':
    """
    启动命令：
    python3 -u response-all-http.py -p 10018
    """
    main()