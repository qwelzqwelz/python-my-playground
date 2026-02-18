## 一、简介

- 基于 `mritd/shadowsocks` 镜像，结合 Subtrace 工具封装新镜像，实现对所有代理请求的监控，同时保留原镜像的启动逻辑。

## 二、构建与使用步骤

### 1. 构建新镜像

```bash
# 构建镜像，命名为ss-subtrace:latest
docker build -t ss-subtrace:latest .
```

### 2. 启动容器（兼容原启动逻辑，新增监控）

```bash
mkdir -p /var/logs/subtrace-logs

# 启动容器（挂载日志目录到宿主机，方便查看监控日志）
docker run -dt -p 6458:6458 \
  --name shadowsocks-monitor \
  --cap-add=SYS_PTRACE \
  -v /var/logs/subtrace-logs:/var/log/subtrace \
  -e SS_PASSWORD="sstest000=" \
  -e SS_PORT=6458 \
  -e SS_METHOD="aes-256-cfb" \
  ss-subtrace:latest
```

### 4. 查看监控日志

```bash
# 实时查看Subtrace监控日志
tail -f /var/logs/subtrace-logs/ss-monitor.log
```

## 三、实验结论

1. 可以监控 HTTP 请求
2. 无法监控 HTTPS 请求，会证书校验失败

# 四、核心要点

1. Dockerfile 中，需要用 ENTRYPOINT 覆盖启动命令
2. SS_CONFIG 等参数传递，需要添加 export
