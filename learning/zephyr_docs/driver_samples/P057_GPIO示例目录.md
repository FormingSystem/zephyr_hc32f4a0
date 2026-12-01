---
id: learning.zephyr-docs.driver_samples.page-57
title: GPIO示例目录
kind: reference
status: maintained
domains: [zephyr, driver_samples, documentation]
source_url: https://docs.zephyrproject.org/latest/samples/drivers/gpio/index.html
---

<!-- Copyright 2015-2026 Zephyr Project members and individual contributors. -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- 中文翻译；编号、导航和明确标注的译注为本地新增。 -->

<a id="general-purpose-i-o-gpio"></a>

# 第57章\_GPIO示例目录

原文：[官方页面](https://docs.zephyrproject.org/latest/samples/drivers/gpio/index.html)。读取日期：2026-10-14；保存的latest页面及HTML摘要见[来源记录](../SOURCES.md)。

## 57.1\_示例范围

这些示例演示如何使用[通用输入输出（General Purpose I/O，GPIO）](../hardware/P005_GPIO.md#gpio-api)驱动API。

| 示例 | 功能 |
| --- | --- |
| [Bouffalolab GPIO FIFO／Wire Out UART](P052_Bouffalolab_GPIO_FIFO串口示例.md#bflb-bl61x-wo-uart) | 通过Wire Out输出UART波形 |
| [按钮中断（Button Interrupt）](P002_GPIO按钮中断示例.md#button_interrupt) | 使用中断处理GPIO输入 |

> 译注——目录边界：两个子页分别解释输出波形和输入中断；本页保留官网导航，不另算为驱动实现或硬件验证。


对应官方文档源码：[samples/drivers/gpio/index.rst](https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/main/samples/drivers/gpio/index.rst)。

> 译注——源码跟踪：本仓库的[对应源码](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/samples/drivers/gpio/index.rst)可用于对照，版本可能与网页不同。源码跟踪和实现依据不绑定作者机器目录；项目环境与实验路线另见[项目实验补充](../../zephyr_project_notes/README.md)。


[上一章](P056_蜂鸣器示例目录.md) · [返回大纲](大纲.md) · [下一章](P058_SPI示例目录.md)
