<!-- SPDX-License-Identifier: Apache-2.0 -->

<a id="83_linux-bash-完成配置和构建"></a>

# Linux 首次构建：为 AN386 编译 hello_world

把 `~/zephyrproject/zephyr` 中的 [hello_world](../../../../zephyr/samples/hello_world/CMakeLists.txt) 编译为 `mps2/an386` 的固件。第一次使用 Ninja；页末另有 Make 实验，便于在相同应用和硬件上比较生成规则。

## 用 Linux 工具链生成 Ninja 规则

按 [Linux 环境准备](../../P002_环境安装与源码准备_Linux.md#section-2-6)确认 SDK 和源码上一级的 `.venv/` 可用，再[核对 CMSIS 模块](../../P005_源码依赖与离线准备.md#53_先核验文件再让配置过程确认发现结果)。如果 SDK 在其他位置，修改下方的 `SDK`。这段命令使用子 shell，遇到错误就在当前步骤停下。

```bash
# Linux Bash。按 P002 Linux 准备源码、venv 和 SDK，按 P005 核验模块。
(
set -e
cd ~/zephyrproject/zephyr
source ../.venv/bin/activate
route=zip                       # 正确 west 工作区可改为 west
SRC="$PWD"
SDK="$HOME/zephyr-sdk-1.0.1"
PY="$(python -c 'import sys; print(sys.executable)')"
BUILD="$SRC/build/learning-tools/first-linux-$route"
export ZEPHYR_BASE="$SRC"
test -f "$SRC/samples/hello_world/CMakeLists.txt"
test -f "$SDK/cmake/Zephyr-sdkConfig.cmake"
"$SDK/gnu/arm-zephyr-eabi/bin/arm-zephyr-eabi-gcc" --version
python -m pip check
cmake --version
ninja --version
MODULE_ARGS=()
case "$route" in
  zip)
    CMSIS="$(cd ../modules/hal/cmsis && pwd)"
    CMSIS6="$(cd ../modules/hal/cmsis_6 && pwd)"
    test -f "$CMSIS/zephyr/module.yml"
    test -f "$CMSIS6/CMSIS/Core/Include/core_cm4.h"
    MODULE_ARGS=("-DZEPHYR_MODULES=$CMSIS;$CMSIS6")
    ;;
  west)
    python -m west topdir
    python -m west list cmsis cmsis_6 -f '{name} {abspath}'
    ;;
  *) printf 'route 只能为 zip 或 west\n' >&2; exit 1 ;;
esac
# -S 选择 hello_world，-B 保存本次缓存，-G Ninja 生成构建规则。BOARD 选择 mps2/an386。
# Zephyr_DIR 指向 ZephyrConfig.cmake 所在目录。PYTHON_EXECUTABLE 和 Python3_EXECUTABLE 都指向项目 venv。
# ZEPHYR_SDK_INSTALL_DIR 指定 Arm 交叉工具链所在的 SDK。
# route=zip 时把两个 CMSIS 根合为一个 ZEPHYR_MODULES 参数；west 时数组为空，由已有工作区提供项目根。
# CMAKE_EXPORT_COMPILE_COMMANDS=ON 导出 compile_commands.json，可查 main.c 用的编译器和头文件路径。
cmake -S "$SRC/samples/hello_world" -B "$BUILD" -G Ninja \
  -DBOARD=mps2/an386 \
  "-DZephyr_DIR=$SRC/share/zephyr-package/cmake" \
  "-DPYTHON_EXECUTABLE=$PY" "-DPython3_EXECUTABLE=$PY" \
  "-DZEPHYR_SDK_INSTALL_DIR=$SDK" \
  "${MODULE_ARGS[@]}" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
)
```

在 `zip` 路线中，CMake 收到用分号连接的两个模块根；`west` 路线从当前工作区查询模块。如果日志中的工作区根或模块目录与已核验的源码不符，先检查路径。出现 `Configuring done` 和 `Generating done` 后，核对输出目录，再开始编译。

![Linux Bash 显式传入两个 CMSIS 根，配置 AN386](../../assets/p007-linux-zip.svg)

只把 `route` 改成 `west`，模块参数数组就为空。下面从同一条 CMake 命令追到工作区提供的根。两次配置写入不同目录，分别检查 `zephyr_modules.txt` 和 `compile_commands.json`。

![Linux Bash 从已有 west 工作区取得项目根并生成规则](../../assets/p007-linux-west.svg)

## 从 Ninja 规则编译固件

下一个命令块重新设置 `route`，要与配置时一致。Ninja 根据刚生成的规则调用 ARM 编译器和链接器。

```bash
# Linux Bash；上方配置成功；route 与上方保持相同。
cd ~/zephyrproject/zephyr
route=zip
build_dir="build/learning-tools/first-linux-$route"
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

[回到第 7 章，解读本次固件](../../P007_选择应用与硬件目标并构建.md#firmware-formats)。要比较两种后端，继续下面的对照实验。

<a id="linux-make-build"></a>

## 对照实验：将生成器换成 Make

完成上面的 Linux 环境与模块准备后，可以选用 GNU Make。下面继续使用同一份 hello_world、MPS2 目标和 ARM SDK，只改变生成器与输出目录。这次采用 P005 已核对的两个模块路径，Git 克隆和归档取得的模块都可以使用，不需要为了 Make 重新下载源码或初始化 west。

下面的命令在新的子 shell 中重新设置源码、SDK、Python 和构建目录。配置成功后，查看 `CMakeCache.txt` 的 `CMAKE_GENERATOR` 字段，核对本次生成的规则格式。

```bash
# Linux Bash。使用 P002 Linux 安装的 SDK 和 P005 核验的模块目录。
(
set -e
cd ~/zephyrproject/zephyr
source ../.venv/bin/activate
SRC="$PWD"
SDK="$HOME/zephyr-sdk-1.0.1"
PY="$(python -c 'import sys; print(sys.executable)')"
BUILD="$SRC/build/learning-tools/first-linux-make"
export ZEPHYR_BASE="$SRC"
make --version
test -f "$SDK/cmake/Zephyr-sdkConfig.cmake"
CMSIS="$(cd ../modules/hal/cmsis && pwd)"
CMSIS6="$(cd ../modules/hal/cmsis_6 && pwd)"
test -f "$CMSIS/zephyr/module.yml"
test -f "$CMSIS6/CMSIS/Core/Include/core_cm4.h"
cmake -S "$SRC/samples/hello_world" -B "$BUILD" -G "Unix Makefiles" \
  -DBOARD=mps2/an386 \
  "-DZephyr_DIR=$SRC/share/zephyr-package/cmake" \
  "-DPYTHON_EXECUTABLE=$PY" "-DPython3_EXECUTABLE=$PY" \
  "-DZEPHYR_SDK_INSTALL_DIR=$SDK" \
  "-DZEPHYR_MODULES=$CMSIS;$CMSIS6" \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
test -f "$BUILD/Makefile"
grep '^CMAKE_GENERATOR:' "$BUILD/CMakeCache.txt"
cmake --build "$BUILD" --parallel 4
test -s "$BUILD/zephyr/zephyr.elf"
)
```

`make --version` 应显示 GNU Make；若不存在，返回 P002 Linux 的 apt 工具安装。`-G "Unix Makefiles"` 让 CMake 生成 Makefile，新的 `first-linux-make` 目录将它与 Ninja 产物隔开。SDK 安装在别处时先修改 `SDK`，模块路径不符时返回 P005 核对，不能移用 Windows 的 `.exe` 或盘符。子 shell 的 `set -e` 会在配置失败时停止，避免把旧 ELF 当成这次结果。

缓存应显示 `CMAKE_GENERATOR:INTERNAL=Unix Makefiles`，随后 `cmake --build` 调用的是 Make。配置成功后，在源码根执行 `make -C build/learning-tools/first-linux-make -j4` 也是构建入口，二者选择一个即可。`-C` 指定 Makefile 所在目录，`-j4` 限制并行任务数。检查 ELF 非空只证明生成了镜像；尚未运行模拟器或开发板。

对照两个构建目录可以发现：执行规则从 `build.ninja` 换成了 `Makefile`，但各自仍有 `zephyr/.config`、配置头和 ELF。软件功能仍由 Kconfig 决定。不要要求两个 ELF 必须逐字节相同，调试路径等构建信息可能不同。后面的菜单实验可以直接复用这个 Make 目录。

[从 ELF 追查配置与控制台](../../P007_选择应用与硬件目标并构建.md#firmware-formats)。
