---
id: zephyr-project-architecture-soc-port
title: 把新 SoC 接入已有架构
kind: engineering
status: maintained
domains: [zephyr, hardware, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 10 章　把新 SoC 接入已有架构

上一章为练习板链接出了官方 `samples/hello_world` 的 `zephyr.elf`。检查生成的设备树，控制台仍指向 MPS2 的 UART0；检查 `.config`，选中的芯片仍是 AN386。现在保留这一份上游应用，把目标换成 UYUP-RPI-A-2.5，板上芯片的完整型号是 **HC32F4A0PITB**。这颗芯片和 MPS2 的 AN386 FPGA 配置都用 Cortex-M4。如果继续沿用上一章的工程，究竟从哪一步开始就走不下去了？

## 10.1 从完整型号确定移植范围

先别改应用。打开 UCRT64，进入实验用的 Zephyr `25c8f4a2` 源码根，用项目 Python 环境运行下面两个查询。两次都从 `./soc/` 查找，唯一改变的是 `--soc` 后的名字。

```bash
cd /g/zephyr_practice/zephyr-main
.venv/Scripts/python.exe scripts/list_hardware.py --soc-root . --soc an386 \
  --format '{type} {name} {series} {family}'
.venv/Scripts/python.exe scripts/list_hardware.py --soc-root . --soc hc32f4a0pitb \
  --format '{type} {name} {series} {family}'
```

第一条打印 `soc an386 mps2 arm`。后三项依次是型号、系列和族，可在 Arm 的 `soc.yml` 中逐项对上；至于 AN386 用哪种内核，还要读系列的 Kconfig。[上游型号登记](../../zephyr/soc/arm/soc.yml)

第二条运行后直接回到命令提示符，一行也没有。在同一个已经能查到 AN386 的目录中，这个结果说明：本次搜索范围里还没有名为 `hc32f4a0pitb` 的登记。如果手头已有别处维护的适配模块，可以再加一个 `--soc-root` 指向其 `soc/` 的父目录。配套的 `hc32_port` 模块已经提供一份完成的移植，可先打开 `learning/board/labs/hc32_port/soc/xhsc/hc32f4a0/soc.yml` 对照。把这个模块的根目录也交给查询脚本时，才会多出 `soc hc32f4a0pitb hc32f4a0 xhsc` 这一行。若准备自己从空目录搭建，现在先记下空结果，等写完型号声明再重做同一项查询。

能不能先给新型号取个名字，把原来的 Cortex-M4 配置拿来跑？想想问候语的第一个字符。AN386 的板文件把它送往基址为 `0x40004000` 的 CMSDK UART。另一块板上，串口线接在 HC32 的 USART1，这个控制器在 `0x4001cc00`。Cortex-M4 能执行访问寄存器的指令，却不会把固件中的第一个地址自动改成第二个。即使手工换掉地址，两种控制器的寄存器操作也各有要求。

![UYUP 板、HC32 芯片和 Arm 架构各自提供什么](assets/hc32-board-soc-architecture.svg)

这样再读目标 `uyup_rpi_a/hc32f4a0pitb`，斜杠两边便有了实物依据：前面认 PCB，它决定串口线接在哪组引脚；后面认芯片，它决定那个控制器在什么地址。图中两者都要补上自己的说明，右边的 Arm 架构代码则能沿用。核对实物时，先把丝印与物料清单对上，再选相应型号的手册。

查询结果决定下一步动哪一层。**型号已登记**时，若只是 PCB、晶振或串口接线改变，可以按上一章的做法新增一块板。若只有某个片上外设还不能用，则先查它的设备树节点，再看能否复用已有 binding 与驱动，原有 SoC 身份仍可沿用。

**完整型号查不到**时，先读同系列的支持范围。容量或封装不同的型号，有时可以共享系列设备树，只给有差异的型号单独列名、选择 Kconfig 符号，补充该型号的存储和可用引脚。如果芯片与系列都是新的，本章这套 HC32 模块就是可照着组装的例子，先做到能启动、有时基、有一个可观察的控制台。

这些做法的共同前提是处理器架构已受支持。若指令集、异常入口或线程上下文都没有实现，还需要架构与工具链移植。

<a id="soc-port-files"></a>

## 10.2 让构建系统找到自己的 SoC 模块

上一节只给芯片查询脚本多指了一个目录，等它结束，这个参数便用完了。稍后直接构建 `hello_world` 时，CMake 还得同时找到这颗芯片、使用它的板以及串口的硬件描述。板实验只追加过一个 `BOARD_ROOT`，如今若仍只交一个板根，芯片登记和设备树文件就各自少了一个入口。把这几项维护在同一模块里，便能让使用它的人只交一次模块路径。

![模块中的三个点如何分别找到板、SoC 和设备树](assets/hc32-module-roots.svg)

图中的 `.` 都指向 `hc32_port/`。先顺着一次实际配置往下走。在本章的独立组装实验里，`-DZEPHYR_MODULES=...` 显式列出三个模块根：CMSIS_6、厂商 HAL、自己组装的移植模块。`zephyr_module.cmake` 把这些根交给 Python 脚本 `zephyr_module.py`。脚本在每个候选根下探测固定的模块入口，解析声明，把三条路径写入 `zephyr_settings.txt`。CMake 再把它们分别加入板、SoC 和设备树的搜索根。这时移植模块才能告诉脚本去哪里找自己的板和芯片。使用 west 清单发现模块的工作区同样要经过模块发现；已经在清单中的模块不必再手列一遍。

Zephyr 硬件模型 v2 允许一个目录描述多颗 SoC。SoC 名称在参与发现的各根目录中应唯一。向 Zephyr 上游贡献时，目录在 `soc/<厂商>/` 下，厂商名须登记在 `dts/bindings/vendor-prefixes.txt`。放在自己的仓库时，官方允许自定 `soc/` 下的布局。新建支持时应优先沿用同厂同系列已有组织方式。

板目录按板厂命名。UYUP 制作 PCB，芯片来自小华，处理器内核属于 Arm。因而这三部分分别落在 `boards/uyup/uyup_rpi_a`、`soc/xhsc/hc32f4a0` 和上游的 `arch/arm`。`boards/arm/mps2` 中的 `arm` 则是 MPS2 的板厂名。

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

<a id="hc32-settings"></a>

### 10.2.1 先从目录树反推 build.settings

自己的板放在 `platform/boards/`，芯片放在 `silicon/soc/`，能不能保留这套目录？先找出**包含 `zephyr/` 的模块根 `R`**。打开 `R/zephyr/module.yml` 后，[process_settings()](../../zephyr/scripts/zephyr_module.py) 用 `R` 加上每个字段的值。当前终端、应用目录、`R/zephyr/` 和 west 工作区都不参与这一步的相对路径计算。

下面两列可以互相替换。声明仍在同一个位置，驱动和构建入口保持原样。

```text
A  原布局                         B  分目录布局
R/                               R/
├── zephyr/module.yml            ├── zephyr/module.yml
├── boards/uyup/…                ├── platform/boards/uyup/…
├── soc/xhsc/…                   └── silicon/
└── dts/                             ├── soc/xhsc/…
    ├── arm/                         └── dts/
    └── bindings/                        ├── arm/
                                         └── bindings/
```

布局 B 的声明如下。`settings` 是映射，里面每一项都是**单个路径字符串**。键名采用 Zephyr 规定的小写拼法，目录名 `platform` 和 `silicon` 可以自己取。若只提供板，保留 `board_root` 即可。若还提供其他能力，查[七种根的完整对照](reference/从模块目录设计module.yml.md#settings)。

```yaml
name: hc32_port
build:
  cmake: .                # 构建脚本仍在 R/CMakeLists.txt
  kconfig: Kconfig        # 配置定义仍在 R/Kconfig
  settings:
    board_root: platform  # 取 boards/ 的父目录
    soc_root: silicon     # 取 soc/ 的父目录
    dts_root: silicon     # 取 dts/ 的父目录
```

![两种布局下每个根的输入、拼接规则、生成记录和实际查找路径](assets/hc32-settings-layouts.svg)

沿图下半部先看板这一行。Python 在构建目录的 `zephyr_settings.txt` 写入 `"BOARD_ROOT":"R/platform"`，实际文件中 `R` 会展开成完整路径。[zephyr_module.cmake](../../zephyr/cmake/modules/zephyr_module.cmake) 用 `list(APPEND ${key} ${value})` 追加到同名列表。板查询再进入 `R/platform/boards/`。填 `platform/boards` 就多拼了一层 `boards/`。填成 `boards_root` 则连这条记录都不会生成。两种错误应从不同位置查起。

**自己改一次布局。** 完成[组装实验](labs/hc32-soc.md)后，在一份独立副本中按 B 移动整棵 `boards`、`soc`、`dts` 子树，改上面三行。沿用实验的配置命令，只把 `port` 换成副本的根、`-B` 换到新目录，保持同一个板目标。先在新目录的 `zephyr_settings.txt` 核对三个根，再从 `zephyr/.config` 查 `CONFIG_SOC="hc32f4a0pitb"`，从 `compile_commands.json` 查 `uart_hc32.c`。两次配置的路径不同，选中的芯片和驱动应相同。不要同时传入两份副本。

### 10.2.2 三类文件分开交付时，应用怎样分别指出目录

上面的模块声明适合整体交付。要是板由产品组维护，芯片和设备树由原厂分别交付，仍然可以把三类搜索根分开给 [root.cmake](../../zephyr/cmake/modules/root.cmake)。下表用同一个 `port` 表示已经算出的 `hc32_port` 绝对路径，拆开后各行换成各自的根。Bash 参数和应用脚本分别使用各自定义的变量。

| 模块描述中的键 | 搜索内容 | 单独交给配置命令 | 自有应用的 `find_package` 前 |
| --- | --- | --- | --- |
| `soc_root` | `soc/` 下的芯片登记 | `"-DSOC_ROOT=$port"` | `list(APPEND SOC_ROOT "${port}")` |
| `dts_root` | `dts/` 下的描述与绑定 | `"-DDTS_ROOT=$port"` | `list(APPEND DTS_ROOT "${port}")` |
| `board_root` | `boards/` 下的板 | `"-DBOARD_ROOT=$port"` | `list(APPEND BOARD_ROOT "${port}")` |

三项都接收根目录列表，按类别合并，命令行有多个同类根时放在一个带引号的分号列表中。`module.yml` 里的 `.` 从模块根算，直接传给这些 CMake 输入的相对路径从应用根算。已由模块带入的路径无需再传。直接指定搜索根也不会自动执行模块里的驱动构建规则。

表中三行解决了“到哪里找硬件”。还有两项容易漏掉：`build.kconfig: Kconfig` 把模块自己的配置定义接入求值，`build.cmake: .` 让 CMake 进入模块根的 `CMakeLists.txt`。两者在芯片终于有名字之后才显出作用；比如 UART 驱动能否被选入编译，就要靠这两份规则接力。

本章修订的官方指南将 `soc.yml`、`Kconfig.soc`、`soc.h` 和 `CMakeLists.txt` 列为 SoC 支持的必备文件，已有系列可以共享其实现。SoC 目录下的 `Kconfig` 和 `Kconfig.defconfig` 按需要增补。为可启动的目标写设备树时，还要在设备树搜索根下组织芯片 `.dtsi`，由使用它的板显式包含。下面沿一次选板看这些文件各自怎样生效。

## 10.3 从型号名追到 Cortex-M4 的配置

![同一板目标怎样经过硬件发现和 Kconfig 选择 Cortex-M4](assets/hc32-soc-identification.svg)

沿 `soc.yml` 和 `board.yml` 向右，可以核对芯片和板如何按名字相认。沿板与 SoC 的 Kconfig 向右，可以核对内核符号的选择。两条路的输入分别写给 Python 查询脚本和 Kconfig，放错任意一侧，即使还能列出板名，也可能得不到预期的 CPU 配置。

<a id="soc-fields"></a>

### 10.3.1 soc.yml 登记什么，board.yml 又引用什么

[芯片描述的字段约束](../../zephyr/scripts/schemas/soc-schema.yaml)把 `family`、`series`、`socs` 都定义为对象列表。按实际层级选择起点。只有单颗型号可以直接写 `socs: [{name: hc32f4a0pitb}]`。有系列时，放进 `series[].socs`。有族时，族可以直接带 `socs`，也可以像下面这样再分系列。

每个新族、系列、型号和 CPU 簇都用必填字符串 `name` 标识。型号可加 `cpuclusters: [{name: cpu0}, {name: cpu1}]`。顶层 `socs` 的条目还可用 `extend: 既有型号` 给已登记的型号补充簇。顶层 `vendor` 和 `comment` 是可选字符串。下面先看名字如何配对，再看哪个文件把它变成内核配置。

### 10.3.2 从登记的型号追到处理器选择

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

现在可以先作一个可检验的预测：完整构建配置通过后，`zephyr/.config` 应同时出现 `CONFIG_SOC="hc32f4a0pitb"` 和 `CONFIG_CPU_CORTEX_M4=y`。若手里只有刚才的查询输出，还没有这份文件，先保留这个预测。第 10.6 节会在构建目录里验证它。

在上述四步之间传递的是两种不同的信息。查询芯片时，`hwm_v2.cmake` 运行 `scripts/list_hardware.py` 并生成各目录的 Kconfig 入口。求值完成后，构建系统再用 `CONFIG_SOC`、系列或族名定位 SoC 的构建规则，选入芯片的实现文件。因此仅能查到型号，还不能证明其代码已经参与编译。

回看本例的目标字符串，最后写到芯片型号就够了，因为只需为一个 CPU 构建。有些上游样例在型号后还多写一级：当一颗 SoC 包含需要分别选为构建目标的 CPU 簇（CPU cluster），可以在该 SoC 下登记 `cpuclusters`。例如上述 Arm 声明只在 AN521 下登记 `cpu0` 和 `cpu1`。构建 `mps2/an521/cpu0` 时，板的 Kconfig 选择对应簇符号，簇再选父 SoC。若两个簇可见的内存、外设不同，还要分别提供各簇的设备树视图。此处的 AN386 和 HC32 都可以停在型号一级。知道由谁执行程序之后，程序要访问的 USART1 又在哪里？内核符号 `CPU_CORTEX_M4` 不携带这块外设的地址，要转去芯片设备树找。

## 10.4 把片上地址和板上接线合到同一个节点

![系列设备树与板覆盖如何合并出一个可用的 USART1 节点](assets/hc32-usart1-merge.svg)

现在回到开头的 `0x4001cc00`。这次准备写的是串口驱动将来要访问的地址，能从芯片手册里查到。仅凭这一页手册，你能断言板上哪两个引脚接到了调试串口吗？从系列设备树的输入端读到的是芯片共同的事实；板 DTS 的输入端还需要 PCB 的接线信息。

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

接着看第二段 `&usart1` 开头的几行。`&` 引用系列文件中 `usart1:` 标出的那个节点，因此板文件只写接线带来的差异，这里用 `okay` 表示启用，用 `115200` 指定波特率。打开[完整板 DTS](../board/labs/hc32_port/boards/uyup/uyup_rpi_a/uyup_rpi_a_hc32f4a0pitb.dts)，`tx-port = <&gpioa>` 配合 `tx-pin = <9>` 给出 PA9，接收方向同理得到 PA10。最后在 `chosen` 中能读到 `zephyr,console = &usart1`。这时才能把“芯片有 USART1”接到“这块板用 USART1 打印问候语”。

这两个文件分开放，构建系统靠什么合到一起？从板 DTS 开头找 `#include <xhsc/hc32f4a0pitb.dtsi>`，打开这份型号 `.dtsi`，再沿它的 `#include <xhsc/hc32f4a0.dtsi>` 找到系列文件中的串口。型号文件还把本型号的主 SRAM 定在 `0x1ffe0000`，容量为 512 KiB。板通过 `zephyr,sram = &sram0` 选择它作系统 RAM，链接时才在这个范围里安排数据段和栈。

假设组装自己的模块时漏放了 `hc32f4a0pitb.dtsi`。前一节查询 `hc32f4a0pitb` 仍会得到结果，因为查询器读的是 `soc.yml`；等 CMake 配置走到设备树预处理，才会报告找不到板文件包含的 `xhsc/hc32f4a0pitb.dtsi`。这是两个可以同时成立的观察。先核对模块的 `dts/arm/xhsc/` 里有没有这个确切文件名，再查 `dts_root` 指向哪里。把包含链接通后，在新构建目录的 `zephyr/zephyr.dts` 中找 `serial@4001cc00`；同一个节点应既有系列给的 `reg`，也有板写的启用状态和波特率。波特率有时显示成十六进制 `0x1c200`，换回十进制正是 115200。

还差最后一步。合并后的节点描述了这块板想用的 UART，实际访问它的 C 函数又从哪里来？设备树工具按 `compatible` 找到 UART 绑定，校验 `current-speed` 等属性，并生成供 C 源码使用的宏。板默认配置请求串口控制台，驱动 Kconfig 确认型号及已启用的兼容节点，得到 `CONFIG_UART_HC32=y`。模块 `CMakeLists.txt` 据此选入 `uart_hc32.c`。到编译时，`DT_INST_REG_ADDR` 和 `DT_INST_PROP` 才把刚才追过的寄存器基址和波特率交给该实例。给另一种外设做适配时，可以先查上游是否已有适用的兼容类型、绑定和驱动。

## 10.5 交给链接器的布局与上电时执行的代码

即使 USART1 的地址和驱动都对了，芯片复位时也不会直接跳进问候程序。镜像要先满足芯片对 Flash 布局的约束；上电后还要建立板上实际使用的时钟，驱动才能按预期配置串口。两者都属于这颗芯片的移植工作，但检查的时机不同。还没上板时，手中哪份产物已经能给出答案？

![构建阶段检查时基并放置配置字，复位后由 SoC 代码切换晶振](assets/hc32-clock-startup.svg)

从左边的常量与 `icg.ld` 向右读到 ELF，可以核对镜像中配置字的位置。继续往右，芯片复位后才执行 `soc_early_init_hook()`，等待外部晶振稳定并切换时钟。末端的 HCLK 检查读取运行时的时钟配置。

在本例中，`soc.h` 提供厂商设备头入口。[芯片 CMakeLists.txt](../board/labs/hc32_port/soc/xhsc/hc32f4a0/CMakeLists.txt) 把设备头路径交给编译器，把 `soc.c`、`reset_hook.S` 和使用到的厂商源码列入构建，选用已有的 Cortex-M 链接脚本，并接入芯片专用的 `icg.ld` 片段。

**链接时先放好芯片配置字。** 打开同一目录的 `icg.ld`，从 `. = 0x400` 往下读。链接器在这里记下 `__hc32_icg_start`，保留输入段 `.icg_sec`，再记下 `__hc32_icg_end`。片段里的断言要求起点为 `0x400`，这段数据的长度等于 24 个 32 位字。若前面的向量表已经越过该位置，链接器会报错，单凭改 `main.c` 无法调整这段布局。构建通过后可以在 `zephyr/zephyr.map` 里搜索两个符号。教学模块得到的起点是 `0x400`，终点是 `0x460`，两数相差 `0x60`，正好是 24 个 32 位字占用的 96 字节。由此能在上电前检查配置字的位置与长度。其他芯片要不要这一段，应从各自的启动存储布局重新判断。

**复位之后。** 以时钟为例，`Kconfig.defconfig` 在本型号条件内给系统时基默认值 12000000 Hz。<span style="color:var(--typora-code-color-b54708, #b54708)">这个数值告诉内核怎样换算时间，真正的时钟切换需要初始化代码。</span> 教学板装有 12 MHz 晶振，当前教学实现选择直接用它启动。Zephyr 复位流程在所选钩子处调用 [soc.c](../board/labs/hc32_port/soc/xhsc/hc32f4a0/soc.c) 的 `soc_early_init_hook()`，由 CPU 执行初始化代码。可以在钩子里找到 `clock_wait_stable(CLK_STB_FLAG_XTAL, SET)`，随后是 `CLK_SetSysClockSrc(CLK_SYSCLK_SRC_XTAL)`，最后调用 `CLK_GetBusClockFreq` 核对 HCLK。它们解释程序怎样等待、切换和检查，实际频率仍需在硬件上测量。换晶振或启用 PLL，需要同步检查实际切换顺序、总线分频、Flash 等待周期、软件时基和板上测量值。

<a id="soc-port-assemble"></a>

## 10.6 从空目录组装 HC32F4A0PITB 支持

现在可以把前面分头追过的输入交给同一次构建。如果要写自己的支持，先在空的 `my-hc32-port/` 中建立模块入口和身份声明，接着加入设备树、Kconfig、启动和驱动实现。在这个实验中，模块里保存自己正在维护的源文件，旁边的 `hc32-hello/` 才是用来核对结果的构建目录。它仍然用 `-S samples/hello_world`，产物名是 `zephyr/zephyr.elf`。[从空目录开始组装并构建](labs/hc32-soc.md)

如果手中已经是一份移植包，眼下的问题会不同：少复制了一组文件，还是有一份内容和原件不一致？这时可以直接[按组复建并比较 HC32 参考模块](labs/hc32-reference-module.md)。两条路线各有自己的工作副本，选择与手头材料对应的一条即可。

这个实例中，先有 `soc.yml`，板的 `socs[].name` 才能指向一个已登记的型号；再把板的 `select SOC_HC32F4A0PITB` 接到 SoC 的 Kconfig，最终配置才能选中 Cortex-M4。板 DTS 通过包含型号设备树取得 USART1 的地址，并在板上启用该节点。芯片 CMake 负责把启动实现与链接规则交给构建系统，模块 CMake 根据有效配置把 UART 驱动加入固件。

<a id="soc-port-verify"></a>

### 10.6.1 按构建阶段查验结果

回到第 10.1 节时，手里只有 AN386 的查询结果。现在哪一步能多拿出一份证据？从芯片与板的查询结果开始，再打开同一次配置留下的两个文件，最后看驱动是否出现在编译清单、镜像是否成功链接。下表里的产物均相对于你所选的构建目录。

| 构建进行到哪一步 | 在哪里核对 | HC32 例子应看到什么 |
| --- | --- | --- |
| 发现型号和板 | `list_hardware.py`、`list_boards.py` 的查询结果 | 芯片 `hc32f4a0pitb` 属于 `hc32f4a0` 系列，`uyup_rpi_a` 的目标限定符是同一个型号 |
| 求出软件配置，合并硬件描述 | `zephyr/.config` 与 `zephyr/zephyr.dts` | 型号与 Cortex-M4 已选中，USART1 位于 `0x4001cc00`，板将其启用并选择 115200 波特 |
| 编译并链接 | `compile_commands.json` 与 `zephyr/zephyr.elf` | `reset_hook.S` 和 `uart_hc32.c` 的编译路径落在新模块，链接生成 ELF |

组装完成后，把自己的模块和下面这棵树对照。刚查过的芯片名可以沿 `soc/` 找到，控制台可以沿 `boards/` 和 `dts/` 找到；如果缺的是复位实现，便知道该查芯片目录里的代码和 CMake 选源规则。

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

### 10.6.2 再把两块板放在一起看

现在回到本章开头的决定：如果从 AN386 转到 HC32，哪些工作可以沿用，哪些必须重新从硬件资料拿到答案？沿着刚刚走过的串口和启动路径，再看这张对照表。

| 对照同一个 hello_world | MPS2 / AN386 基准 | UYUP-RPI-A-2.5 / HC32F4A0PITB |
| --- | --- | --- |
| 芯片身份与架构 | `soc/arm/soc.yml` 登记 `an386`，Kconfig 选择 Cortex-M4 | `soc/xhsc/hc32f4a0/soc.yml` 登记新型号；它的 Kconfig 仍选同一内核 |
| 存储与时钟 | 基准设备树中的 4 MiB 存储区域，系统时基 25 MHz | 2 MiB Flash，主 SRAM 从 `0x1ffe0000` 起共 512 KiB，教学板使用 12 MHz 晶振直驱 |
| 外设与板上连接 | CMSDK UART 和内存映射 GPIO；板的控制台选 UART0 | HC32 USART1 接 PA9/PA10；PD10 接蓝色 LED3，PE15 接绿色 LED4 |
| 构建所需的软件 | CMSIS_6 与已有的 MPS2 驱动 | CMSIS_6、对应版本的 HC32 HAL/DDL，以及将其接入 Zephyr 的适配模块 |

用一个改动检查这条链是否已经接通。假设 USART1 在 `zephyr.dts` 中已是 `okay`、地址也是 `0x4001cc00`，但编译数据库没有 `uart_hc32.c`。此时去改 `soc.yml` 会改变什么？芯片已经发现，串口节点也已合并，应先查 `.config` 中的 `CONFIG_UART_HC32`，再查模块 `CMakeLists.txt` 的选源条件。只有驱动被编译，才能继续追它为哪个节点生成设备对象。

走到链接成功这一步，编译清单能证明 UART 驱动被纳入固件，设备树也写明它该使用的基址。还有一个问题靠这两份文件答不完：程序真的发出字符时，通用的控制台调用怎样得到这个具体实例？下一章回到 QEMU 中可以分别观察两个串口的 MPS2，拿第 2 章自己的 `p03_hello` 做两次对照。[从生成的地址追踪到驱动实例](P011_从配置产物追到驱动实例.md)。

[上一章 · 为已有 SoC 新增开发板](P009_为已有SoC新增开发板.md) · [下一章 · 从配置产物追到驱动实例](P011_从配置产物追到驱动实例.md) · [专题目录](大纲.md)
