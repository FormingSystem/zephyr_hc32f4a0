---
id: zephyr-project-architecture-soc-port
title: 把新 SoC 接入已有架构
kind: engineering
status: maintained
domains: [zephyr, hardware, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 3 章　把新 SoC 接入已有架构

上一章给 `hello_world` 换了一个板名，仍能从 MPS2 的 UART0 打出问候语。现在桌上换成 UYUP-RPI-A-2.5，芯片丝印是 **HC32F4A0PITB**。这颗芯片和 MPS2 的 AN386 FPGA 配置都用 Cortex-M4。如果继续沿用上一章的工程，究竟从哪一步开始就走不下去了？

## 3.1 从完整型号确定移植范围

先别改应用。打开 UCRT64，进入实验用的 Zephyr `25c8f4a2` 源码根，用项目 Python 环境运行下面两个查询。两次都从 `./soc/` 查找，唯一改变的是 `--soc` 后的名字。

```bash
cd /g/zephyr_practice/zephyr-main
.venv/Scripts/python.exe scripts/list_hardware.py --soc-root . --soc an386 \
  --format '{type} {name} {series} {family}'
.venv/Scripts/python.exe scripts/list_hardware.py --soc-root . --soc hc32f4a0pitb \
  --format '{type} {name} {series} {family}'
```

第一条打印 `soc an386 mps2 arm`。后三项依次是型号、系列和族，可在 Arm 的 `soc.yml` 中逐项对上；至于 AN386 用哪种内核，还要读系列的 Kconfig。[上游型号登记](../../zephyr/soc/arm/soc.yml)

第二条运行后直接回到命令提示符，一行也没有。在同一个已经能查到 AN386 的目录中，这个结果说明：本次搜索范围里还没有名为 `hc32f4a0pitb` 的登记。如果手头已有别处维护的适配模块，可以再加一个 `--soc-root` 指向其 `soc/` 的父目录。本章的配套模块加入查询后，返回的便是 `soc hc32f4a0pitb hc32f4a0 xhsc`。

能不能先给新型号取个名字，把原来的 Cortex-M4 配置拿来跑？想想问候语的第一个字符。AN386 的板文件把它送往基址为 `0x40004000` 的 CMSDK UART。另一块板上，串口线接在 HC32 的 USART1，这个控制器在 `0x4001cc00`。Cortex-M4 能执行访问寄存器的指令，却不会把固件中的第一个地址自动改成第二个。即使手工换掉地址，两种控制器的寄存器操作也各有要求。

![UYUP 板、HC32 芯片和 Arm 架构各自提供什么](assets/hc32-board-soc-architecture.svg)

这样再读目标 `uyup_rpi_a/hc32f4a0pitb`，斜杠两边便有了实物依据：前面认 PCB，它决定串口线接在哪组引脚；后面认芯片，它决定那个控制器在什么地址。图中两者都要补上自己的说明，右边的 Arm 架构代码则能沿用。核对实物时，先把丝印与物料清单对上，再选相应型号的手册。

查询结果决定下一步动哪一层。**型号已登记**时，若只是 PCB、晶振或串口接线改变，可以按上一章的做法新增一块板。若只有某个片上外设还不能用，则先查它的设备树节点，再看能否复用已有 binding 与驱动，原有 SoC 身份仍可沿用。

**完整型号查不到**时，先读同系列的支持范围。容量或封装不同的型号，有时可以共享系列设备树，只给有差异的型号单独列名、选择 Kconfig 符号，补充该型号的存储和可用引脚。如果芯片与系列都是新的，本章这套 HC32 模块就是可照着组装的例子，先做到能启动、有时基、有一个可观察的控制台。

这些做法的共同前提是处理器架构已受支持。若指令集、异常入口或线程上下文都没有实现，还需要架构与工具链移植。

<a id="soc-port-files"></a>

## 3.2 让构建系统找到自己的 SoC 模块

已经知道要接入哪颗芯片，还要让 Zephyr 能找到自己的目录。为什么同一份模块描述里会出现三次 `.`？

![模块中的三个点如何分别找到板、SoC 和设备树](assets/hc32-module-roots.svg)

图中的 `.` 都指向 `hc32_port/`。板发现脚本从这里再找 `boards/`，芯片发现脚本找 `soc/`，设备树工具找 `dts/`。同一个起点按不同用途展开，才可以把几类支持放进同一个下游仓库。

Zephyr 硬件模型 v2 允许一个目录描述多颗 SoC。SoC 名称在参与发现的各根目录中应唯一。向 Zephyr 上游贡献时，目录在 `soc/<厂商>/` 下，厂商名须登记在 `dts/bindings/vendor-prefixes.txt`。放在自己的仓库时，官方允许自定 `soc/` 下的布局。新建支持时应优先沿用同厂同系列已有组织方式。

板目录按板厂命名。UYUP 制作 PCB，芯片来自小华，处理器内核属于 Arm。因而这三部分分别落在 `boards/uyup/uyup_rpi_a`、`soc/xhsc/hc32f4a0` 和上游的 `arch/arm`。`boards/arm/mps2` 中的 `arm` 则是 MPS2 的板厂名。

下面这棵目录树属于教学用 `hc32_port` 模块。从根上的 `zephyr/module.yml` 往下读，`soc/` 登记型号并实现启动，`dts/` 提供片上资源描述，`boards/` 指定板接线，`drivers/` 实现操作。

```text
hc32_port/
├── zephyr/module.yml
├── soc/xhsc/hc32f4a0/
│   ├── soc.yml
│   ├── Kconfig.soc
│   ├── Kconfig
│   ├── Kconfig.defconfig
│   ├── CMakeLists.txt
│   ├── soc.h
│   ├── soc.c
│   ├── reset_hook.S
│   └── icg.ld
├── dts/arm/xhsc/
│   ├── hc32f4a0.dtsi
│   └── hc32f4a0pitb.dtsi
├── dts/bindings/serial/xhsc,hc32-uart.yaml
├── boards/uyup/uyup_rpi_a/
│   ├── board.yml
│   ├── Kconfig.uyup_rpi_a
│   ├── uyup_rpi_a_hc32f4a0pitb.dts
│   └── uyup_rpi_a_hc32f4a0pitb_defconfig
├── Kconfig
├── CMakeLists.txt
└── drivers/serial/
    ├── Kconfig.hc32
    └── uart_hc32.c
```

当这个模块进入构建，模块发现脚本先读 [zephyr/module.yml](../board/labs/hc32_port/zephyr/module.yml)。三项 `build.settings` 都填 `.`，让脚本从**同一个模块根**查找三类资源。

```yaml
name: hc32_port
build:
  cmake: .
  kconfig: Kconfig
  settings:
    board_root: .
    soc_root: .
    dts_root: .
```

| 模块描述中的键 | 从模块根寻找 | 独立目录的 CMake 输入 |
| --- | --- | --- |
| `soc_root` | `soc/`，发现芯片型号 | `SOC_ROOT` |
| `dts_root` | `dts/`，寻找芯片描述与绑定 | `DTS_ROOT` |
| `board_root` | `boards/`，发现可选开发板 | `BOARD_ROOT` |

驱动还需要构建与配置入口，由模块描述中的 `build.cmake` 和 `build.kconfig` 分别登记。

本章修订的官方指南将 `soc.yml`、`Kconfig.soc`、`soc.h` 和 `CMakeLists.txt` 列为 SoC 支持的必备文件，已有系列可以共享其实现。SoC 目录下的 `Kconfig` 和 `Kconfig.defconfig` 按需要增补。为可启动的目标写设备树时，还要在设备树搜索根下组织芯片 `.dtsi`，由使用它的板显式包含。下面沿一次选板看这些文件各自怎样生效。

## 3.3 从型号名追到 Cortex-M4 的配置

![同一板目标怎样经过硬件发现和 Kconfig 选择 Cortex-M4](assets/hc32-soc-identification.svg)

图左侧给出芯片和板如何按名字相认。图右侧从板的 Kconfig 一直追到内核。两条路的输入分别写给 Python 查询脚本和 Kconfig，放错任意一侧，即使还能列出板名，也可能得不到预期的 CPU 配置。

1. **登记名字。** 在 [soc.yml](../board/labs/hc32_port/soc/xhsc/hc32f4a0/soc.yml) 中写芯片名称。只有一颗独立 SoC 时可用顶层 `socs` 列表。此模块已经建立族和系列，登记内容如下。

   ```yaml
   family:
     - name: xhsc
       series:
         - name: hc32f4a0
           socs:
             - name: hc32f4a0pitb
   ```

2. **让板引用它。** [board.yml](../board/labs/hc32_port/boards/uyup/uyup_rpi_a/board.yml) 在 `board.socs[].name` 中写同一个 `hc32f4a0pitb`。配置阶段，Zephyr 通过 Python 查询板及 SoC 描述，于是目标 `uyup_rpi_a/hc32f4a0pitb` 可以通过名字检查。
3. **让配置选中芯片。** [Kconfig.uyup_rpi_a](../board/labs/hc32_port/boards/uyup/uyup_rpi_a/Kconfig.uyup_rpi_a) 在板符号下写 `select SOC_HC32F4A0PITB`。`Kconfig.soc` 定义这个布尔符号，让它选中系列，系列再选中族。它还给全局字符串 `SOC` 指定 `default "hc32f4a0pitb" if SOC_HC32F4A0PITB`。芯片、系列、族的字符串要与 YAML 中实际登记的名字一致。没有划分族或系列时，只定义本次存在的层级。
4. **选择已有架构实现。** Kconfig 求值时，[SoC 的 Kconfig](../board/labs/hc32_port/soc/xhsc/hc32f4a0/Kconfig) 在同一型号符号下 `select ARM` 和 `select CPU_CORTEX_M4`。架构、FPU、启动钩子这类 Zephyr 通用选择放在这里。`Kconfig.soc` 还会被 sysbuild 的 Kconfig 树使用，所以应只引用可共享的 SoC 身份符号。

把两份 Kconfig 中接力的符号并排看更容易辨认。下面两段分别摘自板的 `Kconfig.uyup_rpi_a` 与芯片的 `Kconfig`；同名的 `SOC_HC32F4A0PITB` 将它们连起来。

```kconfig
# boards/uyup/uyup_rpi_a/Kconfig.uyup_rpi_a
config BOARD_UYUP_RPI_A
    select SOC_HC32F4A0PITB

# soc/xhsc/hc32f4a0/Kconfig（摘录）
config SOC_HC32F4A0PITB
    select ARM
    select CPU_CORTEX_M4
```

回到输出目录，先找 `zephyr/.config` 中的 `CONFIG_SOC="hc32f4a0pitb"`，再找 `CONFIG_CPU_CORTEX_M4=y`。两行同时出现，才说明软件配置沿着刚才的 `select` 关系选到了处理器。

在上述四步之间传递的是两种不同的信息。查询芯片时，`hwm_v2.cmake` 运行 `scripts/list_hardware.py` 并生成各目录的 Kconfig 入口。求值完成后，构建系统再用 `CONFIG_SOC`、系列或族名定位 SoC 的构建规则，选入芯片的实现文件。因此仅能查到型号，还不能证明其代码已经参与编译。

当一颗 SoC 确实包含需要分别选为构建目标的 CPU 簇（CPU cluster），可以在该 SoC 下登记 `cpuclusters`。例如上述 Arm 声明只在 AN521 下登记 `cpu0` 和 `cpu1`。构建 `mps2/an521/cpu0` 时，板的 Kconfig 选择对应簇符号，簇再选父 SoC。若两个簇可见的内存、外设不同，还要分别提供各簇的设备树视图。AN386 与本例的 HC32 型号均使用不带簇名的目标。

## 3.4 把片上地址和板上接线合到同一个节点

![系列设备树与板覆盖如何合并出一个可用的 USART1 节点](assets/hc32-usart1-merge.svg)

现在回到开头的 `0x4001cc00`。这次准备写的是串口驱动将来要访问的地址，能从芯片手册里查到。仅凭这一页手册，你能断言板上哪两个引脚接到了调试串口吗？图左边的系列设备树先写下芯片共同的事实；图右边那份板文件，得等核对 PCB 的接线后才能填写。

```dts
/* hc32f4a0.dtsi */
usart1: serial@4001cc00 {
    compatible = "xhsc,hc32-uart";
    reg = <0x4001cc00 0x400>;
    status = "disabled";
};

/* uyup_rpi_a_hc32f4a0pitb.dts */
&usart1 {
    status = "okay";
    current-speed = <115200>;
    /* 引脚见同一节点的 tx-port、tx-pin、rx-port、rx-pin */
};
```

先读图左支、第一段代码中的 `reg`。按此节点所在总线的写法，`0x4001cc00` 是寄存器窗口的起点，后面的 `0x400` 是窗口长度。后续几块板如果都使用这颗芯片，即使有的板没把串口引出来，这组寄存器依然在原处。因此[系列设备树](../board/labs/hc32_port/dts/arm/xhsc/hc32f4a0.dtsi)可以一次写好它的地址和兼容类型，并先把节点标为 `disabled`，留给各块板决定是否使用。

接着看第二段 `&usart1` 开头的几行。`&` 引用左边 `usart1:` 标出的那个节点，因此板文件只写接线带来的差异，这里用 `okay` 表示启用，用 `115200` 指定波特率。打开[完整板 DTS](../board/labs/hc32_port/boards/uyup/uyup_rpi_a/uyup_rpi_a_hc32f4a0pitb.dts)，`tx-port = <&gpioa>` 配合 `tx-pin = <9>` 给出 PA9，接收方向同理得到 PA10。最后在 `chosen` 中能读到 `zephyr,console = &usart1`。这时才能把“芯片有 USART1”接到“这块板用 USART1 打印问候语”。

这两个文件分开放，构建系统靠什么合到一起？从板 DTS 开头找 `#include <xhsc/hc32f4a0pitb.dtsi>`，打开这份型号 `.dtsi`，再沿它的 `#include <xhsc/hc32f4a0.dtsi>` 找到左边的串口。型号文件还把本型号的主 SRAM 定在 `0x1ffe0000`，容量为 512 KiB。板通过 `zephyr,sram = &sram0` 选择它作系统 RAM，链接时才在这个范围里安排数据段和栈。

假设组装自己的模块时漏放了 `hc32f4a0pitb.dtsi`。前一节查询 `hc32f4a0pitb` 仍会得到结果，因为查询器读的是 `soc.yml`；等 CMake 配置走到设备树预处理，才会报告找不到板文件包含的 `xhsc/hc32f4a0pitb.dtsi`。这是两个可以同时成立的观察。先核对模块的 `dts/arm/xhsc/` 里有没有这个确切文件名，再查 `dts_root` 指向哪里。把包含链接通后，在新构建目录的 `zephyr/zephyr.dts` 中找 `serial@4001cc00`；同一个节点应既有系列给的 `reg`，也有板写的启用状态和波特率。波特率有时显示成十六进制 `0x1c200`，换回十进制正是 115200。

还差最后一步。合并后的节点描述了这块板想用的 UART，实际访问它的 C 函数又从哪里来？设备树工具按 `compatible` 找到 UART 绑定，校验 `current-speed` 等属性，并生成供 C 源码使用的宏。板默认配置请求串口控制台，驱动 Kconfig 确认型号及已启用的兼容节点，得到 `CONFIG_UART_HC32=y`。模块 `CMakeLists.txt` 据此选入 `uart_hc32.c`。到编译时，`DT_INST_REG_ADDR` 和 `DT_INST_PROP` 才把刚才追过的寄存器基址和波特率交给该实例。给另一种外设做适配时，可以先查上游是否已有适用的兼容类型、绑定和驱动。

## 3.5 交给链接器的布局与上电时执行的代码

固件如何同时满足“芯片配置字放在 Flash 的指定地址”和“上电后以 12 MHz 运行”？前者能从链接结果查出，后者还依赖 CPU 在板上执行初始化。

![构建阶段检查时基并放置配置字，复位后由 SoC 代码切换晶振](assets/hc32-clock-startup.svg)

图上排发生在生成镜像期间。图下排始于芯片复位后调用 `soc_early_init_hook()`，此时操作的是板上的时钟控制器。沿两排分别查验，才知道哪个结果可从 ELF 读取，哪个需要实际运行。

在本例中，`soc.h` 提供厂商设备头入口。[芯片 CMakeLists.txt](../board/labs/hc32_port/soc/xhsc/hc32f4a0/CMakeLists.txt) 把设备头路径交给编译器，把 `soc.c`、`reset_hook.S` 和使用到的厂商源码列入构建，选用已有的 Cortex-M 链接脚本，并接入芯片专用的 `icg.ld` 片段。

**链接阶段。** 这个片段要求芯片配置字在 Flash 的 `0x400` 处。其余芯片是否需要专用汇编或链接片段，取决于其复位与启动存储布局。

**复位之后。** 以时钟为例，`Kconfig.defconfig` 在本型号条件内给系统时基默认值 12000000 Hz。<span style="color:var(--typora-code-color-b54708, #b54708)">这个数值告诉内核怎样换算时间，真正的时钟切换需要初始化代码。</span> 教学板装有 12 MHz 晶振，当前教学实现选择直接用它启动。Zephyr 复位流程在所选钩子处调用 [soc.c](../board/labs/hc32_port/soc/xhsc/hc32f4a0/soc.c) 的 `soc_early_init_hook()`，由 CPU 执行初始化代码。可以在钩子里找到 `clock_wait_stable(CLK_STB_FLAG_XTAL, SET)`，随后是 `CLK_SetSysClockSrc(CLK_SYSCLK_SRC_XTAL)`，最后调用 `CLK_GetBusClockFreq` 核对 HCLK。它们解释程序怎样等待、切换和检查，实际频率仍需在硬件上测量。换晶振或启用 PLL，需要同步检查实际切换顺序、总线分频、Flash 等待周期、软件时基和板上测量值。

<a id="soc-port-assemble"></a>

## 3.6 从空目录组装 HC32F4A0PITB 支持

如果从芯片资料开始，[亲手写模块入口、SoC 登记、设备树和 Kconfig](labs/hc32-soc.md)。如果你拿到的已是配套适配包，需要查自己漏了哪个启动、设备头或驱动文件，[按组对照 HC32 参考模块](labs/hc32-reference-module.md)。前者产出自己写的模块，后者产出可以和原件逐文件比较的副本。

这个实例中，先有 `soc.yml`，板的 `socs[].name` 才能指向一个已登记的型号；再把板的 `select SOC_HC32F4A0PITB` 接到 SoC 的 Kconfig，最终配置才能选中 Cortex-M4。板 DTS 通过包含型号设备树取得 USART1 的地址，并在板上启用该节点。芯片 CMake 负责把启动实现与链接规则交给构建系统，模块 CMake 根据有效配置把 UART 驱动加入固件。

<a id="soc-port-verify"></a>

### 3.6.1 按构建阶段查验结果

| 构建进行到哪一步 | 在哪里核对 | HC32 例子应看到什么 |
| --- | --- | --- |
| 发现型号和板 | `list_hardware.py`、`list_boards.py` 的查询结果 | 芯片 `hc32f4a0pitb` 属于 `hc32f4a0` 系列，`uyup_rpi_a` 的目标限定符是同一个型号 |
| 求出软件配置，合并硬件描述 | `zephyr/.config` 与 `zephyr/zephyr.dts` | 型号与 Cortex-M4 已选中，USART1 位于 `0x4001cc00`，板将其启用并选择 115200 波特 |
| 编译并链接 | `compile_commands.json` 与 `zephyr/zephyr.elf` | `reset_hook.S` 和 `uart_hc32.c` 的编译路径落在新模块，链接生成 ELF |

### 3.6.2 再把两块板放在一起看

现在回到本章开头的决定：如果从 AN386 转到 HC32，哪些工作可以沿用，哪些必须重新从硬件资料拿到答案？沿着刚刚走过的串口和启动路径，再看这张对照表。

| 对照同一个 hello_world | MPS2 / AN386 基准 | UYUP-RPI-A-2.5 / HC32F4A0PITB |
| --- | --- | --- |
| 芯片身份与架构 | `soc/arm/soc.yml` 登记 `an386`，Kconfig 选择 Cortex-M4 | `soc/xhsc/hc32f4a0/soc.yml` 登记新型号；它的 Kconfig 仍选同一内核 |
| 存储与时钟 | 基准设备树中的 4 MiB 存储区域，系统时基 25 MHz | 2 MiB Flash，主 SRAM 从 `0x1ffe0000` 起共 512 KiB，教学板使用 12 MHz 晶振直驱 |
| 外设与板上连接 | CMSDK UART 和内存映射 GPIO；板的控制台选 UART0 | HC32 USART1 接 PA9/PA10；PD10 接蓝色 LED3，PE15 接绿色 LED4 |
| 构建所需的软件 | CMSIS_6 与已有的 MPS2 驱动 | CMSIS_6、对应版本的 HC32 HAL/DDL，以及将其接入 Zephyr 的适配模块 |

用一个改动检查这条链是否已经接通。假设 USART1 在 `zephyr.dts` 中已是 `okay`、地址也是 `0x4001cc00`，但编译数据库没有 `uart_hc32.c`。此时去改 `soc.yml` 会改变什么？芯片已经发现，串口节点也已合并，应先查 `.config` 中的 `CONFIG_UART_HC32`，再查模块 `CMakeLists.txt` 的选源条件。只有驱动被编译，才能继续追它为哪个节点生成设备对象。

若能枚举芯片但没有固件，回到第 3.6.1 节，从最早缺失的那份构建记录查起。实验的查询和编译记录都取自各自选定的目录。下一章沿合并后的设备树继续追踪，[看生成的寄存器地址怎样进入驱动实例](P004_从配置产物追到驱动实例.md)。

[上一章 · 为已有 SoC 新增开发板](P002_为已有SoC新增开发板.md) · [专题目录](大纲.md)
