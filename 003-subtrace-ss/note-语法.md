# Docker & Shell 核心知识点笔记

## 一、docker 中 entrypoint 和 cmd 指令的覆盖和继承关系

### 核心定义

- **ENTRYPOINT**：容器的“入口点”，定义容器启动时**固定执行的核心命令**，优先级更高，通常用于指定程序运行的基础逻辑（如镜像自带的启动脚本）。
- **CMD**：容器启动时的“默认参数”，用于为 ENTRYPOINT 补充参数，或在无 ENTRYPOINT 时指定默认执行命令，可被轻易覆盖。

### 核心关系（覆盖/继承）

| 镜像定义方式                        | 容器启动命令（docker run）        | 实际执行命令 | 核心结论                                  |
| ----------------------------------- | --------------------------------- | ------------ | ----------------------------------------- |
| 仅 CMD ["echo", "hello"]            | docker run 镜像                   | echo hello   | CMD 为默认命令，无覆盖则执行              |
| 仅 CMD ["echo", "hello"]            | docker run 镜像 world             | echo world   | 命令行参数**完全覆盖**CMD                 |
| ENTRYPOINT ["echo"] + CMD ["hello"] | docker run 镜像                   | echo hello   | CMD 作为 ENTRYPOINT 的默认参数            |
| ENTRYPOINT ["echo"] + CMD ["hello"] | docker run 镜像 world             | echo world   | 命令行参数**替换**CMD（补充给ENTRYPOINT） |
| 覆盖 ENTRYPOINT                     | docker run --entrypoint ls 镜像 / | ls /         | --entrypoint 参数可**强制覆盖**ENTRYPOINT |

### 关键补充

1. **继承性**：子镜像（FROM 基础镜像）会继承基础镜像的 ENTRYPOINT/CMD，若子镜像重新定义，则覆盖基础镜像的配置；
2. **exec 模式 vs shell 模式**：
    - exec 模式（推荐）：`ENTRYPOINT ["command", "arg1"]`，直接执行命令，无 shell 解析，环境变量需手动 export；
    - shell 模式：`ENTRYPOINT command arg1`，通过 `/bin/sh` 执行，会继承镜像的 shell 环境变量，但无法被命令行参数覆盖 ENTRYPOINT。

## 二、shell 变量的传递

### 2.1 子进程（export 与非 export）

#### 核心逻辑

shell 变量默认仅在**当前进程**生效，子进程是否能读取变量，取决于是否通过 `export` 声明为“环境变量”。

| 变量定义方式   | 当前进程可访问 | 子进程可访问 | 示例                                            |
| -------------- | -------------- | ------------ | ----------------------------------------------- |
| var=123        | ✅             | ❌           | 定义后执行 `bash` 进入子shell，echo $var 无输出 |
| export var=123 | ✅             | ✅           | 子shell中 echo $var 输出 123                    |

#### 关键知识点

- `export` 本质：将变量写入当前进程的“环境变量表”，子进程会继承父进程的环境变量表；
- 临时取消 export：`unset var`（删除变量）或 `export -n var`（仅取消环境变量属性，变量仍在当前进程生效）；
- 容器场景：Dockerfile 中 `ENV KEY=VALUE` 等价于 `export KEY=VALUE`，容器内所有进程（包括子进程）均可访问。

### 2.2 兄弟进程

#### 核心逻辑

兄弟进程（同一父进程的子进程）**无法直接共享变量**，因为进程间内存隔离，需通过“中间介质”传递：

| 传递方式           | 适用场景                 | 示例                                                                 |
|--------------------|--------------------------|----------------------------------------------------------------------|
| 写入文件           | 简单变量、非实时传递     | 进程A：`echo "var=123" > /tmp/var.txt`；进程B：`source /tmp/var.txt` |
| 管道（pipe）       | 实时字符流传递           | 进程A：`echo "123" \| cat`（进程B为cat，读取标准输入）                 |
| 环境变量+父进程    | 启动前传递固定参数       | 父进程：`export var=123`，再启动进程A/B（均为子进程，可读取）         |     |

#### 容器场景示例

- 容器启动脚本（父进程）export 变量后，启动的 `ss-server`、`subtrace` 等子进程（兄弟关系）均可读取该变量；
- 若未 export，兄弟进程无法访问，如 `mritd/shadowsocks` 镜像中未 export `SS_CONFIG` 会导致子进程报错。

### /bin/bash 与 /bin/sh

#### 核心区别

| 特性     | /bin/bash                                     | /bin/sh                                             |
| -------- | --------------------------------------------- | --------------------------------------------------- |
| 本质     | Bourne-Again Shell（增强版）                  | 通常是 ash（Alpine）/dash（Debian）的软链接，极简版 |
| 兼容性   | 兼容 sh，支持更多扩展语法（如数组、[[判断]]） | 仅支持 POSIX 标准语法，无扩展                       |
| 镜像场景 | 主流 Linux 发行版默认（如Ubuntu）             | Alpine Linux 默认（无 bash，仅 ash）                |
| 执行命令 | `bash -c "command"`                           | `sh -c "command"`                                   |

#### 核心坑点

1. 镜像兼容性：Alpine 镜像无 `/bin/bash`，仅提供 `/bin/sh`，直接用 `RUN bash -c "xxx"` 会报“找不到文件”；
2. 语法兼容：`/bin/sh` 不支持 `[[ ]]`、`array=()` 等 bash 扩展语法，需改用 POSIX 标准（如 `[ ]`、字符串拼接）；
3. Dockerfile 配置：可通过 `SHELL ["/bin/sh", "-c"]` 显式指定 shell，避免默认 bash 导致的执行失败（如 Alpine 镜像）。

### 核心知识点总结

1. Docker 指令：ENTRYPOINT 是核心启动命令（难覆盖），CMD 是默认参数（易覆盖），子镜像会覆盖基础镜像的 ENTRYPOINT/CMD；
2. Shell 变量：`export` 是变量传递给子进程的核心，兄弟进程需通过文件/管道共享变量；
3. Shell 兼容：Alpine 镜像仅支持 `/bin/sh`，需避免 bash 语法和命令，Dockerfile 可通过 `SHELL` 指令显式指定执行环境。
