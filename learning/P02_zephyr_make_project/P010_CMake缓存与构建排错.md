---
id: learning.zephyr.chapter-010
title: 从构建目录读懂一次 Zephyr 构建
kind: engineering
status: maintained
domains: [zephyr, cmake, tools]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 10 章　从构建目录读懂一次 Zephyr 构建

拿到一个刚编过的目录，先别重新配置。上次选了哪个应用、哪块板、哪一套编译器？如果编译命令还在引用旧路径，又该从哪里查起？

先在 `CMakeCache.txt` 中找配置时采用的值，再在 `build.ninja` 或编译数据库中找实际生成的命令。上一章从 `target_sources(app PRIVATE src/main.c)` 追到源文件，这一章从留下的结果倒查同一次构建。

<a id="section-10-1"></a>

## 10.1 一次构建留下什么

沿用 [P007 首次构建](P007_选择应用与硬件目标并构建.md) 的 UCRT64 归档路线。命令中的 `-S samples/hello_world` 指向应用，`-B build/learning-tools/first-ucrt-zip` 指定输出位置。以下文件名都从这个输出目录算起。用 west 或 P007 做过同一单镜像构建的读者也可以读自己的输出目录。

![既有构建目录和新目录中，配置依赖、生成规则、编译和链接的去向](assets/p010-cache-and-reconfigure.svg)

本例启用了编译数据库导出。在同一目录修改 `prj.conf` 后，可从 Ninja 的重新生成命令追到新的 `.config`。只改已经入选的 `main.c` 时，先看该目标的编译与链接命令。

### 上次加的参数，这次没写，为什么还在

假设为了检查编译命令，上次传了 `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`。这次只运行 `cmake --build`，构建后端沿用原规则。即使重新配置，CMake 也会先载入这个目录的缓存。先决定想改变哪一层，再选操作。

| 想得到的结果 | 在相同的 `-B` 目录重新配置时怎么做 | 仍要检查什么 |
| --- | --- | --- |
| 明确关闭这项功能 | `-DCMAKE_EXPORT_COMPILE_COMMANDS=OFF` | 应用是否用普通变量另给了值 |
| 交回默认规则决定 | `-UCMAKE_EXPORT_COMPILE_COMMANDS` | 环境或脚本能重新建立缓存项，旧 JSON 也可能还在 |
| 让另一份构建保留原选择 | 给第二份构建换 `-B`，用 west 则换 `-d` | 旧目录原封不动，新目录仍会读环境与工程脚本 |

用 west 时，前两行的参数放在 `--` 后。`-D名称=` 会留下一个已定义的空值，`-U名称` 才删除匹配的缓存项。例如 Zephyr 判断 `NOT DEFINED CONF_FILE` 后才自动找主配置文件，想恢复自动选择，应移除显式设置。查看缓存时，`cmake -N -LAH` 只列出公开条目，必要时在 `CMakeCache.txt` 查 `INTERNAL` 项。[本章配套的设置与恢复实验](reference/CMake缓存的设置与恢复实验.md)

沿图中的硬件描述打开 `zephyr/zephyr.dts`，搜索 `zephyr,console = &uart0;`，再找 `uart0: uart@40004000`。<span style="color:var(--typora-code-color-18794e, #18794e)">这两处把本次控制台连到了一个具体硬件地址</span>。

再看软件配置，在 `zephyr/.config` 可读到 `CONFIG_UART_CMSDK_APB=y`。P009 里的串口库规则读这个开关，把驱动加入编译任务。

即使此刻还没有运行 Ninja，已经可以从生成的清单看到它准备编哪个文件。

<a id="cmake-result-check"></a>
<a id="section-10-2"></a>
<a id="section-10-2-1"></a>
<a id="section-10-2-2"></a>

## 10.2 从记录中认出应用和工具链

先确认查的是哪一次配置。下面的命令默认读 P007 首次构建的直接 CMake 路线；若要读 west 路线的结果，在同一 UCRT64 终端先执行 `export AN386_BUILD_DIR=build/learning-tools/first-ucrt-west`。两条查询使用同一个目录。

