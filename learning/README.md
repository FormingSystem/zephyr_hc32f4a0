---
id: learning.readme
title: 学习中心
kind: reference
status: maintained
domains: [documentation]
---

<!-- SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# 学习中心

本目录维护原创教材和可复现实验。查上游接口、板卡支持与版本说明，可直接访问 [Zephyr 官方文档](https://docs.zephyrproject.org/latest/index.html)。历史实验的环境补充见[项目实验说明](zephyr_project_notes/README.md)。 教材引用具体实现时，点击文件名即可查看本仓根 `zephyr/` 下的源码。使用 west 同级目录布局时，先按[本地源码阅读入口](../doc/source-baseline.md#reading-source-links)接到已有检出。

这里提供从零准备 Zephyr 环境、理解构建工具并逐步开展实验的 Markdown 笔记、PPT 和配套材料。Windows 主线使用读者自行选择的实验源码根目录；命令执行位置以各章说明为准，不要求固定盘符或作者目录。源码下载、依赖安装、编译、调试及后续移植都围绕这份源码展开。实验会逐步加入 HC32 板级支持、厂商模块、构建与调试工具和文档，最终形成能够独立开发和维护的完整工程。每个文件或工具都在对应实验中创建并解释，不要求起步时已经具备最终目录。

学习主线按“先认识 MCU 硬件，再学习 Zephyr 工程”组织：

| 现在要解决什么问题 | 从哪里读起 | 读到什么结果 |
| --- | --- | --- |
| 程序怎样在 MCU 上运行？ | [P01 计算机组成与 MCU 架构](P01_computer_architecture/大纲.md) | 从一次按键输入走到寄存器、存储、编译链接、中断和 H743 启动。 |
| 怎样用已有的应用和板生成固件？ | [P02 Zephyr 工程准备与构建](P02_zephyr_make_project/大纲.md) | 准备源码和工具，为 `mps2/an386` 构建 `hello_world`，再从输出目录核对选择。 |
| 怎样组织自己的应用和硬件支持？ | [P03 Zephyr 工程架构](P03_zephyr_project_architecture/大纲.md) | 确定应用、板、SoC 文件的归属与读取工具，在下游建工程或按树内布局准备贡献。 |

P01 至 P03 是学习主线编号。P01 下的 P001—P019 是独立专题目录。P02、P03 各自从 P001 编章。刚接触芯片架构的读者可以从 [P01 的按键与指示灯](P01_computer_architecture/P001_input_output/P001_电平怎样变成一次按键操作.md)开始。能构建固件，正在判断某个文件该放在哪里、由谁读取时，可直接从 [P03 的工程分工](P03_zephyr_project_architecture/P001_从应用到固件的工程分工.md)开始。

首次学习 Zephyr，可从 P02 专题的 [P001 认识 Zephyr 与技术选型](P02_zephyr_make_project/P001_认识Zephyr与技术选型.md)进入，再按[专题大纲](P02_zephyr_make_project/大纲.md)准备环境与源码，再对照实际文件理解工程。环境材料统一目录，文件名后缀区分 [Windows](P02_zephyr_make_project/环境与依赖导航.md)与 [Linux](P02_zephyr_make_project/P002_环境安装与源码准备_Linux.md)，安装依据见[官方工具来源](P02_zephyr_make_project/主机工具与官方安装来源.md)。Linux 教程使用 **Ubuntu 22.04 LTS**，按正文补齐工具版本并采用独立的官方工作区示例，不能照搬 Windows 盘符、UCRT64 路径或 venv 布局。

默认使用 UCRT64 Bash，保持 Linux 命令习惯。只有 Zephyr 官方明确采用 PowerShell 的 Windows 下载/安装步骤，以及 setup.cmd 等 Windows 专用脚本和其 Windows 管理操作，才切换到 PowerShell。普通下载、摘要校验、解压、版本检查、Python/venv 与 CMake 工程操作仍用 UCRT64，不能仅因调用 Windows 可执行程序就整段改成 PowerShell。Ubuntu 22.04 使用原生 Linux Bash。每段标明终端和目录，切换时重新进入目录，临时变量不互相继承。

## 怎样使用正文、PPT 和视频

第一次学习时按 Markdown 的章节导航阅读，在正文指定位置完成实验并检查结果。PPT 用于配合视频讲清关键关系、复习阶段与典型操作；安装分支、完整命令、输出解释和排错细节以 Markdown 为完整入口。没有配套 PPT 的专题仍可按正文独立学习，不用等待演示材料。

```mermaid
flowchart LR
    A["读 MD<br/>理解前提"] --> B["按正文操作<br/>核对结果"]
    B --> C["看 PPT 和视频<br/>复盘重点"]
    C --> D["回到正文<br/>查细节与排错"]
```

文件统一三位编号，配套 Markdown/PPT 同编号同题名；平台差异使用文件名后缀。章节内的导航对应实验阶段，目录中不另分 Windows/Linux 文件夹。维护规则见[资料编写约定](资料编写约定.md)。

## 从哪里开始

第一次阅读可沿各专题大纲顺序进行。遇到终端分支或完整移植实验，从正文进入对应操作页，核对结果后按页末链接回到主线。各专题的 `labs/` 保留实验材料，供复制和对照。

面向已有 C/C++ 和嵌入式开发经验、尚未系统使用 Python 环境隔离与 west 的读者。“从零”针对专题知识，不要求重学编程语法。先核对[实验准备](P000_实验准备.md)，然后根据任务选择：

### 准备主机并生成第一份固件

| 你遇到的问题 | 阅读路线 | 完成标志 |
| --- | --- | --- |
| Zephyr 是什么，是否值得用于自己的产品 | [P001 认识 Zephyr 与技术选型](P02_zephyr_make_project/P001_认识Zephyr与技术选型.md) | 能说明期望收益、适配成本与需要验证的产品条件 |
| Windows 上怎样安装终端、国内换源并下载源码 | [Zephyr 下载与工程准备](P02_zephyr_make_project/大纲.md) | 工具可用、源码取得成功，能区分源码快照与 Git 历史 |
| 源码下载后，怎样选 SDK 包并安装构建依赖 | [下载 SDK 与安装依赖包](P02_zephyr_make_project/环境与依赖导航.md) | 主机工具与 Python/venv、SDK、CMSIS/HAL 按依据取得并逐项核验 |
| 从已知芯片确定 CMSIS | [P005 CMSIS 选择与下载](P02_zephyr_make_project/P005_源码依赖与离线准备.md) | 查询当前 SoC/架构接入，再按清单取得配套修订 |
| CMake 怎样描述和构建一个程序 | [P007 原生 CMake](P02_zephyr_make_project/P007_原生CMake与目标模型.md) → [P008 Zephyr 应用](P02_zephyr_make_project/P008_选择应用与硬件目标并构建.md) | 先理解 target、配置/生成和后端，再完成官方应用的首次构建 |
| west 怎样管理工作区，又怎样与 CMake 配合 | [P009 west 零基础与 Zephyr 构建](P02_zephyr_make_project/P009_west工作区与构建入口.md) | 分清核心命令与 Zephyr 扩展，展开 west build 的调用和参数传递 |
| Zephyr 怎样发现 SDK、模块并保存配置 | [P011 输入与依赖发现](P02_zephyr_make_project/P011_Zephyr的CMake输入与依赖发现.md) → [P012 从构建目录读懂一次构建](P02_zephyr_make_project/P012_CMake缓存与构建排错.md) | 沿输入、读取者和产物理解接口，按失败阶段定位问题 |

### 组织工程、移植硬件与驱动

| 你遇到的问题 | 阅读路线 | 完成标志 |
| --- | --- | --- |
| 怎样在独立下游仓库或 Zephyr 树内建立应用 | [P03 树外下游与树内贡献工程](P03_zephyr_project_architecture/P005_树外下游与树内贡献工程.md) | 用同一个应用确认所选 Zephyr、板目标和编译源码的实际路径 |
| 应用与芯片配置怎样接上驱动 | [P010 工程组织与驱动模型](P02_zephyr_make_project/P010_工程分层与驱动模型.md) | 用 MPS2 追踪 DTS、Kconfig、CMake、设备实例与寄存器操作 |
| 怎样确认芯片型号及 CMSIS/HAL 下载依据 | [型号与依赖选择](P02_zephyr_make_project/环境与依赖导航.md#chip-selection) | 丝印/BOM/手册对应 board/SoC，区分官方清单依赖与新增移植依赖 |
| 环境准备之后，怎样编译并新增开发板 | [编译示例与新增开发板](P02_zephyr_make_project/P015_新增开发板与芯片支持.md) | 先认识并编译官方 MPS2，再逐文件新增 AN386 练习板、逐层接入 UYUP HC32 并核验 |
| 为什么引入 HC32 DDL，怎样加入工程 | [P014 HC32 与外部源码模块](P02_zephyr_make_project/P014_HC32与外部源码模块接入.md) | 厂商库与适配层分工、下载、模块发现及自建组件实验 |
| 怎样选芯片、适配 PCB 接线并验证 | [板级配置大纲](board/大纲.md) | 找到 Kconfig/DTS 输入，区分编译、模拟与实板证据 |

### 配置开发工具与调试环境

| 你遇到的问题 | 阅读路线 | 完成标志 |
| --- | --- | --- |
| 不同项目需要不同 Python 包版本 | [venv 大纲](python/venv/大纲.md) | 两个环境同时运行不同版本，第三个环境可重建 |
| 多个代码仓库必须使用配套版本 | [west 大纲](west/大纲.md) | 自建多仓库清单并写一个可运行的新命令 |
| 新增 C 文件或可复用模块怎样参与编译 | [CMake 大纲](cmake/大纲.md) | 定位漏实现链接错误，验证模块开关 |
| VS Code 怎样构建、打断点和单步 | [编辑器与调试大纲](vscode/大纲.md) | 用 GDB 观察变量变化，理解实板调试链路 |
| 用 Zephyr View 应当打开哪个目录 | [Zephyr View 工程识别](../doc/zephyr-view.md) | 看到三个下游应用，选中 HC32 板并核对其 DTS |
| 已有实验环境怎样接入 Zephyr IDE 插件 | [Zephyr IDE 手把手教程](zephyr_vscode/README.md) | 复用 SDK/venv、添加应用与 Build、构建并配置源码浏览 |

west 安装承接 venv 前两章的环境与 pip 知识；已经掌握这些方法的读者可直接读 west。
CMake 主机实验先于 VS Code 单步；板级 P001、P002、P003 依次学习，P003 的模块运行实验还承接 CMake P002 中已讲过的源码。Zephyr 模块与板级实验先完成准备章中的项目工具准备。
先完成原生 `mps2/an386` 编译，确认工具、源码和模块能配合，再开展 HC32 移植。板级 P001/P002 属于移植完成后的配置练习，进入条件写在章节开头；原生源码下载成功不等于已经具备 HC32 支持。

## 文件放在哪里

```text
learning/
  P01_computer_architecture/  计算机组成、H743 架构、中断、汇编与启动实验
  P02_zephyr_make_project/  Windows/Linux 环境、共用实验、截图和演示文稿源码
  P03_zephyr_project_architecture/  工程文件分工、硬件移植、树外开发与树内贡献
  download_zephyr/      下载方案参考草稿，版本与命令待进一步核验
  python/venv/          教程、大纲、labs 实验源码
  west/                教程、大纲、labs 实验源码
  cmake/               源文件、普通库与 Zephyr 模块实验
  vscode/              主机调试工作区与 GDB 命令文件
  zephyr_vscode/       IDE for Zephyr 接入已有工程的图解教程、配置参考与命令附件
  board/               Kconfig、设备树、Twister/QEMU 教程与配置片段
  requirements-tools.txt  已验证的工具直接依赖版本
  check_labs.py        自动验收主线及关键失败场景
```

配套材料按[实验准备](P000_实验准备.md)放入实验源码目录下的 `learning/`。练习副本与运行证据放在 实验源码根目录下的 `build/learning-tools/`；SDK 保存在源码外的工具目录。资料保存位置不决定实验命令的执行位置。

新主题使用英文目录名，正文用 `P001_中文主题.md`，大纲说明先后顺序；可执行源文件放到主题的 `labs/`。需要分析特定版本的第三方源码时，再创建该主题的 `source_reading/`，注明版本、出处和修改边界。不要把实验产物、环境目录、个人凭据混进学习资料。

每个实验至少给出：目的、前提、当前位置、命令、预期输出、失败原因、修改挑战和清理范围。脚本辅助建立重复数据，关键工具命令仍由读者亲手执行。

当前工具路线的准备章及 venv、west、CMake、VS Code、板级配置正文均已按逐步教学方式整理：操作块标出位置，代码与配置配有注释，路线图帮助接回当前步骤。实际实验结果区分主机检查、编译、模拟和实板；已写明的图形操作或实板流程不自动表示维护者已经实测。
