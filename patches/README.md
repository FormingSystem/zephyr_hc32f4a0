<!-- SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# 为 HC32F4A0 的 USB 控制器接入 Zephyr DWC2 驱动

Zephyr 在 `drivers/usb/udc/udc_dwc2.h` 内根据设备树的 compatible 选择平台钩子。HC32F4A0 的 USB FSOTG 控制器复用这份 DWC2 驱动，平台初始化代码位于下游模块的 [udc_dwc2_hc32f4a0.h](../hc32/drivers/usb/udc/udc_dwc2_hc32f4a0.h)。[HC32F4A0 补丁](zephyr/0001-udc-dwc2-hc32f4a0.patch) 为上游头文件增加三行条件包含。启用 `xhsc,hc32f4a0-fsotg` 设备时，编译器由此找到下游提供的钩子。[对应的上游源码](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/drivers/usb/udc/udc_dwc2.h)

先按[源码基线](../project-docs/source-baseline.md)将固定版本放入本仓库根下的 `zephyr/`。若用 west 下载，可用 `git -C zephyr rev-parse HEAD` 核对上游提交 `f19d03c78ba70a670e3dadc2121523d33984a5c7`。若用官方 ZIP 解压，可核对下载地址中的完整提交号。两种方式都从**本仓库根目录**应用同一个补丁。

以下命令适用于 PowerShell 和 Bash。`--directory=zephyr` 将补丁内的 `drivers/usb/udc/udc_dwc2.h` 对应到本仓库下的 `zephyr/drivers/usb/udc/udc_dwc2.h`。先单独执行第一条，检查成功才执行第二条。

```shell
git apply --directory=zephyr --check patches/zephyr/0001-udc-dwc2-hc32f4a0.patch
git apply --directory=zephyr patches/zephyr/0001-udc-dwc2-hc32f4a0.patch
```

如果第一条报错，可从同一目录进行反向检查。反向检查成功表示这份源码已经包含补丁。两个方向均失败时，先核对源码修订和头文件的本地改动。

```shell
git apply --directory=zephyr --reverse --check patches/zephyr/0001-udc-dwc2-hc32f4a0.patch
```

确需撤销补丁时，在反向检查成功后去掉该命令中的 `--check` 再执行。升级 Zephyr 时，先在新版本确认 DWC2 是否已支持该 compatible，再决定是否继续使用补丁。
