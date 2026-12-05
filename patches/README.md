<!-- SPDX-License-Identifier: Apache-2.0 -->

# HC32 怎样接入原版 DWC2 驱动

下游模块对 `CONFIG_UDC_DWC2` 与 `CONFIG_SOC_SERIES_HC32F4A0` 同时开启的配置添加两个源文件级编译选项。编译器在处理上游 `drivers/usb/udc/udc_dwc2.c` 前预包含 `hc32_usbfs_hooks.h`。这个头文件先声明每个 DWC2 实例的平台钩子表，再加载上游私有类型和调度函数，最后由下游给出表的定义。原版驱动据此调用 HC32 提供的时钟、引脚和中断初始化。[模块 CMake](../hc32/zephyr/CMakeLists.txt) · [预包含头](../hc32/drivers/usb/udc/hc32_usbfs_hooks.h) · [平台实现](../hc32/drivers/usb/udc/udc_dwc2_hc32f4a0.h)

在激活工程环境的终端，从下游 Git 根执行：

```shell
west build -b uyup_rpi_a/hc32f4a0pitb apps/usb_console -d build/usb_console -- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
python -c "import json; print(next(x['command'] for x in json.load(open('build/usb_console/compile_commands.json', encoding='utf-8')) if x['file'].endswith('udc_dwc2.c')))"
```

这条编译命令应同时包含来自上游的 `udc_dwc2.c` 和来自下游的 `-include .../hc32_usbfs_hooks.h`。在 west 工作区根运行 `git -C zephyr status --short`，干净的上游工作树应没有输出。使用已解压的官方 ZIP 时也可直接构建。

旧工作区可能已经在 DWC2 私有头中加入过三行 HC32 条件包含；下游平台头的 include guard 允许沿用这些工作区。目录中的旧补丁仅供原维护者对照既有改动。升级 Zephyr 时，应重新检查锁定版本的 `struct dwc2_vendor_quirks` 和实例分派方法，并重新编译 USB 应用。在上游贡献该适配时，平台头、驱动内的选择入口和配套硬件声明需要一起审查。[固定版本 DWC2 源码](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/drivers/usb/udc/udc_dwc2.h)
