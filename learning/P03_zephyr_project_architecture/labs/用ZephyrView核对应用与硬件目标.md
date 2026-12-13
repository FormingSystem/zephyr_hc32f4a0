<!-- SPDX-License-Identifier: Apache-2.0 -->

# 用 Zephyr View 核对应用与硬件目标

编辑器里选中的工程与上一次构建使用的工程一致吗？准备[下游工作区](downstream-workspace.md)或[上游样例](upstream-sample.md)和一份已知构建目录，只比较应用、板目标和 DTS 来源。

<a id="project-discovery"></a>

## 用 Zephyr View 找应用，用构建产物核对选择

同一个 `main.c` 可以从下游或贡献分支编译。回到编辑器，打开哪一层目录会影响看到的候选应用和板。要在插件里复核刚学过的边界，下面先认清本仓库的实际布局，再分别打开下游应用和上游样例。

### 1. 用实际下游核对两个根目录

从教学用的 `product/app` 换到本仓库，同一个 Git 根下面出现了三个应用。要让插件从同一套上游中找到它们，先认清工程本身的目录。本仓库的清单仓库名为 `hc32-downstream`，实际维护三个应用和一个 HC32 模块。与刚建的 `product` 相比，需要多辨认一层目录：哪个文件决定上游版本，哪个文件使 CMake 找得到自己的板？

```mermaid
%%{init: {"markdownAutoWrap": false, "flowchart": {"rankSpacing": 22, "nodeSpacing": 25, "padding": 8, "wrappingWidth": 225}}}%%
flowchart TB
  R["hc32-downstream/<br/>一个 Git 根"] --> M["west.yml"]
  M -->|self.import| V["hc32/west.yml<br/>Zephyr 与 CMSIS 的修订<br/>厂商 HAL 的修订"]
  R --> A["apps/bringup/<br/>CMakeLists.txt"]
  A -->|额外模块指向<br/>hc32/| H["hc32/zephyr/<br/>module.yml"]
  H -->|声明搜索根<br/>和构建入口| F["hc32/boards<br/>hc32/soc<br/>hc32/dts<br/>驱动的 CMake 与 Kconfig"]
```

上图的两个入口分别对应获取依赖和配置应用。下载时，west 从下游根的 `west.yml` 沿 `self.import` 打开 `hc32/west.yml`，于是知道各独立仓库的位置和修订。配置时，应用在 `find_package` 以前设置 `EXTRA_ZEPHYR_MODULES`，让 Zephyr 读取 `hc32/zephyr/module.yml`。其中 `build.settings.board_root: .` 的点是模块根 `hc32/`，板目录因而位于 `hc32/boards/`；`soc_root` 与 `dts_root` 也按各自的规则登记。**Git 根决定把改动提交到哪里，模块描述决定构建系统如何使用这组文件。** 一个下游 Git 仓库可以同时维护多个应用和一个嵌套模块。[下游清单](../../../west.yml) · [依赖清单](../../../hc32/west.yml) · [应用入口](../../../apps/bringup/CMakeLists.txt) · [HC32 模块描述](../../../hc32/zephyr/module.yml)

**为什么应用搬进 `apps/bringup/` 后还能找到同仓库的 `hc32/`？** 打开图中右支的应用入口，找到 `list(APPEND EXTRA_ZEPHYR_MODULES "${CMAKE_CURRENT_LIST_DIR}/../../hc32")`。从 `apps/bringup/` 向上两级，再进入 `hc32/`，这才得到脚本要检查的根。它前面两条 `list(APPEND …)` 分别给板和 SoC 搜索根赋值。三条语句都在 `find_package` 之前执行。因而换一台机器或从另一个目录启动命令，只要仓库内部层级不变，应用仍能给出这三个路径。

要下载这份现成的下游，在已有工作区外的父目录运行下列命令，并选用未占用的 `hc32-workspace` 目录名。它与前面的自建 `workspace/product` 是两份独立练习。

```sh
west init -m https://github.com/FormingSystem/zephyr_hc32f4a0 hc32-workspace
cd hc32-workspace
west update
west manifest --path
west list -f "{name} {revision} {path}"
git -C hc32-downstream rev-parse --show-toplevel
git -C zephyr rev-parse --show-toplevel
```

清单路径应指向 `hc32-downstream/west.yml`。`west list` 应列出 `zephyr/`、`modules/hal/cmsis_6/` 与 `modules/hal/xhsc/`。两次 Git 查询给出两个不同的仓库根；即使这两份源码共同链接成一份镜像，提交边界仍然清楚。

### 2. 从候选板核对到实际固件

图中虚线表示一次核对。选择器可以预览板级 DTS；应用附加 overlay 后，构建产物中才有最终合并的接线。

```mermaid
%%{init: {"markdownAutoWrap": false, "flowchart": {"rankSpacing": 22, "nodeSpacing": 25, "padding": 8, "wrappingWidth": 225}}}%%
flowchart LR
  O["VS Code<br/>打开的目录"] -->|下游根| A["apps/ 下选应用<br/>.west/config<br/>定位清单与 Zephyr"]
  O -->|上游 hello_world/| B["本目录就是应用<br/>沿父目录找到 Zephyr"]
  A --> U["选应用和完整板目标<br/>预览板级 DTS 源文件"]
  B --> U
  U -. 与同次构建核对 .-> V["compile_commands.json<br/>核对源文件<br/>zephyr.dts<br/>核对合并后接线<br/>.config<br/>核对软件选项"]
```

**打开下游。** 在第 5.4.1 节建好的工作区中，用 VS Code 打开 `hc32-workspace/hc32-downstream/`，执行命令面板的 **打开 Zephyr 调试目标**。核对源码根是同级的 `zephyr/`。应用选择器应能列出 `apps/bringup`、`apps/usb_console`、`apps/usb_stdio`。选择 `apps/bringup` 和 `uyup_rpi_a/hc32f4a0pitb`，预览应指到 `hc32/boards/uyup/uyup_rpi_a/uyup_rpi_a_hc32f4a0pitb.dts`。直接打开某个应用目录也可以；在本仓记录的插件版本中，只打开最外层工作区会找到 Zephyr，但选择器未列出这三个候选。

**打开上游。** 在装有源码的工作区直接打开 `zephyr/samples/hello_world/`，选择 `mps2/an386`。预览应指向 `boards/arm/mps2/mps2_an386.dts`。若像第 11 章那样给构建追加 UART1 overlay，板源文件仍显示自己的默认配置。此时应打开实际构建目录的 `zephyr/zephyr.dts` 看合并结果。这样既能辨认插件当前预览的是哪块板，也能辨认烧录镜像所用的控制台。

**离线打开。** 若下游、Zephyr 和模块都是配套的解包目录，在它们新的共同父目录先执行 `west init -l hc32-downstream`，然后在 VS Code 打开下游仓库根。`init -l` 只登记本地清单，目录内容来自已经放好的源码。已有 `.west/config` 的工作区直接用 `west topdir` 和 `west list` 核对。缺少这份位置信息时，插件可能找到下游应用，却无法从应用所在目录推定另一份独立源码包的位置。树内样例的记录来自 VS Code 1.149.0、Zephyr View 0.5.72；三个下游应用及现行板目录另在 0.5.73 核对过。[插件实际识别记录与目录说明](../../../doc/zephyr-view.md)

用编译清单中的 main.c 路径确认工程身份，用本次构建的 zephyr.dts 核对硬件选择。

[返回第 13 章](../P013_树外下游与树内贡献工程.md#project-discovery)
