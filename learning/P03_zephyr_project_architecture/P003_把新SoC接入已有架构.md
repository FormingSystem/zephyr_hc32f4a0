---
id: zephyr-project-architecture-soc-port
title: 把新 SoC 接入已有架构
kind: engineering
status: maintained
domains: [zephyr, hardware, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第3章\_把新 SoC 接入已有架构

[专题大纲](大纲.md) · 上一章 [为已有 SoC 新增开发板](P002_为已有SoC新增开发板.md)

拿到一块自制板，先读芯片丝印上的完整型号。例如本章实验板装的是 HC32F4A0PITB。两块板即使都使用 Cortex-M4，它们的串口寄存器也可能落在不同地址。Zephyr 的 Arm 架构代码负责 Cortex-M 的异常入口和上下文切换，SoC 支持要补上**这颗芯片**的内存、外设和复位要求，板支持再说明 PCB 接了哪路串口、哪颗晶振。下面以 [P015 的 HC32 教学模块](../board/labs/hc32_port/README.md) 为例，最终目标是让同一个 `hello_world` 从这块板的 USART1 输出。要动手搭建，可直接进入[组装 HC32 模块并构建固件](labs/hc32-soc.md)。

## 3.1\_从芯片型号决定移植范围

本章使用 Zephyr 修订 `25c8f4a2`。以下命令使用 UCRT64 和 [P02 的项目 Python 环境](../P02_zephyr_make_project/P003_主机工具与Python环境_UCRT64.md)，从实验源码根查询。先用已有的 AN386 验证查询方法，再换成手上的型号。

```bash
cd /g/zephyr_practice/zephyr-main
.venv/Scripts/python.exe scripts/list_hardware.py --soc-root . --soc an386 \
  --format '{type} {name} {series} {family}'
```

在本章修订中，结果是 `soc an386 mps2 arm`。名字来自 [Arm 的 soc.yml](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/soc/arm/soc.yml)，而同系列的内核选择放在 [mps2/Kconfig](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/soc/arm/mps2/Kconfig)。`--soc-root .` 只查当前源码提供的身份。若还使用外部模块，要为它再加一项 `--soc-root`，指向含 `soc/` 的父目录。

| 手中硬件与已有支持的差异 | 从哪里改起 |
| --- | --- |
| 同一 SoC，换 PCB、晶振或串口连线 | 沿用该 SoC，从 [P015 的新增开发板实验](../P02_zephyr_make_project/P015_新增开发板与芯片支持.md#section-15-4) 建板目录，在板 DTS 描述实际连接。 |
| 芯片已登记，只有目标外设尚未支持 | 查芯片设备树是否描述了该外设的地址和中断，再检查能否复用现有绑定与驱动。保留原有 SoC 身份。 |
| 同一家族新型号，有不同的片上资源或封装限制 | 核实上游是否已用同一个 SoC 名称覆盖该型号。需要独立选择时，在现有系列加入新 SoC 名称和 Kconfig 符号；共享系列描述，将容量、可用引脚等差异放进型号文件。 |
| 芯片或系列全新，处理器架构已获支持 | 创建 SoC 身份、配置、设备树和编译入口，复用架构代码。首个目标可以只实现启动、时基和一个已接出的控制台，再逐个加入其他外设。 |
| 处理器架构本身尚未获支持 | 还要提供指令集相关的异常入口、线程上下文和工具链支持，范围已超出板和 SoC 配置。[官方 Architecture Porting Guide](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/doc/hardware/porting/arch.rst) |

<a id="soc-port-files"></a>

## 3.2\_SoC 目录与搜索根

Zephyr 硬件模型 v2 允许一个目录描述多颗 SoC。SoC 名称在参与发现的各根目录中应唯一。向 Zephyr 上游贡献时，目录在 `soc/<厂商>/` 下，厂商名须登记在 `dts/bindings/vendor-prefixes.txt`。放在自己的仓库时，官方允许自定 `soc/` 下的布局。新建支持时应优先沿用同厂同系列已有组织方式。[本章修订的 SoC Porting Guide · Create your SoC directory](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/doc/hardware/porting/soc_porting.rst#create-your-soc-directory)

下面是配套模块中从 SoC 登记一直走到串口所经过的文件。根目录为 `hc32_port/`，只列出本例要读的部分。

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

独立模块进入构建后，Zephyr 的模块发现脚本读取 [zephyr/module.yml](../board/labs/hc32_port/zephyr/module.yml)。本例的 `build.settings.soc_root: .` 让它在模块下找 `soc/`，`dts_root: .` 让它查找设备树及绑定，`board_root: .` 让它查找板。与三个搜索根并列的 `build.cmake`、`build.kconfig` 登记模块的驱动入口。采用模块以外的目录也可以分别传入 `SOC_ROOT`、`DTS_ROOT` 和 `BOARD_ROOT`。大小写的差异来自两个接口：小写键写在模块元数据中，大写名称供 CMake 使用。[Zephyr 模块的构建设置](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/doc/develop/modules.rst#build-settings)

本章修订的官方指南将 `soc.yml`、`Kconfig.soc`、`soc.h` 和 `CMakeLists.txt` 列为 SoC 支持的必备文件，已有系列可以共享其实现。SoC 目录下的 `Kconfig` 和 `Kconfig.defconfig` 按需要增补。为可启动的目标写设备树时，还要在设备树搜索根下组织芯片 `.dtsi`，由使用它的板显式包含。下面沿一次选板看这些文件各自怎样生效。[官方文件清单及设备树位置](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/doc/hardware/porting/soc_porting.rst)

## 3.3\_从板目标选择芯片与内核

1. **登记名字。** 在 [soc.yml](../board/labs/hc32_port/soc/xhsc/hc32f4a0/soc.yml) 中写芯片名称。只有一颗独立 SoC 时可用顶层 `socs` 列表。此模块已经建立族和系列，登记内容如下。

   ```yaml
   family:
     - name: xhsc
       series:
         - name: hc32f4a0
           socs:
             - name: hc32f4a0pitb
   ```

2. **让板引用它。** [board.yml](../board/labs/hc32_port/boards/uyup/uyup_rpi_a/board.yml) 在 `board.socs[].name` 中写同一个 `hc32f4a0pitb`。配置阶段，Zephyr 通过 Python 查询板及 SoC 描述，于是目标 `uyup_rpi_a/hc32f4a0pitb` 可以通过名字检查。[板目标查询实现](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/scripts/list_boards.py)
3. **让配置选中芯片。** [Kconfig.uyup_rpi_a](../board/labs/hc32_port/boards/uyup/uyup_rpi_a/Kconfig.uyup_rpi_a) 在板符号下写 `select SOC_HC32F4A0PITB`。[Kconfig.soc](../board/labs/hc32_port/soc/xhsc/hc32f4a0/Kconfig.soc) 定义这个布尔符号，让它选中系列，系列再选中族。它还给全局字符串 `SOC` 指定 `default "hc32f4a0pitb" if SOC_HC32F4A0PITB`。芯片、系列、族的字符串要与 YAML 中实际登记的名字一致。没有划分族或系列时，只定义本次存在的层级。
4. **选择已有架构实现。** Kconfig 求值时，[SoC 的 Kconfig](../board/labs/hc32_port/soc/xhsc/hc32f4a0/Kconfig) 在同一型号符号下 `select ARM` 和 `select CPU_CORTEX_M4`。架构、FPU、启动钩子这类 Zephyr 通用选择放在这里。`Kconfig.soc` 还会被 sysbuild 的 Kconfig 树使用，所以应只引用可共享的 SoC 身份符号。[官方 Kconfig 文件分工](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/doc/hardware/porting/soc_porting.rst#write-kconfig-files)

这几步靠什么串起来？Zephyr 的 `hwm_v2.cmake` 运行 `scripts/list_hardware.py` 查询已登记的 SoC，再生成指向各目录 Kconfig 文件的入口。Kconfig 完成求值后，构建系统用 `CONFIG_SOC`、系列或族名定位要加载的 SoC CMake 规则。这样，选板时提供的型号就能决定下一步编译哪些芯片源文件。[生成 Kconfig 入口](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/cmake/modules/hwm_v2.cmake) · [加载 SoC 构建规则](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/soc/CMakeLists.txt)

当一颗 SoC 确实包含需要分别选为构建目标的 CPU 簇（CPU cluster），可以在该 SoC 下登记 `cpuclusters`。例如上述 Arm 声明只在 AN521 下登记 `cpu0` 和 `cpu1`。构建 `mps2/an521/cpu0` 时，板的 Kconfig 选择对应簇符号，簇再选父 SoC。若两个簇可见的内存、外设不同，还要分别提供各簇的设备树视图。AN386 与本例的 HC32 型号均使用不带簇名的目标。[MPS2 的簇选择](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/boards/arm/mps2/Kconfig.mps2)

## 3.4\_芯片设备树与板上连线

先对照数据手册的型号表、存储映射和封装引脚表，再用参考手册确认外设寄存器、中断及复位要求。以此例为准，HC32F4A0PITB 的主 SRAM 从 `0x1ffe0000` 开始，连续 512 KiB。这些数值适用于使用同一型号的板，于是写在 [型号设备树](../board/labs/hc32_port/dts/arm/xhsc/hc32f4a0pitb.dtsi) 中。板 DTS 用 `zephyr,sram = &sram0` 选它作为系统 RAM。链接时才会在这个范围内安排数据段和栈。[芯片与板卡参数依据](../../doc/hardware.md)

USART1 同时涉及芯片、板与软件。沿下表自上而下，可把“这个型号有 UART”与“应用能打印”之间的条件逐项落实。

| 已经查明的事实或决定 | 写入文件 | 谁消费，产生什么结果 |
| --- | --- | --- |
| 片上 USART1 占用从 `0x4001cc00` 开始的一段寄存器 | [系列 .dtsi](../board/labs/hc32_port/dts/arm/xhsc/hc32f4a0.dtsi) 的 `usart1` 节点，写 `reg`、`compatible = "xhsc,hc32-uart"`，初始为 disabled | 板 DTS 包含型号 .dtsi，型号再包含系列 .dtsi。配置阶段 Zephyr 的设备树工具取得节点及地址。具体包含哪个芯片文件，由板 DTS 的 `#include` 决定。 |
| 这块板把 USART1 接到了 PA9/PA10，控制台期望 115200 | [板 DTS](../board/labs/hc32_port/boards/uyup/uyup_rpi_a/uyup_rpi_a_hc32f4a0pitb.dts) 覆盖 `&usart1` 的 `status`、`current-speed`、引脚，并以 `chosen` 选择控制台 | 配置阶段合并两层描述，在 `zephyr.dts` 中得到同一个节点的地址、引脚、波特率和启用状态。 |
| 驱动接受哪些属性、类型和值 | [UART binding](../board/labs/hc32_port/dts/bindings/serial/xhsc,hc32-uart.yaml) 按 compatible 定义必填的 `current-speed` 等属性 | Zephyr 的 Python 设备树工具读取 YAML 绑定并校验已启用的节点，为 C 源码生成设备树宏。片上外设若已符合已有 compatible 和绑定，应先复用。 |
| 构建需要用于控制台的串口软件 | [板默认配置](../board/labs/hc32_port/boards/uyup/uyup_rpi_a/uyup_rpi_a_hc32f4a0pitb_defconfig) 启用串口/控制台；[驱动 Kconfig](../board/labs/hc32_port/drivers/serial/Kconfig.hc32) 要求型号和已启用的 compatible | Kconfig 写出 `CONFIG_UART_HC32=y`；[模块 CMakeLists.txt](../board/labs/hc32_port/CMakeLists.txt) 按此选入驱动源文件，编译器在 [uart_hc32.c](../board/labs/hc32_port/drivers/serial/uart_hc32.c) 中展开 `DT_INST_REG_ADDR`、`DT_INST_PROP`。 |

## 3.5\_编译、链接与芯片初始化

在本例中，[soc.h](../board/labs/hc32_port/soc/xhsc/hc32f4a0/soc.h) 提供厂商设备头入口。[芯片 CMakeLists.txt](../board/labs/hc32_port/soc/xhsc/hc32f4a0/CMakeLists.txt) 把设备头路径交给编译器，把 `soc.c`、`reset_hook.S` 和使用到的厂商源码列入构建，选用已有的 Cortex-M 链接脚本，并接入芯片专用的 `icg.ld` 片段。这个片段要求芯片配置字在 Flash 的 `0x400` 处。其余芯片是否需要专用汇编或链接片段，取决于其复位与启动存储布局。[芯片配置字的链接断言](../board/labs/hc32_port/soc/xhsc/hc32f4a0/icg.ld)

以时钟为例，[Kconfig.defconfig](../board/labs/hc32_port/soc/xhsc/hc32f4a0/Kconfig.defconfig) 在本型号条件内给系统时基默认值 12000000 Hz。<span style="color:var(--typora-code-color-b54708, #b54708)">这个数值告诉内核怎样换算时间，真正的时钟切换需要初始化代码。</span> 教学板装有 12 MHz 晶振，当前教学实现选择直接用它启动。Zephyr 复位流程在所选钩子处调用 [soc.c](../board/labs/hc32_port/soc/xhsc/hc32f4a0/soc.c) 的 `soc_early_init_hook()`，由 CPU 执行初始化代码。换晶振或启用 PLL，需要同步检查实际切换顺序、总线分频、Flash 等待周期、软件时基和板上测量值。

<a id="soc-port-assemble"></a>

## 3.6\_从空目录组装 HC32F4A0PITB 支持

这个实例中，先有 `soc.yml`，板的 `socs[].name` 才能指向一个已登记的型号；再把板的 `select SOC_HC32F4A0PITB` 接到 SoC 的 Kconfig，最终配置才能选中 Cortex-M4。板 DTS 通过包含型号设备树取得 USART1 的地址，并在板上启用该节点。芯片 CMake 负责把启动实现与链接规则交给构建系统，模块 CMake 根据有效配置把 UART 驱动加入固件。

要自己建立这条链，在[组装 HC32 模块的实验](labs/hc32-soc.md)中依次写模块入口、型号设备树和配置规则，再接入经芯片资料核对的启动与驱动实现。各步都使用同一份新模块。

<a id="soc-port-verify"></a>

## 3.7\_从芯片身份核对到固件

| 构建进行到哪一步 | 在哪里核对 | HC32 例子应看到什么 |
| --- | --- | --- |
| 发现型号和板 | `list_hardware.py`、`list_boards.py` 的查询结果 | 芯片 `hc32f4a0pitb` 属于 `hc32f4a0` 系列，`uyup_rpi_a` 的目标限定符是同一个型号 |
| 求出软件配置，合并硬件描述 | `zephyr/.config` 与 `zephyr/zephyr.dts` | 型号与 Cortex-M4 已选中，USART1 位于 `0x4001cc00`，板将其启用并选择 115200 波特 |
| 编译并链接 | `compile_commands.json` 与 `zephyr/zephyr.elf` | `reset_hook.S` 和 `uart_hc32.c` 的编译路径落在新模块，链接生成 ELF |

若能枚举芯片但没有固件，从表中第一项未出现的结果查起。[实验中的查询、构建命令和故障定位](labs/hc32-soc.md#soc-port-verify)使用同一输出目录。下一章沿合并后的设备树继续追踪，[看生成的寄存器地址怎样进入驱动实例](P004_从配置产物追到驱动实例.md)。
