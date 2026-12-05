---
id: learning.zephyr-project-notes.readme
title: Zephyr 项目实验补充
kind: reference
status: evolving
domains: [zephyr, documentation]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# Zephyr 项目实验补充

这里保留编写教材时针对本工程补充的实验环境说明。各节链接可对照 Zephyr 官方原文。文中记录的实验结果与版本以当节所列环境为准。

- [Zephyr 入门指南](https://docs.zephyrproject.org/latest/develop/getting_started/index.html)
- [Zephyr 官方文档目录](https://docs.zephyrproject.org/latest/index.html)
- [仓库自有工程准备教程](../P02_zephyr_make_project/大纲.md)

## 分出的项目说明

### P001_应用开发 · 补充 1

[对应官方原文](https://docs.zephyrproject.org/latest/develop/application/index.html)

> 译注：上述路径是官方示例布局。本文保存在文档仓库，实际从零实验仍在实验工程中进行。已有工作区无需重新初始化；只有选择“新建独立工作区”路线时才执行对应 `west init`。以下构建命令依赖已经准备好的主机工具、Python 环境、Zephyr 模块和目标工具链；本次翻译没有执行这些操作。

### P001_应用开发 · 补充 2

[对应官方原文](https://docs.zephyrproject.org/latest/develop/application/index.html)

> 译注：这是官方描述的协作模式，不代表本次要替换项目清单、发布仓库或执行推送。这里修改的是示例新建的清单仓库；本项目上游 `west.yml` 和现有工作区不因此改动。

### P003_入门之后 · 补充 3

[对应官方原文](https://docs.zephyrproject.org/latest/develop/beyond-GSG.html)

> 译注：本章承接官方 `zephyrproject` 示例，默认已经取得源码、工具并激活虚拟环境。下面的更新、别名和模拟运行是不同用途的分支，不应连续粘贴执行。既有实验工程的日常操作仍按[工程准备教程](../P02_zephyr_make_project/大纲.md)进行。

### P003_入门之后 · 补充 4

[对应官方原文](https://docs.zephyrproject.org/latest/develop/beyond-GSG.html)

> 译注：这是官方工作区的更新说明，不是本项目文档仓库与实验工程之间的同步方案。若 Git 报告冲突或本地修改问题，先处理该问题，不要继续执行后续步骤来掩盖失败。

### P002_入门指南 · 补充 5

[对应官方原文](https://docs.zephyrproject.org/latest/develop/getting_started/index.html)

> 译注——如何使用本章：以下是 **官方独立工作区示例** 的完整翻译，保留原文的系统、终端和 `zephyrproject` 路径。若你正在沿本项目现有教程实验，应从[工程准备大纲](../P02_zephyr_make_project/大纲.md)复用已建立的实验源码根目录和环境，不要在文档仓库运行下面的 `west init`，也不要把两套目录中的命令交叉拼接。已有 `.west` 工作区时不要重复初始化或删除它。

### P002_入门指南 · 补充 6

[对应官方原文](https://docs.zephyrproject.org/latest/develop/getting_started/index.html)

> 译注：工具安装改变的是主机环境。下一步重新打开终端，才能使用更新后的环境变量。这里保留官方 PowerShell/cmd 分支，并未将其改造成现有 UCRT64 教程。

### P002_入门指南 · 补充 7

[对应官方原文](https://docs.zephyrproject.org/latest/develop/getting_started/index.html)

> 译注：原文使用 `HOMEPATH`，该值不一定含盘符。在其他盘符打开终端时，先核对所在位置；明确选择既有实验路线的读者，应使用既有工程教程中的路径和复用步骤，不照抄此独立工作区示例。

### P002_入门指南 · 补充 8

[对应官方原文](https://docs.zephyrproject.org/latest/develop/getting_started/index.html)

> 译注：本节介绍官方工具自动安装路线，不是在辨别完整 SDK、Minimal SDK 与独立工具链归档。需要手动选包或复用已有 SDK 时，使用[既有 SDK 教程](../P02_zephyr_make_project/P004_SDK准备与编译器选型.md)中的分支；本次翻译没有执行安装。

### P002_入门指南 · 补充 9

[对应官方原文](https://docs.zephyrproject.org/latest/develop/getting_started/index.html)

> 译注：动画用于展示预期现象，本译文没有把它作为本项目的实板验证证据。

### P008_Rust语言支持 · 补充 10

[对应官方原文](https://docs.zephyrproject.org/latest/develop/languages/rust/index.html)

> 译注：上面两个模块源码链接保留官方文档给出的固定提交号；实际工作区通过 west 取得哪个修订，应以当前清单为准。此页不声称本项目 HC32 目标已经支持 Rust，也未安装 Rust 工具链。

### P002_ZephyrSDK · 补充 11

[对应官方原文](https://docs.zephyrproject.org/latest/develop/toolchains/zephyr_sdk.html)

> 译注：下面保留官方独立安装示例及其终端。当前项目已有 SDK 时应先复用，不要为了阅读翻译重复下载；本次翻译也没有执行这些安装或卸载动作。Windows 示例的 `%HOMEPATH%` 是原文写法，不是要求将本项目文档放到系统盘。

### P002_基本概念 · 补充 12

[对应官方原文](https://docs.zephyrproject.org/latest/develop/west/basics.html)

> 译注：这是官方示例布局，目录由初始化和更新过程产生。已使用实验工程的读者以实际 `.west/config` 为准，不要求把工程重命名成 `zephyrproject`。

### P007_构建烧录与调试 · 补充 13

[对应官方原文](https://docs.zephyrproject.org/latest/develop/west/build-flash-debug.html)

> 译注：以下命令以已有 Zephyr 工作区、所需模块和工具链为前提。构建操作在应用目录、源码根或明确指定的构建目录进行；烧录还要求目标板和对应主机工具可用。示例中的 `reel_board`、`qemu_x86`、J-Link 和 Renode 不代表本项目 HC32 板已支持这些组合。普通命令可在项目约定的 UCRT64 Bash 中执行；路径应替换为实验工程的实际路径。本章没有实际执行构建或硬件操作。

### P001_安装west · 补充 14

[对应官方原文](https://docs.zephyrproject.org/latest/develop/west/install.html)

> 译注：官方入门主线使用 Python 虚拟环境。已经在已有实验环境中安装 west 的读者先复用；在虚拟环境内不要额外添加 `--user`。这里保留的是该安装页的通用命令，并不是要求覆盖已经验证的工具版本。`-U` 表示升级已有软件包，执行前应考虑当前项目版本约束。

### P005_故障排查 · 补充 15

[对应官方原文](https://docs.zephyrproject.org/latest/develop/west/troubleshooting.html)

> 译注：本节是针对旧版 west 的特定历史故障的原文恢复方案，**不适用于当前项目的一般初始化错误**。本项目明确要求复用已存在的工作区，不能为了绕过“already initialized”删除 `.west`。应先核对实际 west 版本、工作区位置与配置，保留现有数据；本轮没有执行上述移除或初始化操作。

### P004_工作区 · 补充 16

[对应官方原文](https://docs.zephyrproject.org/latest/develop/west/workspaces.html)

> 译注：“不会失败”应放在当前分支处理策略的语境中理解，不能据此断言网络获取、磁盘读写等其他步骤不会失败。这里是上游工作流译文，不授权改写本项目已发布历史；本项目仍遵守自身 Git 约定。

### P004_LED闪烁示例 · 补充 17

[对应官方原文](https://docs.zephyrproject.org/latest/samples/basic/blinky/README.html)

> 译注：这里翻译的是原文对行为的描述，不是本次运行结果。构建失败时不要继续烧录；也不要把 reel_board 的配置当作 HC32 开发板配置。已有实验环境在该实验源码根目录操作，不切回文档仓库。
