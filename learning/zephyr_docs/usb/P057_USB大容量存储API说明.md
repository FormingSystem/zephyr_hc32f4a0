---
id: learning.zephyr-docs.usb.page-57
title: USB大容量存储API说明
kind: reference
status: maintained
domains: [zephyr, usb, driver]
source_url: https://docs.zephyrproject.org/latest/services/connectivity/usb/device_next/api/usbd_msc_device.html
---

<!-- Copyright 2015-2026 Zephyr Project members and individual contributors. -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- 中文翻译；编号、导航和明确标注的译注为本地新增。 -->

# 第57章\_USB大容量存储API说明

原文：[官方页面](https://docs.zephyrproject.org/latest/services/connectivity/usb/device_next/api/usbd_msc_device.html)。读取日期：2026-10-14；保存的 latest 页面及 HTML 摘要见[来源记录](../SOURCES.md)。

## 57.1\_USB大容量存储类设备API（USB Mass Storage Class Device API）

USB大容量存储类（Mass Storage Class，MSC）设备API定义在 [`include/zephyr/usb/class/usbd_msc.h`](https://github.com/zephyrproject-rtos/zephyr/blob/main/include/zephyr/usb/class/usbd_msc.h) 中。

## 57.2\_API参考（API Reference）

[USB大容量存储类设备API](P058_USB大容量存储API.md)。

## 57.3\_相关代码示例（Related Code Samples）

[USB大容量存储](P060_USB大容量存储示例.md#usb-mass)：使用USB大容量存储驱动，将开发板的RAM或Flash作为USB磁盘提供给主机。


译注核对来源：[include/zephyr/usb/class/usbd_msc.h](https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/main/include/zephyr/usb/class/usbd_msc.h)。

本仓库的[对应源码](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/include/zephyr/usb/class/usbd_msc.h)可用于跟踪，版本可能与网页不同；本批仅翻译和核对文档，没有执行固件构建、模拟运行或烧录。

<a id="usb-mass-storage-class-device-api"></a>
<a id="usbd-msc-device"></a>
<a id="api-reference"></a>

<!-- reading-navigation:start -->

**主线阅读**

[上一篇：旧版HID类API说明](P044_旧版HID类API说明.md) · [本模块主线目录](../reading/usb.md) · [全部主线](../reading/README.md) · [下一篇：USB设备固件升级API说明](P061_USB设备固件升级API说明.md)

<details>
<summary>原册编号导航（含扩展参考）</summary>

[上一章](P056_CDCACM桥接示例.md) · [返回大纲](大纲.md) · [下一章](P058_USB大容量存储API.md)

</details>

<!-- reading-navigation:end -->
