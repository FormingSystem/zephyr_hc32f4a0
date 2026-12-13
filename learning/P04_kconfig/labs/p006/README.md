---
id: zephyr-p006-lab-files
title: Kconfig 问候开关实验原件
kind: reference
status: evolving
---

# 普通组件怎样随应用配置进入固件

固定 `mps2/an386` 和同一套编译工具，只改变问候组件的配置。<span style="color:var(--typora-code-color-18794e, #18794e)">预期两次构建都发现模块</span>：开启时编入 `greeting.c`，关闭时应用改走备用输出。目录名 `p006` 是材料标识，完整实验在 [第 4 章](../../P004_Kconfig配置开关与条件编译.md#section-4-1)。

1. 完成 [MPS2 基线构建](../../../P03_zephyr_project_architecture/reference/MPS2串口构建与驱动源码实验.md#section-10-3-3)，确认这套工具可以构建官方应用。
2. 按[文件布局与创建步骤](../../P004_Kconfig配置开关与条件编译.md#section-4-2-1)准备[组件声明](components/app_greeting/zephyr/module.yml)、[选源规则](components/app_greeting/CMakeLists.txt)和[应用](applications/component_hello/src/main.c)。目录内共九个原件。[创建组件命令](../../commands/current/P004_Kconfig配置开关与条件编译/complete/create-greeting-component.txt) · [创建应用命令](../../commands/current/P004_Kconfig配置开关与条件编译/complete/create-component-application.txt)
3. 先[构建开启版](../../P004_Kconfig配置开关与条件编译.md#section-4-3-1)，再按[关闭对照](../../P004_Kconfig配置开关与条件编译.md#section-4-4-1)传入 [off.conf](applications/component_hello/off.conf)，分别保留输出目录。
4. 对照两份 `zephyr/.config` 与 `compile_commands.json`。若两边均编入 `greeting.c`，先查关闭版是否确实读到了 `off.conf`。有 QEMU 时可进一步比较两次串口输出。

用[开关两版的预期结果](../../P004_Kconfig配置开关与条件编译.md#section-4-4-2)核对本次构建，再回到正文。