```bash
# UCRT64，在已按 P007 首次构建设置 ZEPHYR_BASE 的终端执行。
cd "$ZEPHYR_BASE"
build_dir="${AN386_BUILD_DIR:-build/learning-tools/first-ucrt-zip}"
grep -E '^(CMAKE_HOME_DIRECTORY|BOARD|ZEPHYR_SDK_INSTALL_DIR|Zephyr-sdk_DIR|CMAKE_C_COMPILER):' "$build_dir/CMakeCache.txt"
grep '"cmsis_6"' "$build_dir/zephyr_modules.txt"
```

`CMakeCache.txt` 每项写成 `名字:类型=值`。先看 `CMAKE_HOME_DIRECTORY` 是否以 `samples/hello_world` 结尾，再看 `BOARD` 是否为 `mps2/an386`。如果第一项指向整个 Zephyr 源码根，当前目录就无法作为这次应用构建的依据，应先核对原配置命令的 `-S` 和 `-B`。第二条查询显示 Zephyr 识别出的 CMSIS 模块路径；模块提供头文件，SDK 则提供编译器。

在本例的 P007 首次构建目录里，SDK 的两项记录是：

```text
ZEPHYR_SDK_INSTALL_DIR:INTERNAL=G:/zephyr_practice/zephyr-sdk-1.0.1
Zephyr-sdk_DIR:PATH=G:/zephyr_practice/zephyr-sdk-1.0.1/cmake
```

两行路径有相同的前半段，各自回答一个问题。自己的安装盘符可以不同。

- `ZEPHYR_SDK_INSTALL_DIR` 给出 Zephyr 在哪里搜索 SDK。本例指向 `zephyr-sdk-1.0.1`。
- `Zephyr-sdk_DIR` 记录 CMake 在哪里找到了 SDK 的包配置文件。本例还要进入 SDK 的 `cmake` 子目录。

要核实编译应用时会调用谁，打开同一目录的 `compile_commands.json`。每个条目对应一个源文件，下面只打印 `hello_world` 的那一条。

```bash
# UCRT64，在已按 P007 首次构建设置 ZEPHYR_BASE 的终端执行。
cd "$ZEPHYR_BASE"
build_dir="${AN386_BUILD_DIR:-build/learning-tools/first-ucrt-zip}"
.venv/Scripts/python.exe -X utf8 - "$build_dir/compile_commands.json" <<'PY'
import json
import sys
from pathlib import Path

entries = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
for entry in entries:
    source = Path(entry["directory"]) / entry["file"]
    if source.resolve() == Path("samples/hello_world/src/main.c").resolve():
        print(entry.get("command") or entry["arguments"])
        break
else:
    raise SystemExit("这份编译清单没有 hello_world 的 main.c，请核对应用目录。")
PY
```

从打印结果两头往中间读：开头的 `arm-zephyr-eabi-gcc.exe` 应位于所选 SDK，输入文件应是刚才在应用脚本中看到的 `src/main.c`，中间的 `-mcpu=cortex-m4` 对应 AN386 的内核。

编译数据库记录的是生成阶段安排的命令；要观察实际执行，在上述终端运行 `cmake --build "$build_dir" --verbose`。若输入和产物都是最新的，Ninja 可以直接报告无需重编。

<a id="input-lifetime"></a>
<a id="section-10-1-1"></a>
<a id="section-10-1-2"></a>
<a id="section-10-3"></a>

## 10.3 换了终端里的 SDK，为何仍用旧编译器

普通 CMake 工程也会遇到这个问题的前半段：`-D名字=值` 把值写进所选构建目录，关闭终端后仍然保留。在脚本中写 `${名字}` 时，CMake <span style="color:var(--typora-code-color-175cd3, #175cd3)">先查当前可见的普通变量，再查同名缓存项</span>；要专门读启动进程时的环境，则写 `$ENV{名字}`。环境和缓存同时给了 SDK 路径，究竟取哪个，要看 Zephyr 怎样写它的 SDK 查找脚本。

打开 [cmake/modules/FindZephyr-sdk.cmake](../../zephyr/cmake/modules/FindZephyr-sdk.cmake)，搜索 `zephyr_get(ZEPHYR_SDK_INSTALL_DIR)`。脚本先调用这行取得搜索位置，随后在显式指定位置并加载 SDK 的分支执行：

```cmake
find_package(Zephyr-sdk ${Zephyr-sdk_FIND_VERSION_COMPLETE}
             REQUIRED QUIET CONFIG HINTS ${ZEPHYR_SDK_INSTALL_DIR} NO_DEFAULT_PATH
)
```

