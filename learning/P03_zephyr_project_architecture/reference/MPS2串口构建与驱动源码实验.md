<!-- SPDX-License-Identifier: Apache-2.0 -->

# MPS2 串口的构建、模块与编译记录

用同一份 AN386 `hello_world` 固件核对项目清单、CMSIS 接入目录和实际编译的串口驱动源码。准备与当前 Zephyr 修订配套的 SDK、Python 环境和 CMSIS 模块，可用 west 工作区或显式给出本地源码。要从已选驱动继续查到发送函数，读 [MPS2 的设备实例与寄存器访问](../../P03_zephyr_project_architecture/reference/从MPS2设备实例追到UART发送寄存器.md#section-10-3-5-4)。

板目标确定以后，构建系统还要取得硬件描述、软件默认配置和启动代码。下表列出这些文件在 Zephyr 源码根中的位置。

| 源码位置 | 提供的内容 | 在 AN386 构建中的作用 |
| --- | --- | --- |
| `boards/arm/mps2/board.yml`、`Kconfig.mps2` | 板目标存在，并选择 `SOC_AN386` | 复用 SoC 支持，不把完整芯片实现复制到板目录 |
| `boards/arm/mps2/mps2_an386.dts` | 当前目标的硬件描述入口，包含 `mps2_base.dtsi` 和公共 `arm/armv7-m.dtsi` | 资源描述可以引用板目录及 `dts/` 中的共用定义 |
| `boards/arm/mps2/mps2_an386_defconfig` | 串口、控制台等默认功能 | 与应用要求一起形成最终软件配置 |
| `soc/arm/mps2/Kconfig`、`Kconfig.defconfig.an386` | CPU 能力与该系统的默认配置 | 选择可复用的架构支持 |
| `soc/arm/mps2/CMakeLists.txt`、`soc.c`、`soc.h` | 系统支持源码、头文件与链接接入 | 提供 Zephyr 所需的平台支持；这些文件还服务于 MPS2 的其他目标 |
| `arch/arm/core/cortex_m/` | Cortex-M 架构共用实现 | 不为每块 MPS2 或 HC32 PCB 复制一份 |
| `boards/arm/mps2/board.cmake` | 仿真器、烧录与调试工具的板目标设置 | 板支持还包含开发工具配置，不止 PCB 资源描述 |

板级文件维护本板的资源连接和默认配置；SoC 目录提供处理器系统所需的平台代码。例如，`soc/arm/mps2/CMakeLists.txt` 用 `zephyr_sources(soc.c)` 将平台实现加入构建，并指定公共 Cortex-M 链接脚本。

固件启动时，公共的 Cortex-M 入口可以调用 SoC 支持提供的平台初始化代码。后文将通过编译清单核对本例实际采用的平台源码。

依据：[Board terminology](https://docs.zephyrproject.org/latest/hardware/porting/board_porting.html#board-terminology) 与 [SoC directory](https://docs.zephyrproject.org/latest/hardware/porting/soc_porting.html#create-your-soc-directory)；本地原件为 `doc/hardware/porting/board_porting.rst`、`soc_porting.rst`。上面的具体选择以所列 MPS2 文件为准。定位硬件支持后，接下来追踪同一个应用的打印如何进入驱动。

<a id="section-10-3-3"></a>

### 10.3.3\_构建 AN386 控制台示例

以下使用本页 10.3.3 的目录布局。第一次单独做本实验时，先设置环境，再按持有的材料选择一条构建路线。检查命令应列出应用入口、板清单、模块声明和 Cortex-M4 头文件。[复制环境准备与材料检查命令](../commands/current/P007_从配置产物追到驱动实例/complete/check-baseline-inputs.txt)

```bash
# UCRT64；进入源码根，激活项目环境，检查两条路线共用的材料。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
export ZEPHYR_BASE="$PWD"
export ZEPHYR_SDK_INSTALL_DIR="$PWD/../zephyr-sdk-1.0.1"
ls samples/hello_world/src/main.c boards/arm/mps2/board.yml
ls ../modules/hal/cmsis/zephyr/module.yml ../modules/hal/cmsis_6/CMSIS/Core/Include/core_cm4.h
```

**west 工作区。** 清单中的模块已在本机时，`west build` 取得它们的位置，随后调用 CMake 为应用和 AN386 生成固件。[复制 west 构建命令](../commands/current/P007_从配置产物追到驱动实例/complete/build-baseline-west.txt)

```bash
# UCRT64；在上述环境中使用已有的 west 工作区。
cd "$ZEPHYR_BASE"
export AN386_BUILD_DIR=build/learning-tools/p010/west-an386
west build -b mps2/an386 -d "$AN386_BUILD_DIR" samples/hello_world -- \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

**本地源码归档。** 两个 CMSIS 根目录由 `ZEPHYR_MODULES` 传入。第一条 CMake 命令生成构建规则，第二条执行编译和链接。[复制直接 CMake 构建命令](../commands/current/P007_从配置产物追到驱动实例/complete/build-baseline-cmake.txt)

```bash
# UCRT64；在上述环境中使用本地 CMSIS 目录。
cd "$ZEPHYR_BASE"
export AN386_BUILD_DIR=build/learning-tools/p010/cmake-an386
hal_dir="$(cygpath -am ../modules/hal)"
cmake -S samples/hello_world -B "$AN386_BUILD_DIR" -G Ninja \
  -DBOARD=mps2/an386 "-DZEPHYR_MODULES=$hal_dir/cmsis;$hal_dir/cmsis_6" \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON &&
cmake --build "$AN386_BUILD_DIR"
```

已按本页或 [P02 P007 首次构建](../../P02_zephyr_make_project/P007_选择应用与硬件目标并构建.md) 构建的读者可直接复用固件。在准备好的终端中，west 路线设置 `export AN386_BUILD_DIR=build/learning-tools/p010/west-an386`，归档路线设置 `export AN386_BUILD_DIR=build/learning-tools/p010/cmake-an386`。以下均在源码根读取该目录。构建成功时，其中应有 `zephyr/zephyr.elf`、`compile_commands.json` 和 `zephyr_modules.txt`。

<a id="section-10-3-4"></a>

### 10.3.4\_AN386 的板级硬件描述

`mps2/an386` 先在 `boards/arm/mps2/board.yml` 中找到板与 SoC 组合。`Kconfig.mps2` 为这个目标选择 `SOC_AN386`；`soc/arm/mps2/Kconfig.soc` 把它放入 MPS2 系列，`soc/arm/mps2/Kconfig` 再选 ARM 架构、Cortex-M4 及相关 CPU 能力。后续规则据此选择架构实现和编译器目标参数。

图中的文件已经随官方源码提供。要维护新板或芯片，可从 [P03 的板与 SoC 接入路径](../../P03_zephyr_project_architecture/大纲.md) 进入。

![BOARD、硬件描述与应用汇入编译](../assets/p010-board-hardware-application-build.svg)

图例与读图：浅紫是 BOARD 与最终编译产物，浅蓝是支持身份与架构，浅橙是硬件描述与选源规则，浅绿是应用输入；灰箭头表示选择和输入依赖。BOARD 不会替应用指定业务，应用也不会替硬件描述补出寄存器。

图表示选择关系，不表示每个文件是独立进程。实际 CMake 中 `zephyr_default.cmake` 按顺序加载模块、板、硬件模型、DTS、Kconfig、架构和 SoC 规则；DTS 和 Kconfig 也相互提供配置依据，不能把它们理解成各自孤立的一遍文件扫描。

<a id="section-10-3-5"></a>
<a id="section-10-3-5-1"></a>
<a id="section-10-3-5-2"></a>
<a id="section-10-3-5-3"></a>
<a id="section-10-3-5-4"></a>
<a id="section-10-3-5-5"></a>

### 从编译记录进入驱动源码

在 `compile_commands.json` 找到 `uart_cmsdk_apb.c` 后，可以继续逐项查证 [UART 节点与寄存器地址](../../P03_zephyr_project_architecture/reference/从MPS2设备实例追到UART发送寄存器.md#section-10-3-5-1)、[Kconfig 规则](../../P03_zephyr_project_architecture/reference/从MPS2设备实例追到UART发送寄存器.md#section-10-3-5-2)、[CMake 选源和条件编译](../../P03_zephyr_project_architecture/reference/从MPS2设备实例追到UART发送寄存器.md#section-10-3-5-3)、[逐实例生成配置](../../P03_zephyr_project_architecture/reference/从MPS2设备实例追到UART发送寄存器.md#section-10-3-5-4)及[操作表如何转入寄存器访问](../../P03_zephyr_project_architecture/reference/从MPS2设备实例追到UART发送寄存器.md#section-10-3-5-5)。如果当前目的是定位系统与模块分别来自哪个仓库，继续读下面的目录和编译记录。

<a id="section-10-3-6"></a>

### 10.3.6\_MPS2 的硬件支持已经在哪里实现

MPS2 有自己的硬件支持体系。按前面的分层，**本例的 CMSDK UART 寄存器定义与底层操作没有再剥离成一套独立的厂商 HAL/DDL 库，它们与 Zephyr 接口适配一起位于 `drivers/serial/uart_cmsdk_apb.c`。** 独立厂商库没有加入此依赖链，不表示设备树和标准设备模型缺失；上一节已逐步说明它们怎样接到真实寄存器。

因此本例应登记为“外设底层实现：Zephyr 树内 IP 驱动；独立 MPS2 HAL/DDL 包：本次构建未使用”。不要把整个 `boards + soc + arch + drivers` 笼统改称一个厂商 HAL 包，它们承担的是不同层的硬件支持。启动、中断和线程上下文还有 Zephyr 架构代码参与，不能只看有没有 `hal_mps2` 目录就判断支持是否存在。

Arm Keil 也确实提供独立的 **V2M-MPS2_CMx_BSP**。官方 Pack 页面在本次核对时列出 `Keil::V2M-MPS2_CMx_BSP@1.8.2`，包含板支持与设备支持；官方板页面还列出 USART 驱动和示例。所以本章的结论不是“Arm 没有给 MPS2 提供库”，而是：**当前 Zephyr 的 `mps2/an386` 接入采用了下面这套实现，本次依赖链未直接使用该 BSP Pack。** 其他 IDE、裸机示例或 CMSIS 工程可能选择它，不能把它们的依赖直接套到本次 Zephyr 构建。[Arm Keil Pack](https://www.keil.arm.com/packs/v2m-mps2_cmx_bsp-keil/boards/)、[Arm V2M-MPS2 板与示例](https://www.keil.com/boards2/arm/v2m_mps2/)是查找入口，不是本章新增下载步骤。

上一节 UART 的例子说明了一项外设怎样连接。下面把范围扩展到整个板目标，避免只看到串口就以为启动、时钟、GPIO 或中断支持尚未提供。

| 硬件支持职责 | 已有位置与作用 | 选择依据与本次使用范围 |
| --- | --- | --- |
| 板资源、内存与时钟描述 | `boards/arm/mps2/mps2_base.dtsi`：Flash、SRAM、25 MHz fixed-clock、外设与 console | BOARD 加载 DTS；内存描述供链接布局使用，时钟节点提供外设时钟频率 |
| SoC 身份和共用接入 | `soc/arm/mps2`：SoC/CPU选择、`soc.h`、`soc_registers.h`、共用 `soc.c` | 系列 CMake 进入 mps2；AN386 选 Cortex-M4。共用文件包含其他变体辅助函数，不能推断每个函数都运行 |
| 复位、向量和线程上下文 | `arch/arm/core/cortex_m`：`reset.S`、`vector_table.S`、`thread.c` 等 | Cortex-M 架构条件选入；这些是系统启动与调度所需支持 |
| NVIC 中断接口 | `arch/arm/core/cortex_m/irq_manage.c` 配合外部 CMSIS 内核头 | Zephyr 中断函数调用 `NVIC_EnableIRQ()`、`NVIC_SetPriority()` 等接口访问内核中断控制器 |
| CMSIS 内核寄存器与接口定义 | 外部 `modules/hal/cmsis_6/CMSIS/Core/Include` | Cortex-M 模块接入添加头目录，MPS2 `soc.h` 经兼容头最终包含 `core_cm4.h` |
| 系统节拍 | `drivers/timer/cortex_m_systick.c` | `CONFIG_CORTEX_M_SYSTICK=y` 使驱动 CMake 选入，用于内核计时 |
| console 和 UART | `drivers/console/uart_console.c`、`drivers/serial/uart_cmsdk_apb.c` | 默认配置与 DTS 选中驱动，hello_world 通过 console 输出问候 |
| CMSDK GPIO 与板载 MMIO GPIO | `drivers/gpio/gpio_cmsdk_ahb.c`、`gpio_mmio32.c` | 板默认开启 GPIO，对应 DTS 节点及 Kconfig 选入；文件被编译不代表 hello_world 业务调用了 GPIO |
| 引脚复用 | `drivers/pinctrl/pinctrl_arm_mps2.c` 与 `drivers/pinctrl/common.c` | UART 驱动选择 PINCTRL，匹配 MPS2 pinctrl 节点后选入 |
| 其他板描述中的外设 | `drivers/counter/` 中 CMSDK timer、`drivers/watchdog/wdt_cmsdk_apb.c`，以及相应 I²C/以太网驱动 | 是否进入某次固件还要看功能配置、节点状态与实际编译；本章不把板支持范围当成全部已启用或运行验证 |

例如内核希望开启一个外部中断时，先经过 Zephyr 的架构中断管理代码，再调用 CMSIS 的 NVIC 接口，最终写 Cortex-M 的中断控制寄存器。系统节拍则由 Zephyr 的 Cortex-M SysTick 驱动管理。这里 CMSIS 提供内核接口，Zephyr 提供系统如何使用这些接口的策略；不需要重复引入另一套启动与中断管理代码来替换它们。

内存和时钟也不是空白：当前板描述给出 `0x00000000` 起始的 4 MiB Flash 区和 `0x20000000` 起始的 4 MiB SRAM 区，并给 UART 等外设引用的 `sysclk` 声明 25 MHz 固定频率。这些是当前 AN386 板目标的输入，不能改写成所有 MPS2 FPGA 配置或所有实际晶振都相同。此处也没有证据表明 `soc.c` 承担 AN386 的 PLL 配置，不能照搬其他 MCU 的“先跑厂商 SystemInit 配时钟”叙述。

GPIO 不是遗漏的一份 DDL：`gpio_cmsdk_ahb.c` 也从设备树取得寄存器地址，在自己的接口实现里读写端口寄存器；`gpio_mmio32.c` 处理对应的通用 MMIO GPIO。当前 hello_world 的默认板配置已打开 GPIO，因此两份 GPIO 源文件可出现在编译数据库中，但应用 `main()` 没有因此自动开始闪灯或读取按键。

这形成三层不同的判断：**板支持了什么、本次配置编译了什么、应用实际使用并验证了什么。** 官方板文档可用来确认支持范围；`.config`、最终 DTS 和编译数据库说明本次选择；运行观察才能说明行为。模块记录同样不能证明每个模块都提供了运行时代码。下面继续用本次构建记录确认，而不是要求读者凭目录名猜测。

这里的 **CMSDK** 是板上相应 Arm 外设接口的名称，**CMSIS** 是本例使用的 Arm 内核接口源码，**Zephyr SDK** 是电脑上的编译工具包，三者不能因拼写相近混为一个下载对象。

依据路径为 `boards/arm/mps2/mps2_base.dtsi`、`drivers/serial/Kconfig.cmsdk_apb`、`drivers/serial/CMakeLists.txt`。设备树解释见 [官方 Devicetree](https://docs.zephyrproject.org/latest/build/dts/index.html)，构建阶段说明见 [CMake build system](https://docs.zephyrproject.org/latest/build/cmake/index.html)。

<a id="section-10-3-7"></a>

### 10.3.7\_反查同一次构建的记录

四条查询依次读取所选输出目录中的配置符号、驱动源文件、CMSIS 头文件目录和控制台节点。[复制四项查询](../commands/current/P007_从配置产物追到驱动实例/complete/trace-baseline-build.txt)

```bash
# UCRT64；在源码根读取 10.3.3 选定的 AN386 输出目录。
cd "$ZEPHYR_BASE"
: "${AN386_BUILD_DIR:?请先设置本次 AN386 的输出目录}"
grep -E '^CONFIG_(BOARD_MPS2|SOC_AN386|ARM|CPU_CORTEX_M4|HAS_CMSIS_CORE|UART_CMSDK_APB|GPIO_CMSDK_AHB|GPIO_MMIO32|PINCTRL_ARM_MPS2|CORTEX_M_SYSTICK)=' \
  "$AN386_BUILD_DIR/zephyr/.config"
grep -F 'uart_cmsdk_apb.c' "$AN386_BUILD_DIR/compile_commands.json"
grep -F 'CMSIS/Core/Include' "$AN386_BUILD_DIR/compile_commands.json" | head -n 2
grep -E 'zephyr,console|arm,cmsdk-uart' "$AN386_BUILD_DIR/zephyr/zephyr.dts"
```

按四条查询依次看结果：第一条从 `zephyr/.config` 取板、SoC、CPU 与驱动符号；第二条在 `compile_commands.json` 找 UART 源文件；第三条在同一数据库找 CMSIS 头文件路径；第四条从 `zephyr/zephyr.dts` 找控制台和 UART 节点。没有输出时先核对本次构建目录与对应配置，不能用另一份旧产物补结果。

应能看到 `samples/hello_world/src/main.c`、MPS2 的 `soc.c`、Cortex-M 架构源文件、`uart_console.c`、`uart_cmsdk_apb.c` 等编译记录。CMSIS_6 通过编译参数中的 `CMSIS/Core/Include` 被使用：MPS2 的 `soc.h` 引入 `cmsis_core_m_defaults.h`，Cortex-M4 条件再引入 `core_cm4.h`。并非每个依赖都必须表现为独立 `.c` 文件。

若配置符号与编译清单不同步，先确认两份文件均来自 `AN386_BUILD_DIR` 指定的目录。

<a id="section-10-3-8"></a>

把同一个字符交给两个串口时，[对照两个设备对象](../../P03_zephyr_project_architecture/reference/从MPS2设备实例追到UART发送寄存器.md#section-10-3-8)可以看到操作表和寄存器地址各来自哪里。

<a id="section-10-4"></a>

## 10.4\_从已有构建确认主仓与 CMSIS 的边界

已经找到系统和驱动代码后，再检查处理器接口来自哪里。这里用清单和生成记录对照主仓与外部 CMSIS，区分磁盘上有源码和本次确实使用源码。

<a id="section-10-4-1"></a>

### 10.4.1\_清单管理源码，构建记录证明使用

打开 Zephyr 源码根自带的 `west.yml`。`projects` 条目的 `name` 标识项目，`revision` 指定版本，`path` 给出工作区中的落盘位置。归档路线可直接在文件中读取 `cmsis_6` 条目。已有 west 工作区时还可以运行下面的查询，查看解析导入文件后的结果。

本块附件：[复制完整命令](../commands/current/P007_从配置产物追到驱动实例/006-bash.txt)。

```bash
# UCRT64；使用 west 工作区时，从 Zephyr 源码根查询清单。
cd "$ZEPHYR_BASE"
west list -f '{name}: {path} @ {revision}'
west list cmsis_6 -f '{name} {revision} {path} {url}'
```

本次源码 `25c8f4a23988dd3b2cfb463613622738298c2d6c` 的 `cmsis_6` 项指向 `modules/hal/cmsis_6`，修订为 `1c1840af7a7e757d6e2fec3ddb0e5ce0dfcc93c8`。目录相对 `/g/zephyr_practice`，因此源码在 `/g/zephyr_practice/modules/hal/cmsis_6`，不在 `zephyr-main/modules/hal/cmsis_6`。**west list 不是“输入 BOARD 就算出全部依赖”的包依赖求解器**，它显示当前清单管理范围；具体构建选择仍由板、配置和接入代码共同决定。

`west update cmsis_6` 单独获取这条清单项目；本专题的完整准备列表是 `cmsis` 与 `cmsis_6`，按 P005 的来源核对和获取步骤一起准备，不能从此处只追踪 Core 头文件推断只需下载一个模块。清单也列有其他 CMSIS 项，不能只按名字相似任意替换。当前 Cortex-M 规则使用 CMSIS_6 的接入代码和头文件，是选择此项目的源码依据。

**west 管理项目不等于全部项目都编进当前固件。** 模块发现记录说明某目录可被构建系统使用；Kconfig、设备树和 CMake 还会进一步决定具体代码。CMSIS 在本例主要贡献头文件，所以编译数据库没有 CMSIS 的 `.c` 条目，也不能据此认为它未使用。

<a id="section-10-4-2"></a>

### 10.4.2\_两个 modules 目录怎样配合

`/g/zephyr_practice/zephyr-main/modules/cmsis_6` 是 **主仓里的 Zephyr 接入规则**，不是完整 Arm CMSIS 源码；真正包在工作区根的 `/g/zephyr_practice/modules/hal/cmsis_6`。前者告诉 Zephyr 如何使用包，后者提供接口头等内容。只下载主仓并看到前者目录，不能认为 CMSIS 已经取得。

外部 CMSIS 包的 `zephyr/module.yml` 声明 `name: cmsis_6`，并设置 `cmake-ext: true`、`kconfig-ext: true`。这表示使用 Zephyr 一侧提供的接入规则。主仓 `modules/cmsis_6/CMakeLists.txt` 在 Cortex-M 条件下加入 `${ZEPHYR_CURRENT_MODULE_DIR}/CMSIS/Core/Include`，因此实际头文件从外部包读取。

<a id="section-10-4-3"></a>

### 10.4.3\_换硬件时怎样判断要不要另找底层库

第一步看该板官方文档的功能与限制，确定当前想使用哪个外设；再从板 DTS 中找到对应节点的 compatible。本章查到的是 `arm,cmsdk-uart`，不是先猜一个 `hal_mps2` 仓库名。

第二步找到匹配的驱动及其 Kconfig/CMake。确认它是直接访问寄存器，还是调用厂商接口、引用 `${ZEPHYR_某模块_MODULE_DIR}` 下的源码或头文件。本章 UART 是树内直接实现；当前 Cortex-M 接入又确实引用了树外 CMSIS_6。这两种情况可以在同一次构建中并存。

第三步按发现的外部引用核对当前 `west list` 和模块声明。项目在清单中就按固定 revision 获取；不在清单中则先查来源、兼容性和 Zephyr 接口，再决定外部模块追加或维护自有清单。清单没有一个猜测出来的名称，不足以证明板缺支持；必须先确认驱动是否已经内置。

第四步配置实际应用，检查模块记录、最终 Kconfig/DTS 与编译数据库。由此得到三类结论：**树内已实现的支持直接使用；清单管理的外部依赖按清单获取；清单外需求有依据地集成。** 这比“每块芯片都先找一份 HAL/DDL”更符合实际 Zephyr 工程。

<a id="section-10-5"></a>

## 10.5\_串口驱动的构建记录与运行入口

到这里有三件事不能互相替代。源码包管理决定磁盘上有什么、从哪个版本取得；构建选择决定哪些 `.c` 和头文件参加当前固件；设备模型决定运行时一个 API 调用进入哪份设备配置和操作函数。即使驱动来自外部模块，后两件事仍然需要完成，不会因为“已经是一个独立库”就自动接上设备树。

![把配置来源、选源与设备调用放回同一条链](../assets/p010-diagram-05.svg)

图例与读图：浅蓝节点表示文件或软件对象，深灰箭头的具体关系由线旁文字标明；上半部按配置选择源码与硬件参数，下半部由启动初始化设备，再由运行 API 调用硬件。编译时的生成关系不能被理解成每次发送一个字节都重新执行构建。

**图中的阶段分界是“编译、链接为固件”节点**：从“源码位置”进入各配置与选源节点的过程发生在电脑构建时；从固件进入“启动：初始化选中的设备实例”，再进入“调用：标准 API → 实例操作表 → 具体硬件实现”，才是目标处理器运行时的过程。下载 HAL 并不会执行芯片初始化；Kconfig 文件中有驱动名字并不表示它被编译；编译成功也不表示本应用实际调用过全部设备。对 MPS2，具体 UART 实现已经位于主仓；对 HC32，第 4 章会同时引入树外适配和所需 DDL 源码，之后仍进入相同的实例/操作表链。

最后对照 `AN386_BUILD_DIR` 中的 Kconfig 配置来源、生成头和编译命令。下面的命令只读取构建记录。

本块附件：[复制完整命令](../commands/current/P007_从配置产物追到驱动实例/007-bash.txt)。

```bash
# UCRT64；在源码根读取同一输出目录的驱动配置和编译清单。
cd "$ZEPHYR_BASE"
: "${AN386_BUILD_DIR:?请先设置本次 AN386 的输出目录}"
python - "$AN386_BUILD_DIR" <<'PY'
import sys
import json
from pathlib import Path

build = Path(sys.argv[1])
for rel in ('zephyr/.config', 'zephyr/include/generated/zephyr/autoconf.h'):
    print('\n' + rel)
    for line in (build / rel).read_text(encoding='utf-8').splitlines():
        if 'CONFIG_UART_CMSDK_APB' in line or 'CONFIG_UART_INTERRUPT_DRIVEN' in line:
            print(line)
sources = (build / 'zephyr/kconfig/sources.txt').read_text(encoding='utf-8')
print('\nKconfig.cmsdk_apb 已被读取:', 'Kconfig.cmsdk_apb' in sources)
entries = json.loads((build / 'compile_commands.json').read_text(encoding='utf-8'))
for entry in entries:
    if Path(entry['file']).name == 'uart_cmsdk_apb.c':
        print('已选驱动:', entry['file'])
        print('编译命令含 -imacros:', '-imacros' in entry['command'])
        print('编译命令含 autoconf.h:', 'autoconf.h' in entry['command'])
print('设备树生成头存在:',
      (build / 'zephyr/include/generated/zephyr/devicetree_generated.h').is_file())
PY
```

本章已有 baseline 的两个 UART 符号均为开启；配置文件显示 y，生成头显示 1；配置来源记录包含 `Kconfig.cmsdk_apb`，编译数据库有该驱动且命令读取 autoconf.h，设备树生成头存在。如果第一个文件就缺失，先确认 baseline 是否成功和输出目录是否一致；如果配置为 n，不应把它当成编译器漏文件，而应回到 10.3.5.2 检查最终配置依据。该检查证明构建输入和生成记录，模拟运行结果在 [第 3 章 3.4.2](../P003_自定义源码模块与配置开关.md#section-3-1-12) 的独立记录中说明。
