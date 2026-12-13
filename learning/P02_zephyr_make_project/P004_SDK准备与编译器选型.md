---
id: zephyr-p002-module-2
title: 为 ARM 目标选择和安装 SDK
kind: engineering
status: evolving
domains: [zephyr, tools]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 4 章　为 ARM 目标选择和安装 SDK

上一章准备的 CMake、Ninja 和 Python 都在主机上工作。要让 `samples/hello_world` 在 AN386 上运行，还需要一套能在 Windows 上生成 Cortex-M 指令的交叉工具链。HC32F4A0 同属 Cortex-M4 系列，可以复用编译器；外设支持由相应芯片的源码提供。

本章以 **Zephyr SDK 1.0.1** 为例。先从下载页选包、校验并解压，再运行其中的 ARM 编译器核对版本，最后让 Zephyr 的配置步骤找到这一份 SDK。

- **UCRT64**　完成 [P003 的主机环境准备](P003_主机工具与Python环境_UCRT64.md#section-3-2)后，沿本文操作。`setup.cmd` 与注册表步骤使用 PowerShell；新终端须重新确认当前目录和临时环境变量。
- **PowerShell**　完成对应 P002 后，可直接按[完整 GNU 安装操作](reference/用PowerShell安装Windows版Zephyr_SDK.md)下载和解压。
- **Linux**　沿用 [Ubuntu 的 SDK 安装步骤](P002_环境安装与源码准备_Linux.md)，使用 Linux 版软件包。

图形界面与命令行均可完成文件下载、解压和启动安装脚本。需要复制摘要校验、安装或版本查询命令时，打开[本章命令索引](commands/current/P004_SDK准备与编译器选型/README.md)。[环境与依赖导航](环境与依赖导航.md)

![SDK准备与编译器选型](assets/p005-diagram-01.svg)

**读图**　从同版的附件和 sha256.sum 向右追。全量 SDK 与补齐 ARM 的 Minimal 都在 SDK 根汇合。若独立使用 ARM 组件，则沿 cross-compile 的前缀找到 gcc，最后用编译命令核实选中哪套工具。

先在资源管理器确认安装结果，再决定注册或传路径；这两步都不是编译固件。

<a id="section-4-1"></a>

## 4.1 先分清包类型，再选择安装路线

先把下载时的两个选择分开：`windows-x86_64` 对应运行工具的电脑，`arm-zephyr-eabi` 对应接收固件的目标架构。开发板是 ARM，不代表要下载 ARM 主机的 SDK；MPS2 与 HC32 外设不同，也不意味着需要两套按芯片品牌命名的编译器。

SDK（Software Development Kit，软件开发工具包）在这里指 Zephyr 配套的交叉编译工具及接入脚本。工具链是其中负责编译、链接和调试目标程序的一组工具；GNU 工具链以 GCC（GNU Compiler Collection，GNU 编译器集合）为编译器。SDK 的 `.cmake` 文件则告诉构建系统怎样使用它们。

下载页同时出现平台、架构、版本、GNU、LLVM 和 Minimal，不能把它们当成同一层的“几种 SDK”。先按下表逐项回答，才知道应该点哪个附件。

| 选择维度 | 回答什么问题 | 本章选择 |
| --- | --- | --- |
| SDK 发行版本 | 哪一批工具与脚本配套发布？ | 源码推荐的 `1.0.1`；不是 GCC 版本号 |
| 主机系统与架构 | 编译器程序在哪台电脑上运行？ | Windows x64，即 `windows-x86_64`；UCRT64 仍运行 Windows 程序 |
| 编译器体系 | 采用哪一套编译器及配套规则？ | GNU；LLVM 是另一套体系，本章不安装 |
| 包含范围 | 一次装多种目标工具链，还是按需补装？ | 完整 GNU 包，或 Minimal 加 ARM 组件 |
| 目标架构 | 最终生成什么处理器能执行的指令？ | `arm-zephyr-eabi`，用于本系列的 32 位 ARM 目标 |

因此 **Minimal 是未预装目标工具链的 SDK 框架，GNU/LLVM 是工具链体系**。Minimal 可以补入 GNU ARM 工具链；“Minimal”和“GNU”不是互相排斥的编译技术。发行页的 SDK Bundle 是可安装的 SDK 包，GNU Toolchains 是可单独下载的目标工具链组件。

| 本章涉及的 Windows 附件 | 自带 SDK 的 CMake 接入文件 | 目标工具链 | 解压后接着做什么 |
| --- | --- | --- | --- |
| `zephyr-sdk-1.0.1_windows-x86_64_gnu.7z` | 有 | 已打包多种 GNU 目标工具链 | 解压后核验 ARM |
| `zephyr-sdk-1.0.1_windows-x86_64_minimal.7z` | 有 | 未预装 | 补装需要的 ARM 工具链 |
| `toolchain_gnu_windows-x86_64_arm-zephyr-eabi.7z` | 不包含完整 SDK 接入框架 | ARM GCC、GDB、二进制工具、目标头文件与库 | 补入 SDK，或选择独立工具链路线 |

Minimal 自带 `cmake/Zephyr-sdkConfig.cmake`，因此可以被定位；但还没有 ARM 工具链时不能编译 ARM。独立 ARM 包不能当作 SDK 根。它的文件名没有 SDK 版本号，所属版本由下载的 Release 页面与同版 `sha256.sum` 确定。

“多种工具链”指 ARM、RISC-V 等不同目标架构，不是同一个 GCC 的多个版本。`1.0.1` 是 SDK 发行版本，`14.3.0` 是该发行内 GCC 的版本。`Source code (zip/tar.gz)` 则是构建 SDK 的工程源码，不能当成上表的预编译工具包安装。[官方发行表](https://github.com/zephyrproject-rtos/sdk-ng/releases/tag/v1.0.1)

SDK 提供把源码变成目标指令的工具。MPS2 的板描述、芯片支持和驱动在 Zephyr 源码中；CMSIS_6 是下一章按 `west.yml` 清单取得的 ARM 配套源码模块；HC32 的厂商库与适配另在 [P03 P005](../P03_zephyr_project_architecture/P005_HC32与外部源码模块接入.md) 准备。因此“SDK 安装成功”和“某块板所需源码已经齐全”是两个判断。工程各部分怎样连接，留到 [P03 第 2 章](../P03_zephyr_project_architecture/P002_从应用到固件的工程分工.md) 展开。

### 4.1.1 三条路线分别走到哪里

**第一次安装且不需要节省下载量，选择完整 GNU 包即可。** 只做 ARM 开发、希望减少下载和占用时，选择 Minimal 再补 ARM。已有独立工具链、希望自行管理它时，才选择第三条路线；它使用不同的工程输入。

![三条路线：完整 GNU 与 Minimal 加 ARM 汇入 SDK 接口，独立 ARM 使用 cross-compile 接口](assets/p005-diagram-02.svg)

**图例**　蓝色是完整 GNU 包路线，橙色是 Minimal 补装路线，紫色是独立 ARM 路线，绿色是 SDK 安装结果，实线表示取得工具，灰色虚线表示接入工程。

先选一条路线，再沿其连线核对最终目录。

图中 **蓝色路线①** 解压后已经有 ARM；**橙色路线②** 多一步补装，再与①汇合到同一种 SDK 根；**紫色路线③** 保留独立 ARM 目录，走 `cross-compile` 接口。绿色框是可供工程使用的结果，灰色虚线表示后续工程接入。①和②在 ARM 编译能力上可以相同，区别是取得文件的过程；③则连工程接入方式也变了。

下面先看①或②完成后的目录目标，随后动手生成它。第三条路线的目录和操作在 [4.4.2](#standalone-toolchain) 单列。**无需三条都做。**

以下以 `zephyr-sdk-1.0.1` 为 SDK 根。文件由官方归档提供，不需要读者新建 `.cmake` 文件。

```text
zephyr-sdk-1.0.1/                    # 官方 SDK 根
├── sdk_version                     # 官方 SDK 发行版本
├── sdk_gnu_toolchains              # setup 可安装的 GNU 目标名
├── setup.cmd                       # 官方 Windows 安装 / 注册脚本
├── cmake/
│   ├── Zephyr-sdkConfig.cmake       # CMake 包入口
│   ├── Zephyr-sdkConfigVersion.cmake
│   ├── zephyr_sdk_export.cmake     # 可选：保存当前用户包记录
│   └── zephyr/gnu/target.cmake     # 架构 → 目标工具链的规则
├── hosttools/                      # 内容因主机平台而异
└── gnu/arm-zephyr-eabi/             # GNU 已带；Minimal 补装后产生
    ├── bin/arm-zephyr-eabi-gcc.exe
    └── arm-zephyr-eabi/            # sysroot：目标头文件与库等
```

P003 安装的 `cmake.exe` 是在电脑上运行的工具；SDK 的 `cmake/` 是供它读取的脚本。Minimal 不需要在这个目录再放一份 `cmake.exe`。Windows SDK 1.0.1 的 `hosttools` 内容与 Linux 不同，不能由目录名字推断其中一定有 QEMU、DTC 或所有主机工具。

<a id="section-4-2"></a>
<a id="download"></a>

## 4.2 下载、解压与补装

先看下载包能否提供本例真正要运行的程序。对 AN386，目标是 SDK 中的 `gnu/arm-zephyr-eabi/bin/arm-zephyr-eabi-gcc.exe`。完整 GNU 包解压后即可检查该路径；选择 Minimal 包时，还要把 ARM 目标组件补齐。下载与资源管理器操作两种 Windows 路线共用，之后按当前终端继续：

- **UCRT64** 先按 4.2.1 选包，再按[UCRT64 安装操作](reference/用UCRT64安装Windows版Zephyr_SDK.md)展开材料，运行 Windows 的 `setup.cmd` 时使用 PowerShell。
- **PowerShell** 在 4.2.1 选择相同的包，再按 [PowerShell 安装操作](reference/用PowerShell安装Windows版Zephyr_SDK.md)校验和解压。

<a id="section-4-2-1"></a>

### 4.2.1 从当前源码确定版本，再选主机与目标

**先在源码中看版本。** 在资源管理器地址栏输入 `G:\zephyr_practice\zephyr-main`，找到官方已有的 `SDK_VERSION`，右键用文本编辑器打开。本期内容是一行 `1.0.1`，它决定进入哪个 SDK Release。旁边的 `VERSION` 是 Zephyr 源码自身的版本文件，二者不要混淆，也不需要修改。

习惯终端时，下面两条 `cat` 命令把文件内容输出到窗口，完成相同的只读查看；其输出对应紧接的截图：

```bash
# Windows UCRT64；进入已下载的 Zephyr 源码根。
cd /g/zephyr_practice/zephyr-main
cat VERSION
cat SDK_VERSION
```

![UCRT64 读取 VERSION 与 SDK_VERSION](assets/p002-source-version.png)

看图中最下面的 `cat SDK_VERSION`，返回 `1.0.1`；上面的 `VERSION_MAJOR/MINOR` 等字段属于 Zephyr，不能据此去找“SDK 4.5”。本章采用源码修订 `25c8f4a23988dd3b2cfb463613622738298c2d6c`，Zephyr 为 `4.5.0-rc1`；截图来自早期修订 `3777ab91262f93c2c2da7e1ab8cff4e8ea5f4ce4`，这两个版本文件内容一致。升级源码后应重新读取文件。

**再在 Windows 设置中看主机。** 鼠标打开“开始 → 设置 → 系统 → 系统信息（关于）”，看“设备规格 → 系统类型”。下图的“基于 x64 的处理器”对应下载页的 `x86-64`。

![Windows 设置中的 x64 主机架构](assets/p002-windows-x64.png)

这里检查的是运行编译器的电脑。开发目标 **MPS2 / AN386（Cortex-M4）** 与后续实板 **HC32F4A0（Cortex-M4F）** 都选 `arm-zephyr-eabi`，但不因此改下载 ARM 主机包。HC32 的板与芯片适配在 [P03 P005](../P03_zephyr_project_architecture/P005_HC32与外部源码模块接入.md) 准备，SDK 安装不会自动增加芯片支持。

**最后在浏览器中下载所选路线的文件。** 打开 [SDK 1.0.1 发行页](https://github.com/zephyrproject-rtos/sdk-ng/releases/tag/v1.0.1)，先确认页面标题为 `Zephyr SDK 1.0.1`，再向下找到 Downloads。按下表定位行列，点击交叉处的 **x86-64** 链接：

| 所选路线 | 页面上点击的位置 | 应下载的文件 |
| --- | --- | --- |
| ① 完整 GNU | SDK Bundle 表：Windows 行、GNU 列 | `zephyr-sdk-1.0.1_windows-x86_64_gnu.7z` |
| ② Minimal | SDK Bundle 表：Windows 行、Minimal 列 | `zephyr-sdk-1.0.1_windows-x86_64_minimal.7z` |
| ② 手动补 ARM，或③独立 ARM | GNU Toolchains 表：arm-zephyr-eabi 行、Windows 列 | `toolchain_gnu_windows-x86_64_arm-zephyr-eabi.7z` |
| 上述手动下载均需要 | 展开发行页底部 Assets，找到 `sha256.sum` | 同版的文件摘要清单，用于下一步校验 |

选①只取 GNU 包和摘要清单；选②在线补装只取 Minimal 和清单，ARM 组件稍后由 setup 下载；选②离线补装再多取 ARM 组件。下载结束后点击浏览器下载列表中的文件夹图标，在资源管理器确认实际文件名，不能把浏览器未下载完的临时文件拿去解压。

下载目录为 `G:\zephyr_practice`。

<details>
<summary>查证下载地址的来源：官方源码 doc/conf.py 中的 SDK_URL_BASE</summary>

在编辑器中打开实验源码下官方已有的 `doc/conf.py`，搜索 `SDK_URL_BASE`，只读即可。下图红框给出 `sdk-ng/releases/download`，附近的 `sdk-version` 替换项用于生成文档中的版本化链接。**图中红框证明的是下载地址来源**；具体版本仍读取前面的 `SDK_VERSION`，不是改这段 Python 来选择 SDK。

![doc/conf.py 中 SDK_URL_BASE 的地址指向 sdk-ng 的发行附件](assets/p002-doc-sdk-version.png)

</details>

<a id="section-4-2-2"></a>

**UCRT64 安装 GNU 或 Minimal。** [校验归档并解压](reference/用UCRT64安装Windows版Zephyr_SDK.md#section-4-2-2)后，完整 GNU 包已带 ARM 编译器。

<a id="install-arm"></a>

如果选的是 Minimal，接着[在线补装或用同版归档补齐 ARM 组件](reference/用UCRT64安装Windows版Zephyr_SDK.md#install-arm)。

<a id="section-4-2-4"></a>

两种包都以[核验编译器版本和目标三元组](reference/用UCRT64安装Windows版Zephyr_SDK.md#section-4-2-4)结束。

<a id="sdk-native-powershell"></a>

**PowerShell 安装完整 GNU。** 在同一个窗口内[校验、解压并运行 ARM 编译器](reference/用PowerShell安装Windows版Zephyr_SDK.md#sdk-native-powershell)。

<a id="sdk-discovery"></a>

## 4.3 zephyr-main 怎样发现 SDK

应用先加载 **Zephyr 源码包**，然后由 Zephyr 的 CMake 逻辑查找 **SDK 包**。二者分别有包配置文件：

| 对象 | 官方原有文件 | 显式输入的指向 |
| --- | --- | --- |
| Zephyr 源码 | `zephyr-main/share/zephyr-package/cmake/ZephyrConfig.cmake` | `Zephyr_DIR` 指向含此文件的目录 |
| Zephyr SDK | `SDK根/cmake/Zephyr-sdkConfig.cmake` | `ZEPHYR_SDK_INSTALL_DIR` 指向 SDK 根 |

![zephyr-main 怎样发现 SDK](assets/p005-diagram-03.svg)

**读图**　从应用的 find_package(Zephyr) 向右读。显式 SDK 根和自动发现候选分别接到 SDK 包查找，再由匹配的配置文件加载目标工具链。

<span style="color:var(--typora-code-color-b54708, #b54708)">找到目录后还要满足包版本约束</span>，不能把存在一个 cmake 文件夹当成必然兼容。

**沿图中的 SDK 查找分支阅读**：从“FindHostTools 请求 Zephyr-sdk 包”到“是否显式指定 SDK 根”，再按“是/否”进入给定目录或用户包记录，最后汇合到“读取 SDK/cmake/Zephyr-sdkConfig.cmake”。这些调用都发生在配置阶段的 CMake 进程内，图中的脚本不是独立服务。SDK 保持独立安装，不复制进 `zephyr-main`。GNU 与补齐 ARM 的 Minimal 走同一链路；CMake 不靠压缩包原文件名来判断安装方式。

### 4.3.1 发现入口与读取者

安装文件齐全之后，CMake 还必须知道去哪里找 SDK。它按兼容性选择工具包：本期源码 `cmake/modules/FindHostTools.cmake` 请求 `find_package(Zephyr-sdk 1.0)`，随后由 SDK 的版本脚本判断能否接受。`SDK_VERSION` 的推荐版本与这个兼容版本请求承担不同职责，不要求两个字符串完全一样。

<details>
<summary>在编辑器中查看请求 SDK 的原有代码与截图</summary>

打开实验源码下 `cmake/modules/FindHostTools.cmake`，搜索 `find_package(Zephyr-sdk`。下图红框就是调用处，不需要修改。截图工作区标题是文档仓库名，仅用于对照这行官方代码；实际实验继续使用 `G:\zephyr_practice\zephyr-main`。

![FindHostTools.cmake 中请求兼容 1.0 的 Zephyr-sdk 包](assets/p002-cmake-sdk-request.png)

</details>

| 入口 | 提供什么 | 保存范围 / 默认行为 |
| --- | --- | --- |
| 默认自动发现 | CMake 用户包记录、原生包搜索输入与 Zephyr 预设路径 | 选择兼容 SDK；找到后缓存本次位置 |
| Zephyr 输入 `ZEPHYR_SDK_INSTALL_DIR` | SDK 根，或包含多套 `zephyr-sdk-*` 的父目录；可由环境变量或 `-D` 传入 | 由 `zephyr_get` 读取；限定搜索前缀，本例选择单套 SDK 根 |
| CMake 原生 `Zephyr-sdk_DIR` | `SDK根/cmake`，直接含 SDK 包配置文件的目录 | CMake 包目录提示；与 SDK 根不是同一层 |
| CMake 原生 `CMAKE_PREFIX_PATH` | 包的安装前缀，本例为 SDK 根 | 可影响多个包的搜索，不只 SDK |

本章示例传入单套 SDK 根，以便固定 1.0.1；接口本身也允许传入多版本父目录，例如 `G:/zephyr_practice`，再从其下 `zephyr-sdk-*` 安装中查找兼容版本。因此“显式路径”不必然等于“已固定唯一版本”。

**默认自动发现成功时，不需要额外填写 SDK 根或 `ZEPHYR_TOOLCHAIN_VARIANT=zephyr`。** 不愿写用户注册表，或需要明确固定某套 SDK 时，用环境变量或 `-D` 即可。不需要将所有入口叠加设置；普通使用优先理解 Zephyr 的 SDK 根接口。

依据可直接打开官方源码 `doc/develop/toolchains/zephyr_sdk.rst`、`cmake/modules/FindHostTools.cmake`、`cmake/modules/FindZephyr-sdk.cmake`，以及 SDK 的 `cmake/Zephyr-sdkConfig.cmake`。在线入口：[SDK 使用说明](https://docs.zephyrproject.org/latest/develop/toolchains/zephyr_sdk.html)；[固定源码修订中的查找实现](../../zephyr/cmake/modules/FindZephyr-sdk.cmake)。网页 latest 可能更新，复现时以上述本期源码和实际 SDK 包为准。

以下是**只读原文件中的关键调用**，不创建或替换任何文件：

```cmake
# zephyr-main/cmake/modules/FindZephyr-sdk.cmake 中的读取调用
zephyr_get(ZEPHYR_SDK_INSTALL_DIR)

# 在显式 SDK 路径的 LOAD 分支内，官方调用的关键参数
find_package(Zephyr-sdk ${Zephyr-sdk_FIND_VERSION_COMPLETE}
             REQUIRED QUIET CONFIG HINTS ${ZEPHYR_SDK_INSTALL_DIR} NO_DEFAULT_PATH)
```

**对应 `FindZephyr-sdk.cmake` 片段中的 `find_package(Zephyr-sdk …)`：** 末尾的 `NO_DEFAULT_PATH` 限制这次查包使用的默认搜索位置；在没有旧包缓存或其他直接包目录输入的新构建目录中，不会因指定位置不兼容而退回注册表里的另一套 SDK。给定位置仍可采用上一段的多版本父目录布局。它不会清空已有 `Zephyr-sdk_DIR` 包缓存，因此改 SDK 时应使用新的构建目录，或按 P010 明确更新相应缓存，不能把这一选项理解为“强制覆盖旧选择”。未显式指定 SDK 路径时，Zephyr 则进入后续自动搜索分支。

<a id="section-4-2-6"></a>
<a id="sdk-registry"></a>

### 4.3.2 可选注册：当前 Windows 用户的自动发现

`setup.cmd /c` 调用 SDK 自带的 `cmake/zephyr_sdk_export.cmake`，把 `SDK根/cmake` 写入当前用户的 `HKCU\Software\Kitware\CMake\Packages\Zephyr-sdk`。它保存的是 CMake 查包候选，不绑定某个工程，也不安装 ARM 编译器。已经有效注册则跳过；选择显式路径则可以完全不做。

**鼠标入口就是前面双击 `setup.cmd` 的最后一问。** 已完成安装而只想注册时，前三项安装问题选 N，`Register Zephyr SDK CMake package` 选 Y。已有注册则无需重做。想直接完成这一项，用下面的 `/c` 命令替代交互；末尾 `reg.exe query` 是只读查询。

```powershell
# Windows PowerShell；可选：准备当前用户的自动发现入口。
Set-Location -LiteralPath 'G:\zephyr_practice\zephyr-sdk-1.0.1'
Get-Command cmake, 7z -ErrorAction Stop
.\setup.cmd /c
if ($LASTEXITCODE -ne 0) { throw '注册失败，查看前面的错误' }
reg.exe query 'HKCU\Software\Kitware\CMake\Packages\Zephyr-sdk'
```

预期 query 输出包含当前 SDK 的 `.../cmake`。记录跨终端、注销和重启保留，同账户启动且允许使用用户包注册表的 Windows CMake 可以查询。别的 Windows 账户、WSL 或 Linux 不自动继承此记录。多个记录只是候选，具体工程还会按版本、输入和缓存选择。

**用鼠标查看同一结果：** 在开始菜单搜索并打开“注册表编辑器”，在地址栏输入 `计算机\HKEY_CURRENT_USER\Software\Kitware\CMake\Packages\Zephyr-sdk`。定位后看右侧 **数据** 列，它应指向实际 SDK 根的 `cmake` 子目录；值名称是一串标识，不需要与截图一致。

![注册表编辑器中的 Zephyr-sdk 包记录：数据列保存各个 SDK 的 cmake 目录](assets/p003-sdk-saved-38-1.png)

图中有两条历史路径，说明同一用户可以留下多套 SDK 的记录，**不表示一个 SDK 要注册两次**。按本文单层路径安装时，应看到 `G:/zephyr_practice/zephyr-sdk-1.0.1/cmake`。右边每个目录都可以复制到资源管理器核对，不能直接照抄图里的旧路径。只核验时无须修改注册表。

<details>
<summary>命令行核验同一记录：对照 reg.exe query 的输出</summary>

下面是上方 `reg.exe query` 的一种历史输出。看 `REG_SZ` 后面的路径，与注册表界面的“数据”列是同一内容；它能证明记录存在，不能证明目录中的 GCC 一定能运行。

![reg.exe query 查询 Zephyr-sdk 包记录，REG_SZ 后为已注册的 cmake 目录](assets/p003-sdk-saved-40-1.png)

</details>

SDK 移动后需在新根重新注册，或改用显式根；旧缓存不会随之更新。若要删除一条记录，在 Windows 注册表编辑器定位上述键，按值数据中的目录识别相应值，不删除其他 SDK 项。此操作不卸载工具链。

应用首先要找到 **Zephyr 源码包**，<span style="color:var(--typora-code-color-175cd3, #175cd3)">随后才由 Zephyr 查找本节的 SDK 包</span>。源码包有自己的注册入口 `west zephyr-export`，也能直接用 CMake 脚本导出；Windows 保存到同级的 `Packages\Zephyr`，与本节的 `Packages\Zephyr-sdk` 分开。完整操作放在 [P007：让 CMake 找到这份 Zephyr](P007_选择应用与硬件目标并构建.md#zephyr-package-export)，紧接应用的 find_package 讲解。`.venv` 负责 Python，不负责这两种包注册。

<a id="section-4-2-5"></a>
<a id="sdk-environment"></a>

### 4.3.3 不注册：环境变量传给当前终端启动的 CMake

```bash
# Windows UCRT64；源码根；可选：把 SDK 根交给本窗口启动的 CMake。
cd /g/zephyr_practice/zephyr-main
export ZEPHYR_SDK_INSTALL_DIR="$(cygpath -m /g/zephyr_practice/zephyr-sdk-1.0.1)"
printf '%s\n' "$ZEPHYR_SDK_INSTALL_DIR"
```

这里的 `export` 是 Bash 命令，`ZEPHYR_SDK_INSTALL_DIR` 是 Zephyr 提供的输入变量。赋值时选 SDK 根。之后从同一窗口启动的 CMake 会继承；不是已经完成一次工程配置。

关闭窗口会失去这次进程环境设置，但已经产生的构建缓存仍可能保留 SDK 选择。当前窗口取消输入用：

```bash
# Windows UCRT64；任意目录；仅取消本终端的 SDK 环境输入。
unset ZEPHYR_SDK_INSTALL_DIR
```

不要把设置写进 Python 生成的 `.venv/Scripts/activate`：重建虚拟环境会丢失，`deactivate` 也不会自动恢复你手工添加的 SDK 设置。需要长期保存应用的配置组合时，用 P010 讲解的 `CMakeUserPresets.json`；它在应用源码目录创建，由 `cmake --preset` 读取，不是 SDK 提供的文件。

<a id="sdk-configure"></a>

### 4.3.4 不注册：在完整应用配置命令中传入 SDK 根

显式路径由一次应用配置的 `-DZEPHYR_SDK_INSTALL_DIR=SDK根` 参数交给 CMake，并保存在那个构建目录的缓存中。本章先取得并核验 SDK 根；P007 的首次构建会在配套模块齐全后实际传入这个参数。完整的路径对照实验与逐项解释放在[构建后的 SDK 选择验证](reference/SDK选择与构建证据.md#sdk-configure)，不属于安装阶段的操作。

<a id="compiler-selection"></a>

## 4.4 找到 SDK 后，怎样选择编译器

SDK 已经定位后，还要根据板目标决定用其中哪套编译器。下面先说明这一选择如何发生，再对照保留独立工具链目录时的输入变化。

### 4.4.1 SDK 根与芯片配置分别决定什么

打开安装目录的 `gnu/arm-zephyr-eabi/bin`，并排找 `arm-zephyr-eabi-gcc.exe` 和 `arm-zephyr-eabi-objdump.exe`。前者把 C 函数编成目标文件，后者能把其中的机器指令显示出来。两次操作用的是不同程序，路径和程序名的前半段却完全相同。例如终端执行 `arm-zephyr-eabi-gcc -c probe.c -o probe.o` 时写出目标文件，再执行 `arm-zephyr-eabi-objdump -d probe.o` 时就能读回其中的指令。把两条命令并排看，`arm-zephyr-eabi-` 一样，末尾的名字才决定由哪个程序工作。独立工具链的 `CROSS_COMPILE` 保存目录和这段共同前缀，后续规则分别补上 `gcc`、`objdump` 等名字。[亲手编译一个函数并反汇编](P009_Zephyr的CMake输入与依赖发现.md#section-9-2-2)

SDK 根决定使用哪一套发行包；板与 SoC 的配置给出目标架构、CPU、FPU 与 ABI。对于本系列 32 位 ARM 目标，SDK 的 `cmake/zephyr/gnu/target.cmake` 把 `ARCH=arm` 对应到 `arm-zephyr-eabi`，据此组成 `SDK根/gnu/arm-zephyr-eabi/bin/arm-zephyr-eabi-` 前缀。Zephyr 的 GCC 规则再选择程序、生成 CPU/FPU 参数。

![一条 ARM 编译命令的工具路径与目标参数从何而来](assets/p005-diagram-04.svg)

打开一条编译记录，先看 GCC 路径指向哪套 SDK，再读 `-mcpu` 和 `-mthumb`。前者可追到已发现的工具包，后两项可追到板所选的处理器配置。

CPU 是处理器内核，FPU（Floating-Point Unit，浮点运算单元）是硬件浮点单元。ABI（Application Binary Interface，应用二进制接口）约定编译后如何传递参数和返回值。选择工具包以后，仍须核对这些目标参数。

调用入口在官方源码 `cmake/toolchain/zephyr/target.cmake`，它加载 SDK 的目标规则；参数来源在 `cmake/compiler/gcc/target_arm.cmake`。对于 HC32F4A0 的 Cortex-M4F，需要 ARM 工具链与正确的 CPU/FPU 选择，而非下载一个叫 HC32 的专用 SDK。新增芯片的存储器、时钟、引脚与驱动属于 [P03 P005](../P03_zephyr_project_architecture/P005_HC32与外部源码模块接入.md) 的板 / SoC 适配工作。其他架构的映射应看本版 SDK 文件，不能把 ARM 前缀套给 RISC-V。

<a id="standalone-toolchain"></a>

### 4.4.2 可选路线：保持独立 ARM 目录

这是图中的 **③ 独立 ARM 路线**。它只取得工具链，不组装 Minimal，也不运行 SDK 的 setup。按 4.2.1 下载同版 ARM 组件与清单，按[4.2.3 的组件校验命令](reference/用UCRT64安装Windows版Zephyr_SDK.md#install-arm)确认 `OK`。用 7-Zip 的“提取文件…”把组件解压到 **`G:\zephyr_practice\`**，归档内的 `arm-zephyr-eabi` 成为独立根；这次不放到某个 SDK 的 `gnu` 里面。已有 GNU / Minimal 路线可用时无需另做一次。

下面的 UCRT64 命令将校验、已有目录检查与解压连续完成，可替代上述鼠标解压：

```bash
# Windows UCRT64；独立路线；同版 ARM 包和 sha256.sum 已下载。
cd /g/zephyr_practice
grep -F ' toolchain_gnu_windows-x86_64_arm-zephyr-eabi.7z' sha256.sum |
  sha256sum --check &&
  test ! -e arm-zephyr-eabi &&
  7z x toolchain_gnu_windows-x86_64_arm-zephyr-eabi.7z "-o$(cygpath -m "$PWD")"
```

成功后应有 `arm-zephyr-eabi/bin/arm-zephyr-eabi-gcc.exe` 和配套库目录。若目录已存在，上面的检查会阻止覆盖，先用其 GCC 的 `--version` 与 `-dumpmachine` 核对即可。此处没有 SDK 的 `cmake` 和 `sdk_version` 是正常情况，不需要新建它们。

```bash
# Windows UCRT64；独立 ARM 工具链根；解压完成后只读核验。
cd /g/zephyr_practice/arm-zephyr-eabi
./bin/arm-zephyr-eabi-gcc.exe --version
./bin/arm-zephyr-eabi-gcc.exe -dumpmachine
```

本期组件预期返回 GCC `14.3.0` 和目标 `arm-zephyr-eabi`。此时已经有可运行的编译器，但不能把这个目录当成 `ZEPHYR_SDK_INSTALL_DIR` 传入：它没有 SDK 包入口。

这条路线由 **Zephyr 源码内**的 `cmake/toolchain/cross-compile/generic.cmake` 读取以下输入：

| 输入 | 含义 |
| --- | --- |
| `ZEPHYR_TOOLCHAIN_VARIANT=cross-compile` | 主动选择独立 GNU 工具链的接入规则 |
| `CROSS_COMPILE` | 目录加程序共同前缀；末尾必须保留 `arm-zephyr-eabi-` 的横线 |
| `CROSS_COMPILE_TOOLCHAIN_PATH` | 独立根，供当前源码检查配套 Newlib/Picolibc 头文件等 C 库能力 |

安装阶段确认目录、GCC 版本与目标架构即可。P007 先完成默认 SDK 路线的首次构建；需要比较独立工具链时，再使用[独立 ARM 工具链配置实验](reference/SDK选择与构建证据.md#standalone-toolchain)，对照同一应用如何传入上述三个变量。

<a id="sdk-evidence"></a>
<a id="section-4-2-8"></a>

## 4.5 核验安装结果并进入源码依赖准备

本章用 GCC 版本、目标三元组和 SDK 文件核验安装结果；此时应用尚未配置，不要求存在 `CMakeCache.txt` 或 `compile_commands.json`。P007 生成实际构建结果后，可在[SDK 选择验证参考](reference/SDK选择与构建证据.md#sdk-evidence)读取配置记录，证明工程选中了哪套工具。

| 现象 | 先检查 | 返回位置 |
| --- | --- | --- |
| `7z` 找不到 | 对应终端的 PATH、是否安装后重开终端 | P003 |
| `.\setup.cmd` 无法执行，或双击后窗口消失 | 是否使用 PowerShell、是否在 SDK 根；在窗口中重跑以查看缺失依赖 | [4.2.3 补装 ARM](reference/用UCRT64安装Windows版Zephyr_SDK.md#install-arm) |
| 找不到 `Zephyr-sdk` 包 | 根是否含 `cmake/Zephyr-sdkConfig.cmake`，路径层级和注册记录是否有效 | 4.3 |
| 找到 SDK，缺 ARM 编译器 | Minimal 是否补齐 `gnu/arm-zephyr-eabi`，是否多套一层目录 | [4.2.3 补装](reference/用UCRT64安装Windows版Zephyr_SDK.md#install-arm)、[4.2.4 核验](reference/用UCRT64安装Windows版Zephyr_SDK.md#section-4-2-4) |
| SDK 路径仍为旧值 | 当前 shell、CMake 缓存；换路线先用新 `-B` | P010 |
| `west update` 报 `^commit: not a valid SHA1` | Windows Python 实际选择的 Git，`^{commit}` 是否变形 | [P005 故障案例](reference/west更新CMSIS时的Git修订表达式排错.md) |
| SDK 已找到，MPS2 随后缺 CMSIS | 检查当前清单指定的 CMSIS_6 是否取得并被发现 | P005—P009 |
| HC32 配置缺 HAL / 设备头 | 检查 HC32 分支的源码根和模块输入；与 SDK 安装分开判断 | P03 P003、P004 |

按主线①或②读到这里，应得到一个含 `sdk_version` 的 SDK 根、能运行的 `arm-zephyr-eabi-gcc`，以及自己选定的 SDK 发现方式。选择③的读者得到的是独立 ARM 根，使用 `cross-compile` 输入。首次阅读还没有执行完整应用配置时，缓存和编译数据库不存在是正常状态；后续在 P007 完成首次构建，再用参考页中的产物核验确认工程确实选用了这套工具。

下一章 [P005](P005_源码依赖与离线准备.md) 从已知芯片与当前架构规则确定 CMSIS-Core 需求，再按清单取得配套版本。[P03 P002 从应用到固件的工程分工](../P03_zephyr_project_architecture/P002_从应用到固件的工程分工.md) 解释官方工程的设备树、配置、驱动和实例如何连接；[P03 P005 HC32 接入](../P03_zephyr_project_architecture/P005_HC32与外部源码模块接入.md) 再取得 HC32 DDL 并接入适配模块。源码依赖不放入 SDK/gnu；SDK 安装成功也不会自动生成它们。

以后补装 SDK 已发布的其他目标工具链，先核对 SDK 的 `sdk_gnu_toolchains` 与同版发行附件；SDK 根和发现机制不变。若是外部 GNU 编译器，按对应原生 variant 的官方接口使用；如果要制作 SDK 自己未发布的架构 / 编译器发行，则属于 sdk-ng 构建和兼容验证工作，不是编辑清单或复制一个 exe 就能完成。本章到此为止，接口体系见 P009，新增板与芯片见 P03 P004。

<a id="west-git-handoff"></a>

### 4.5.1 转入 west 下载前的 Git 检查

SDK 和交叉编译器核验成功后，下一章按 Git/west 或归档路线取得模块。本节只对需要调用 Git 的路线检查工具；ZIP 路线可以跳过。若此时出现 `^commit: not a valid SHA1`，先对照原本的 `^{commit}`：这是 Git 修订表达式的字符差异，应进入 Git 调用排错。

本次记录中，Windows Python 调用 `/usr/bin/git` 更新失败；保持 Zephyr、清单和 CMSIS 提交不变，改用 `/ucrt64/bin/git` 后恢复。这个对照强烈支持跨运行时调用兼容性问题，但尚未定位花括号消失的具体层级。Bash 直接执行 `cat-file` / `rev-parse` 成功，只证明对应检查通过，不能覆盖 west 的 `update-ref` 阶段。

在 UCRT64 激活 P003 创建的 `.venv` 后，先查看 Python 实际发现的 Git：

```bash
# Windows UCRT64；实验源码根；先激活 P003 创建的 Windows Python 环境。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
type -a git
python -c "import sys, shutil; print(sys.executable); print(shutil.which('git'))"
git --version
```

优先选择 `/ucrt64/bin/git`，已安装的 Git for Windows 也可使用；若输出仍在 `usr/bin`，先停止下载，按 [P003 的 Git 入口检查](P003_主机工具与Python环境_UCRT64.md#section-3-1-1) 修正。MSYS2 官方区分了 [Windows 原生与 MSYS2 两种 Git](https://www.msys2.org/docs/git/)。完整报错、对照证据、恢复命令及结果判断见 [Git/Python 兼容排错参考](reference/west更新CMSIS时的Git修订表达式排错.md)。无需因此重装 SDK 或修改清单。

---

上一章　[第 3 章 · 在 UCRT64 中固定主机工具和 Python 环境](P003_主机工具与Python环境_UCRT64.md)　·　下一章　[第 5 章 · 按清单准备源码依赖](P005_源码依赖与离线准备.md)
