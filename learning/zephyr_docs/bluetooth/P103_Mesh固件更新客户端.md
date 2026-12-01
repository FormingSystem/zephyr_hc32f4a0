---
id: learning.zephyr-docs.bluetooth.page-103
title: Mesh固件更新客户端
kind: reference
status: maintained
domains: [zephyr, bluetooth, documentation]
source_url: https://docs.zephyrproject.org/latest/services/connectivity/bluetooth/api/mesh/dfu_cli.html
---

<!-- Copyright 2015-2026 Zephyr Project members and individual contributors. -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- 中文翻译；编号、导航和明确标注的译注为本地新增。 -->

<a id="firmware-update-client"></a>

<a id="bluetooth-mesh-dfu-cli"></a>

# 第103章\_固件更新客户端（Firmware Update Client）

原文：[官方页面](https://docs.zephyrproject.org/latest/services/connectivity/bluetooth/api/mesh/dfu_cli.html)。快照读取日期：2026-10-15；来源摘要见[来源记录](../SOURCES.md)。

固件更新客户端（Firmware Update Client）负责通过 Mesh 网络分发固件更新，并使用大对象传输客户端作为底层传输机制。 相关链接：[大对象传输客户端（BLOB Transfer Client）](P099_Mesh大对象传输客户端.md#bluetooth-mesh-blob-cli)。

<a id="api-reference"></a>

## 103.1 API 参考（API reference）

[固件更新客户端模型（Firmware Update Client model；原文标题拼作 Firmware Uppdate Client model）](https://docs.zephyrproject.org/latest/doxygen/html/group__bt__mesh__dfu__cli.html)

对应官方文档源码：[doc/services/connectivity/bluetooth/api/mesh/dfu_cli.rst](https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/main/doc/services/connectivity/bluetooth/api/mesh/dfu_cli.rst)。

> 译注——源码跟踪：本仓库[对应源码](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/doc/services/connectivity/bluetooth/api/mesh/dfu_cli.rst)可用于对照，版本可能与网页不同。本批仅翻译和核对文档，未构建固件、运行认证测试或连接设备。

<!-- reading-navigation:start -->

**主线阅读**

[上一篇：Mesh设备固件更新](P102_Mesh设备固件更新.md) · [本模块主线目录](../reading/bluetooth.md) · [全部主线](../reading/README.md) · [下一篇：Mesh固件更新服务端](P104_Mesh固件更新服务端.md)

<details>
<summary>原册编号导航（含扩展参考）</summary>

[上一章](P102_Mesh设备固件更新.md) · [返回大纲](大纲.md) · [下一章](P104_Mesh固件更新服务端.md)

</details>

<!-- reading-navigation:end -->
