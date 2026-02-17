import os
import sys
from signal_codec import SignalCodec

# 常量定义
BROKER_PID_FILE = 'broker.pid'

def main():
    """生产者主函数：接收命令行参数作为消息，发送给代理"""
    # 校验代理是否运行
    if not os.path.exists(BROKER_PID_FILE):
        print(f"错误：代理未运行，未找到{ BROKER_PID_FILE }文件", file=sys.stderr)
        sys.exit(1)
    # 读取代理PID
    with open(BROKER_PID_FILE, 'r') as f:
        broker_pid = int(f.read().strip())
    # 校验命令行参数（消息）
    if len(sys.argv) < 2:
        print(f"使用方法：python { sys.argv[0] } <要发送的消息>", file=sys.stderr)
        print(f"示例：python { sys.argv[0] } Hello, World!", file=sys.stderr)
        sys.exit(1)
    # 拼接消息（支持空格）
    message = ' '.join(sys.argv[1:])
    # 初始化编解码器并发送消息
    codec = SignalCodec()
    print(f"[PRODUCER] 准备发送消息: {message}")
    print(f"[PRODUCER] 目标代理PID: {broker_pid}")
    codec.send_message(message, broker_pid)
    print("[PRODUCER] 消息发送完成！")

if __name__ == '__main__':
    main()