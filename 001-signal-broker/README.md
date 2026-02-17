# 简介

> 原文：https://leandronsp.com/articles/you-dont-need-kafka-building-a-message-queue-with-only-two-unix-signals

- 基于 UNIX 信号系统，传递消息

# 运行步骤（按顺序执行，打开多个终端/命令行窗口）

#### 窗口1：启动消息代理

```bash
python broker.py
# 输出：[BROKER] 代理启动成功，PID: xxx → 等待消息
```

#### 窗口2：启动消费者（可启动多个，实现负载均衡）

```bash
python consumer.py
# 输出：[CONSUMER] 消费者启动成功，PID: yyy → 等待分发
```

**可选**：打开窗口3，再启动一个消费者，测试轮询分发。

#### 窗口4：启动生产者发送消息

```bash
# 示例1：发送简单消息
python producer.py Hello, World!
# 示例2：发送带空格的复杂消息
python producer.py 用UNIX信号实现的消息队列，太酷了！
```

### 预期运行效果

1. 生产者窗口：打印**发送成功**提示
2. 代理窗口：打印**接收消息并入队**→**分发消息到消费者PID**
3. 消费者窗口：打印**[CONSUMER] 接收到消息: xxx**
4. 启动多个消费者时，代理会**轮询**将消息分发到不同消费者，实现简单负载均衡
5. 关闭进程后，会自动清理PID文件/消费者注册信息

### 注意事项

1. **系统兼容性**：仅支持**Linux/macOS**（UNIX-like系统），Windows不支持SIGUSR1/SIGUSR2信号，无法运行
2. **进程权限**：需保证同一用户运行所有进程，否则会出现**权限不足**（os.kill失败）
3. **信号丢失**：若高频率发送消息，可适当增大`SIGNAL_DELAY`（如0.005），避免信号丢失
4. **异常处理**：代码做了基础的PID存活校验/文件校验，生产环境可补充更多异常处理
5. **多消费者**：消费者文件`consumers.txt`会自动维护在线PID，进程挂掉后会被过滤

### 核心逻辑与原文对齐点

1. 用**SIGUSR1表示0，SIGUSR2表示1**，通过位运算实现字节编解码
2. 消息以**NULL字节（0x00）**作为终止符，实现消息边界识别
3. 代理采用**队列缓存消息+轮询分发**，对应原文的消息队列逻辑
4. 生产者→代理→消费者的三层架构，完全复现原文的消息队列模型
5. 进程注册通过**文件持久化PID**实现，与原文的broker.pid/consumers.txt一致
