#!/bin/bash
set -e

# 定义默认配置参数（可通过环境变量覆盖）
export SS_PORT=${SS_PORT:-6458};
export SS_METHOD=${SS_METHOD:-aes-256-cfb};
export SS_PASSWORD=${SS_PASSWORD:-sstest000=};
export SUBTRACE_LOG_FILE=${SUBTRACE_LOG_FILE:-/var/log/subtrace/ss-monitor.log};

# 关键修复：生成符合mritd/shadowsocks要求的JSON格式配置，设置到SS_CONFIG
export SS_CONFIG=$(
  cat <<EOF
[{
  "server":"0.0.0.0",
  "server_port":${SS_PORT},
  "password":"${SS_PASSWORD}",
  "method":"${SS_METHOD}"
}]
EOF
);

# 验证配置是否生成（调试用，可注释）
echo "Generated SS_CONFIG: ${SS_CONFIG}"

# 核心：用subtrace包裹镜像原生的启动命令（/entrypoint.sh），而非直接执行ss-server
echo "启动Shadowsocks并通过Subtrace监控请求..."
echo "参数 -s 0.0.0.0 -p ${SS_PORT} -m ${SS_METHOD} -k ${SS_PASSWORD}"
subtrace run -logfile /var/log/subtrace/ss-monitor.log -- /entrypoint.sh -m "ss-server" -s "-s 0.0.0.0 -p ${SS_PORT} -m ${SS_METHOD} -k ${SS_PASSWORD}"

tail -f /dev/null

# 保持容器运行（若进程退出，容器也退出）
wait $!