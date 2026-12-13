---
id: zephyr-project-architecture-board-port
title: 为已有 SoC 新增开发板
kind: engineering
status: maintained
domains: [zephyr, cmake, devicetree, kconfig]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 6 章　为已有 SoC 新增开发板

第 5 章把厂商库接进了构建，编译清单里同时出现了适配驱动和厂商源文件。现在把目标换回官方 `mps2/an386`，只试验新板定义，用已经在官方板上验证过的 `samples/hello_world` 作对照，两轮硬件实验都沿用这份上游应用。先让同一套参考硬件再拥有一个板名 `practice_mps2`。如果选板列表里已经能找到它，原来的问候程序就能为它生成固件了吗？先只写一份文件，让工具分别回答“我认得这块板吗”和“我能为它构建吗”。

<a id="board-port-roots"></a>

## 6.1 让 Zephyr 在自己的目录里找到板

![用板搜索根和完整目标定位练习板的 board.yml](assets/practice-board-discovery.svg)

`BOARD_ROOT` 给出查找起点，`BOARD` 给出要匹配的名字。沿 `BOARD_ROOT` 的连线，脚本在 `new-board/boards/` 下搜索 `board.yml`。沿 `BOARD` 的连线，目标 `practice_mps2/an386` 要求声明同时包含下面的板名和芯片名。在已激活项目 Python 环境的 Zephyr 源码根，以 `build/learning-tools/p003/new-board/` 作为自己的板根。

<a id="board-fields"></a>

### 6.1.1 board.yml 的哪一行决定板目标

[板描述的字段约束](../../zephyr/scripts/schemas/board-schema.yaml)区分新增板和扩展板。新建一块板用顶层 `board:` 映射，同一个文件登记多块板用 `boards:` 列表。两种写法选其一。先试着从下一段 YAML 预测 `practice_mps2/an386` 中斜杠两边的来源。

