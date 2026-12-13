---
id: zephyr-project-architecture-lab-hc32-soc
title: 从空目录组装 HC32F4A0PITB 模块并构建固件
kind: lab
status: maintained
domains: [zephyr, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 从空目录组装 HC32F4A0PITB 模块并构建固件

在 AN386 练习里，板只要引用已有芯片，就能沿用它的启动代码和驱动。现在保留同一个官方 `samples/hello_world`，把板换成 `uyup_rpi_a`。如果搜索根里还没有 `hc32f4a0pitb`，连这个板目标都无法完整解析。先让型号可见，再逐项补齐可链接镜像依赖的输入。本实验在已有 Arm 架构上完成这条路径。自己写模块、型号与配置规则，再从配套原件引入有硬件依据的复位、时钟和驱动实现。

```mermaid
%%{init: {"markdownAutoWrap": false, "flowchart": {"wrappingWidth": 240}}}%%
flowchart LR
    A["登记<br/>hc32f4a0pitb"] --> B["板引用该 SoC"]
    B --> D["设备树<br/>USART1 地址<br/>与板上连线"]
    B --> K["Kconfig<br/>Cortex-M4<br/>与 UART 驱动"]
    K --> C["编译与链接"]
    D --> C
    C --> E["核对生成的设备树、<br/>编译清单与 ELF"]
```

每写完一组文件，就用图中下一站判断能验证到哪一步。名称能被查询说明登记已生效；直到驱动出现在编译清单且应用成功链接，才得到了可以交给板子运行的固件。

## 准备原件、工作目录与工具链

| 路径或环境 | 在本实验中做什么 |
| --- | --- |
| [hc32_port 教学原件](../../board/labs/hc32_port/README.md) | 按文件名取用板接线、启动代码、厂商配置和驱动，下面用 `P03_HC32_SOURCE` 指向它 |
| Zephyr `25c8f4a2` 与 [P02 的 UCRT64 环境](../../P02_zephyr_make_project/P003_主机工具与Python环境_UCRT64.md) | 以下命令共用同一终端；示例的 Zephyr 源码根为 `/g/zephyr_practice/zephyr-main` |
| `build/learning-tools/p03/my-hc32-port/` 与同级 `hc32-hello/` | 前者从空目录开始组装模块，后者存生成文件和固件 |

前四步可逐项编写输入。最终配置和链接时需装好 Arm SDK，准备 CMSIS_6 与华大 HAL；取得这些依赖的位置见[最后的构建步骤](#soc-port-verify)。

在 UCRT64 中指定教材原件的位置。把第一行的示例路径换成你自己的绝对路径，指到包含 `zephyr/module.yml` 和 `soc/` 的 `hc32_port` 目录。资料可以留在与 Zephyr 源码完全分开的磁盘或目录。校验通过会打印原件位置，请在同一终端继续执行各段。

```bash
export P03_HC32_SOURCE='/g/zephyr_practice/course-materials/learning/board/labs/hc32_port'
test -f "$P03_HC32_SOURCE/zephyr/module.yml" && \
  test -f "$P03_HC32_SOURCE/soc/xhsc/hc32f4a0/soc.c" && \
  printf '已找到 HC32 教材原件：%s\n' "$P03_HC32_SOURCE"
```

校验通过后保留这个终端。如果你的 Zephyr 实验源码在别处，把后续命令中的 `/g/zephyr_practice/zephyr-main` 换成该源码根。

## 1. 登记模块，让查询脚本找到芯片

在 UCRT64 中执行。先检查教材原件，再用 `mkdir` 创建此前不存在的工作模块。若目标目录已经存在，当前块会停止，请打开已有练习继续阅读，或选用新的空目录并同步后面各段的路径。

```bash
(
set -eu
cd /g/zephyr_practice/zephyr-main
test -f "${P03_HC32_SOURCE:?请先设置教材原件的绝对路径}/soc/xhsc/hc32f4a0/soc.c"
mkdir -p build/learning-tools/p03
port=build/learning-tools/p03/my-hc32-port
mkdir "$port"
mkdir -p "$port/zephyr" "$port/soc/xhsc/hc32f4a0"
cat > "$port/zephyr/module.yml" <<'YAML'
# SPDX-License-Identifier: Apache-2.0
name: my_hc32_port
build:
  cmake: .
  kconfig: Kconfig
  settings:
    board_root: .
    soc_root: .
    dts_root: .
YAML
cat > "$port/soc/xhsc/hc32f4a0/soc.yml" <<'YAML'
# SPDX-License-Identifier: Apache-2.0
family:
  - name: xhsc
    series:
      - name: hc32f4a0
        socs:
          - name: hc32f4a0pitb
YAML
.venv/Scripts/python.exe scripts/list_hardware.py --soc-root "$port" \
  --soc hc32f4a0pitb --format '{type} {name} {series} {family}'
)
```

预期输出 `soc hc32f4a0pitb hc32f4a0 xhsc`。这次独立查询直接把搜索根给 `list_hardware.py`，它就能从 `soc.yml` 读出身份。到完整配置时，Zephyr 的模块发现脚本才会读取 `module.yml`，取得同一个搜索根。这里把新模块命名为 `my_hc32_port`，后面可以在生成记录里辨认它；芯片登记名仍是数据手册对应的型号。[官方 · Write your SoC YAML](../../../zephyr/doc/hardware/porting/soc_porting.rst)

## 2. 合并芯片资源和板上接线

刚才的查询由你亲自指定 `--soc-root`，只回答了“这里有哪个型号”。它读出的那行文字没有板名，也没有一个寄存器地址。要让应用能在板上使用串口，我们至少要回答两件事：硅片把 USART1 放在哪里，这块 PCB 又把哪个 USART 接到了控制台。

`hc32f4a0.dtsi` 保存系列公共的 CPU、UART 和 GPIO 节点。下面从原件取这个文件，自己写型号层 `hc32f4a0pitb.dtsi`。除了容量，还要按 LQFP100 封装限制可用引脚：例如这个封装没有引出 GPIOF/G 的引脚，H 和 I 也只引出了部分位。其余文件保留原来的名称和厂商前缀，让板 DTS 能找到型号文件，节点的 `compatible` 能找到对应绑定。[官方 · Write your SoC devicetree](../../../zephyr/doc/hardware/porting/soc_porting.rst) · [型号设备树的资料依据](../../board/labs/hc32_port/dts/arm/xhsc/hc32f4a0pitb.dtsi)

```bash
(
set -euC
cd /g/zephyr_practice/zephyr-main
src=${P03_HC32_SOURCE:?请先设置教材原件的绝对路径}
test -f "$src/dts/arm/xhsc/hc32f4a0.dtsi"
port=build/learning-tools/p03/my-hc32-port
test -f "$port/soc/xhsc/hc32f4a0/soc.yml"
target=$(realpath -e "$port")
cd "$src"
board=boards/uyup/uyup_rpi_a
cp --parents --no-clobber dts/arm/xhsc/hc32f4a0.dtsi \
  dts/bindings/vendor-prefixes.txt 'dts/bindings/gpio/xhsc,hc32-gpio.yaml' \
  'dts/bindings/serial/xhsc,hc32-uart.yaml' "$target/"
cat > "$target/dts/arm/xhsc/hc32f4a0pitb.dtsi" <<'DTS'
/* SPDX-License-Identifier: Apache-2.0 */
#include <xhsc/hc32f4a0.dtsi>

&flash0 { reg = <0x00000000 DT_SIZE_M(2)>; };
&sram0  { reg = <0x1ffe0000 DT_SIZE_K(512)>; };

&gpiof { gpio-reserved-ranges = <0 16>; };
&gpiog { gpio-reserved-ranges = <0 16>; };
&gpioh { gpio-reserved-ranges = <2 14>; };
&gpioi { gpio-reserved-ranges = <0 13>, <14 2>; };
DTS
cp --parents --no-clobber "$board/board.yml" "$board/Kconfig.uyup_rpi_a" \
  "$board/uyup_rpi_a_hc32f4a0pitb.dts" "$board/uyup_rpi_a_hc32f4a0pitb_defconfig" "$target/"
)
```

`cp --parents` 保留列出的相对路径。在新板目录里核对四个文件的去向。

- 板查询器读 `board.yml`，给出板名和可用型号。
- Kconfig 读 `Kconfig.uyup_rpi_a` 和目标的 `_defconfig`，求出板和默认软件配置。
- 设备树工具合并板的 `.dts`、包含的 `.dtsi` 和匹配的绑定。完成配置后，USART1 节点应同时具有芯片提供的地址与板设定的波特率。

在刚写好的源码里沿 `&usart1` 回到系列 `.dtsi`，可以看到 `0x4001cc00` 这个片上地址，再回到板 `.dts` 找 `current-speed = <115200>`。先记下这两个来自不同文件的数，最后用生成的 `zephyr.dts` 检查它们是否落到同一节点。此刻还能直接核对 `board.yml` 与板 Kconfig 的型号拼写，最终的 `.config` 要等 CMake 配置后才会出现。

本次构建单个应用，仅引入这四项。测试平台描述、板文档和烧录 runner 分别随 Twister、Sphinx 与烧录流程使用。

## 3. 用 Kconfig 从型号选到 Cortex-M4

在新模块同一个芯片目录里写两份规则。`Kconfig.soc` 让板 Kconfig 选中的符号推导出型号、系列和族的字符串。`Kconfig` 则把这个型号接到现有 Arm 架构的 Cortex-M4、FPU 和启动钩子。芯片现有的时基和中断默认值从对应的 `Kconfig.defconfig` 取得。[官方 · Write Kconfig files](../../../zephyr/doc/hardware/porting/soc_porting.rst)

```bash
(
set -euC
cd /g/zephyr_practice/zephyr-main
soc=soc/xhsc/hc32f4a0
chip=build/learning-tools/p03/my-hc32-port/$soc
src=${P03_HC32_SOURCE:?请先设置教材原件的绝对路径}
test -f "$src/$soc/Kconfig.defconfig"
cat > "$chip/Kconfig.soc" <<'KCONFIG'
# SPDX-License-Identifier: Apache-2.0
config SOC_FAMILY_XHSC
	bool

config SOC_FAMILY
	default "xhsc" if SOC_FAMILY_XHSC

config SOC_SERIES_HC32F4A0
	bool
	select SOC_FAMILY_XHSC

config SOC_SERIES
	default "hc32f4a0" if SOC_SERIES_HC32F4A0

config SOC_HC32F4A0PITB
	bool
	select SOC_SERIES_HC32F4A0

config SOC
	default "hc32f4a0pitb" if SOC_HC32F4A0PITB
KCONFIG
cat > "$chip/Kconfig" <<'KCONFIG'
# SPDX-License-Identifier: Apache-2.0
config SOC_HC32F4A0PITB
	select ARM
	select CPU_CORTEX_M4
	select CPU_HAS_FPU
	select CPU_HAS_ARM_MPU
	select CPU_CORTEX_M_HAS_SYSTICK
	select CPU_CORTEX_M_HAS_VTOR
	select SOC_RESET_HOOK
	select SOC_EARLY_INIT_HOOK
	select CMSIS_CORE_HAS_SYSTEM_CORE_CLOCK
KCONFIG
cp --no-clobber "$src/$soc/Kconfig.defconfig" "$chip/"
)
```

对照新目录中的板 Kconfig，可以从 `select SOC_HC32F4A0PITB` 连到这两份规则。最终配置的证据是构建目录里的 `.config`，包含 `CONFIG_SOC="hc32f4a0pitb"` 和 `CONFIG_CPU_CORTEX_M4=y`。生成这份证据前还要让编译系统找到启动代码和控制台驱动。

## 4. 接入能编译、链接的启动代码与驱动

把上一步的选择顺着读下来，已经能解释为什么为 Cortex-M4 编译。可处理器从复位向量开始执行时，需要真正的机器指令来建立时钟，链接器也要知道芯片配置字放在哪里。打开教学原件中的 SoC `CMakeLists.txt`，按下面的用途找它带进来的文件，再复制这组实现。

| 从教学原件引入的文件 | 消费者和职责 |
| --- | --- |
| 芯片目录的 `CMakeLists.txt` | Zephyr 选择该 SoC 后，CMake 读取它，加入芯片与 DDL 源码、头文件路径和 Cortex-M 链接脚本。 |
| `soc.h`、`hc32_ll_conf.h`、`hc32f4xx_conf.h` | C 预处理器读取头文件。`soc.h` 引入厂商设备/系统定义；另外两份头文件让 DDL 使用本移植的功能选择，芯片 CMake 通过 `-include` 使配置统一。 |
| `soc.c`、`reset_hook.S`、`icg.ld` | C 编译器与汇编器生成时钟初始化和复位钩子，链接器按脚本片段放置芯片配置字，上电后 CPU 才执行入口。 |
| 模块根的 `Kconfig` 和各驱动的 `Kconfig.hc32` | Kconfig 求值时沿 `rsource` 找到 GPIO/UART 的依赖，产生供 CMake 判断的 `CONFIG_GPIO_HC32`、`CONFIG_UART_HC32`。 |
| 模块根的 `CMakeLists.txt`、`gpio_hc32.c`、`uart_hc32.c` | CMake 按配置选源，Ninja 调用编译器为本目标生成驱动对象，链接进固件。 |

```bash
(
set -eu
cd /g/zephyr_practice/zephyr-main
port=$(realpath -e build/learning-tools/p03/my-hc32-port)
cd "${P03_HC32_SOURCE:?请先设置教材原件的绝对路径}"
soc=soc/xhsc/hc32f4a0
test -f "$soc/CMakeLists.txt"
cp --parents --no-clobber "$soc"/{CMakeLists.txt,soc.h,hc32_ll_conf.h,hc32f4xx_conf.h} \
  "$soc"/{soc.c,reset_hook.S,icg.ld} "$port/"
cp --parents --no-clobber Kconfig CMakeLists.txt \
  drivers/gpio/{Kconfig.hc32,gpio_hc32.c} drivers/serial/{Kconfig.hc32,uart_hc32.c} "$port/"
)
```

硬件相关文件在目标端都已具名，新模块缺的只剩两个外部依赖：处理器支持使用的 CMSIS_6，以及该移植调用的华大 DDL。下面将它们和新模块一起交给 CMake；教学原件不加入模块列表。

<a id="soc-port-verify"></a>

## 5. 从芯片身份核对到固件

### 先查询芯片与板名

前四步建立的 `my-hc32-port/` 现已具备板和芯片的登记文件。回到实验源码根，用项目 Python 核对两者。

```bash
cd /g/zephyr_practice/zephyr-main
port=build/learning-tools/p03/my-hc32-port
.venv/Scripts/python.exe scripts/list_hardware.py --soc-root "$port" \
  --soc hc32f4a0pitb --format '{type} {name} {series} {family}'
.venv/Scripts/python.exe scripts/list_boards.py --board-root "$port" --soc-root "$port" \
  --board uyup_rpi_a --cmakeformat '{NAME};{QUALIFIERS}'
```

第一个查询应返回 `soc hc32f4a0pitb hc32f4a0 xhsc`；第二个查询应返回 `NAME;uyup_rpi_a;QUALIFIERS;hc32f4a0pitb`。若第一个查询已经查不到芯片，从 `--soc-root` 及其下的 `soc.yml` 查起。只有第二项失败时，再查板的搜索根、名称和 `socs[].name`。至此已验证文件可发现。

### 编译并链接这个模块

接下来要有可用的 Arm 工具链、本例所需的 CMSIS_6 和带 HC32F4A0 DDL 的厂商 HAL。如果还缺少其中之一，分别按 [SDK 准备](../../P02_zephyr_make_project/P004_SDK准备与编译器选型.md)和[HC32 外部依赖接入](../P004_HC32与外部源码模块接入.md)取得。下面从本章的独立构建目录开始。命令用 `ZEPHYR_MODULES` 明确列出这个小实验使用的三个模块，`cygpath -am` 给 Windows 原生 CMake 提供绝对路径，分号分隔同一个 CMake 列表的成员。这里列入的是刚才亲手组装的 `my_hc32_port`。教学原件也登记了同名板和 SoC，同时加载两份会让同一个硬件身份出现两次。稍后要用 `zephyr_modules.txt` 的路径核实选中的是哪一份。

```bash
# UCRT64；Zephyr SDK 已注册，或当前终端已按 P02 指定 SDK。
(
set -eu
cd /g/zephyr_practice/zephyr-main
source_root=$(cygpath -am .)
python_exe=$(cygpath -am .venv/Scripts/python.exe)
cmsis=$(cygpath -am ../modules/hal/cmsis_6)
port=$(cygpath -am build/learning-tools/p03/my-hc32-port)
hal=../hal_xhsc
if [ ! -f "$hal/zephyr/module.yml" ]; then hal=../hal_xhsc-zephyr; fi
hal=$(cygpath -am "$hal")
out=build/learning-tools/p03/hc32-hello
test -f "$cmsis/zephyr/module.yml"
test -f "$port/zephyr/module.yml"
test -f "$hal/hc32_ddl/hc32f4a0/soc/hc32f4a0.h"
cmake -S samples/hello_world -B "$out" -G Ninja \
  -DBOARD=uyup_rpi_a/hc32f4a0pitb \
  "-DZephyr_DIR=$source_root/share/zephyr-package/cmake" "-DZEPHYR_BASE=$source_root" \
  "-DPython3_EXECUTABLE=$python_exe" "-DZEPHYR_MODULES=$cmsis;$hal;$port" \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build "$out"
)
```

### 在同一输出目录交叉核对

Ninja 的最后一步应链接 `zephyr.elf`。随后打开刚才生成的同一目录，分别读型号、串口节点和编译命令。

```bash
cd /g/zephyr_practice/zephyr-main
out=build/learning-tools/p03/hc32-hello
grep -E '^CONFIG_(SOC|SOC_SERIES|SOC_FAMILY|CPU_CORTEX_M4|UART_HC32)=' "$out/zephyr/.config"
grep -F 'my_hc32_port' "$out/zephyr_modules.txt"
grep -A 8 'usart1: serial@4001cc00' "$out/zephyr/zephyr.dts"
grep -E '"file":.*(reset_hook\.S|uart_hc32\.c)"' "$out/compile_commands.json"
ls -l "$out/zephyr/zephyr.elf"
```

- **芯片选择。** `.config` 应同时包含 `CONFIG_SOC="hc32f4a0pitb"`、`CONFIG_CPU_CORTEX_M4=y` 和 `CONFIG_UART_HC32=y`。身份查询成功而这里型号不符，检查板 Kconfig 的 `select` 和 SoC 的字符串默认值。
- **板上连线。** `zephyr.dts` 的 USART1 节点应同时有 `0x4001cc00`、`status = "okay"` 与 `current-speed = < 0x1c200 >`（十进制 115200）。若地址正确但节点禁用，回查板 DTS 对 `&usart1` 的覆盖。
- **目标代码。** 编译数据库中的两条源文件记录表明生成规则已包含复位钩子与 UART 驱动。构建命令成功并生成 ELF 才到达链接阶段。若配置和链接均通过，而实板仍无输出，继续在 [P011 的启动与运行验证](../../P02_zephyr_make_project/P011_从固件镜像到启动与运行验证.md) 核对复位入口、时钟和串口信号。

模块记录应指向本节新建的 `my-hc32-port`。编译数据库中的 `reset_hook.S` 与 `uart_hc32.c` 路径也应落在该目录。下一章 [从配置产物追到驱动实例](../P007_从配置产物追到驱动实例.md) 继续从设备树节点查到运行时使用的设备对象。

[返回芯片文件分工](../P006_把新SoC接入已有架构.md#soc-port-files) · [返回专题大纲](../大纲.md)
