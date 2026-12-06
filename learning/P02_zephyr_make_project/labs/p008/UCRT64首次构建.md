<!-- SPDX-License-Identifier: Apache-2.0 -->

<a id="85_windows-ucrt64-明确工具和路径边界"></a>

# 在 UCRT64 下为 MPS2/AN386 构建 hello_world

在 Windows UCRT64 终端中调用原生 CMake，为 `samples/hello_world` 选择 `mps2/an386`。先确认终端调用的工具，再配置、构建并核对输出目录中的芯片与 UART。

执行前可回看[UCRT64 环境恢复](../../P003_主机工具与Python环境_UCRT64.md#section-3-2-2)与[P005 §5.3 的模块核验](../../P005_源码依赖与离线准备.md#53_先核验文件再让配置过程确认发现结果)；Windows SDK 的安装检查见 [UCRT64 核验 ARM 编译器](../../reference/用UCRT64安装Windows版Zephyr_SDK.md#section-4-2-4)。

本节在 UCRT64 使用 Windows 原生工具；目录写法见 [P002 的路径示例](../../P002_环境安装与源码准备_UCRT64.md#section-2-4)。

## 检查工具并准备终端

先确认使用 UCRT64 构建工具。下面的补装块只适用于 P003 尚未装齐、并且允许访问所用软件仓库的环境；已有工具的读者跳过它，直接执行下一块版本查询。离线读者先用准备好的安装材料补齐，不能把 pacman 在线补装当成构建必经步骤。

```bash
# Windows UCRT64；任意目录；仅缺少工具且允许访问软件仓库时执行。
pacman -S --needed mingw-w64-ucrt-x86_64-cmake \
  mingw-w64-ucrt-x86_64-ninja mingw-w64-ucrt-x86_64-dtc
```

工具就绪后，在当前终端激活项目环境并核对所用程序。源码与 SDK 的位置在此设置一次。

```bash
# UCRT64；从任意目录进入示例源码根，准备本次终端的工具环境。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
export ZEPHYR_BASE="$PWD"
export ZEPHYR_SDK_INSTALL_DIR="$PWD/../zephyr-sdk-1.0.1"
type -a cmake ninja python
cmake --version
ninja --version
dtc --version
```

确认 `cmake` 和 `ninja` 来自 `/ucrt64/bin`，`python` 来自项目的 `.venv`。模块来自本地归档时选 `zip`，清单项目已由 west 取得时选 `west`。
## 配置应用并选择模块来源


```bash
# UCRT64；已完成本节环境准备。以源码根为起点，配置 samples/hello_world。
(
set -e
cd "$ZEPHYR_BASE"
route=zip                  # 已用 west 取得清单项目时改为 west
module_args=()
case "$route" in
  zip)
    test -f ../modules/hal/cmsis/zephyr/module.yml
    test -f ../modules/hal/cmsis_6/CMSIS/Core/Include/core_cm4.h
    hal_dir="$(cygpath -am ../modules/hal)"
    module_args=("-DZEPHYR_MODULES=$hal_dir/cmsis;$hal_dir/cmsis_6")
    ;;
  west)
    west list cmsis cmsis_6 -f '{name} {abspath}'
    ;;
  *) echo 'route 应为 zip 或 west' >&2; exit 1 ;;
esac
cmake -S samples/hello_world -B "build/learning-tools/first-ucrt-$route" -G Ninja \
  -DBOARD=mps2/an386 "${module_args[@]}" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
)
```

<!-- parameter-lines:start -->
| 块内行号 | 参数 | 作用 |
| --- | --- | --- |
| 12 | `ZEPHYR_MODULES` | 在本地归档路线中指定完整模块列表。 |
| 19 | `-S`、`-B`、`-G` | 选择应用目录、构建目录和 Ninja 生成器。 |
| 20 | `BOARD`、`CMAKE_EXPORT_COMPILE_COMMANDS` | 选择 AN386，并生成编译命令清单。 |
<!-- parameter-lines:end -->

日志若出现 `samples/hello_world/G:/...`，按 [P012 的源码包路径故障](../../reference/UCRT64构建故障与源码依据.md#section-12-4-3)检查实际调用的 CMake 和缓存。

## 编译并核验芯片与控制台

配置完成后编译：

```bash
# UCRT64；已完成本节环境准备，route 应与配置时一致。
cd "$ZEPHYR_BASE"
route=zip
build_dir="build/learning-tools/first-ucrt-$route"
cmake --build "$build_dir" &&
test -s "$build_dir/zephyr/zephyr.elf" &&
grep -E '^CONFIG_(SOC_AN386|CPU_CORTEX_M4|UART_CMSDK_APB)=y$' "$build_dir/zephyr/.config" &&
grep -F 'zephyr,console =' "$build_dir/zephyr/zephyr.dts"
```

不删除整个 build。若同名目录曾由别的 Python、SDK 或 CMake 配置，保留现场，为这次配置选择新的输出目录，并同步修改配置与构建两处路径。

[从 ELF 追查配置与控制台](../../P008_选择应用与硬件目标并构建.md#firmware-formats)。
