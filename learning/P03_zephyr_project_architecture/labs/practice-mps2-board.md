---
id: zephyr-project-architecture-lab-practice-mps2-board
title: 复用 AN386，为 practice_mps2 创建树外板目录
kind: lab
status: maintained
domains: [zephyr, hardware, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 复用 AN386，为 practice_mps2 创建树外板目录

保持 `samples/hello_world` 不变，新增 `practice_mps2` 板目录，复用官方 SoC `an386`。做完后应能从同一个固件的配置中同时读到新板名和原有 Cortex-M4。

![练习板的板名和搜索根怎样找到同一目录](../assets/practice-board-roots.svg)

图中两条输入分别决定“从哪里找”和“选择哪个板目标”。`BOARD_ROOT` 指向含 `boards/` 的 `build/learning-tools/p003/new-board`，`BOARD` 取 `practice_mps2/an386`。板查询程序从新目录读取身份，SoC 仍来自官方源码中已有的 `an386`。以下命令将按读取顺序创建板声明、Kconfig 选择、DTS 和默认配置。[硬件模型 v2 的目录命名与必需文件](../P002_为已有SoC新增开发板.md#board-port-files)

这块“树外板”由自己的 `BOARD_ROOT` 提供。为了和 P02 的命令共用路径，练习把它暂放在源码根的 `build/learning-tools/` 下。这里的 `new-board/` 装的是你写的源码，旁边的 `build-practice-sdk-auto/` 才是能重新生成的构建结果。如果要长期维护这块板，把 `new-board/` 放进自己的仓库，让 `BOARD_ROOT` 随它移动。

## 准备源码根与基准固件

本实验面向 Windows 的 UCRT64 Bash，假设有一份可构建 AN386 的 Zephyr `25c8f4a2`、源码根内的 Windows `.venv`、已注册的 Arm SDK 和 west 工作区中的 CMSIS_6。新开终端时，将下面第一行换成本机实际含 `VERSION` 的源码根，确认最后打印的是这份源码的 Windows 绝对路径。

```bash
cd /g/zephyr_practice/zephyr-main &&
test -f VERSION && test -f scripts/list_boards.py &&
source .venv/Scripts/activate &&
export ZEPHYR_BASE="$(cygpath -am .)" && printf '%s\n' "$ZEPHYR_BASE"
```

先按[官方板基准的输入检查](../../P02_zephyr_make_project/labs/p015/构建AN386基准.md#section-15-2-1)确认 CMSIS、SDK 与主机工具。如还没有可比较的固件，[用同一工具链构建官方 AN386](../../P02_zephyr_make_project/labs/p015/构建AN386基准.md#section-15-2-2)。以下命令都在刚才的终端执行，输出各用独立的目录。

<a id="section-15-4-1"></a>

## 先登记新板身份

**从空目录开始**，执行下面的完整块。它创建两个相邻文件。`board.yml` 把名字和 SoC 报给板查询器，`Kconfig.practice_mps2` 则在稍后的配置阶段把选板动作接到 `SOC_AN386`。Bash 会将每对 `<<'EOF'` 与独占一行的 `EOF` 之间的文本写入指定文件。

**从第二章接着做**，如果已经写好了 `board.yml`，跳过下面的创建命令，保留自己的文件。先对照块中板名和 `socs`，再看看同目录里有没有 `Kconfig.practice_mps2`。缺这一个文件时，在编辑器中新建它，内容取第二段 `EOF` 之间的三行，从 `# SPDX-License-Identifier` 到 `select SOC_AN386`。两个文件都在，就直接运行块后的板查询。

```bash
# UCRT64；源码根。首次创建；已存在则先检查，勿覆盖已有练习。
(
set -euC
cd "$ZEPHYR_BASE"
if test -e build/learning-tools/p003/new-board/boards/others/practice_mps2; then
  printf '%s\n' '练习板目录已存在；停止创建，先只读核对已有文件。' >&2
  exit 1
fi
mkdir -p build/learning-tools/p003/new-board/boards/others
mkdir build/learning-tools/p003/new-board/boards/others/practice_mps2
cat > build/learning-tools/p003/new-board/boards/others/practice_mps2/board.yml <<'EOF'
# SPDX-License-Identifier: Apache-2.0
board:
  name: practice_mps2
  full_name: AN386 board registration exercise
  vendor: others
  socs:
    - name: an386
EOF
cat > build/learning-tools/p003/new-board/boards/others/practice_mps2/Kconfig.practice_mps2 <<'EOF'
# SPDX-License-Identifier: Apache-2.0
config BOARD_PRACTICE_MPS2
    select SOC_AN386
EOF
)
```

原板的 `Kconfig.mps2` 用 `select SOC_AN386 if BOARD_MPS2_AN386` 在多个 SoC 间选择。本练习只声明一个 SoC，所以选中 `BOARD_PRACTICE_MPS2` 就能选择 `SOC_AN386`。构建系统负责生成板符号，此处只补 `select` 关系。可以在添加 DTS 前先运行提供板查询的同一份 Python 脚本。[原板的 Kconfig 规则](../../../zephyr/boards/arm/mps2/Kconfig.mps2)

```bash
cd "${ZEPHYR_BASE:?请先准备源码根}" &&  # UCRT64；源码根。BOARD_ROOT 指包含 boards 的父目录。
.venv/Scripts/python.exe scripts/list_boards.py --board-root build/learning-tools/p003/new-board \
  --soc-root . --board practice_mps2 --cmakeformat '{NAME};{DIR};{QUALIFIERS}'
```

输出中可以读到三对键值，形如 `NAME;practice_mps2;DIR;…/boards/others/practice_mps2;QUALIFIERS;an386`。此时板目录里还没有 DTS 或默认配置。这个结果说明发现工具已从 YAML 查到目标，并给出了稍后加载板文件的目录。

<a id="section-15-4-2"></a>

## 加入硬件描述和默认配置

查询器已经给出 `practice_mps2/an386`，但这个名字还没告诉设备树工具 UART 在哪，也没告诉 Kconfig 本板默认打开串口。为了让结果能与原板逐项比较，下面直接沿用原板的接线和引脚描述，只给顶层 DTS 换上新板目标对应的文件名。已经完成这一步的读者可以核对这四个文件，齐全后接着构建。

```bash
# UCRT64；源码根。复制当前同一修订的官方文件，保留 SPDX 和版权。
(
set -euC
cd "${ZEPHYR_BASE:?请先完成本页的准备步骤}"
test -f build/learning-tools/p003/new-board/boards/others/practice_mps2/board.yml
for source_file in mps2_an386.dts mps2_base.dtsi mps2-pinctrl.dtsi; do
  test -f "boards/arm/mps2/$source_file" || { printf '缺少上游文件：%s\n' "$source_file" >&2; exit 1; }
done
for name in practice_mps2_an386.dts mps2_base.dtsi mps2-pinctrl.dtsi practice_mps2_an386_defconfig; do
  if test -e "build/learning-tools/p003/new-board/boards/others/practice_mps2/$name"; then
    printf '目标已存在，停止复制：%s\n' "$name" >&2
    exit 1
  fi
done
cp boards/arm/mps2/mps2_an386.dts \
  build/learning-tools/p003/new-board/boards/others/practice_mps2/practice_mps2_an386.dts
cp boards/arm/mps2/mps2_base.dtsi boards/arm/mps2/mps2-pinctrl.dtsi \
  build/learning-tools/p003/new-board/boards/others/practice_mps2/
cat > build/learning-tools/p003/new-board/boards/others/practice_mps2/practice_mps2_an386_defconfig <<'EOF'
# SPDX-License-Identifier: Apache-2.0
CONFIG_GPIO=y
CONFIG_SERIAL=y
CONFIG_CONSOLE=y
CONFIG_UART_CONSOLE=y
EOF
)
```

对照 DTS 的 include 链：AN386 文件引入 mps2_base，后者引用 pinctrl，因此不能只复制最外层 DTS。`chosen` 决定使用哪一个 UART，defconfig 决定启用 UART 控制台软件功能；两者都需要。另须保留 `CONFIG_GPIO=y`：当前 `drivers/pinctrl/pinctrl_arm_mps2.c` 通过 GPIO 设备设置引脚复用，删去 GPIO 会导致 `__device_dts_ord_*` 链接错误；这是复用原硬件描述时必须一并保留的驱动依赖。此练习没有编造新的 PCB，所以硬件 compatible 保留 mps2；“板登记名变了”不等于硬件设计变了。

<a id="section-15-4-3"></a>

## 用同一应用验证最小增量

如果已经在第二章 2.4 构建过，`practice-full/` 里就有同一块练习板的结果，可以直接对照本节末尾的观察。下面给单独跟做本实验的读者用直接 CMake 构建，结果放在 `build-practice-sdk-auto/`，板源码仍是同一份。

仍在刚才的 UCRT64 终端。相对官方板的配置，只更换 `BOARD`、新增 `BOARD_ROOT`，并选择独立输出目录；`Zephyr_DIR` 指向这份源码内的 CMake 包。

```bash
cd "${ZEPHYR_BASE:?请先准备源码根}" &&  # Windows UCRT64；源码根；已按本页准备源码根和 venv；SDK 已注册，使用新构建目录。
cmake -S samples/hello_world -B build/learning-tools/p003/build-practice-sdk-auto -G Ninja \
  -DBOARD=practice_mps2/an386 \
  "-DBOARD_ROOT=$ZEPHYR_BASE/build/learning-tools/p003/new-board" \
  "-DZephyr_DIR=$ZEPHYR_BASE/share/zephyr-package/cmake" \
  "-DZEPHYR_BASE=$ZEPHYR_BASE" \
  -DEXTRA_ZEPHYR_MODULES= -DZEPHYR_EXTRA_MODULES= \
  "-DPython3_EXECUTABLE=$PWD/.venv/Scripts/python.exe" \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

<!-- parameter-lines:start -->
| 命令行号（含注释） | 参数 | 读取者与作用 |
| --- | --- | --- |
| 2 | `-S`、`-B`、`-G` | CMake 选择入口目录；普通构建为应用，sysbuild 为 share/sysbuild；CMake 把缓存、规则与产物写入所选构建目录；CMake 选择规则生成器，本例为 Ninja |
| 3 | `-DBOARD=` | Zephyr 选择板、SoC 及适用的核目标 |
| 4 | `-DBOARD_ROOT=` | 把含 boards 子目录的根加入板定义搜索 |
| 5 | `-DZephyr_DIR=` | CMake 定位 Zephyr 包入口 |
| 6 | `-DZEPHYR_BASE=` | Zephyr 使用指定源码根 |
| 7 | `-DEXTRA_ZEPHYR_MODULES=`、`-DZEPHYR_EXTRA_MODULES=` | Zephyr 在默认发现之外追加模块；兼容旧变量的残留清理；本行传空值，不是新增模块接口 |
| 8 | `-DPython3_EXECUTABLE=` | 固定 CMake Python3 查找所用解释器 |
| 9 | `-DCMAKE_EXPORT_COMPILE_COMMANDS=` | CMake 导出 compile_commands.json 供核对编译命令 |
<!-- parameter-lines:end -->

```bash
cd "${ZEPHYR_BASE:?请先准备源码根}" &&  # Windows UCRT64；Zephyr 源码根；根 .venv 已激活。
cmake --build build/learning-tools/p003/build-practice-sdk-auto &&
grep -E '^CONFIG_(BOARD|SOC|CPU_CORTEX_M4)' \
  build/learning-tools/p003/build-practice-sdk-auto/zephyr/.config &&
ls -l build/learning-tools/p003/build-practice-sdk-auto/zephyr/zephyr.elf
```

在输出中依次找 `CONFIG_BOARD_TARGET="practice_mps2/an386"`、`CONFIG_SOC="an386"` 和 `CONFIG_CPU_CORTEX_M4=y`。第一项随新板改变，后两项沿用原 SoC。打开两个构建目录中的 `zephyr/zephyr.dts`，沿 `chosen` 的 `zephyr,console` 所指节点找到 `uart@40004000`。若板能列出而设备树预处理报 include 找不到，从同名 DTS 开始检查两层 `#include`。若 UART 节点正确而控制台软件未启用，则打开最终 `.config` 核对 `CONFIG_UART_CONSOLE` 及其依赖。这几项观察把板发现、硬件描述、软件配置与 ELF 链接分开验证。

| 本次新建或复用的文件 | 操作后能检验的结果 |
| --- | --- |
| 新建 `board.yml` 与 `Kconfig.practice_mps2` | 查询返回新板及限定名，配置时选中 `SOC_AN386` |
| 将官方 `mps2_an386.dts` 复制为 `practice_mps2_an386.dts`，保留所包含的两份 `.dtsi` | 合并后的 `zephyr.dts` 仍把控制台指向相同的 UART0 |
| 新建 `practice_mps2_an386_defconfig` | Kconfig 保留 GPIO 和串口控制台，最终值写入 `.config` |

若准备为自己的板添加烧录器、调试器或 Twister 测试信息，可按[要实现的功能选择板文件](../P002_为已有SoC新增开发板.md#board-port-optional)。这份练习已经能把 `hello_world` 编译成新板目标的镜像，需要比较构建结果时，保留这个输出目录。

把两份 `.config` 中的板名和 SoC 名带回[第 2 章的验证步骤](../P002_为已有SoC新增开发板.md#board-port-verify)。两者能分别变化，是因为芯片支持已经有人写好。下一次换到 Zephyr 里还查不到的型号，`select SOC_AN386` 所借用的那一层就得自己补上。[第 3 章 · 把新 SoC 接入已有架构](../P003_把新SoC接入已有架构.md)
