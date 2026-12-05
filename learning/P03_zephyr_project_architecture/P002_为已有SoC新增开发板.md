---
id: zephyr-project-architecture-board-port
title: 为已有 SoC 新增开发板
kind: engineering
status: maintained
domains: [zephyr, cmake, devicetree, kconfig]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第2章\_为已有 SoC 新增开发板

[专题大纲](大纲.md) · 上一章 [从应用到固件的工程分工](P001_从应用到固件的工程分工.md)

同一颗芯片可以装在两块连线不同的板上。芯片上的 UART 有自己的寄存器地址，哪一个 UART 接到调试串口、板上有没有 LED，则要由板的设计决定。已有 SoC 和驱动覆盖应用所需外设时，新增板的工作是给 Zephyr 一个可选的板目标，选中对应的芯片支持，再把本板的接线和默认功能描述出来。

以 `practice_mps2/an386` 为例。它是基于官方 MPS2 的软件练习板，沿用 Cortex-M4、内存和 UART。构建前半段要能回答“从哪里找、这个目标能不能选”，后半段要能核对“编译进去的是哪个芯片、控制台接到哪里”。以下文件与规则按实验固定修订 `25c8f4a2` 的硬件模型 v2 说明。[Zephyr 官方 Board Porting Guide](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/doc/hardware/porting/board_porting.rst)

<a id="board-port-roots"></a>

## 2.1\_搜索根与板目标

假设自己维护硬件定义的目录叫 `new-board`。对于这个简单板，最终文件是这样的：

```text
new-board/                                  ← BOARD_ROOT 指到这一层
└── boards/
    └── others/
        └── practice_mps2/
            ├── board.yml                   ← 登记板和可用的 SoC
            ├── Kconfig.practice_mps2       ← 让选板同时选中 SoC 软件支持
            ├── practice_mps2_an386.dts     ← 这个目标的硬件描述入口
            ├── mps2_base.dtsi              ← 本例共用的板上资源与连接
            ├── mps2-pinctrl.dtsi           ← 本例共用的引脚描述
            └── practice_mps2_an386_defconfig
                                            ← GPIO 和串口控制台的默认开关
```

