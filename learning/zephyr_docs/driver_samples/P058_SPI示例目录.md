---
id: learning.zephyr-docs.driver_samples.page-58
title: SPI示例目录
kind: reference
status: maintained
domains: [zephyr, driver_samples, documentation]
source_url: https://docs.zephyrproject.org/latest/samples/drivers/spi/index.html
---

<!-- Copyright 2015-2026 Zephyr Project members and individual contributors. -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- 中文翻译；编号、导航和明确标注的译注为本地新增。 -->

<a id="spi"></a>

# 第58章\_SPI示例目录

原文：[官方页面](https://docs.zephyrproject.org/latest/samples/drivers/spi/index.html)。读取日期：2026-10-14；保存的latest页面及HTML摘要见[来源记录](../SOURCES.md)。

## 58.1\_示例范围

这些示例演示如何使用[串行外设接口（Serial Peripheral Interface，SPI）总线](../hardware/P014_SPI总线.md#spi-api)驱动API。

| 示例 | 功能 |
| --- | --- |
| [SPI实时I/O（Real-time I/O，RTIO）回环](P003_SPI实时IO回环示例.md#spi-rtio-loopback) | 使用RTIO在SPI控制器（Controller）与SPI目标端（Target）之间执行传输 |

> 译注——目录边界：接线、运行目标和完整日志见已有回环示例译文；本页仅为官方SPI示例入口。


对应官方文档源码：[samples/drivers/spi/index.rst](https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/main/samples/drivers/spi/index.rst)。

> 译注——源码跟踪：本仓库的[对应源码](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/samples/drivers/spi/index.rst)可用于对照，版本可能与网页不同。源码跟踪和实现依据不绑定作者机器目录；项目环境与实验路线另见[项目实验补充](../../zephyr_project_notes/README.md)。


[上一章](P057_GPIO示例目录.md) · [返回大纲](大纲.md) · [下一章](P059_驱动示例总目录.md)
