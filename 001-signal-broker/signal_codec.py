import os
import signal
import time

class SignalCodec:
    SIGNAL_DELAY = 0.001  # 信号发送延迟，保证接收方处理
    SIG_MAP = {0: signal.SIGUSR1, 1: signal.SIGUSR2}  # 0→SIGUSR1，1→SIGUSR2

    def __init__(self):
        self.accumulator = 0  # 位累加器
        self.position = 0     # 位位置（0-7，对应1字节）
        self.buffer = []      # 字节缓存，拼接成最终消息
        self.callback = None  # 消息解码完成后的回调函数

    def set_callback(self, callback):
        """设置消息解码完成的回调函数"""
        self.callback = callback

    def accumulate_bit(self, bit):
        """累加位，凑够1字节后处理，接收到NULL(0)时触发回调"""
        self.accumulator += (bit << self.position)
        self.position += 1

        # 凑够8位（1字节），开始解析
        if self.position == 8:
            if self.accumulator == 0:  # NULL终止符，消息完成
                if self.callback and self.buffer:
                    # 字节数组转UTF-8字符串
                    decoded = bytes(self.buffer).decode('utf-8', errors='replace')
                    self.callback(decoded)
                self.buffer.clear()
            else:  # 普通字节，加入缓存
                self.buffer.append(self.accumulator)
            # 重置累加器和位置
            self.accumulator = 0
            self.position = 0

    def send_message(self, message, target_pid):
        """将消息编码为位，通过SIGUSR1/SIGUSR2发送给目标进程"""
        # 遍历消息每个字节
        for byte in message.encode('utf-8'):
            # 从最低位(LSB)到最高位(MSB)提取8位
            for i in range(8):
                bit = (byte >> i) & 1
                # 发送对应信号
                os.kill(target_pid, self.SIG_MAP[bit])
                time.sleep(self.SIGNAL_DELAY)
        # 发送NULL终止符（8个0→8次SIGUSR1）
        for _ in range(8):
            os.kill(target_pid, signal.SIGUSR1)
            time.sleep(self.SIGNAL_DELAY)
            