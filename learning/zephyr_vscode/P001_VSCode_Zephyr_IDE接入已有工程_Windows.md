---
id: zephyr-vscode-existing-workspace
title: VS Code Zephyr IDE 接入已有工程
kind: engineering
status: evolving
domains: [zephyr, vscode, tools]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第1章\_VS\_Code\_Zephyr\_IDE接入已有工程

本章从 Windows 上的一份 Zephyr 源码开始。示例源码在 `G:\zephyr_practice\zephyr-main`，要编译的应用是其中的 `samples/hello_world`。先给这份源码准备运行 west 的 Python 环境，再让 west 登记工作区，最后把应用接入 VS Code。[取得示例源码](../P02_zephyr_make_project/P002_环境安装与源码准备_UCRT64.md)

<a id="prepare-python"></a>

## 1.1\_先准备项目的 Python 环境，再建立 west 工作区

从源码新建环境时，会先后得到两个目录。**`zephyr-main/.venv`** 保存项目使用的 Python 解释器入口、west 和其他 Python 包；**`zephyr_practice/.west`** 保存 west 工作区配置，指明从哪里读取清单。先让 west 在 `.venv` 中运行起来，才能用它创建 `.west`。

### 1.1.1\_在源码根创建 .venv

打开 **UCRT64 Bash**，进入源码根并确认当前修订的清单和 Python 依赖文件都在这里。本例沿用系列教程的 Windows CPython 3.12.10。若电脑尚未安装该解释器，或终端找不到 `py`，先按 [P003 安装并定位 Windows Python](../P02_zephyr_make_project/P003_主机工具与Python环境_UCRT64.md#section-3-1-2) 准备主机工具。

```bash
# Windows UCRT64 Bash
cd /g/zephyr_practice/zephyr-main
ls west.yml scripts/requirements-base.txt
py -3.12 --version
```

确认两个文件都能列出、版本为 `Python 3.12.10` 后，首次在这份源码里创建环境。已有可用 `.venv` 时，直接进入[激活与核对](#activate-venv)。

```bash
# Windows UCRT64 Bash；仅在源码根还没有 .venv 时执行。
cd /g/zephyr_practice/zephyr-main
py -3.12 -m venv .venv
```

最后一个 `.venv` 是创建位置。命令成功后，`G:\zephyr_practice\zephyr-main\.venv\Scripts\python.exe` 和同目录的 `activate` 脚本才会出现。

![Windows Python 在源码根创建 .venv，UCRT64 激活后使用其中的解释器](../P02_zephyr_make_project/assets/p003-python-ownership.svg)

<a id="activate-venv"></a>

### 1.1.2\_激活 .venv，确认 pip 属于当前工程

```bash
# Windows UCRT64 Bash；新开终端时也从这里重新激活。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
python -c "import sys; print(sys.executable)"
python -m pip --version
```

`sys.executable` 应指向刚才创建的 `.venv\Scripts\python.exe`，pip 的路径也应在这份 `.venv` 内。这样，下一步执行 `python -m pip` 时，包就装进当前工程。

<a id="install-west"></a>

### 1.1.3\_下载并安装 west 命令行工具

west 以 Python 包的形式发布，本例使用 **west 1.5.0**。下面的 `pip install` 一次完成下载和安装：pip 从配置的包索引（默认是 PyPI）取得 west 及其依赖，并在项目的 `.venv/Scripts/` 下生成 Windows 命令入口 `west.exe`。[west 1.5.0 发布与下载文件](https://pypi.org/project/west/1.5.0/#files)

```bash
# Windows UCRT64 Bash；在已创建的项目虚拟环境中安装。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
python -m pip install "west==1.5.0"
command -v west
west --version
```

`command -v west` 显示的路径应落在当前工程的 `.venv/Scripts/` 中，版本输出应为 `West version: v1.5.0`。此时已有可运行的 west，工作区将在后面的初始化步骤中建立。

接着安装 **Zephyr 基础构建依赖**。这些包由当前源码的 `scripts/requirements-base.txt` 列出，供后续配置和编译使用。

```bash
# Windows UCRT64 Bash；使用当前源码的基础依赖清单。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
python -m pip install -r scripts/requirements-base.txt
python -m pip check
```

依赖满足时，`pip check` 应报告 `No broken requirements found.`。以后重新打开终端，激活同一份 `.venv` 就能再次使用已安装的 west。

<a id="workspace-check"></a>

### 1.1.4\_检查源码是否已属于 west 工作区

`zephyr-main/west.yml` 是随源码提供的清单，声明这个版本的 Zephyr 配套哪些仓库。工作区根里的 `.west/config` 告诉 west 去哪个目录读这份清单。第一次拿到源码时，先检查当前目录是否已经归某个工作区管理。

```bash
# Windows UCRT64 Bash；从已有源码目录检查。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
west --version
west topdir
```

如果 `west --version` 正常，而 `west topdir` 报 `no west workspace found`，走下面的初始化步骤。如果已经返回 `G:/zephyr_practice`，直接[核对清单位置](#verify-workspace)。若返回其他根，先检查那个根的 `.west/config` 是否指向你要接入的源码。

![从已有源码运行 west topdir，决定初始化还是复用工作区](assets/west-workspace.svg)

<a id="init-workspace"></a>

### 1.1.5\_尚无工作区时，让 west 生成 .west

切到源码的父目录 `G:/zephyr_practice`，将已有清单仓库 `zephyr-main` 交给 `west init -l`。`-l` 表示使用本地清单仓库。[初始化命令附件](commands/15-init-local-west.txt)

```bash
# Windows UCRT64 Bash；仅在 west topdir 已确认没有工作区时运行。
cd /g/zephyr_practice
source zephyr-main/.venv/Scripts/activate
west init -l zephyr-main
```

执行成功后，west 创建 `G:/zephyr_practice/.west/config`，其中 `manifest.path` 为 `zephyr-main`。此时 `.west` 和 `zephyr-main` 是同级目录。初始化只登记清单位置；清单中的模块仍需单独取得。

<a id="verify-workspace"></a>

### 1.1.6\_从源码目录核对工作区根和清单

无论是刚初始化还是复用已有工作区，都回到应用所在的源码树，再运行一次查询。这样核对的是之后要在 VS Code 中打开的那份源码。

```bash
# Windows UCRT64 Bash；从即将在编辑器中打开的源码根复查。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
west topdir
west config manifest.path
```

本例两行输出依次是 `G:/zephyr_practice` 和 `zephyr-main`，对应的清单文件是 `G:/zephyr_practice/zephyr-main/west.yml`。若仅有主仓源码，先[按清单取得本例所需的 CMSIS 6](#check-cmsis)；若尚未安装 Arm 工具链，先[准备 SDK](../P02_zephyr_make_project/P004_SDK准备与编译器选型.md)。材料齐全后，再打开 VS Code。[完整环境检查命令](commands/01-check-environment.txt)

<a id="open-folder"></a>

## 1.2\_在 VS Code 中打开已有源码

工作区根与清单位置都已核对。启动 VS Code，选择 **文件 → 打开文件夹**，选 `G:\zephyr_practice\zephyr-main`。打开后，在左侧资源管理器展开 `samples → hello_world`，确认能看到 `CMakeLists.txt`、`prj.conf` 和 `src/main.c`。此时你打开了源码，应用还没有登记到插件的 Projects 列表。

![同一棵目录树上，登记工作区、打开源码和添加应用分别选哪一级](assets/folder-selection.svg)

图中三个目录各有用途。编辑器打开 `zephyr-main`，因此既能读应用，也能查内核和驱动源码。稍后登记环境时要向上选一层，找到管理依赖的 west 工作区；添加应用时要向下选到 `samples/hello_world`，让插件找到该应用自己的 `CMakeLists.txt`。

按 `Ctrl+Shift+X` 打开扩展视图，搜索 `@id:mylonics.zephyr-ide`，安装并在当前工作区启用 **Mylonics · IDE for Zephyr**。本文截图对应 4.1.1。后面要用 `F12` 阅读 C 源码时，还会用到 Microsoft C/C++（`ms-vscode.cpptools`）。若 VS Code 显示受限模式，先确认打开的是自己的源码，再检查工作区信任状态。

![image-20261122192340199](./assets/image-20261122192340199.png)

![image-20261122192356922](./assets/image-20261122192356922.png)

<a id="edit-settings"></a>

## 1.3\_填写环境路径，登记并扫描工作区

编辑器继续打开 `zephyr-main`。接下来先让插件找到运行 west 的 Python 和安装好的工具链，再告诉它要扫描哪一个工作区。

### 1.3.1\_在插件设置页填写两个目录

在 **VS Code 命令面板** 中操作：按 `Ctrl+Shift+P`，输入完整命令 **Zephyr IDE: Open Settings**。执行图中高亮的命令，打开插件自己的设置页。如果命令面板中找不到它，先回到扩展视图检查发布者、版本和启用状态。

![在命令面板搜索 Zephyr IDE: Open Settings](assets/verified_20261010/02-open-settings-command.jpg)

在 **Directory Settings** 中填写下表两项。每一行右侧的作用域选 **Workspace**，只对当前打开的文件夹生效。

| 设置项 | 本例填写 | 插件从这里取得什么 |
| --- | --- | --- |
| **Toolchain Directory** | `G:/zephyr_practice` | 在这个父目录下搜索已安装的 SDK（软件开发工具包） |
| **Virtual Environment Folder** | `G:/zephyr_practice/zephyr-main/.venv` | 使用该虚拟环境里的 Python 和 west |

![Zephyr IDE 4.1.1 的 Open Settings 与 Directory Settings](assets/verified_20261010/03-plugin-settings.jpg)

如果 SDK 安装位置拿不准，先[核对 SDK 根目录和编译器](#sdk-check)。要检查保存的值，运行 **Preferences: Open Workspace Settings (JSON)**，在源码根的 `.vscode/settings.json` 中查看下列字段。已有其他设置时按字段合并。[工作区设置示例](commands/03-settings.json)

```json
{
  "zephyr-ide.venvFolder": "G:/zephyr_practice/zephyr-main/.venv",
  "zephyr-ide.toolchainDirectory": "G:/zephyr_practice",
  "zephyr-ide.useClangd": false,
  "C_Cpp.intelliSenseEngine": "default",
  "cmake.configureOnOpen": false
}
```

前两项记录目录。`useClangd=false` 和 `C_Cpp.intelliSenseEngine` 选择本章使用的 C/C++ 语言服务；`cmake.configureOnOpen=false` 避免 CMake Tools 在打开源码根时发起另一次配置。终端里激活 venv 只影响那个终端，插件从自己的工作区设置读取路径。

<a id="register-scan"></a>

### 1.3.2\_选择含 .west 的父目录并扫描

1. 按 `Ctrl+Shift+P`，运行 **Zephyr IDE: Setup Workspace from External Directory**。选刚才 `west topdir` 返回的 `G:\zephyr_practice`。
2. 选择 **Mark workspace as already set up**，登记这套已有环境。
3. 再运行 **Zephyr IDE: Configure Existing Environment (Scan Zephyr Dir/Version)**。插件用刚设置的 Python 环境运行 `west list`，从清单项目中定位 Zephyr 源码并读取版本。

![已有环境的四个动作：选择父目录、标记已设置、扫描、核对信息](assets/register-scan.svg)

![Workspace Information 页面上核对登记的环境和 Zephyr 版本](assets/verified_20261010/05-workspace-information.jpg)

在 **查看 → 输出 → Zephyr IDE** 或工作区信息页核对环境根和源码位置：前者应是 `G:/zephyr_practice`，后者应以 `zephyr-main` 结尾。两者正确即可[添加应用](#add-project)。若扫描找到另一份源码，先复查所选根及其 `.west/config`。

<a id="add-project"></a>

## 1.4\_把已有应用添加到 Projects

工作区扫描完成后，插件已经知道 Zephyr 源码的位置。现在把要开发的应用登记到 Projects 中。

1. 按 `Ctrl+Shift+P`，运行 **Zephyr IDE: Add Project**。
2. 在文件夹选择器中展开 `zephyr-main → samples`，选择 `G:\zephyr_practice\zephyr-main\samples\hello_world` 并确认。
3. 在活动栏打开 **Zephyr IDE → Projects**。看到列表中出现 **hello_world**，就完成了应用导入。

![选择应用、创建板配置、指定输出目录后，Project 树依次保存什么](assets/project-build.svg)

图中第一行对应刚完成的操作。插件检查应用的 `CMakeLists.txt`，用末级目录名建立 Project，并将 `samples/hello_world` 写入 `.vscode/zephyr-ide.json` 的 `relPath`。若列表仍为空，检查所选目录是否直接包含应用的 `CMakeLists.txt`；若已有同名 Project，可核对其 `relPath` 后选用。

在这个目录里，`CMakeLists.txt` 加入 `src/main.c`，`src/main.c` 负责打印，`prj.conf` 仅有 `# nothing here` 一行注释。构建仍会合并板和 Zephyr 的默认配置，所以可以先用默认串口和控制台。[检查应用与板的原文件](commands/20-read-app-target.txt)

若想单独修改样例，可先复制到 `apps/hello_ide`，再 Add Project。此时侧栏会显示 `hello_ide`，后续路径和项目名也要跟着换。[复制示例应用](commands/07-create-app.txt)

<a id="add-build"></a>

## 1.5\_为 hello_world 创建板配置 ide-mps2

刚导入的 Project 确定了要编译哪份源码。同一份源码可以在多块板上使用，因此还要为它创建一项 **Build Configuration**，用来保存板目标、编译参数和输出目录。本例选 Arm 的 `mps2/an386`，把这项配置命名为 `ide-mps2`。

### 1.5.1\_在向导中选板并命名配置

运行 **Zephyr IDE: Add Build Configuration**，有多个 Project 时先选择 `hello_world`。侧栏短标签可能是 Add Build，完整命令以上述名称为准。

![Add Build Configuration 的各屏提示与 ide-mps2 的填写值，第 3 项只在板有修订时出现](assets/build-wizard.svg)

向导中选择 **Zephyr Directory Only → mps2/an386**，配置名填 `ide-mps2`。优化选 **Not set (configured in KConfig)**。**Additional Build Arguments** 留空；**Modify CMake Arguments** 填 `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`，让编辑器之后可以读取每个源文件的编译参数。

板列表由 `west boards` 产生。若列表为空，回到[扫描环境](#register-scan)检查插件输出。向导结束后，侧栏应能在 `hello_world` 下选中 `ide-mps2`。

<a id="edit-project"></a>

### 1.5.2\_设置输出目录并选中活动 Build

向导没有单列输出目录。打开源码根的 `.vscode/zephyr-ide.json`，找到 `projects → hello_world → buildConfigs → ide-mps2`，将 **该 Build** 的 `relPath` 设为下面一行。

```text
build/learning-tools/zephyr-vscode/hello_world
```

路径从 VS Code 打开的 `zephyr-main` 解析。Project 上也有 `relPath`，其值仍应为 `samples/hello_world`。未指定 Build 的 `relPath` 时，插件按应用目录与配置名推导默认输出位置。已有多个 Project 时只合并目标成员。[完整项目 JSON 示例](commands/04-zephyr-ide.example.json)

回到 **Projects**，展开 **hello_world** 并选中 **ide-mps2**。此时可以同时核对应用名、板目标和输出目录。若当前工程需要指定某一版 SDK，先[给这项 Build 固定 SDK](#pin-sdk)，再继续。

<a id="first-build"></a>

## 1.6\_编译已导入的应用并核对固件

确认侧栏的活动组合为 **hello_world → ide-mps2**，Board 为 **mps2/an386**。现在点击 **Build**。第一次编译会先运行 CMake 配置应用，再出现 Ninja 的编译和链接进度。看到链接 `zephyr/zephyr.elf` 且任务成功退出后，打开刚指定的输出目录。

### 1.6.1\_在当前输出目录核对板、驱动和 ELF

在 VS Code 资源管理器中打开 `build/learning-tools/zephyr-vscode/hello_world`。这里保存了刚才那次配置与编译的结果，可以按生成阶段找到每份文件。

![配置、任务生成与链接三个阶段，各自能从哪些文件验证](assets/build-evidence.svg)

```bash
# Windows UCRT64；在当前 Build 完成后核对同一个输出目录。
cd /g/zephyr_practice/zephyr-main
out=build/learning-tools/zephyr-vscode/hello_world
grep -E '^(BOARD|APPLICATION_SOURCE_DIR|ZEPHYR_SDK_INSTALL_DIR):' "$out/CMakeCache.txt"
grep '"cmsis_6"' "$out/zephyr_modules.txt"
grep -E '^CONFIG_(BOARD_TARGET|UART_CMSDK_APB)=' "$out/zephyr/.config"
ls -l "$out/zephyr/zephyr.elf"
```

本例的 `BOARD` 应为 `mps2/an386`，模块记录应指向外部的 `modules/hal/cmsis_6`，串口驱动配置应为 `CONFIG_UART_CMSDK_APB=y`。再在编译数据库中查 `uart_cmsdk_apb.c`，可以从板的选择追到驱动任务。同样可查应用 `main.c`、MPS2 的 `soc.c`、Cortex-M 的 `reset.S` 与 SysTick 驱动。[完整只读检查](commands/19-verify-build.txt)

若终端报错，即使目录里已有编译数据库或旧 ELF，仍要处理本轮最早的错误。要验证程序已经打印问候，还需在模拟器或板上运行并读取控制台。本章的完成点是成功链接和源码导航。

<a id="source-navigation"></a>

### 1.6.2\_让 C/C++ 使用本次编译数据库

先确认 `compile_commands.json` 存在，再打开 **Preferences: Open Workspace Settings (JSON)**，合并如下字段。原件 [06-cpp-settings.json](commands/06-cpp-settings.json)。

```json
{
  "C_Cpp.default.compileCommands": "${workspaceFolder}/build/learning-tools/zephyr-vscode/hello_world/compile_commands.json"
}
```

打开 `samples/hello_world/src/main.c`，将光标放在 `printf` 上按 `F12`；能跳到当前工具链的声明，就可以用本次编译参数阅读这个应用。`${workspaceFolder}` 指 VS Code 打开的 `zephyr-main`。若只有编辑器标红，先检查 Microsoft C/C++ 是否启用，以及数据库是否属于当前 Build。切到 `ide-hc32` 时，相应地切换数据库路径。

<a id="stage-map"></a>

## 1.7\_构建原理：从 west 命令到板级驱动

回看刚才的构建日志：活动配置里选的是 `mps2/an386`，终端执行的却是 `west build`。插件把哪几个值放进了命令？从命令中的应用、板和输出目录，可以一路追到已经生成的 ELF。

### 1.7.1\_对照插件配置和终端命令

![点击 Build 后，west 怎样取得应用、板目标和模块并决定输出目录](assets/west-inputs.svg)

要把输出里的命令和 IDE 配置对起来，可以在相同环境运行下面的等效命令。`westBuildArgs` 放在 `--` 之前，`westBuildCMakeArgs` 放在其后。`-b` 来自 Build 的 `board`，`-d` 来自 Build 的 `relPath`，而中间的应用来自 Project 的 `relPath`。插件的首次或 Pristine 路线还可能带 `-p`，普通增量路线可复用缓存。[终端对照命令](commands/05-build-cli.txt)

```bash
# Windows UCRT64；使用已登记的工作区、CMSIS 和可发现的 SDK。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
export ZEPHYR_BASE='G:/zephyr_practice/zephyr-main'
west build -b mps2/an386 samples/hello_world \
  -d build/learning-tools/zephyr-vscode/hello_world \
  -- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

插件发起命令后，应用的构建规则接手。图中应用、板和模块的输入汇合在 CMake，最终由 Ninja 执行编译和链接。

```mermaid
flowchart TB
    A["应用 CMakeLists.txt /<br/> prj.conf / 设备树"] --> C["Zephyr CMake 规则"]
    B["板与 SoC 支持"] --> C
    M["CMSIS / 所需厂商 HAL 模块"] --> C
    C --> N["Ninja 构建任务"]
    S["SDK 中的目标编译器和库"] --> N
    S ~~~ C
    N --> F["zephyr.elf 等构建产物"]
    W["west build 命令"] --> C
    I["Zephyr IDE 的 Build 按钮"] --> W
```

应用的 `CMakeLists.txt` 用 `find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})` 加载 Zephyr 构建规则，用 `target_sources(app PRIVATE src/main.c)` 把应用源码交给 `app` 目标。CMake 汇合应用、板、配置和模块，生成 `build.ninja`。Ninja 按这些规则调用 SDK 中的编译器和链接器，产生固件。[Zephyr 应用构建](https://docs.zephyrproject.org/latest/develop/application/index.html)

west 管理工作区里的源码仓库，Zephyr 通过 `scripts/west-commands.yml` 为它提供 `build`、`boards`、`flash` 等扩展命令。项目也可以直接调用 CMake；使用这一版插件的板列表和 Build 按钮时，需要能在相应的工作区里运行 west。

### 1.7.2\_在编译记录中找出 CMSIS 和串口驱动

刚才检查的 `zephyr_modules.txt` 记录了 `cmsis_6`，而 `.config` 记录了串口驱动 `CONFIG_UART_CMSDK_APB=y`。前者来自工作区中的外部模块，后者由这个板的硬件和配置决定。先看生成模块记录时各工具如何配合。

```mermaid
sequenceDiagram
    autonumber
    participant I as Zephyr IDE
    participant W as west 进程
    participant C as CMake 进程内的 Zephyr 规则
    participant P as 模块发现 Python 脚本
    I->>W: build 应用、BOARD、输出目录、CMake 参数
    W->>C: 配置应用
    C->>P: 启动发现脚本，传入额外模块参数（若有）
    Note over P: 从当前 west 工作区读取活动项目
    P-->>C: 模块名称、源码根和接入目录记录
    Note over C: 读取 module.yml 描述的 CMake/Kconfig 接口
    C-->>W: 生成 build.ninja 和配置结果
```

第 3、4 步中，发现脚本检查模块元数据，将源码根和接入目录返回给 CMake。`west list` 能看到清单项目；要确认当前配置实际发现了什么，应在这次 Build 的 `zephyr_modules.txt` 里找 `cmsis_6`。

MPS2 是 Arm 的现场可编程门阵列（FPGA）原型开发平台，AN386 是其中一套 Cortex-M4 系统映像。Zephyr 的 AN386 配置启用浮点单元，本章以 Cortex-M4F 表示。官方板页的示范命令使用 `mps2/an385`，复现本文时选 `mps2/an386`。[Arm MPS2 手册](https://documentation-service.arm.com/static/5fd9f120d68fe412ba040ffd) · [Zephyr MPS2 板说明](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/boards/arm/mps2/doc/mps2_armv7m.rst#L236) · [QEMU 的 MPS2 映像列表](https://www.qemu.org/docs/master/system/arm/mps2.html)

![AN386 在配置时选中 CMSDK 串口驱动，运行时由控制台送出问候文本](assets/mps2-console.svg)

| 硬件支持职责 | 本章 Zephyr 路线的实现来源 | 对 `hello_world` 的作用 |
| --- | --- | --- |
| 板身份、内存地址、外设节点和时钟描述 | `boards/arm/mps2` 的 YAML、DTS、defconfig | 确定 AN386 平台与硬件布局 |
| SoC 接入 | `soc/arm/mps2` 的 Kconfig、`soc.c`、`soc.h` | 将 AN386 接到 Cortex-M4 配置与 Zephyr 初始化 |
| 启动、异常和线程上下文 | `arch/arm/core/cortex_m` | 把处理器带到 Zephyr 内核运行状态 |
| 内核寄存器接口 | 外部 CMSIS 6 的 `CMSIS/Core/Include`，由主仓 `modules/cmsis_6` 接入 | 提供 Cortex-M4、NVIC 等 Arm Core 接口 |
| 中断与系统节拍实现 | 主仓 Cortex-M 中断代码、`drivers/timer/cortex_m_systick.c` | 把硬件中断和 SysTick 接到 Zephyr |
| 控制台和串口 | `drivers/console/uart_console.c`、`drivers/serial/uart_cmsdk_apb.c` | 输出应用的打印内容 |

以表中最后一行为例，板的设备树用 `zephyr,console` 指向 `uart0`，节点的 `compatible` 为 `arm,cmsdk-uart`。串口配置选中 `CONFIG_UART_CMSDK_APB` 后，`drivers/serial/CMakeLists.txt` 加入 `uart_cmsdk_apb.c`。该驱动直接写 UART 的 `bauddiv` 寄存器。换板时也可以这样追：从控制台节点找到驱动，再查这个驱动依赖哪份库。

CMSIS Core 提供 Arm 内核的寄存器和中断控制器（NVIC）接口，本例的 `core_cm4.h` 来自外部 CMSIS 6。HAL 是硬件抽象层，DDL 是厂商设备驱动库，BSP 则是板级支持包。Keil 提供 MPS2 的 `V2M-MPS2_CMx_BSP`（文中查阅版本为 1.8.2），本例使用上表中的 Zephyr 实现。GPIO、看门狗等外设要另查板的支持列表、节点和驱动配置。[MPS2 BSP Pack](https://www.keil.arm.com/packs/v2m-mps2_cmx_bsp-keil/boards/) · [Keil 板与示例](https://www.keil.com/boards2/arm/v2m_mps2/)

### 1.7.3\_按结果找到对应的配置文件

插件把应用目录记为一个 **Project**，把板、参数和输出目录记为这个 Project 下的一项 **Build**。例如 `hello_world` 是应用，`ide-mps2` 是为 AN386 编译它的配置。一个 Project 可以有多项 Build，每项有自己的构建目录。

| 原生概念 | 插件对应对象 | 保存或观察位置 |
| --- | --- | --- |
| west 工作区和 Zephyr 源码位置 | Workspace 环境登记、扫描结果 | 插件管理的环境记录 |
| 已有 venv、SDK 搜索父目录 | Open Settings → Directory Settings | 工作区 `.vscode/settings.json` |
| 应用源目录 | Project | `.vscode/zephyr-ide.json` 的 `projects` |
| BOARD、west 参数、CMake 参数 | Project 下的 Build | 同一 JSON 的 `buildConfigs` |
| 内核/驱动功能、硬件描述 | `.conf`、`.overlay` | 应用源文件；插件可以选择这些文件 |
| 实际 SDK、模块与编译选项 | 配置与编译结果 | 构建目录的缓存、模块记录和编译数据库 |

### 1.7.4\_用同一应用对照直接 CMake 构建

如果只想在终端编译已有源码，CMake 可以直接接收应用、板、SDK 和一份完整的模块列表。下面沿用同一个应用和板，输出放在 `hello_world-native`。命令中的环境变量 `ZEPHYR_BASE` 指向 Zephyr 源码根，`-D` 为 CMake 设置变量：`BOARD` 选板，`ZEPHYR_SDK_INSTALL_DIR` 选 SDK，`ZEPHYR_MODULES` 列模块，`CMAKE_EXPORT_COMPILE_COMMANDS=ON` 要求导出编译数据库。

![直接调用 CMake 时，应用、板和显式模块列表怎样进入同一套生成规则](assets/cmake-inputs.svg)

```bash
# Windows UCRT64；直接调用 CMake/Ninja，不执行 west。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
export ZEPHYR_BASE='G:/zephyr_practice/zephyr-main'
cmake -S samples/hello_world \
  -B build/learning-tools/zephyr-vscode/hello_world-native -G Ninja \
  -DBOARD=mps2/an386 \
  -DZEPHYR_SDK_INSTALL_DIR=G:/zephyr_practice/zephyr-sdk-1.0.1 \
  -DZEPHYR_MODULES=G:/zephyr_practice/modules/hal/cmsis_6 \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON && \
cmake --build build/learning-tools/zephyr-vscode/hello_world-native
```

从图中 `-DBOARD=mps2/an386` 这一支，可以在主仓找到 `boards/arm/mps2/mps2_an386.dts`；配置完成后，在 `-B` 指定目录的 `zephyr/zephyr.dts` 里核对展开的硬件描述。另一支 `-DZEPHYR_MODULES` 直接指定外部 CMSIS 根。若需要列出多个模块，在 Bash 中把整个参数放进双引号，如 `"-DZEPHYR_MODULES=目录1;目录2"`。最后的 `&&` 使 `cmake --build` 只在配置成功后执行，并读取同一个 `-B` 目录中的 Ninja 规则。[完整命令](commands/11-local-cmsis-build.txt) · [Zephyr 的无 west 模块配置](https://docs.zephyrproject.org/latest/develop/modules.html#without-west)

<a id="prepare-inputs"></a>

## 1.8\_工作区安装向导与 CMSIS、SDK 准备

如果前面的目录检查、扫描或配置失败，先看缺的是哪一项：west 找不到根时查 `.west`，编译器报缺 `core_cm4.h` 时查 CMSIS，CMake 找不到工具链时查 SDK。修复对应输入后，回到发生错误的步骤。

<a id="workspace-install"></a>

### 1.8.1\_可选：用插件向导创建工作区

若 `west topdir` 找不到工作区，又希望由插件初始化，从 **Setup Workspace from External Directory** 选择父目录，选 **Use west.yml file**，指定已有的 `zephyr-main/west.yml`。这条路线会准备 Python/west、初始化工作区、更新模块并安装 Python 依赖。若终端已经完成初始化，返回[登记与扫描](#register-scan)。

从 **Zephyr IDE: Workspace Config** 打开 Workspace 页面。没有活动工作区时，**Create New Workspace in Current Folder** 使用当前目录，**Create New Workspace in External Directory** 先选目的地，随后在 **New Workspace** 卡片继续安装。

也可以运行 **Zephyr IDE: Create New West Workspace** 直接进入向导。按当前登记状态选择 **Use Current Folder**、**Select Other Folder** 或新的安装目录。**Workspace from Git** 以 Git 清单仓库为起点，**Workspace from Zephyr IDE** 克隆整套 IDE 工作区布局。使用 **Use .west folder (Recommended)** 前先核对后续是否执行 setup/update；已有完整环境可直接[登记并扫描](#register-scan)。

<a id="check-cmsis"></a>

### 1.8.2\_按清单检查 CMSIS 源码和版本

一个 west 项目是清单（manifest）管理的源码仓库。它要成为 Zephyr 模块，还要提供构建系统可识别的入口，例如 `zephyr/module.yml`。CMSIS 6 正好可以沿这条路径从下载追到编译。

![west 清单、外部 CMSIS 源码、主仓接入规则与编译命令之间的关系](assets/cmsis-discovery.svg)

在 `west.yml` 里找 `projects` 下的 `name`、`revision` 和 `path`。遇到 `import` 时，用 `west list` 查看解析导入后的项目集合。[项目查询命令](commands/14-west-projects.txt)

```bash
# Windows UCRT64；前提：已有正确的 west 工作区。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
west list -f '{name}: {path} @ {revision}'
west list cmsis_6 -f '{name} {revision} {path} {url}'
west list -f '{name}' | grep -E '^(cmsis|cmsis_6|hal_)'
```

本次 `cmsis_6` 行的路径是 `modules/hal/cmsis_6`，URL 是 `https://github.com/zephyrproject-rtos/CMSIS_6`，修订是 `1c1840af7a7e757d6e2fec3ddb0e5ce0dfcc93c8`。清单同时列有 `cmsis`，不能因名字相似就任选一个；应看当前版本的架构与模块接入要求。

查不到名字时，用 `west list --all` 把未启用分组也列出来。无参数的 `west update` 面向活动项目集合；只补本例依赖时可以指定 `cmsis_6`。[west 内置命令](https://docs.zephyrproject.org/latest/develop/west/built-in.html)

已取得源码时，先检查 `../modules/hal/cmsis_6` 当前检出的 Git 提交（`HEAD`）和 Core 头文件，修订与清单一致即可复用。首次取得或需要对齐修订时，在 UCRT64 用 `command -v git` 确认选用原生 Git（如 `/ucrt64/bin/git`），再运行下面的更新。

```bash
# Windows UCRT64；前提：已核对原生 Git、west 工作区。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
command -v git
west update cmsis_6 && \
  git -C ../modules/hal/cmsis_6 rev-parse HEAD && \
  cat ../modules/hal/cmsis_6/zephyr/module.yml && \
  test -f ../modules/hal/cmsis_6/CMSIS/Core/Include/cmsis_gcc.h
```

图中②的外部 `module.yml` 声明 `name: cmsis_6`，并以 `cmake-ext`、`kconfig-ext` 指示构建系统使用③的主仓适配。编译器从外部源码的 `CMSIS/Core/Include` 读取头文件，所以数据库中可以有 Core 包含路径而没有单独的 CMSIS `.c` 任务。[CMSIS 更新与核对命令](commands/16-update-cmsis.txt)

<a id="sdk-check"></a>

### 1.8.3\_核对 SDK 根与 Arm 编译器

SDK（软件开发工具包）提供在电脑上运行的交叉编译器、目标库和主机工具。下面三个位置嵌套在同一棵目录树中，用错一级，可能看到 SDK 目录却无法编译。

![插件的 SDK 搜索父目录、CMake 的 SDK 根和运行 GCC 的目录](assets/sdk-locations.svg)

```bash
# Windows UCRT64；前提：P004 已完成 SDK 安装。
cd /g/zephyr_practice/zephyr-main
cat ../zephyr-sdk-1.0.1/sdk_version
../zephyr-sdk-1.0.1/gnu/arm-zephyr-eabi/bin/arm-zephyr-eabi-gcc.exe --version
```

`sdk_version` 应输出 SDK 版本，下一条应输出 Arm GCC 版本。完整 SDK 根下还应有 `cmake`、`gnu`、`hosttools` 和 Windows 的 `setup.cmd`。若只解压了 Minimal 包，检查 Arm 工具链是否已安装。[Zephyr SDK 安装说明](https://docs.zephyrproject.org/latest/develop/toolchains/zephyr_sdk.html)

若已按 P004 注册 SDK，首次 Build 可以由 CMake 自动发现，再从配置日志核对版本。想让某项 Build 固定使用这个 SDK，按[固定 SDK 的两步输入](#pin-sdk)传入具体根目录。

需要由插件安装时，在命令面板运行 **Zephyr IDE: Install SDK**，在 **Install Zephyr SDK** 向导中选版本和工具链。已安装的 SDK 可从 **Zephyr IDE: SDK Management** 查看。

## 1.9\_调整已有 Build 的参数或应用配置

回到 **Projects → hello_world → ide-mps2**。要改变交叉编译工具的位置，编辑这个 Build 的 CMake 参数；要改变固件的功能或硬件描述，则给应用选择配置文件。

<a id="pin-sdk"></a>

### 1.9.1\_在 CMake arguments 中固定 SDK

在侧栏选中 `hello_world / ide-mps2`，展开 **Project Details**，点 **CMake Args**。下图来自另一项已有 Build，用来定位入口；操作时看自己选中的 Build 名称。

![活动 Build 的 Project Details 中，West Args 与 CMake Args 位于不同入口](assets/verified_20261010/04-sidebar.jpg)

点击后会连续出现两个输入框。**第 1/2 步 West build arguments** 位于命令分隔符 `--` 之前，主线保留原值并回车。图中的灰色 `--sysbuild` 是输入提示。

![第一个输入框收集 west 自身的构建参数](assets/verified_20261010/06-build-args-west.jpg)

**第 2/2 步 CMake arguments** 接收 `--` 后的参数。截图里的模块参数属于旧 Build；本例保留编译数据库开关，需要固定 SDK 时再追加下方的 `-D` 参数。

![第二个输入框收集 CMake 参数，截图中显示的是已有配置的内容](assets/verified_20261010/07-build-args-cmake.jpg)

```text
-DZEPHYR_SDK_INSTALL_DIR=G:/zephyr_practice/zephyr-sdk-1.0.1
```

保存后查看所选 Build 的 `westBuildCMakeArgs`。更换 SDK 后，对该 Build 执行 **Pristine** 重新配置，从配置日志核对选中的 SDK。命令面板的 **Zephyr IDE: Modify Build Arguments** 也能打开同一向导。[SDK 参数的 JSON 写法](commands/18-sdk-cmake-args.json)

### 1.9.2\_追加 Kconfig 配置和设备树 overlay

在 **Project Details → Kconfig** 添加附加 `.conf`，在 **Devicetree Overlay** 添加 `.overlay`。**Extra** 追加文件，**Overridden** 替换默认文件列表。只需修改默认配置时，直接编辑应用的 `prj.conf` 即可。`CONFIG_…` 由 Kconfig 读取，设备树节点和属性写在 overlay，SDK 和模块路径通过 Build 的 CMake `-D` 参数传入。

重新配置后分别检查 `zephyr/.config` 与 `zephyr/zephyr.dts`。需要持久修改时，回到生成这些结果的 `.conf` 或 `.overlay`。

<a id="hc32-build"></a>

## 1.10\_给同一应用增加 HC32 板配置

第一次完成 MPS2 构建后，再为同一个应用增加 `ide-hc32`。这次换板需要两项额外输入：`hal_xhsc` 提供芯片头文件和厂商 DDL，`hc32_port` 提供 Zephyr 认识这块板所需的板、SoC、设备树和驱动。按 [P03 P004 建立适配工作副本](../P03_zephyr_project_architecture/P004_HC32与外部源码模块接入.md#section-4-6-1)，逐层实现见 [P03 的板与芯片适配](../P03_zephyr_project_architecture/P006_把新SoC接入已有架构.md)。

![同一应用切换到 HC32 后，CMSIS、厂商 HAL 与树外适配模块的汇合位置](assets/hc32-inputs.svg)

建 Build 前运行[HC32 输入检查](commands/22-check-hc32-inputs.txt)。它先查三个模块的实际文件，再用 `west boards` 同时指定板根与 SoC 根。最后应列出 `uyup_rpi_a/hc32f4a0pitb`。如果只取得 HAL，先补齐 `hc32_port` 再继续。

### 1.10.1\_取得清单外的厂商模块

换到 HC32 时，清单外的厂商模块 `hal_xhsc` 要单独准备。本系列采用上游修订 `a84e04900616f68097d80cda2e89eaa8af3afadd`。下载目录可以名为 `hal_xhsc` 或 `hal_xhsc-zephyr`；归档解压后缺少 `.git` 时，用归档来源和内容核对版本。[P03 P004 获取与固定 HAL](../P03_zephyr_project_architecture/P004_HC32与外部源码模块接入.md#hal-origin) · [hal_xhsc 上游仓库](https://github.com/zephyrproject-rtos/hal_xhsc)

以 `G:/zephyr_practice/hal_xhsc-zephyr/zephyr/module.yml` 为例，构建读取以下声明。

```yaml
# 只读 HAL 仓库原有文件，不新建、不替换。
name: hal_xhsc
build:
  cmake: .
```

`name` 给模块命名，`cmake: .` 指向模块根的 `CMakeLists.txt`。准备好厂商代码和 `hc32_port` 后，才能在新的 Build 中使用这套板和 SoC 定义。

### 1.10.2\_核对树外 SoC 的选板限制

对已有 SoC 的树外新板，向导 **Pick Additional Board Directory → Select Other Folder** 可以选择额外 `boards` 文件夹。当前 HC32 是另一种情况：它的 SoC 也在清单外的 `hc32_port` 中。

4.1.1 的选板向导只向 `west boards` 追加 `--board-root`。当 SoC 也在树外时，仅有板根会报 `SoC 'hc32f4a0pitb' is not found`。向导在 CMake 配置之前枚举板，此时 Build 中的模块参数尚未生效。因此对这条路线，先按上述命令核对目标，再直接登记 Build。[4.1.1 选板实现](https://github.com/mylonics/zephyr-ide/blob/v4.1.1-prerelease/src/project_utilities/build_selector.ts)

### 1.10.3\_在已有 Project 下合并 HC32 Build

在 VS Code 打开 `.vscode/zephyr-ide.json`，进入 `projects → hello_world → buildConfigs`。把 [21-hc32-build-fragment.json](commands/21-hc32-build-fragment.json) 中的 `ide-hc32` 成员合并为 `ide-mps2` 的同级项；保留原 Project、原 Build 及其他成员。下面完整展示这个新增成员，不是覆盖整个 JSON 文件：

```json
{
  "ide-hc32": {
    "name": "ide-hc32",
    "relPath": "build/learning-tools/zephyr-vscode/hello_world-hc32",
    "board": "uyup_rpi_a/hc32f4a0pitb",
    "westBuildArgs": [],
    "westBuildCMakeArgs": [
      "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON",
      "-DEXTRA_ZEPHYR_MODULES=G:/zephyr_practice/hal_xhsc-zephyr;G:/zephyr_practice/zephyr-main/build/learning-tools/p003/hc32_port"
    ],
    "confFiles": {"config": [], "overlay": []}
  }
}
```

`ide-hc32` 与 `ide-mps2` 各用独立输出目录。保存后在 Projects 中选中 `ide-hc32`，核对 `board` 和 `relPath`。清单仍提供 `cmsis_6`；`EXTRA_ZEPHYR_MODULES` 追加两个本地根。若将基础列表 `ZEPHYR_MODULES` 设为单独的 HAL，反而会漏掉原来的 CMSIS。

如果 HAL 的实际目录名是 `hal_xhsc`，在这个 Build 中改用真实路径。JSON 数组的一个字符串表示一个参数；改用图中的 **CMake arguments** 文本框时，带分号的列表要整体加双引号。

```text
"-DEXTRA_ZEPHYR_MODULES=G:/zephyr_practice/hal_xhsc-zephyr;G:/zephyr_practice/zephyr-main/build/learning-tools/p003/hc32_port"
```

已有正确 HC32 Build 时也可以合并字段片段。[追加两个模块的 JSON 参数](commands/17-hc32-extra-modules.json)

### 1.10.4\_从模块路径追到硬件与源码输入

打开 `hc32_port/zephyr/module.yml`，可以看到三个搜索根来自同一个适配模块。

```yaml
# 只读已建立的 hc32_port/zephyr/module.yml，不在 IDE 设置中粘贴。
name: hc32_port
build:
  cmake: .
  kconfig: Kconfig
  settings:
    board_root: .
    soc_root: .
    dts_root: .
```

每个 `.` 都相对 `hc32_port` 模块根。构建系统到它下面找 `boards`、`soc` 和 `dts`，再加载适配模块的 Kconfig 与 CMake。若这些支持已合入 Zephyr 源码树，按实际依赖追加 HAL 即可。

另一个模块的名字 `hal_xhsc` 产生 `ZEPHYR_HAL_XHSC_MODULE_DIR`。适配模块的 SoC CMake 从这个目录选择 `system_hc32f4a0.c`、所需的 `hc32_ll_*.c` 和设备头，启动则使用适配的 `soc.c`、`reset_hook.S` 和链接片段。HAL 自带的整套入口受 `CONFIG_HAS_HC32_DDL` 控制，并按硬件模型选择启动文件。这条显式选源路线应沿用适配配置，以免重复加入启动或 DDL 实现。

检查结果时，`zephyr_modules.txt` 应列出图中的三个模块，`.config` 应选中 HC32F4A0PITB 与 Cortex-M4，`zephyr.dts` 应描述本板资源，编译数据库应含所选 DDL 的任务。厂商的 `hc32f4a0.h` 定义片上外设并包含通用 `core_cm4.h`，后一个头仍由 CMSIS 6 提供。[Zephyr 模块接入规则](https://docs.zephyrproject.org/latest/develop/modules.html#integrate-modules-in-zephyr-build-system)

## 1.11\_日常动作、排错与源码依据

下次打开这份工程，先在侧栏确认活动 Build。改一行应用代码、换一块板、更新一个模块，会用到三个不同的入口。

### 1.11.1\_以后改东西，回到哪一层

| 要做什么 | 去哪里操作 | 看什么结果 |
| --- | --- | --- |
| 改 `.c` 文件 | 编辑源码后 Build | 增量编译与 ELF 更新 |
| 换板或保存另一套参数 | Add Build Configuration | 独立 Build 与缓存 |
| 改 venv/SDK 搜索父目录 | Open Settings → Directory Settings | settings.json 与环境扫描 |
| 固定 SDK、加清单外 HAL | Project Details → CMake Args；第二步输入框 | Pristine 后缓存与模块记录 |
| 改功能或硬件配置 | `.conf` / `.overlay` | 最终 `.config` / `zephyr.dts` |
| 更新清单依赖 | `west update 项目名` 或 West Update | Git 修订符合 manifest |

依赖更新、CMake 重配置、编译、烧录是不同动作。改应用一般用 Build；版本确需更新才 West Update，不把更新当成每次构建必点按钮。

<a id="troubleshooting"></a>

### 1.11.2\_从错误位置判断原因

| 现象 | 先查什么 | 返回位置 |
| --- | --- | --- |
| 通用设置没有 Add Project/Add Build | 入口是否选错 | [添加应用](#add-project)和[添加板配置](#add-build) |
| Open Settings 命令也没有 | 扩展 ID、启用状态、版本 | [打开源码并启用扩展](#open-folder) |
| west 命令不存在 | venv 与 west 安装 | [P003 主机工具与 Python](../P02_zephyr_make_project/P003_主机工具与Python环境_UCRT64.md) |
| west topdir 找不到根 | `.west` 是否存在 | [核对工作区](#workspace-check) |
| unknown project: hal_xhsc | 解析清单是否有该项目 | [HC32 清单外模块](#hc32-build) |
| 已登记环境却提示先 West Update | 用 `Zephyr IDE: Select Existing West Workspace` 选中已有环境，再扫描源码与版本；`Skip West Setup` 只修改准备标记 | [登记与扫描](#register-scan) |
| 终端停在 `git fetch` 或 `Counting objects` | 当前任务正在同步依赖；编译进度由 Ninja 报告 | [依赖检查](#check-cmsis) |
| Build None/板列表为空 | Build 是否创建/选中、扫描是否成功 | [扫描工作区](#register-scan)与[创建板配置](#add-build) |
| 找不到 SDK/GCC | SDK 根、目标工具链、缓存 | [SDK 根与编译器](#sdk-check) |
| 缺 CMSIS 头文件 | 下载版本、模块发现、显式列表 | [按清单检查 CMSIS](#check-cmsis) |
| HAL 已发现但没编译 HC32 源码 | SoC/驱动符号定义和选择 | [HC32 板配置](#hc32-build) |
| 编译成功但符号跳转失败 | 运行 `C/C++: Log Diagnostics`，核对当前翻译单元读取的编译数据库 | [源码浏览](#source-navigation) |

本系列曾遇到 `west update cmsis_6` 报 `...^commit: not a valid SHA1`，正确 Git 对象表达式应含 `^{commit}`。提交对象存在、直接 Git 检查成功，而 Windows Python 调用 MSYS2 Git 失败时，应优先核对 Git 实现与调用路径。切换原生 `/ucrt64/bin/git` 后该次更新成功，支持跨运行时调用兼容性的诊断；花括号丢失的具体环节尚未经进程跟踪定位。

如果终端成功而插件内更新失败，在插件进程的环境中也核对 Git 路径。原生 Git 调整后执行 `hash -r` 可刷新 Bash 的命令缓存。[west 与 Git 兼容性排查记录](../P02_zephyr_make_project/reference/CMSIS来源与历史排错.md#west-git-compat)

### 1.11.3\_从 README 到实现的查证路线

插件源码固定为 `v4.1.1-prerelease`。按按钮名查 `package.json`，按保存和执行行为查下表的实现。[IDE for Zephyr 4.1.1 README](https://github.com/mylonics/zephyr-ide/blob/v4.1.1-prerelease/README.md)

| 插件行为 | 4.1.1 源码路径 |
| --- | --- |
| 命令标题与设置键 | `package.json` 的 contributes |
| Workspace 页面按钮 | `src/panels/workspace_panel/components/workspace-app.ts` |
| 环境扫描与初始化 | `src/setup_utilities/workspace-setup.ts`、`src/setup_utilities/workspace-config.ts`、`src/setup_utilities/west-operations.ts` |
| Add Project、默认输出目录 | `src/project_utilities/project.ts` |
| 板列表、Add Build 向导 | `src/project_utilities/build_selector.ts` |
| 参数解析 | `src/project_utilities/build_args.ts` |
| 详情的两个参数区 | `src/panels/project_build_view/components/build-section.ts` |
| west build 命令生成 | `src/zephyr_utilities/build.ts` |

Zephyr 源码依据为本次实验树 `25c8f4a23988dd3b2cfb463613622738298c2d6c`。固定源码便于复查；latest 官方网页用于概念说明，升级后以实际版本为准。

| 原生机制 | Zephyr 源码路径 |
| --- | --- |
| 项目、revision、落盘路径 | `west.yml` 及其导入清单 |
| west 可选性 | `cmake/modules/west.cmake` |
| 默认/显式/追加模块输入 | `cmake/modules/zephyr_module.cmake` |
| module.yml 解析与记录生成 | `scripts/zephyr_module.py` |
| CMSIS_6 include/Kconfig 接入 | `modules/cmsis_6` 与外部模块 `zephyr/module.yml` |
| SDK 根和版本查找 | `cmake/modules/FindZephyr-sdk.cmake` |
| 模块文档 | `doc/develop/modules.rst`，对应[官方页面](https://docs.zephyrproject.org/latest/develop/modules.html) |

查设置键、默认值和 Runner 字段时，使用[插件配置参考](CONFIGURATION_REFERENCE.md)。可复制的命令和 JSON 示例集中在[附件索引](commands/README.md)。

需要对照原生工程时，可按依赖、工程分层、HC32 接入的顺序阅读。[P005 源码依赖](../P02_zephyr_make_project/P005_源码依赖与离线准备.md) · [P03 P002 从应用到固件的工程分工](../P03_zephyr_project_architecture/P002_从应用到固件的工程分工.md) · [P03 P004 外部模块接入](../P03_zephyr_project_architecture/P004_HC32与外部源码模块接入.md)