| 新板中的位置 | 类型和可选范围 | 在查询或构建中起什么作用 |
| --- | --- | --- |
| `name` | 必填字符串，本例 `practice_mps2` | 板的短名，供 `--board` 和构建目标使用 |
| `full_name`、`vendor` | 前者必填显示字符串，后者为可选厂商标识字符串 | 展示全名和厂商信息。选择板时仍输入短名 |
| `socs` | 新板必填对象列表，每项必填字符串 `name` | 引用已登记的 [SoC 名](P007_把新SoC接入已有架构.md#soc-fields)。查询脚本据此生成可用限定符 |
| `socs[].variants` | 可选对象列表，每项要有 `name`，还能限定 `cpucluster`、嵌套 `variants` | 为同一硬件提供更细的目标选择。扩展已有板时另用 `extend: 原板名` 和顶层 `variants`，每项写 `name` 与 `qualifier`，沿用已有 `socs` |
| `revision` | 可选映射。`format` 选 `letter`、`number`、`major.minor.patch` 或 `custom` | 前三种分别写单个大写字母、数字字符串或三段版本号，配 `default` 与 `revisions: [{name: "…"}]`。`exact` 是布尔量，默认 `false`。特殊规则用 `custom` 交给板的修订处理逻辑 |

### 6.1.2 让查询脚本读这块板

先只新建 `boards/others/practice_mps2/board.yml`，内容如下。

```yaml
board:
  name: practice_mps2
  full_name: AN386 board registration exercise
  vendor: others
  socs:
    - name: an386
```

斜杠左侧的 `practice_mps2` 来自 `board.name`。右侧的 `an386` 列在 `socs` 下，它对应的系统已经由上游登记。在源码根执行下面的只读查询，让板脚本同时看到自己的板根和上游 SoC 定义。[Arm 的 SoC 登记表](../../zephyr/soc/arm/soc.yml)

```bash
# UCRT64，Zephyr 源码根。--board-root 指向含 boards 的根，--soc-root . 使用上游的 SoC 定义。
# --board 只匹配板名，--cmakeformat 依次输出名称、目录和可用限定符。
python scripts/list_boards.py --board-root build/learning-tools/p003/new-board \
  --soc-root . --board practice_mps2 --cmakeformat '{NAME};{DIR};{QUALIFIERS}'
```

![直接调用 list_boards.py 的四个参数与返回字段](assets/p005-board-query.svg)

输出中应有 `NAME;practice_mps2`，`DIR` 指向刚建的目录，末尾是 `QUALIFIERS;an386`。到这里，新板登记成功了。再看一眼刚写下的 YAML。能从中找到 Cortex-M4 的软件配置，或是 UART0 的寄存器地址吗？

<a id="board-port-files"></a>

## 6.2 登记板名、选中芯片、描述接线

```mermaid
%%{init: {"markdownAutoWrap": false, "flowchart": {"wrappingWidth": 240}}}%%
flowchart LR
    meta["board.yml<br/>板名与 SoC"] -->|list_boards.py 查询| choice["CMake 取得板目录<br/>及已选目标"]
    choice --> rules["Kconfig.practice_mps2"]
    choice --> tree["practice_mps2_an386.dts"]
    rules -->|Kconfig 求值| soft[".config<br/>CONFIG_SOC_AN386=y"]
    tree -->|预处理和设备树解析| hard["zephyr.dts<br/>控制台指向 uart0"]
```

从左边的板声明向右追，板名查询已经通过，Kconfig 和设备树两条分支还需要各自的输入。可以趁板目录里只有 `board.yml` 时做一次配置，观察系统最先停在哪里。

### 6.2.1 观察只有板声明时的首次配置

仍从上节的 Zephyr 源码根运行，在 P02 已经能构建官方 AN386 的 Windows UCRT64 west 工作区中执行。为这次不完整的配置使用单独的输出目录，后面完整构建使用另一个目录。

```bash
west build --cmake-only -b practice_mps2/an386 -d build/learning-tools/p003/name-only \
  samples/hello_world -- "-DBOARD_ROOT=$(cygpath -am build/learning-tools/p003/new-board)"
```

在本仓清单指定的 `f19d03c7` 上，第一条有用的日志是 `Board: practice_mps2, qualifiers: an386`。CMake 确实找到了新板。再往下看，`Found BOARD.dts` 指向上游的 `boards/common/stub.dts`，也就是缺少板设备树时使用的占位描述。最后配置停在 `ARCH not defined`，尚未调用编译器编译应用。[设备树入口选择](../../zephyr/cmake/modules/dts.cmake)

为何连已知的 AN386 都没选出架构？`board.yml` 列出的芯片名说明这个组合**可以选择**。生成固件时，还需要板的 Kconfig 规则选中 AN386 的软件支持，并需要板的设备树给出实际运行硬件。先沿图中通往 `.config` 的一支补上芯片选择，再沿另一支把占位描述换成真正的板描述。

### 6.2.2 由板符号选择 SOC_AN386

回看日志里的 `ARCH not defined`。芯片型号已可查询，欠缺的是“选择这块板时，把哪套芯片软件配置为启用”。在 `board.yml` 同目录新建 `Kconfig.practice_mps2`。配置系统已经为板名生成了板符号 `BOARD_PRACTICE_MPS2`，这个文件给该符号补上下面的选择关系。这个板只列了一个 SoC，选板后即可选择 `SOC_AN386`。在官方 MPS2 的多目标文件中，对应规则还带有 `if BOARD_MPS2_AN386`，使得选另一限定符时走另一条规则。[MPS2 的选择条件](../../zephyr/boards/arm/mps2/Kconfig.mps2)

```kconfig
config BOARD_PRACTICE_MPS2
    select SOC_AN386
```

`soc/arm/mps2/Kconfig.soc` 提供 `SOC_AN386` 这个符号，同目录的 `Kconfig` 为它选择 Cortex-M4 等芯片能力。因此<span style="color:var(--typora-code-color-175cd3, #175cd3)">改板名后仍能选中同一套 SoC 与架构代码</span>。`Kconfig.<板名>` 可被 Zephyr 和 sysbuild 的配置树共用，只应选择板、SoC 配置树内的设置。串口控制台这样的普通软件功能放到目标默认配置中。[AN386 的芯片能力](../../zephyr/soc/arm/mps2/Kconfig) · [官方指南 · Write Kconfig files](../../zephyr/doc/hardware/porting/board_porting.rst)

### 6.2.3 在板 DTS 里选择控制台

现在已经知道处理器要用 Cortex-M4 的软件支持，可同一款处理器可以接不同的串口。要让 `hello_world` 的问候语继续从 UART0 输出，还要补上首次配置中缺失的硬件描述。Zephyr 的 `dts.cmake` 找到匹配目标的 DTS，安排 C 预处理器展开 `#include`，随后调用 Python 设备树工具结合绑定描述解析节点与属性。从 `boards/arm/mps2/` 取官方 `mps2_an386.dts`，复制到练习板目录并命名为 `practice_mps2_an386.dts`。这样 CMake 能以新目标的名字找到它。它引入 `mps2_base.dtsi`，后者又引入 `mps2-pinctrl.dtsi`，所以练习目录中保留这两份同名文件。其他板需要哪些 `.dtsi` 由自身的包含关系决定。[AN386 的 DTS 入口](../../zephyr/boards/arm/mps2/mps2_an386.dts)

下面两行分别摘自同一份 `mps2_base.dtsi` 的 `chosen` 和 `uart0` 节点。第一行引用标签，第二行给出该节点的基址以及寄存器窗口长度。

```dts
zephyr,console = &uart0;
/* uart0: uart@40004000 节点内 */
reg = <0x40004000 0x1000>;
```

沿着 `mps2_base.dtsi` 的 `chosen` 可以从 `uart0` 查到 UART0 的基址 `0x40004000`。同一文件的 `uart1` 节点对应 `0x40005000`。若另一个 PCB 把默认控制台接到 UART1，可在该板 DTS 的根节点覆盖 `chosen` 选择。只想为某个应用改用 UART1 时，把覆盖放入该应用的 overlay，就能让其他应用继续采用板默认值。[MPS2 的 UART 节点](../../zephyr/boards/arm/mps2/mps2_base.dtsi)

## 6.3 为选中的 UART 启用控制台软件

完成前三份入口，构建系统已经有了板名、芯片选择和硬件描述。这个 `hello_world` 还需要串口控制台软件，练习板的 `practice_mps2_an386_defconfig` 为它提供默认开关。被板端选中的 UART 实例来自 DTS，而编进固件的控制台软件取决于 Kconfig 的最终求值。该板同时选 GPIO，因为复用的 MPS2 引脚控制驱动通过 GPIO 设备访问引脚复用寄存器。[MPS2 的默认配置](../../zephyr/boards/arm/mps2/mps2_an386_defconfig)

```ini
CONFIG_GPIO=y
CONFIG_SERIAL=y
CONFIG_CONSOLE=y
CONFIG_UART_CONSOLE=y
```

把刚才组装的练习板目录合起来看。`board.yml` 是第一步就能让板查询成功的文件，其余文件让这份固件选中芯片、描述资源并启用串口软件。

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

<a id="board-port-verify"></a>

## 6.4 用查询、配置与固件核验同一块板

现在回到最初那次未完成的配置。预期会改变两件事：日志里的 `Found BOARD.dts` 应从 `stub.dts` 变成新板自己的文件，`ARCH not defined` 也应随着 AN386 的软件配置被选中而消失。至于应用，仍用同一份 `samples/hello_world`。在已激活项目 Python、能构建官方 AN386 的 UCRT64 环境中执行：

```bash
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
out=build/learning-tools/p003/practice-full
west build -b practice_mps2/an386 -d "$out" samples/hello_world -- \
  "-DBOARD_ROOT=$(cygpath -am build/learning-tools/p003/new-board)"
```

### 查询脚本刚才已经找到板，为什么构建还要再传目录

查询进程结束后，它用过的 `--board-root` 不会写入应用。构建时，[root.cmake](../../zephyr/cmake/modules/root.cmake) 先准备搜索目录，[boards.cmake](../../zephyr/cmake/modules/boards.cmake) 再用目标名挑出一块板。假设 `board_root` 已保存图中 `new-board` 的绝对路径，下面每列都能独立表达这次选择。

| 问题 | west 命令 | 直接 CMake 配置 | 自有应用的 `find_package` 前 |
| --- | --- | --- | --- |
| 到哪里找 | `--` 后 `"-DBOARD_ROOT=$board_root"` | 同一个 `-D` 参数 | `list(APPEND BOARD_ROOT "${board_root}")` |
| 选其中哪一块 | `--` 前 `-b practice_mps2/an386` | `-DBOARD=practice_mps2/an386` | `set(BOARD practice_mps2/an386)` 提供默认板 |

`BOARD_ROOT` 能追加多个含 `boards/` 的根。相对路径按应用源码目录解析，本实验从 Zephyr 根启动且选用官方应用，所以用 `cygpath -am` 直接交绝对路径，无需修改示例脚本。`BOARD` 每次只选一个目标。换板时另选构建目录，回到同一块板只想撤销额外搜索根时，移除脚本设置或在配置时传 `-UBOARD_ROOT`。

`out` 指向一份新的完整构建目录，原来的 `name-only` 仍可用来对比。只建了 `board.yml` 的读者，可以保留现有文件，从 `6.2.2` 起补齐板输入；[配套实验](labs/practice-mps2-board.md)也给出了从空目录开始的分步命令和直接 CMake 入口。已经写好全部文件时，直接核对配置与固件即可。

| 实验位置 | 看到什么才说明这一步成功 |
| --- | --- |
| 登记板名并运行板查询 | 查询返回 `NAME;practice_mps2` 和 `QUALIFIERS;an386`。只依靠板名和 SoC 声明就可以完成枚举。 |
| 加入板的 DTS 和默认配置 | 练习板目录有自己的 `practice_mps2_an386.dts` 和 `practice_mps2_an386_defconfig`，DTS 包含的两份本地文件也能打开。 |
| 配置并编译同一应用 | `Found BOARD.dts` 指向练习板的 DTS。首次配置时，`Loaded configuration` 指向练习板默认配置，`Merged configuration` 指向应用的 `prj.conf`。此处构建官方样例，固件为 `$out/zephyr/zephyr.elf`。在 `$out/zephyr/.config` 核对 `CONFIG_BOARD_TARGET="practice_mps2/an386"` 与 `CONFIG_SOC_AN386=y`。 |

### 6.4.1 从第一个不符的结果定位输入

如果只看最后有没有 ELF，板名拼错和硬件描述缺文件都会表现为没有固件。保留板查询输出、配置日志和最终目录，可以在它们第一次出现差别的地方停下来。

| 观察到的现象 | 先打开哪里 |
| --- | --- |
| 运行板查询未列出板名 | 核对 `BOARD_ROOT` 下是否有 `boards/`，再看 `board.yml` 中的名字。 |
| 配置期间报告缺少设备树包含文件 | 从 `practice_mps2_an386.dts` 沿 `#include` 找到缺失的 `.dtsi`。 |
| 镜像生成，仍需确认控制台 | 从 `$out/zephyr/zephyr.dts` 的 `chosen` 找到 `uart0`，从该节点的 `reg` 读出 `0x40004000`。相应的 C 宏在 `$out/zephyr/include/generated/zephyr/devicetree_generated.h`；再核对 `$out/zephyr/.config` 中的 `CONFIG_UART_CONSOLE=y`。 |

<a id="board-port-optional"></a>

## 6.5 同一份板定义还可以交给哪些工具

练习板已经能生成镜像。若要让同事用 `west flash` 下载程序，或者让自动测试识别这块板，他们还需要知道用哪种探针、应该运行哪些测试。这些需求各自有专门的读取工具和输入文件，可以按[官方板移植指南](../../zephyr/doc/hardware/porting/board_porting.rst)选择。

已有的四个开关是板默认值。以它们为起点，下面把新增功能与需要增补的文件放在一起核对。

| 想提供的功能 | 文件与直接使用者 | 怎样看出它生效 |
| --- | --- | --- |
| 为这个目标提供板默认开关 | `<目标>_defconfig` 是 Kconfig 加载的赋值片段，语法同应用的 `prj.conf` | 配置日志列出所加载的文件，最终值在 `zephyr/.config` |
| 新增板独有的可配置项，或为现有符号提供条件默认值 | `Kconfig` 定义板选项，`Kconfig.defconfig` 通过 `default` 指定已有符号在本板上的默认值 | 用 `menuconfig` 查符号的定义和依赖，再查 `.config` 的实际值 |
| 编译板独有的初始化代码 | 板目录的 `CMakeLists.txt` 把源文件加入构建目标，Ninja 按生成的规则调用编译器 | 在 `compile_commands.json` 中能找到板源文件及编译参数 |
| 通过 west 烧录或调试 | `board.cmake` 在配置时指定 runner 和参数，`west flash` 或 `west debug` 再按构建目录内的 `zephyr/runners.yaml` 调用烧录、调试工具 | 教学修订 `25c8f4a2` 的 MPS2 通过 `board_set_flasher_ifnset(pyocd)` 指定默认烧录器 |
| 把板纳入自动化测试 | `<目标>.yaml` 供 Twister 读取，描述平台标识、已支持功能、模拟器等 | `mps2_an386.yaml` 的 `identifier` 为 `mps2/an386`，`simulation` 包含 `qemu` |
| 将板贡献给 Zephyr 上游 | 按上游要求准备 `doc/index.rst` 和板图，由文档系统生成板页 | 读者能在板页核对实物、烧录方法与运行结果 |

要添加的功能决定了文件与工具的对应关系。比如复制测试平台 YAML 能让 Twister 得到测试信息，要让 `west build -b` 找到板仍需登记 `board.yml`。这两种 YAML 可以在同一个板目录中对照。[板目标声明](../../zephyr/boards/arm/mps2/board.yml) · [Twister 平台元数据](../../zephyr/boards/arm/mps2/mps2_an386.yaml)

AN386 的模拟与调试入口在同目录的 `board.cmake`。本仓锁定的 `f19d03c7` 通过 `qemu.board.cmake` 接入 QEMU，教学修订 `25c8f4a2` 还为 pyOCD 登记了 runner。[本地 MPS2 的 board.cmake](../../zephyr/boards/arm/mps2/board.cmake)

### 6.5.1 将板目录交给其他工程复用

如果板长期随外部模块维护，可在 `zephyr/module.yml` 的 `build.settings.board_root` 登记搜索根。模块进入本次构建后，脚本按模块根解析相对路径。例如 `.` 表示到该模块的 `boards/` 下查找。[外部板的搜索根](../../zephyr/doc/develop/application/index.rst)

板名取 `board.yml` 的 `name`，在发现范围内必须唯一。**准备贡献给上游时**，用 `boards/<vendor>/<目录>` 组织文件；厂商前缀查 `dts/bindings/vendor-prefixes.txt`，其他板可放 `others`。自己的仓库可以按需要组织 `boards/` 下的子目录。同一个板目录也可登记多块板。

例如板文件放在 `new-board/boards/prototypes/v1/`，仍应给 `BOARD_ROOT` 传 `new-board`。实验版本的 `find_v2_boards()` 首次从板根发现硬件时，会在每个 `<root>/boards/` 下递归查找 `board.yml`，用该文件所在目录作为板目录。若传入 `prototypes/`，它就会去错误的位置找下一层 `boards/`。

硬件模型的完整目标可表示为 `<板名>[@<修订>][/<SoC>[/<CPU cluster>[/<variant>]]]`。限定符中用来分层的 `/` 在板目标的 DTS 和默认配置文件名里转为 `_`。因此本例入口为 `practice_mps2_an386.dts`，选择 SoC 的 Kconfig 文件则只用板名，即 `Kconfig.practice_mps2`。对单 SoC、无其他限定符或变体的简单板可使用短文件名；保留显式限定名，未来增加可选 SoC 或变体时仍能辨认原目标的文件。[官方指南 · Board terminology 与 Create your board directory](../../zephyr/doc/hardware/porting/board_porting.rst)

## 6.6 把同样的检查用于自己的 PCB

先在 SoC 清单中确认丝印对应哪个芯片目标，然后用自己的唯一板名和确认的 SoC 替换 `board.yml` 中的板名与 SoC 名。板级 DTS 改用这颗 SoC 对应的设备树描述，根据原理图填入板载器件、引脚、时钟以及 `chosen` 的控制台选择；练习里复制的 MPS2 文件只适用于这套参考硬件。用同样的查询、配置、构建步骤验证后，再用板上适用的探针加载镜像，在实际接线的串口观察输出。要把这套定义提交给 Zephyr 上游，还需按板贡献要求完善测试、文档和图像。[官方指南 · Contributing your board](https://docs.zephyrproject.org/latest/hardware/porting/board_porting.html#contributing-your-board)

最后用一次改动检验自己能否分清板与芯片。假设 `practice_mps2` 的下一版 PCB 把控制台改接 UART1，芯片仍是 AN386。你会修改哪个文件？构建结果中哪两处应保持原值？

板级 DTS 应调整 `chosen`，合并后的 `zephyr.dts` 将指向 UART1（基址 `0x40005000`）。芯片没有更换，因此 `board.yml` 的 SoC 名仍是 `an386`，`.config` 仍应有 `CONFIG_SOC_AN386=y` 和 `CONFIG_CPU_CORTEX_M4=y`。只是想让某个应用试用 UART1 时，则把相同改动放入该应用的 overlay。

如果第一步就发现芯片型号在可见 SoC 根下没有声明，给板 DTS 改名也补不出芯片支持。下一章从同一个工程分工进一步讨论，哪些文件该放进 `soc/` 与 `dts/`，谁读取芯片身份和片上地址，以及怎样证明启动代码真正参加了构建。

[上一章：接入 HC32 厂商库和外部模块](P005_HC32与外部源码模块接入.md) · [下一章：把新 SoC 接入已有架构](P007_把新SoC接入已有架构.md) · [专题目录](大纲.md)