`BOARD_ROOT` 的值是**含有 `boards/` 的目录**。配置时把这个目录加入搜索根，再给出 `BOARD=practice_mps2/an386`。Zephyr 的 `boards.cmake` 调用 Python 脚本 `list_boards.py` 查询；脚本读取 `board.yml` 并与已知 SoC 对照，把板目录和可用限定符交回 CMake。通过 west 启动时，`west build -b practice_mps2/an386` 会把同一个板目标交给 CMake。长期在一个外部模块里维护板定义时，可以在模块的 `zephyr/module.yml` 声明 `build.settings.board_root`。其值相对于模块根解析，例如 `.` 会让 Zephyr 在该模块根下查找 `boards/`。这个方式的前提是模块已经被构建系统发现。[外部板的搜索根](https://docs.zephyrproject.org/latest/develop/application/index.html#custom-board-definition) · [配套模块的真实入口](../board/labs/hc32_port/zephyr/module.yml)

**板名和目录名分别怎么定？** 板名由 `board.yml` 的 `name` 给出，要在可发现的板中唯一。提交给上游的板定义按 `boards/<vendor>/<目录>` 放置，已登记厂商用 `dts/bindings/vendor-prefixes.txt` 中的前缀，其他板可用 `others`。在自有仓库里，`boards/` 下的子目录可以自行组织。本实验修订的 `find_v2_boards()` 在首次从搜索根发现板时，递归查找每个 `<root>/boards/` 下名为 `board.yml` 的文件，把该文件所在目录作为板目录。比如把板放进 `new-board/boards/prototypes/v1/`，仍应传 `BOARD_ROOT=new-board`。传到 `prototypes/` 就会让查询从错误的层级再找一次 `boards/`。同一个板目录可以登记多块板，本例让目录与板同名以便查找。[板目录的实际搜索规则](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/scripts/list_boards.py#L226-L255)

硬件模型的完整目标可表示为 `<板名>[@<修订>][/<SoC>[/<CPU cluster>[/<variant>]]]`。限定符中用来分层的 `/` 在板目标的 DTS 和默认配置文件名里转为 `_`。因此本例入口为 `practice_mps2_an386.dts`，选择 SoC 的 Kconfig 文件则只用板名，即 `Kconfig.practice_mps2`。对单 SoC、无其他限定符或变体的简单板可使用短文件名；保留显式限定名，未来增加可选 SoC 或变体时仍能辨认原目标的文件。[官方指南 · Board terminology 与 Create your board directory](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/doc/hardware/porting/board_porting.rst#L123-L312)

<a id="board-port-files"></a>

## 2.2\_三份必需入口分别交给谁

```mermaid
flowchart TB
    meta["board.yml · 板名与 SoC"] -->|list_boards.py 查询| choice["CMake 取得板目录及已选目标"]
    choice --> rules["Kconfig.practice_mps2"]
    choice --> tree["practice_mps2_an386.dts"]
    rules -->|Kconfig 求值| soft[".config · CONFIG_SOC_AN386=y"]
    tree -->|预处理和设备树解析| hard["zephyr.dts · 控制台指向 uart0"]
```

先沿上方的板声明找到板目录，再沿左右两路读。同一个目标给软件配置和硬件描述各选一份入口，所以要查“编译成哪种 CPU”和“串口接到什么地址”时，会看到不同的文件。

**第一份是 `board.yml`，供板查询工具读取。** 在上图的板目录新建该文件。`name` 决定能选择什么板名，`socs` 列出允许与之组合的 SoC。这里的 `an386` 必须能从 SoC 搜索根查到，官方源码已在 `soc/arm/soc.yml` 登记它。如果新硬件的 SoC 还不存在，应先准备下一章的芯片声明与支持。[Arm 的 SoC 登记表](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/soc/arm/soc.yml)

```yaml
board:
  name: practice_mps2
  full_name: AN386 board registration exercise
  vendor: others
  socs:
    - name: an386
```

**第二份是 `Kconfig.practice_mps2`，供 Kconfig 求值。** 配置系统根据选中的目标构造 `BOARD_PRACTICE_MPS2` 等板符号。新文件在该符号上补一个选择关系，写成下面两行。这个板只列了一个 SoC，选板后即可选择 `SOC_AN386`。在官方 MPS2 的多目标文件中，对应规则还带有 `if BOARD_MPS2_AN386`，使得选另一限定符时走另一条规则。[MPS2 的选择条件](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/boards/arm/mps2/Kconfig.mps2)

```kconfig
config BOARD_PRACTICE_MPS2
    select SOC_AN386
```

`soc/arm/mps2/Kconfig.soc` 提供 `SOC_AN386` 这个符号，同目录的 `Kconfig` 为它选择 Cortex-M4 等芯片能力。因此<span style="color:var(--typora-code-color-175cd3, #175cd3)">改板名后仍能选中同一套 SoC 与架构代码</span>。`Kconfig.<板名>` 可被 Zephyr 和 sysbuild 的配置树共用，只应选择板、SoC 配置树内的设置。串口控制台这样的普通软件功能放到目标默认配置中。[AN386 的芯片能力](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/soc/arm/mps2/Kconfig) · [官方指南 · Write Kconfig files](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/doc/hardware/porting/board_porting.rst#L500-L605)

**第三份是 `practice_mps2_an386.dts`，供设备树构建步骤读取。** Zephyr 的 `dts.cmake` 找到匹配目标的 DTS，安排 C 预处理器展开 `#include`，随后调用 Python 设备树工具结合绑定描述解析节点与属性。本例把官方 `mps2_an386.dts` 复制后改为目标文件名。它引入 `mps2_base.dtsi`，后者又引入 `mps2-pinctrl.dtsi`，所以练习目录中保留这两份同名文件。其他板需要哪些 `.dtsi` 由自身的包含关系决定。[AN386 的 DTS 入口](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/boards/arm/mps2/mps2_an386.dts) · [Zephyr 的设备树配置脚本](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/cmake/modules/dts.cmake)

沿着 `mps2_base.dtsi` 的 `chosen` 可以读到 `zephyr,console = &uart0;`。同一文件中，`uart0` 是地址 `0x40004000` 的 UART，`uart1` 是地址 `0x40005000` 的 UART。若另一个 PCB 把默认控制台接到 UART1，可在该板 DTS 的根节点覆盖 `chosen` 选择。只想为某个应用改用 UART1 时，把覆盖放入该应用的 overlay，就能让其他应用继续采用板默认值。[MPS2 的 UART 节点](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/boards/arm/mps2/mps2_base.dtsi)

<a id="board-port-optional"></a>

## 2.3\_按功能决定哪些文件还要新增

完成前三份入口，构建系统已经有了板名、芯片选择和硬件描述。这个 `hello_world` 还需要串口控制台软件，练习板的 `practice_mps2_an386_defconfig` 为它提供默认开关。被板端选中的 UART 实例来自 DTS，而编进固件的控制台软件取决于 Kconfig 的最终求值。该板同时选 GPIO，因为复用的 MPS2 引脚控制驱动通过 GPIO 设备访问引脚复用寄存器。[MPS2 的默认配置](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/boards/arm/mps2/mps2_an386_defconfig) · [MPS2 的引脚控制实现](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/drivers/pinctrl/pinctrl_arm_mps2.c)

```ini
CONFIG_GPIO=y
CONFIG_SERIAL=y
CONFIG_CONSOLE=y
CONFIG_UART_CONSOLE=y
```

其余板文件随板要支持的功能添加。可以先问“谁会用这份文件”，再决定是否需要把它放进工程。

| 想提供的功能 | 文件与直接使用者 | 怎样看出它生效 |
| --- | --- | --- |
| 为这个目标提供板默认开关 | `<目标>_defconfig` 是 Kconfig 加载的赋值片段，语法同应用的 `prj.conf` | 配置日志列出所加载的文件，最终值在 `zephyr/.config` |
| 新增板独有的可配置项，或为现有符号提供条件默认值 | `Kconfig` 定义板选项，`Kconfig.defconfig` 通过 `default` 指定已有符号在本板上的默认值 | 用 `menuconfig` 查符号的定义和依赖，再查 `.config` 的实际值 |
| 编译板独有的初始化代码 | 板目录的 `CMakeLists.txt` 把源文件加入构建目标，Ninja 按生成的规则调用编译器 | 在 `compile_commands.json` 中能找到板源文件及编译参数 |
| 通过 west 烧录或调试 | `board.cmake` 在配置时指定 runner 和参数，`west flash` 或 `west debug` 再按构建目录内的 `zephyr/runners.yaml` 调用烧录、调试工具 | 官方 MPS2 通过 `board_set_flasher_ifnset(pyocd)` 指定默认烧录器 |
| 把板纳入自动化测试 | `<目标>.yaml` 供 Twister 读取，描述平台标识、已支持功能、模拟器等 | `mps2_an386.yaml` 的 `identifier` 为 `mps2/an386`，`simulation` 包含 `qemu` |
| 将板贡献给 Zephyr 上游 | 按上游要求准备 `doc/index.rst` 和板图，由文档系统生成板页 | 读者能在板页核对实物、烧录方法与运行结果 |

要添加的功能决定了文件与工具的对应关系。比如复制测试平台 YAML 能让 Twister 得到测试信息，要让 `west build -b` 找到板仍需登记 `board.yml`。查看 MPS2 的实际目录可以同时看到两种 YAML。[MPS2 的 runner 配置](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/boards/arm/mps2/board.cmake) · [MPS2 的 Twister 平台元数据](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/boards/arm/mps2/mps2_an386.yaml)

<a id="board-port-verify"></a>

## 2.4\_沿构建结果判断缺的是哪一层

Windows 读者在 UCRT64 中完成下面五步。先按 [P015 15.2.1](../P02_zephyr_make_project/P015_新增开发板与芯片支持.md#section-15-2-1) 将 `ZEPHYR_BASE` 指向自己的 Zephyr 实验源码根并激活该根的 `.venv`；检查 `cmake`、`ninja`、`dtc`、SDK 的 Arm 工具链、CMSIS 模块和 `samples/hello_world` 都已就绪。这里从**还没有练习板目录**开始。源码、工具链与模块如果还未准备，可先按 P02 的环境路线取得。

以下每个命令附件都是一个完整的 UCRT64 命令块，可以按顺序复制。创建后，自己的板文件位于 `$ZEPHYR_BASE/build/learning-tools/p003/new-board/boards/others/practice_mps2/`。用新目录承载这块板，官方 `boards/arm/mps2/` 只用来读取参考文件。需要对照完整命令与解释时，分别打开[登记新板](../P02_zephyr_make_project/P015_新增开发板与芯片支持.md#section-15-4-1)、[加入硬件描述](../P02_zephyr_make_project/P015_新增开发板与芯片支持.md#section-15-4-2)和[配置与构建](../P02_zephyr_make_project/P015_新增开发板与芯片支持.md#section-15-4-3)。

| 顺序与官方指南中的步骤 | 在练习目录实际做什么 | 做完怎样核对 |
| --- | --- | --- |
| 1 · Create your board directory / Write your board YAML | [创建目录并写两个文件（011）](../P02_zephyr_make_project/commands/current/P015_新增开发板与芯片支持/011-bash.txt)。向 `board.yml` 填 `name: practice_mps2`，在 `socs` 列表中填 `name: an386`，向 `Kconfig.practice_mps2` 填 `select SOC_AN386`。两份文件的完整内容在 2.2。 | 板目录里先只有这两份文件。已有同名目录时，命令会停止，让你检查现有内容。 |
| 2 · 核对刚登记的板 | [运行板查询（012）](../P02_zephyr_make_project/commands/current/P015_新增开发板与芯片支持/012-bash.txt)。`scripts/list_boards.py` 在 `--board-root` 指定的位置查板，用 `--soc-root .` 查询官方源码的 SoC。 | 输出含 `NAME;practice_mps2;DIR;…/boards/others/practice_mps2;QUALIFIERS;an386`，此时尚无 DTS。 |
| 3 · Write your devicetree / Write Kconfig files | [加入硬件描述和默认配置（013）](../P02_zephyr_make_project/commands/current/P015_新增开发板与芯片支持/013-bash.txt)。从 `boards/arm/mps2/` 复制同修订的 `mps2_an386.dts`，改名为 `practice_mps2_an386.dts`，复制它所需的两个 `.dtsi`，再写入 2.3 的四行板默认开关。 | 与 2.1 的目录树比对，板目录现在有六份文件。 |
| 4 · Build, test, and fix：先配置 | [运行 CMake（014）](../P02_zephyr_make_project/commands/current/P015_新增开发板与芯片支持/014-bash.txt)。`-S samples/hello_world` 选择应用，`-DBOARD_ROOT=…/new-board` 指向自有硬件根，`-DBOARD=practice_mps2/an386` 选择板目标。 | 日志的 `Found BOARD.dts` 指向练习目录，`Loaded configuration` 指向同目录的 `practice_mps2_an386_defconfig`，`Merged configuration` 指向应用的 `prj.conf`。 |
| 5 · Build, test, and fix：生成并检查镜像 | [构建并核对结果（015）](../P02_zephyr_make_project/commands/current/P015_新增开发板与芯片支持/015-bash.txt)。`cmake --build` 让 Ninja 按上一步生成的规则编译、链接。 | 输出目录 `build/learning-tools/p003/build-practice-sdk-auto/zephyr/` 中有 `zephyr.elf`，同目录 `.config` 能找到 `CONFIG_BOARD_TARGET="practice_mps2/an386"` 和 `CONFIG_SOC_AN386=y`。 |

如果第 2 步就查不到板，先核对 `BOARD_ROOT` 和 `board.yml` 中的名字。如果第 4 步报 DTS 的 `#include` 找不到，从板 DTS 沿包含链逐层找文件。要继续确认控制台，打开生成的 `zephyr.dts`，沿 `zephyr,console` 找到 `uart0`；`include/generated/zephyr/devicetree_generated.h` 中的 `DT_CHOSEN_zephyr_console` 应指向地址含 `40004000` 的节点，`.config` 中则应有 `CONFIG_UART_CONSOLE=y`。[官方指南的必需和可选文件清单](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/doc/hardware/porting/board_porting.rst#L274-L311)

**换成自己的 PCB。** 先在 SoC 清单中确认丝印对应哪个芯片目标，然后用自己的唯一板名和确认的 SoC 替换第 1 步的两个名字。第 3 步改用这颗 SoC 对应的设备树描述，根据原理图填入板载器件、引脚、时钟以及 `chosen` 的控制台选择；练习里复制的 MPS2 文件只适用于这套参考硬件。用同样的查询、配置、构建步骤验证后，再用板上适用的探针加载镜像，在实际接线的串口观察输出。要把这套定义提交给 Zephyr 上游，还需按板贡献要求完善测试、文档和图像。[官方指南 · Contributing your board](https://docs.zephyrproject.org/latest/hardware/porting/board_porting.html#contributing-your-board)

如果第一步就发现芯片型号在可见 SoC 根下没有声明，给板 DTS 改名也补不出芯片支持。下一章从同一个工程分工进一步讨论，哪些文件该放进 `soc/` 与 `dts/`，谁读取芯片身份和片上地址，以及怎样证明启动代码真正参加了构建。

[上一章：从应用到固件的工程分工](P001_从应用到固件的工程分工.md) · [下一章：把新 SoC 接入已有架构](P003_把新SoC接入已有架构.md)
