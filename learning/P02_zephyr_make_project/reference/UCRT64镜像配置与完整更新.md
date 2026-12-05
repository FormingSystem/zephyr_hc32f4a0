<!-- SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# 配置 MSYS2 镜像并完成 UCRT64 更新

在 Windows x64 上打开 MSYS2 UCRT64，按[终端检查](../P002_环境安装与源码准备_UCRT64.md#section-2-1)确认当前环境。接下来让 pacman 找到正确的软件仓库、验证下载地址并完成更新。保留原镜像列表，便于出现下载错误时恢复。

<a id="host-and-repository"></a>

## 2.2.1 主机架构、工具环境与开发板架构

换源时要下载的是在电脑上运行的工具，因此先看 **主机架构**，即运行 Windows 的电脑采用哪种处理器指令集。常见 Intel/AMD 64 位电脑使用 `x86_64`，也称 x64 或 AMD64；Windows ARM64 电脑使用 `aarch64`，也称 ARM64。旧称“x86”有时专指 32 位，对应这里的 `i686`，不要把它与 x64 混用。可以在 Windows“设置 → 系统 → 系统信息”的“系统类型”中确认自己的电脑。

开发板是另一个运行程序的设备。HC32 的 Cortex-M4 属于 32 位 ARM 微控制器；电脑通过交叉编译器生成供它运行的固件。**给 ARM 开发板编译程序，不会把电脑上的 UCRT64 工具变成 ARM64 工具**，也不需要因此改成 `clangarm64` 仓库。

MSYS2 将不同工具环境的包分开保存。UCRT64 和 CLANG64 都面向 x64 Windows，但工具链不同，因此仍有各自的仓库；CLANGARM64 则提供原生 ARM64 Windows 工具。Windows 11 ARM64 读者选择官网的 ARM64 安装入口，安装后打开 `clangarm64.exe`。安装器的架构与各组件的架构要分别看：当前 Bash 等 MSYS 通用工具仍通过 x64 模拟运行。这也解释了为什么 ARM64 电脑上的 MSYS 镜像目录仍可能是 `msys/x86_64/`。

| 使用场景 / 工具环境 | 原生工具架构 | pacman 仓库名 | 镜像站内对应的目录 |
| --- | --- | --- | --- |
| 本文主线：UCRT64 | `x86_64` | `ucrt64` | `msys2/mingw/ucrt64/` |
| x64 的 Clang 工具：CLANG64 | `x86_64` | `clang64` | `msys2/mingw/clang64/` |
| Windows ARM64 原生工具：CLANGARM64 | `aarch64` | `clangarm64` | `msys2/mingw/clangarm64/` |
| 旧环境 MINGW64 | `x86_64` | `mingw64` | `msys2/mingw/mingw64/` |
| 旧环境 MINGW32 | `i686` | `mingw32` | `msys2/mingw/mingw32/` |
| 各环境共用的 MSYS 通用工具 | 当前为 `x86_64` | `msys` | `msys2/msys/x86_64/` |

表中的旧环境用于读懂已有配置；新读者按本文使用 UCRT64。本文后续的 UCRT64 包名不直接适用于 CLANGARM64。ARM64 原生工具通常使用 `mingw-w64-clang-aarch64-` 包名前缀，是否有对应包要另行核对，也不能由换源成功推断本章全部 Zephyr 工具都已在 ARM64 主机验证。

这些目录由两份镜像列表描述：`mirrorlist.msys` 对应 Bash、Git 等通用工具，`mirrorlist.mingw` 供 UCRT64、CLANG64、CLANGARM64 等仓库共用。文件中的 `$arch` 和 `$repo` 是 **pacman 配置占位符**，不是让读者手工填写的 Bash 变量：

- `$arch` 由 pacman 的 `Architecture` 配置确定，当前这套 MSYS2 安装通常是 `x86_64`。MSYS 镜像使用 `msys/$arch/`。
- `$repo` 取自 `/etc/pacman.conf` 中的仓库段名，例如 `[ucrt64]` 对应 `ucrt64`。共用的 MinGW 镜像列表必须使用 `mingw/$repo/`，才能分别访问 `ucrt64`、`clangarm64` 等目录。

因此，即使在 x64 电脑上，**也不能把 MinGW 镜像统一写成 `mingw/$arch/` 或 `mingw/x86_64/`**。当 pacman 同步 UCRT64 时，错误模板会请求 `mingw/x86_64/ucrt64.db`，正确模板才会请求 `mingw/ucrt64/ucrt64.db`。同样，不要因使用 ARM64 电脑就把所有路径替换成 `aarch64`。

<a id="section-2-2-2"></a>

## 2.2.2 备份并写入中科大源与后备源

以下命令在 **MSYS2 的 Bash 终端**中执行，本文使用 UCRT64，ARM64 原生环境则使用 CLANGARM64；不要直接粘贴到 PowerShell 或 CMD。两种环境使用相同的占位符模板，无需手工替换架构名。配置文件位于当前 MSYS2 安装的 `/etc/pacman.d/`，其 Windows 路径可用 `cygpath -w /etc/pacman.d` 查看，与安装盘符无关。

先保存当前列表。下面仅在备份不存在时复制，重复操作不会覆盖首次备份；任何复制错误都应先处理，再继续写入：

```bash
# 当前位置：任意目录；终端：MSYS2 UCRT64 / CLANGARM64 的 Bash。
if [ ! -e /etc/pacman.d/mirrorlist.msys.before-cn ]; then
    cp /etc/pacman.d/mirrorlist.msys /etc/pacman.d/mirrorlist.msys.before-cn
fi
if [ ! -e /etc/pacman.d/mirrorlist.mingw.before-cn ]; then
    cp /etc/pacman.d/mirrorlist.mingw /etc/pacman.d/mirrorlist.mingw.before-cn
fi
```

确认备份成功后，用下面两组完整内容替换镜像列表：中科大优先，清华后备。原来的完整列表留在备份中；若有自己维护的其他源，也先确认它们已备份。采用替换写入，可以同时清除旧教程留下的错误首行和重复条目，重复执行也不会叠加服务器行。

```bash
# 当前位置：任意目录；终端：MSYS2 UCRT64 / CLANGARM64 的 Bash。
cat > /etc/pacman.d/mirrorlist.msys <<'EOF'
Server = https://mirrors.ustc.edu.cn/msys2/msys/$arch/
Server = https://mirrors.tuna.tsinghua.edu.cn/msys2/msys/$arch/
EOF
```

**对应 `mirrorlist.msys` 写入块第 2 行：** `>` 覆盖 `/etc/pacman.d/mirrorlist.msys`，而非追加内容。`<<'EOF'` 到独占一行的 `EOF` 之间是要写入的文字，结束标记前后不要加空格。`'EOF'` 的单引号阻止 Bash 提前展开 `$arch`，让 pacman 以后读取配置时再处理它。下面的 `mirrorlist.mingw` 块写入 `/etc/pacman.d/mirrorlist.mingw`；它的两个 `Server` 值使用 `$repo`，由 pacman 替换成当前仓库名。两份文件的占位符不能互换：

```bash
# 当前位置：任意目录；终端：MSYS2 UCRT64 / CLANGARM64 的 Bash。
cat > /etc/pacman.d/mirrorlist.mingw <<'EOF'
Server = https://mirrors.ustc.edu.cn/msys2/mingw/$repo/
Server = https://mirrors.tuna.tsinghua.edu.cn/msys2/mingw/$repo/
EOF
```

<a id="section-2-2-3"></a>

## 2.2.3 检查 pacman 实际使用的地址

只看文件首行，还无法确认占位符是否正确展开。用 `pacman-conf` 读取与 pacman 相同的配置，先核对当前环境、配置架构和启用的仓库：

```bash
# 当前位置：任意目录；终端：MSYS2 UCRT64 / CLANGARM64 的 Bash。只读检查。
echo "$MSYSTEM"
pacman-conf Architecture
pacman-conf --repo-list
```

**对应检查块第 2—4 行：** `echo "$MSYSTEM"` 确认环境，主线应为 `UCRT64`；`pacman-conf Architecture` 查询配置架构，应为 `x86_64`；`pacman-conf --repo-list` 列出启用的仓库名。Windows ARM64 上的 CLANGARM64 环境，第一项是 `CLANGARM64`，当前 MSYS 通用层的配置架构仍为 `x86_64`。不要仅凭 `uname -m` 判断电脑物理架构，它可能反映模拟运行的 MSYS 进程。

接着检查通用仓库，以及上一条命令实际列出的工具仓库。默认配置包含下面三个仓库时，可以逐条执行：

```bash
# 当前位置：任意目录；终端：MSYS2 UCRT64 / CLANGARM64 的 Bash。只读检查。
pacman-conf --repo msys Server
pacman-conf --repo ucrt64 Server
pacman-conf --repo clangarm64 Server
```

**对应 `pacman-conf --repo … Server` 的三个查询：** 第 2 行查 `msys`，第 3 行查 `ucrt64`，第 4 行查 `clangarm64`；每条输出该仓库已展开的中科大与清华地址。下面三项与这三个仓库一一对应：

```text
https://mirrors.ustc.edu.cn/msys2/msys/x86_64/
https://mirrors.ustc.edu.cn/msys2/mingw/ucrt64/
https://mirrors.ustc.edu.cn/msys2/mingw/clangarm64/
```

若某个仓库没有启用，就跳过对应查询，不需要为了检查它而新增仓库。若 UCRT64 的查询结果出现 `mingw/x86_64/`，说明还有错误配置，先重做 2.2.2；若错误地址仍存在，检查 `/etc/pacman.conf` 对应仓库段中是否直接写了 `Server` 或引用了另一份列表。

同步输出同时出现 `clangarm64`、`mingw32`、`mingw64` 等名称，并不表示选错电脑架构。`pacman -Syyu` 同步的是配置中所有启用的仓库索引，而当前终端的 `$MSYSTEM` 主要决定工具路径等环境。同步 ARM64 仓库索引也不等于安装了 ARM64 软件。

路径依据为官方实际使用的 [mirrorlist.mingw](https://github.com/msys2/MSYS2-packages/blob/master/pacman-mirrors/mirrorlist.mingw) 和 [pacman.conf](https://github.com/msys2/MSYS2-packages/blob/master/pacman/pacman.conf)；架构关系参照 [MSYS2 Environments](https://www.msys2.org/docs/environments/) 与 [ARM64 Support](https://www.msys2.org/docs/arm64/)。镜像服务参照[中科大使用帮助](https://mirrors.ustc.edu.cn/help/msys2.html)与[清华使用帮助](https://mirrors.tuna.tsinghua.edu.cn/help/msys2/)，核对日期为 2026-10-02。

<a id="section-2-2-4"></a>

## 2.2.4 刷新索引并完成系统更新

实际地址检查正确后，强制重新下载软件包索引，并升级已有软件包：

```bash
# 当前位置：任意目录；终端：UCRT64。
pacman -Syyu
```

选项 `-S` 使用软件仓库，选项 `yy` 强制刷新索引，选项 `u` 升级已安装包。按提示确认；如果核心组件更新要求关闭全部 MSYS2 进程，先保存其他 MSYS2 窗口里的工作，再允许关闭。

重新打开 **MSYS2 UCRT64**，继续完成更新：

```bash
# 当前位置：任意目录；终端：重新打开的 UCRT64。
pacman -Syu
```

直到没有待更新包再安装新工具。以后日常更新使用 `pacman -Syu` 即可，不必每次强制刷新。MSYS2 采用滚动更新，只支持完整升级；不要仅执行 `pacman -Sy` 后停在索引已更新、旧软件未升级的状态。关闭终端后继续更新的流程见 [Updating MSYS2](https://www.msys2.org/docs/updating/)。

<a id="section-2-2-5"></a>

## 2.2.5 根据错误类型排查与恢复

`404` 表示服务器上找不到所请求的文件，要先检查请求路径。若 `ucrt64.db`、`clang64.db` 等多个数据库一起失败，优先按 2.2.3 检查展开地址，特别是旧教程误写的 `mingw/$arch/`。后面即使还有正确的清华地址，前面的错误请求也可能触发“返回错误过多，将跳过该服务器”的警告，因此只在错误行后面追加正确行仍可能失败。

如果已经执行过旧版插入命令，按 2.2.2 重新写入两份列表，再检查实际地址并执行 `pacman -Syyu`。这会清理重复行及错误路径，不需要重装 MSYS2。若路径正确，只是个别软件包文件 404，才继续考虑镜像同步延迟；若连接超时，则检查网络或稍后重试。后备镜像可以提高可用性，但不能保证服务器故障时完全没有警告。

需要恢复换源前配置时，先确认 `.before-cn` 确实保存的是可用列表；如果备份时配置就已经错误，恢复也会带回错误。确认后逐条执行：

```bash
# 当前位置：任意目录；终端：UCRT64。恢复本节保存的原始列表。
cp /etc/pacman.d/mirrorlist.msys.before-cn /etc/pacman.d/mirrorlist.msys
cp /etc/pacman.d/mirrorlist.mingw.before-cn /etc/pacman.d/mirrorlist.mingw
pacman -Syyu
```

恢复后重新同步并完整升级。若报签名错误，先核对系统时间和官方密钥更新说明，不用关闭签名校验来绕过问题。恢复列表不会卸载已安装工具。

完成完整升级后，[回到第 2 章安装 Git 和下载工具](../P002_环境安装与源码准备_UCRT64.md#section-2-3)。
