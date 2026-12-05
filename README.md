<!--
SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors
SPDX-License-Identifier: Apache-2.0
-->

# zephyr_hc32f4a0

本仓库维护 HC32F4A0 的板卡、SoC、驱动、应用及中文教材。新建工作区时，west 按根清单克隆下游仓库并取得指定修订的 Zephyr、CMSIS_6 和华大 HAL。各仓库有自己的 Git 历史。依赖修订见 [west 清单](hc32/west.yml)，离线包的版本、放置位置与核验步骤见[工作区与离线获取](project-docs/source-baseline.md)。

```text
workspace/
├── .west/                 west 工作区配置
├── hc32-downstream/       本仓库，含 west.yml、hc32/、apps/、learning/
├── zephyr/                Zephyr 官方源码，解压包时这一层直接可见 VERSION
└── modules/hal/           cmsis_6/ 和 xhsc/ 两个依赖
```

```sh
west init -m https://github.com/FormingSystem/zephyr_hc32f4a0 workspace
cd workspace
west update
west build -b uyup_rpi_a/hc32f4a0pitb hc32-downstream/apps/bringup
```

这组命令需要已安装 west、Zephyr Python 依赖和交叉工具链。已在本仓根目录放置 `zephyr/VERSION`、`modules/hal/` 的旧工作区，可以沿用原下载位置，具体步骤见[源码基线](project-docs/source-baseline.md)。自有代码集中在下游，整站官方文档从 [Zephyr 文档站](https://docs.zephyrproject.org/latest/index.html)查阅。

当前已实现 HC32 SoC、板级设备树、GPIO、轮询 USART1 与 USBFS CDC ACM，默认构建目标为
`uyup_rpi_a/hc32f4a0pitb`。实装晶振仍为 12 MHz，当前板级使用 PLLH 生成 48 MHz 系统及 USB 时钟；
12 MHz 直驱是早期 GPIO/UART 教学阶段。USB1 日志构建和 COM 使用见 [USB 控制台示例](apps/usb_console/README.md)；`printf` / `scanf` 交互见 [USB 标准输入输出示例](apps/usb_stdio/README.md)。
板卡事实与已确认能力见 [硬件依据](project-docs/hardware.md)；编译、模拟和实板验证的范围在对应变更的 Git 提交正文中分别说明。

## 阅读文档与使用移植参照

从零实验先读[学习中心](learning/README.md)和[实验准备](learning/P000_实验准备.md)。以下入口介绍保留的移植实现与环境资料，供维护和故障对照使用。

了解这份参照工程时，先读[从哪里开始学习](project-docs/learning/开始学习.md)，按阅读顺序完成第一次软件实验。

第一次接触本工程，可以先按[四篇入门介绍](project-docs/README.md)的顺序认识工程、运行过程、构建和芯片移植。
随后沿[Zephyr 学习与实验路线](project-docs/learning/README.md)逐篇深入；完整蓝图规划了 14 组、88 个专题，
分别说明前置知识、实验目标与平台条件。第一组 T01—T06 已完成正文与相应实验，
从[版本与证据](project-docs/learning/evidence/README.md)开始，按[学习路线](project-docs/learning/README.md)选择实验。

Zephyr View 的打开目录、应用发现和核验步骤见 [Zephyr View 工程识别](project-docs/zephyr-view.md)。项目自带的 [VS Code 工作区](zephyr_hc32f4a0.code-workspace)另提供本仓库的工程任务。

Python 环境隔离与 west 的专题入门、常用命令及本地实验见 [工具学习中心](learning/README.md)，
主线采用 UCRT64 Bash。项目自身的用法分别见 [Python 环境](project-docs/python/venv/README.md)
和 [west 的项目边界](project-docs/west/README.md)。

学习主线先从 [P01 计算机组成与 MCU 架构](learning/P01_computer_architecture/大纲.md)认识数字电路、CPU、存储、H743 外设、中断、汇编与芯片启动，再进入 P02 Zephyr 工程准备与构建。已有硬件基础的读者可从 P02 的[认识 Zephyr 与技术选型](learning/P02_zephyr_make_project/P001_认识Zephyr与技术选型.md)开始，再按[工程准备与构建大纲](learning/P02_zephyr_make_project/大纲.md)准备环境与源码、理解工程组成并完成构建。

新机器先按[下载与安装说明](project-docs/environment.md)取得本工程、安装主机工具和 SDK，再建立根目录 `.venv`。
Windows 读者可在工程根运行 `setup-windows.cmd`，选择中英文、安装目录与镜像后自动准备工具；
教学前的完整 MSYS2 备份、教学后恢复及环境变量回退见[Windows 一键环境](project-docs/windows-bootstrap.md)。
已有开发环境时，在仓库根目录的 UCRT64 Bash 执行：

```bash
source .venv/Scripts/activate
python scripts/configure_west.py
python scripts/project_env.py doctor
python scripts/project_env.py check
python scripts/project_env.py build
```

构建脚本使用工作区中的 Zephyr 和两个模块。离线环境可按源码基线文档准备相同的目录。
HC32 固件输出到 `build/bringup/zephyr/`，编译数据库为 `build/bringup/compile_commands.json`。
QEMU 软件回归使用独立目标：

```bash
python scripts/project_env.py test
```

该测试运行 `mps2/an386`，用于软件回归；HC32 实板下载和运行另行验证。

west 读取[根清单](west.yml)并导入[锁定清单](hc32/west.yml)，详细配置见[项目 west](project-docs/west/README.md)。
新 GitHub 仓库给别人克隆时，提交源码、依赖说明和初始化脚本，由对方安装工具，见[发布与重建](project-docs/distribution.md)。
要判断新文件该交给哪一个工具、如何独立维护应用或向 Zephyr 提交树内样例，可读 [P03 工程架构](learning/P03_zephyr_project_architecture/大纲.md)。
完整日常命令、调试与板卡操作见 [开发文档](project-docs/development.md)。

## 目录

| 位置 | 内容 |
| --- | --- |
| 工作区的 `zephyr/`、`modules/hal/` | 三个独立的上游项目，由清单管理 |
| `hc32/hardware/soc/xhsc/hc32f4a0/` | HC32 启动、12 MHz 晶振时钟、ICG 布局与 DDL 集成 |
| `hc32/hardware/boards/uyup/`、`hc32/hardware/dts/` | UYUP 板卡、HC32 SoC 及存储/引脚描述 |
| `hc32/drivers/` | 本工程的 GPIO、USART、HWINFO 和 USB 控制器适配 |
| `apps/bringup/` | 控制台与 GPIO 心跳示例 |
| `samples/learning/`、`tests/learning/` | 编译观察、对象边界与断言等课程实验 |
| [`scripts/learning/`](scripts/learning/README.md) | 学习应用构建、模拟运行与证据记录入口 |
| `debug/` | 10 MHz SWD 配置、SRAM 地址修正及离线检查 |
| `scripts/`、`tests/tooling/` | 环境入口、工程命令和工具回归 |
| [`project-docs/`](project-docs/README.md) | 工程介绍、移植记录和 Zephyr 学习资料 |
| [`learning/`](learning/README.md) | 环境工具知识、构建调试与板级配置的可运行实验 |
| `governance/` | Git 协作框架 |
| `patches/zephyr/` | 旧版 DWC2 补丁供维护时对照，当前应用可直接使用清单锁定的官方源码 |

本机 SDK、虚拟环境、`.local/` 和 `build/` 不提交。各依赖的许可证随其源码提供。自研实现采用
Apache-2.0，治理框架的来源和许可见 [框架来源](governance/architecture/framework_provenance.md)。

- [工程文档与学习资料](project-docs/README.md)
- [组件架构](project-docs/architecture.md)
- [硬件事实与操作](project-docs/hardware.md)
- [开发与调试](project-docs/development.md)
- [Git 规范](governance/conventions/git_guide.md)
