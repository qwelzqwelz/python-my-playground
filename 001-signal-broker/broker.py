import os
import signal
import threading
import queue
from signal_codec import SignalCodec

# 常量定义
PID_FILE = 'broker.pid'
CONSUMER_FILE = 'consumers.txt'
SIGNALS = [signal.SIGUSR1, signal.SIGUSR2]

class Broker:
    def __init__(self):
        self.codec = SignalCodec()  # 信号编解码器
        self.msg_queue = queue.Queue()  # 消息队列
        self.consumer_index = 0  # 消费者轮询索引（负载均衡）
        # 注册编解码回调：解码完成后加入消息队列
        self.codec.set_callback(self._on_message_decoded)
        # 初始化信号处理（主进程处理信号，解耦到队列）
        self.signal_queue = queue.Queue()
        self._register_signal_handler()

    def _register_signal_handler(self):
        """注册SIGUSR1/SIGUSR2处理函数，将位放入信号队列"""
        def handler(signum, frame):
            bit = 0 if signum == signal.SIGUSR1 else 1
            self.signal_queue.put(bit)
        # 注册两个用户信号
        for sig in SIGNALS:
            signal.signal(sig, handler)

    def _process_signals(self):
        """循环处理信号队列中的位，交给编解码器"""
        while True:
            bit = self.signal_queue.get()
            self.codec.accumulate_bit(bit)
            self.signal_queue.task_done()

    def _on_message_decoded(self, message):
        """编解码回调：消息解码完成，加入消息队列"""
        if message:
            self.msg_queue.put(message)
            print(f"[BROKER] 接收消息并入队: {message}")

    def _register_broker(self):
        """注册代理PID到文件，程序退出时删除"""
        with open(PID_FILE, 'w') as f:
            f.write(str(os.getpid()))
        # 注册退出钩子
        def cleanup():
            if os.path.exists(PID_FILE):
                os.remove(PID_FILE)
            print("[BROKER] 代理已退出，清理PID文件")
        import atexit
        atexit.register(cleanup)

    def _get_consumers(self):
        """获取在线消费者PID列表"""
        if not os.path.exists(CONSUMER_FILE):
            return []
        with open(CONSUMER_FILE, 'r') as f:
            # 过滤空行和无效PID
            pids = [int(line.strip()) for line in f if line.strip().isdigit()]
        # 校验PID是否存活（简单校验）
        alive_pids = []
        for pid in pids:
            try:
                os.kill(pid, 0)  # 发送0信号，仅校验PID是否存在
                alive_pids.append(pid)
            except OSError:
                continue
        return alive_pids

    def _distribute_messages(self):
        """循环分发消息到消费者（轮询策略）"""
        while True:
            try:
                # 非阻塞获取消息，无消息则休眠
                message = self.msg_queue.get(block=False)
            except queue.Empty:
                time.sleep(0.1)
                continue

            consumers = self._get_consumers()
            if not consumers:
                print("[BROKER] 无在线消费者，消息暂存")
                self.msg_queue.put(message)
                time.sleep(1)
                continue

            # 轮询选择消费者
            target_pid = consumers[self.consumer_index % len(consumers)]
            self.consumer_index += 1
            # 发送消息到消费者
            self.codec.send_message(message, target_pid)
            print(f"[BROKER] 分发消息: {message} → 消费者PID: {target_pid}")
            self.msg_queue.task_done()

    def start(self):
        """启动代理主流程"""
        self._register_broker()
        # 启动信号处理线程（后台守护）
        threading.Thread(target=self._process_signals, daemon=True).start()
        # 启动消息分发线程（后台守护）
        threading.Thread(target=self._distribute_messages, daemon=True).start()
        # 打印代理信息
        print(f"[BROKER] 代理启动成功，PID: {os.getpid()}")
        print("[BROKER] 等待生产者消息...")
        # 主进程挂起（防止退出）
        while True:
            time.sleep(1)

if __name__ == '__main__':
    import time
    broker = Broker()
    broker.start()