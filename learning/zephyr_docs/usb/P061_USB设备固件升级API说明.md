---
id: learning.zephyr-docs.usb.page-61
title: USB设备固件升级API说明
kind: reference
status: maintained
domains: [zephyr, usb, driver]
source_url: https://docs.zephyrproject.org/latest/services/connectivity/usb/device_next/api/usbd_dfu.html
---

<!-- Copyright 2015-2026 Zephyr Project members and individual contributors. -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- 中文翻译；编号、导航和明确标注的译注为本地新增。 -->

# 第61章\_USB设备固件升级API说明

原文：[官方页面](https://docs.zephyrproject.org/latest/services/connectivity/usb/device_next/api/usbd_dfu.html)。读取日期：2026-10-14；保存的 latest 页面及 HTML 摘要见[来源记录](../SOURCES.md)。

## 61.1\_USB设备固件升级API（USB DFU Device API）

USB设备固件升级（Device Firmware Upgrade，DFU）专用API定义在 [`include/zephyr/usb/class/usbd_dfu.h`](https://github.com/zephyrproject-rtos/zephyr/blob/main/include/zephyr/usb/class/usbd_dfu.h) 中。

## 61.2\_API参考（API Reference）

[USB DFU设备更新API](P062_USB设备固件升级API.md)。

## 61.3\_相关代码示例（Related Code Samples）

[USB DFU示例](P064_USB设备固件升级示例.md#usb-dfu)：实现一个基本的USB DFU设备。


译注核对来源：[include/zephyr/usb/class/usbd_dfu.h](https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/main/include/zephyr/usb/class/usbd_dfu.h)。

本仓库的[对应源码](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/include/zephyr/usb/class/usbd_dfu.h)可用于跟踪，版本可能与网页不同；本批仅翻译和核对文档，没有执行固件构建、模拟运行或烧录。

<a id="usb-dfu-device-api"></a>
<a id="usbd-dfu"></a>
<a id="api-reference"></a>

<!-- reading-navigation:start -->

**主线阅读**

[上一篇：USB大容量存储API说明](P057_USB大容量存储API说明.md) · [本模块主线目录](../reading/usb.md) · [全部主线](../reading/README.md) · [下一篇：USB主机API目录](P071_USB主机API目录.md)

<details>
<summary>原册编号导航（含扩展参考）</summary>

[上一章](P060_USB大容量存储示例.md) · [返回大纲](大纲.md) · [下一章](P062_USB设备固件升级API.md)

</details>

<!-- reading-navigation:end -->
