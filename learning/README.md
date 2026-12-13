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

同一行 C 代码，从谁来编译、在哪颗芯片上执行，到从哪个串口输出，可以沿这五个专题一路追下去。

## 五个专题

### P01　计算机组成与 MCU 架构

从按键电平进入 CPU、寄存器和总线，再用 STM32H743 的中断、启动代码和镜像解释程序怎样运行。初读从[一次按键操作](P01_computer_architecture/P001_input_output/P001_电平怎样变成一次按键操作.md)开始。[P01 全部 19 个专题](P01_computer_architecture/大纲.md)

### P02　Zephyr 工程准备与构建

用官方样例 `hello_world` 为 `mps2/an386` 生成第一份固件。还在选型时，先读[为什么采用 Zephyr](P02_zephyr_make_project/P001_认识Zephyr与技术选型.md)；环境已经就绪，就从[选定应用和板目标](P02_zephyr_make_project/P007_选择应用与硬件目标并构建.md)开始，到构建目录核对实际编译了哪些文件，最后读懂固件镜像怎样启动。[P02 章节与终端入口](P02_zephyr_make_project/大纲.md)

### P03　Zephyr 的 CMake 构建机制与工程架构

从[应用入口](P03_zephyr_project_architecture/P002_从应用到固件的工程分工.md#cmake-entry)找到 `app` 在哪里创建。再看如何[加入模块](P03_zephyr_project_architecture/P003_自定义源码模块与配置开关.md)、登记文件、链接库、选择驱动，最后从编译命令核对目标属性。[P03 正文与工程案例](P03_zephyr_project_architecture/大纲.md)

### P04　Kconfig 的定义、求值与输出

从配置请求和条件编译，到组织定义树、选择组与默认值，最后用 QEMU 和 traceconfig 核对取值来源。[P04 正文与实验](P04_kconfig/大纲.md)

### P05　west 工作区、项目清单与命令扩展

从工作区和 YAML 清单追到 Python 对象、Git 检出与构建命令，再用团队工程验证版本重建和自定义检查。[P05 正文与实验](P05_west_workspace/大纲.md)

掌握三套机制后，回到 [HC32 外部源码接入](P03_zephyr_project_architecture/P008_HC32与外部源码模块接入.md)和[下游交付](P03_zephyr_project_architecture/P013_树外下游与树内贡献工程.md)，检查同一套工程的来源、配置和编译证据。

## 从哪里开始

下面按手头的任务选章。动手前核对[实验准备](P000_实验准备.md)。正文给出要解释的问题，独立实验页列出操作和判据，`labs/` 保存可取用的源码与配置。

### 准备主机并生成第一份固件

| 你遇到的问题 | 阅读路线 | 完成标志 |
| --- | --- | --- |
| Zephyr 是什么，是否值得用于自己的产品 | [P001 认识 Zephyr 与技术选型](P02_zephyr_make_project/P001_认识Zephyr与技术选型.md) | 能说明期望收益、适配成本与需要验证的产品条件 |
| Windows 上怎样安装终端、国内换源并下载源码 | [Zephyr 下载与工程准备](P02_zephyr_make_project/大纲.md) | 工具可用、源码取得成功，能区分源码快照与 Git 历史 |
| 源码下载后，怎样选 SDK 包并安装构建依赖 | [下载 SDK 与安装依赖包](P02_zephyr_make_project/环境与依赖导航.md) | 主机工具与 Python/venv、SDK、CMSIS/HAL 按依据取得并逐项核验 |
| 从已知芯片确定 CMSIS | [P005 CMSIS 选择与下载](P02_zephyr_make_project/P005_源码依赖与离线准备.md) | 查询当前 SoC/架构接入，再按清单取得配套修订 |
| CMake 怎样描述和构建一个程序 | [P006 原生 CMake](P02_zephyr_make_project/P006_原生CMake与目标模型.md) → [P007 Zephyr 应用](P02_zephyr_make_project/P007_选择应用与硬件目标并构建.md) | 先理解 target、配置/生成和后端，再完成官方应用的首次构建 |
| west 怎样管理工作区，又怎样与 CMake 配合 | [P008 west 零基础与 Zephyr 构建](P02_zephyr_make_project/P008_west工作区与构建入口.md) | 分清核心命令与 Zephyr 扩展，展开 west build 的调用和参数传递 |
| Zephyr 怎样发现 SDK、模块并保存配置 | [P009 输入与依赖发现](P02_zephyr_make_project/P009_Zephyr的CMake输入与依赖发现.md) → [P010 从构建目录读懂一次构建](P02_zephyr_make_project/P010_CMake缓存与构建排错.md) | 沿输入、读取者和产物理解接口，按失败阶段定位问题 |

### 组织工程、移植硬件与驱动

| 你遇到的问题 | 阅读路线 | 完成标志 |
| --- | --- | --- |
| 怎样在独立下游仓库或 Zephyr 树内建立应用 | [P03 树外下游与树内贡献工程](P03_zephyr_project_architecture/P013_树外下游与树内贡献工程.md) | 用同一个应用确认所选 Zephyr、板目标和编译源码的实际路径 |
| 应用与芯片配置怎样接上驱动 | [P03 · 从配置产物追到驱动实例](P03_zephyr_project_architecture/P011_从配置产物追到驱动实例.md) | 用 MPS2 追踪 DTS、Kconfig、CMake、设备实例与寄存器操作 |
| 怎样确认芯片型号及 CMSIS/HAL 下载依据 | [型号与依赖选择](P02_zephyr_make_project/环境与依赖导航.md#chip-selection) | 丝印/BOM/手册对应 board/SoC，区分官方清单依赖与新增移植依赖 |
| 同一个应用换板后，怎样确认编的是哪块板 | [P03 · 核验不同板目标](P03_zephyr_project_architecture/P012_用同一应用核验不同板目标.md) | 比较构建缓存、最终设备树和固件 |
| 怎样为已支持的 SoC 新增一块板 | [P03 · 创建树外练习板](P03_zephyr_project_architecture/labs/practice-mps2-board.md) | 从板名登记到用同一个应用生成 ELF |
| 为什么引入 HC32 DDL，怎样加入工程 | [P03 P008 HC32 与外部源码模块](P03_zephyr_project_architecture/P008_HC32与外部源码模块接入.md) | 厂商库与适配层分工、下载、模块发现及自建组件实验 |
| 怎样选芯片、适配 PCB 接线并验证 | [板级配置大纲](board/大纲.md) | 找到 Kconfig/DTS 输入，区分编译、模拟与实板证据 |

### 配置开发工具与调试环境

| 你遇到的问题 | 阅读路线 | 完成标志 |
| --- | --- | --- |
| 不同项目需要不同 Python 包版本 | [venv 大纲](python/venv/大纲.md) | 两个环境同时运行不同版本，第三个环境可重建 |
| 多个代码仓库必须使用配套版本 | [P05 正文](P05_west_workspace/大纲.md) | 自建多仓库清单并写一个可运行的新命令 |
| 新增 C 文件或可复用模块怎样参与编译 | [P03 正文](P03_zephyr_project_architecture/大纲.md) · [主机程序与静态库](P03_zephyr_project_architecture/labs/cmake/主机程序与静态库.md) · [按配置编译模块](P03_zephyr_project_architecture/labs/cmake/按配置编译模块.md) | 定位漏实现链接错误，验证模块开关 |
| VS Code 怎样构建、打断点和单步 | [编辑器与调试大纲](vscode/大纲.md) | 用 GDB 观察变量变化，理解实板调试链路 |
| 用 Zephyr View 应当打开哪个目录 | [Zephyr View 工程识别](../doc/zephyr-view.md) | 看到三个下游应用，选中 HC32 板并核对其 DTS |
| 已有实验环境怎样接入 Zephyr IDE 插件 | [Zephyr IDE 手把手教程](zephyr_vscode/README.md) | 复用 SDK/venv、添加应用与 Build、构建并配置源码浏览 |

### 选择实验环境

**Windows** 可按[环境与依赖导航](P02_zephyr_make_project/环境与依赖导航.md)选择 UCRT64 或 PowerShell。UCRT64 路线在 Bash 中使用 Windows 原生工具，遇到 `setup.cmd` 等专用步骤时依正文切换终端。更换窗口后，按所在小节重新进入目录并设置临时变量。

**Linux** 使用 [Ubuntu 22.04 的准备步骤](P02_zephyr_make_project/P002_环境安装与源码准备_Linux.md)，配套 Linux Bash、Linux SDK 和自己的虚拟环境。SDK 和编译缓存按平台分别准备。[主机工具的官方安装来源](P02_zephyr_make_project/主机工具与官方安装来源.md)

west 的安装示例承接 venv 的环境与 pip 知识；VS Code 的单步调试承接原生 CMake 实验。先完成已支持的 `mps2/an386` 构建，再移植 HC32；板级配置和模块运行实验的具体前提列在各章开头。

## 怎样使用正文、PPT 和视频

Markdown 按三个专题各自的章节组织，给出完整操作、输出解释和故障定位。配套 PPT 和视频适合在实验后复盘图中关系。历史环境补充见[项目实验说明](zephyr_project_notes/README.md)，正文、实验与演示材料的编写约定见[资料编写约定](资料编写约定.md)。

## 文件放在哪里

```text
learning/
  P01_computer_architecture/  计算机组成、H743 架构、中断、汇编与启动实验
  P02_zephyr_make_project/  Windows/Linux 环境、CMake/west 构建、镜像与演示文稿资产
  P03_zephyr_project_architecture/  工程布局与分工、模块与厂商库接入、板/SoC 移植、驱动实例与交付
  P04_kconfig/          符号定义、依赖、配置片段和开关实验
  P05_west_workspace/   工作区、清单、导入、版本固定与命令扩展
  download_zephyr/      下载方案参考草稿，版本与命令待进一步核验
  python/venv/          教程、大纲、labs 实验源码
  vscode/              主机调试工作区与 GDB 命令文件
  zephyr_vscode/       IDE for Zephyr 接入已有工程的图解教程、配置参考与命令附件
  board/               Kconfig、设备树、Twister/QEMU 教程与配置片段
  requirements-tools.txt  已验证的工具直接依赖版本
  check_labs.py        自动验收主线及关键失败场景
```

源码、SDK 和输出目录分别放置。按[实验准备](P000_实验准备.md)把所需材料放到实验源码目录的 `learning/`，在正文指定的工作目录运行命令。P05 的独立工作区在既有 west 工作区外建立。其他构建练习遵循各章的目录说明，通用练习副本与输出写入实验源码根的 `build/learning-tools/`，SDK 安装在源码以外。主机检查、编译、模拟和实板运行各有自己的验证结果。
