import os
import signal
import threading
import queue
from signal_codec import SignalCodec
import time

# 常量定义
CONSUMER_FILE = 'consumers.txt'
SIGNALS = [signal.SIGUSR1, signal.SIGUSR2]

class Consumer:
    def __init__(self):
        self.codec = SignalCodec()
        # 注册编解码回调：接收到消息后打印
        self.codec.set_callback(self._on_message_received)
        # 信号队列解耦（避免信号处理函数阻塞）
        self.signal_queue = queue.Queue()
        self._register_signal_handler()

    def _register_signal_handler(self):
        """注册信号处理函数，将位放入信号队列"""
        def handler(signum, frame):
            bit = 0 if signum == signal.SIGUSR1 else 1
            self.signal_queue.put(bit)
        for sig in SIGNALS:
            signal.signal(sig, handler)

    def _process_signals(self):
        """循环处理信号队列，交给编解码器"""
        while True:
            bit = self.signal_queue.get()
            self.codec.accumulate_bit(bit)
            self.signal_queue.task_done()

    def _on_message_received(self, message):
        """接收到消息的回调函数"""
        print(f"\n[CONSUMER] 接收到消息: {message}")

    def _register_consumer(self):
        """注册消费者PID到文件，退出时注销"""
        pid = os.getpid()
        # 追加PID到文件
        with open(CONSUMER_FILE, 'a+') as f:
            f.seek(0)
            content = f.read()
            if str(pid) not in content:  # 避免重复注册
                f.write(f"{pid}\n")
        # 注册退出钩子，注销PID
        def cleanup():
            if os.path.exists(CONSUMER_FILE):
                with open(CONSUMER_FILE, 'r') as f:
                    lines = [line.strip() for line in f if line.strip() != str(pid)]
                with open(CONSUMER_FILE, 'w') as f:
                    f.write('\n'.join(lines) + '\n')
            print(f"[CONSUMER] 消费者已退出，PID: {pid}")
        import atexit
        atexit.register(cleanup)

    def start(self):
        """启动消费者主流程"""
        self._register_consumer()
        # 启动信号处理线程（后台守护）
        threading.Thread(target=self._process_signals, daemon=True).start()
        # 打印消费者信息
        print(f"[CONSUMER] 消费者启动成功，PID: {os.getpid()}")
        print("[CONSUMER] 等待代理分发消息...")
        # 主进程挂起
        while True:
            time.sleep(1)

if __name__ == '__main__':
    consumer = Consumer()
    consumer.start()