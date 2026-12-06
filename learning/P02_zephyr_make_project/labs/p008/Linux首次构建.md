<!-- SPDX-License-Identifier: Apache-2.0 -->

<a id="83_linux-bash-完成配置和构建"></a>

# 在 Linux 下为 MPS2/AN386 构建 hello_world

在 Linux Bash 中固定应用 `samples/hello_world` 和板目标 `mps2/an386`，先用 Ninja 生成 ELF。如果要比较生成器，再用同一组输入生成 Makefile。

执行前可回看[Linux 环境恢复](../../P002_环境安装与源码准备_Linux.md#section-2-6)与[P005 §5.3 的模块核验](../../P005_源码依赖与离线准备.md#53_先核验文件再让配置过程确认发现结果)。

## 用 Ninja 配置应用

本节采用 Linux 准备章的源码、父目录 venv 和 Linux SDK。SDK 在别处时修改 SDK 变量。以下子 shell 在错误处停止：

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
cmake -S "$SRC/samples/hello_world" -B "$BUILD" -G Ninja \
  -DBOARD=mps2/an386 \
  "-DZephyr_DIR=$SRC/share/zephyr-package/cmake" \
  "-DPYTHON_EXECUTABLE=$PY" "-DPython3_EXECUTABLE=$PY" \
  "-DZEPHYR_SDK_INSTALL_DIR=$SDK" \
  "${MODULE_ARGS[@]}" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
)
```

<!-- parameter-lines:start -->
| 命令行号（含注释） | 参数 | 读取者与作用 |
| --- | --- | --- |
| 25 | `-DZEPHYR_MODULES=` | Zephyr 使用显式完整模块列表，分号列表须保持为一个参数 |
| 33 | `-S`、`-B`、`-G` | CMake 选择入口目录；普通构建为应用，sysbuild 为 share/sysbuild；CMake 把缓存、规则与产物写入所选构建目录；CMake 选择规则生成器，本例为 Ninja |
| 34 | `-DBOARD=` | Zephyr 选择板、SoC 及适用的核目标 |
| 35 | `-DZephyr_DIR=` | CMake 定位 Zephyr 包入口 |
| 36 | `-DPYTHON_EXECUTABLE=`、`-DPython3_EXECUTABLE=` | 固定 Zephyr 构建脚本使用的 Python；固定 CMake Python3 查找所用解释器 |
| 37 | `-DZEPHYR_SDK_INSTALL_DIR=` | Zephyr 从指定 SDK 根选择工具链 |
| 38 | `-DCMAKE_EXPORT_COMPILE_COMMANDS=` | CMake 导出 compile_commands.json 供核对编译命令 |
<!-- parameter-lines:end -->

zip 分支把两个模块根作为一个分号列表参数交给 CMake；west 分支由配置过程查询当前工作区。日志中的 topdir 和模块位置若不符合 P005 的布局，先修正，不能继续使用相似名称的另一份目录。

## 编译并核验芯片与控制台

显示 `Configuring done`、`Generating done` 且输出目录正确后，再执行：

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

Ninja 此时才按规则调用 SDK 的 ARM 编译器和链接器。ELF 存在且非空是构建产物检查，不是程序已经运行。

<a id="linux-make-build"></a>

## 8.3.1　用 Make 构建同一个应用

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

[从 ELF 追查配置与控制台](../../P008_选择应用与硬件目标并构建.md#firmware-formats)。
