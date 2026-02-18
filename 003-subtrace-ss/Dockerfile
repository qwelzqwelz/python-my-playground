# 基于原shadowsocks镜像（Alpine Linux系统）
FROM mritd/shadowsocks:latest

# 维护者信息（可选）
LABEL maintainer="your-name <your-email>"

# 显式设置默认shell为/bin/sh（适配Alpine）
SHELL ["/bin/sh", "-c"]

# 设置工作目录
WORKDIR /app

# 用/bin/sh执行apk命令，先更新源再安装curl，最后清理缓存
RUN apk update && \
    apk add --no-cache curl && \
    rm -rf /var/cache/apk/*

# 安装Subtrace（Linux版本，适配Alpine）
RUN curl -fsSL https://subtrace.dev/install.sh | sh

# 创建日志目录（用于存储Subtrace监控日志）
RUN mkdir -p /var/log/subtrace && chmod 777 /var/log/subtrace

# 复制启动脚本
COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh

# 暴露原shadowsocks端口（与原命令一致）
EXPOSE 6458

# 启动容器时执行脚本
ENTRYPOINT ["/app/start.sh"]
