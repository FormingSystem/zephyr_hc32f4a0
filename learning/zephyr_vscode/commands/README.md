---
id: zephyr-vscode-commands
title: Zephyr IDE 可复制操作索引
kind: reference
status: maintained
domains: [zephyr, vscode, tools]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 命令与配置附件

[主教程](../P001_VSCode_Zephyr_IDE接入已有工程_Windows.md)给出完整命令及参数图解。以下终端命令使用 Windows UCRT64 Bash；JSON 示例按字段合并到当前工程。命令中的应用路径和输出路径均以 `zephyr-main` 为起点。

| 操作 | 附件 |
| --- | --- |
| 首次准备项目 Python 环境 | [创建并激活 .venv](../P001_VSCode_Zephyr_IDE接入已有工程_Windows.md#prepare-python) |
| 下载 west 并核对命令路径、版本 | [安装 west 1.5.0](../P001_VSCode_Zephyr_IDE接入已有工程_Windows.md#install-west) |
| 核对 Python、west、SDK 和工作区根 | [检查环境](01-check-environment.txt) |
| 确认尚无 west 工作区时，用已有清单初始化 | [建立工作区](15-init-local-west.txt) |
| 检查清单与模块修订 | [查询清单](14-west-projects.txt) · [按需取得 CMSIS](16-update-cmsis.txt) |
| 登记已有环境，添加应用与 Build | [工作区设置](03-settings.json) · [Project 与 Build 配置](04-zephyr-ide.example.json) |
| 核对应用与板，编译并查看结果 | [读取应用与板输入](20-read-app-target.txt) · [west 构建](05-build-cli.txt) · [检查产物](19-verify-build.txt) |
| 让源码跳转使用当前 Build | [C/C++ 编译数据库设置](06-cpp-settings.json) |

## 按工程条件选择

| 条件 | 附件 |
| --- | --- |
| 使用 CMake 和显式 CMSIS 路径直接构建 | [CMake 配置与构建](11-local-cmsis-build.txt) |
| 从样例复制自己的应用 | [创建练习应用](07-create-app.txt) |
| 指定本次构建使用的 SDK | [固定 SDK 根目录](18-sdk-cmake-args.json) |
| 为同一应用添加 HC32 配置 | [核对 HAL、板与 SoC 输入](22-check-hc32-inputs.txt) · [添加独立 Build](21-hc32-build-fragment.json) · [给已有 Build 追加模块](17-hc32-extra-modules.json) |
| 比较桌面与终端启动 VS Code 时继承的环境 | [从终端启动](02-launch-vscode.txt) |
