<!-- SPDX-License-Identifier: Apache-2.0 -->

<a id="85_windows-ucrt64-明确工具和路径边界"></a>

# UCRT64 首次构建：为 AN386 编译 hello_world

在 Windows 上由 Bash 输入命令，运行 UCRT64 的原生 CMake、Ninja 和项目的 Windows Python。构建对象是 [hello_world](../../../../zephyr/samples/hello_world/CMakeLists.txt)，目标是 `mps2/an386`。与 Linux 路线最容易混淆的地方，是哪种路径会交给 Windows 程序。

## 在同一个 UCRT64 窗口准备工具

先[恢复项目 Python](../../P003_主机工具与Python环境_UCRT64.md#section-3-2-2)，确认 [ARM 编译器](../../reference/用UCRT64安装Windows版Zephyr_SDK.md#section-4-2-4)和[模块源码](../../P005_源码依赖与离线准备.md#53_先核验文件再让配置过程确认发现结果)已就位。[资源管理器和 Bash 的路径写法](../../P002_环境安装与源码准备_UCRT64.md#section-2-4)

**工具尚未装齐时**，可联网的环境使用下面的补装命令；离线环境使用准备好的安装材料。工具已经齐备可直接进入版本检查。

```bash
# Windows UCRT64；任意目录；仅缺少工具且允许访问软件仓库时执行。
pacman -S --needed mingw-w64-ucrt-x86_64-cmake \
  mingw-w64-ucrt-x86_64-ninja mingw-w64-ucrt-x86_64-dtc
```

**检查本窗口实际调用的程序。** 在随后的输出中，`cmake` 和 `ninja` 应来自 `/ucrt64/bin`，`python` 应来自源码目录里的 `.venv`。下面导出的两个路径会传给本窗口启动的进程。

```bash
# UCRT64，在已准备的 Zephyr 源码根执行。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
export ZEPHYR_BASE="$PWD"
export ZEPHYR_SDK_INSTALL_DIR="$PWD/../zephyr-sdk-1.0.1"
type -a cmake ninja python
cmake --version
ninja --version
dtc --version
```

## 将模块目录交给 Windows CMake

若模块来自归档，保留 `route=zip`。Bash 用 `cygpath -am` 把模块的父目录写成 Windows 可识别的绝对路径，再将两个模块放在同一个 `ZEPHYR_MODULES` 参数中。若已在正确的 west 工作区完成同步，改为 `route=west` 并核对列出的项目路径。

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
# -S 选择 hello_world，-B 保存本次缓存，-G Ninja 生成构建规则。BOARD 选择 mps2/an386。
# route=zip 时把两个 CMSIS 根合为一个 ZEPHYR_MODULES 参数；west 时数组为空，由已有工作区提供项目根。
# CMAKE_EXPORT_COMPILE_COMMANDS=ON 导出 compile_commands.json，可查 main.c 用的编译器和头文件路径。
cmake -S samples/hello_world -B "build/learning-tools/first-ucrt-$route" -G Ninja \
  -DBOARD=mps2/an386 "${module_args[@]}" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
)
```

![UCRT64 显式传入两个 CMSIS 根，配置 AN386](../../assets/p007-ucrt-zip.svg)

只把 `route` 改成 `west`，模块参数数组就为空。下面从同一条 CMake 命令追到工作区提供的根。两次配置写入不同目录，分别检查 `zephyr_modules.txt` 和 `compile_commands.json`。

![UCRT64 从已有 west 工作区取得项目根并生成规则](../../assets/p007-ucrt-west.svg)

如果日志把 Windows 盘符接到了 `samples/hello_world/` 后面，先[检查原生 CMake 的实际路径及其缓存](../../reference/UCRT64构建故障与源码依据.md#section-12-4-3)。同名目录如果已有另一套工具生成的缓存，保留现场，给配置及下方构建命令同时换用新的输出目录。

## 运行 Ninja，再查控制台指向哪个实例

配置通过后，在同一窗口执行下面的命令，保持两处 `route` 一致。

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

| 到构建目录看 | 本例应能确认的结果 |
| --- | --- |
| `zephyr/zephyr.elf` | 编译器和链接器已经为这次配置生成固件。运行效果还要在模拟器或硬件上观察。 |
| `zephyr/.config` | `CONFIG_SOC_AN386=y`、`CONFIG_CPU_CORTEX_M4=y`、`CONFIG_UART_CMSDK_APB=y` 分别对应芯片、内核与串口驱动。 |
| `zephyr/zephyr.dts` | 在 `chosen` 中找到 `zephyr,console`，顺着引用定位控制台设备。 |

[回到第 7 章，将固件与输入文件逐项对上](../../P007_选择应用与硬件目标并构建.md#firmware-formats)