这里的 `HINTS` 把取到的位置交给 CMake 去找 SDK 包。这个位置可以是一套 SDK 的根，也可以是包含多个版本的上级目录。要知道传进去的究竟是哪一个值，再打开 [cmake/modules/extensions.cmake](../../zephyr/cmake/modules/extensions.cmake)（[实验版 25c8f4a2](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/cmake/modules/extensions.cmake)），在 `function(zephyr_get` 中找下面两行。第一行规定尝试顺序，第二行位于选中环境值的分支：

```cmake
set(scopes "sysbuild_local;sysbuild_global;CACHE;snippets;ENV;current")
```

```cmake
set(${var} $ENV{${var}} CACHE INTERNAL "Cached environment variable ${var}")
```

把 `var` 换成本例的 `ZEPHYR_SDK_INSTALL_DIR` 来读。在这次不含 snippets 的单镜像构建中，若首次配置只有环境提供 SDK A，函数就把 A 写进缓存。

第二次在终端改成 SDK B，<span style="color:var(--typora-code-color-b54708, #b54708)">仍对原目录配置</span>，函数会先在 `CACHE` 找到 A，取到值便返回。于是传给 `HINTS` 的仍然是 A。这个顺序来自 Zephyr 函数；同一工程里采用 `MERGE` 的额外模块列表还会合并多个来源。

确实要更换工具链时，保留旧目录，用新的 `-B` 配置同一应用，再比较 10.2 的两行和实际编译器路径。即使改了搜索提示，原目录里还可能保留有效的 `Zephyr-sdk_DIR`。只想撤销一项可变设置时，可以用 `-U 名字` 在重配时移除该缓存项；要观察这个动作，可单独做[使用日志级别演示设置与恢复的实验](reference/CMake缓存的设置与恢复实验.md)。

<a id="section-10-2-3"></a>

## 10.4 从第一处失败找回工程输入

假设编译 Cortex-M 源文件时，第一条错误是找不到 `core_cm4.h`。这时 Ninja 已经开始执行编译任务，可以从失败的文件向前追三步：

1. 在这次构建的 `compile_commands.json` 找到该源文件，检查 `-I` 列表里有没有以 `CMSIS/Core/Include` 结尾的目录。编译器会在这个目录下拼出 `core_cm4.h`。
2. 在磁盘上打开拼出的路径。文件缺失时回到模块获取步骤；文件存在却缺少 `-I` 时，继续查谁应当添加目录。
3. 在同一输出目录的 `zephyr_modules.txt` 查 `cmsis_6`。若没有记录，回查传入的模块根；已有记录，则打开 Zephyr 的 `modules/cmsis_6/CMakeLists.txt`，检查它在 `if(CONFIG_CPU_CORTEX_M)` 下加入的头文件目录。[P009 的 CMSIS 接入实例](reference/从CMSIS头文件反查模块入口.md#section-9-3-2)

| 最先出现问题的位置 | 可以据此检查的工程输入 |
| --- | --- |
| CMake 找不到应用或 Zephyr 包 | 检查 `-S` 指向的目录是否有应用脚本，再检查该脚本的 `find_package(Zephyr …)` 能否找到源码包。 |
| 配置选中了另一块板或另一套 SDK | 对照 10.2 的应用、板和 SDK 记录，再用独立的构建目录验证新的选择。 |
| Ninja 开始执行，编译或链接失败 | 读第一条失败任务和诊断。编译缺头文件查包含目录；链接缺符号查提供实现的源文件或库是否进入目标。 |
| 已有 ELF，串口没有预期输出 | 核对下载或模拟运行的是哪份镜像，再查控制台节点与驱动初始化。[从镜像到运行](P011_从固件镜像到启动与运行验证.md) |

下载时的代理认证和配置时 Python 打不开 YAML 各有自己的报错现场。[按原始诊断核对 UCRT64 故障](reference/UCRT64构建故障与源码依据.md)

---

[P009 Zephyr 的 CMake 输入与依赖发现](P009_Zephyr的CMake输入与依赖发现.md) · [P03 P003 自定义源码模块与配置开关](../P03_zephyr_project_architecture/P003_自定义源码模块与配置开关.md)

上一章　[第 9 章 · Zephyr 的 CMake 输入与依赖发现](P009_Zephyr的CMake输入与依赖发现.md)　·　下一章　[第 11 章 · 从固件镜像到启动与运行验证](P011_从固件镜像到启动与运行验证.md)
