---
id: zephyr-project-architecture-lab-downstream-workspace
title: 用自己的清单仓库构建树外应用
kind: lab
status: maintained
domains: [zephyr, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 用自己的清单仓库构建树外应用

准备好 [P02 的 west、Python 环境、SDK 和构建工具](../../P02_zephyr_make_project/大纲.md)。本实验将三个应用文件放在 `product/app/`，由自己的 Git 仓库交付；west 负责在同级下载指定修订的 Zephyr 和 CMSIS_6。

## 建立 product 仓库和应用目录

在已有 west 工作区以外新建空目录 `workspace/`，进入它，创建 `product/`，执行 `git init product`，然后按下表放入文件。官方 `example-application` 把模块描述直接放在清单仓库根下的 `zephyr/module.yml`。本练习也采用这个位置，因此模块发现脚本可以从 west 的项目列表直接找到它。两种组织方式的区别是**谁把模块根目录提供给构建**。[官方树外应用实例](https://github.com/zephyrproject-rtos/example-application) · [Zephyr Modules](https://docs.zephyrproject.org/latest/develop/modules.html)

| 新建文件 | 直接读取者 | 在练习中提供什么 |
| --- | --- | --- |
| `product/west.yml` | west 清单解析器 | 固定 Zephyr 的来源和版本，从这版上游清单导入 AN386 所需的 `cmsis_6` |
| `product/zephyr/module.yml` | Zephyr CMake 调起的 `scripts/zephyr_module.py` | 命名可发现的模块，为将来放到 `product/boards/` 下的板登记搜索根 |
| `product/app/CMakeLists.txt` | CMake | `find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})` 加载构建系统，`target_sources(app PRIVATE src/main.c)` 登记自己的源码 |
| `product/app/prj.conf` | Zephyr 的 Kconfig 配置步骤 | `CONFIG_KERNEL_BIN_NAME="reader"` 让最终 ELF 采用可辨认的名字 |
| `product/app/src/main.c` | 构建后端调起的 C 编译器 | 用 `printf` 打印 `P03 application on ...`；完整的三个应用文件见 [P001 第 1.4 节](../P001_从应用到固件的工程分工.md#first-standalone-app) |

<a id="product-files"></a>

## 写入清单和模块入口

将以下内容保存到 `product/west.yml`。`revision` 固定具体提交，`import.name-allowlist` 只导入这一块板需要的依赖。更换芯片时，应根据所用板和驱动把必需模块加入清单。`self.path` 决定从远端初始化时把这个清单仓库放在哪里。[固定修订的上游清单](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/west.yml) · [West manifest imports](https://docs.zephyrproject.org/west/latest/manifest.html#manifest-imports)

```yaml
manifest:
  remotes:
    - name: upstream
      url-base: https://github.com/zephyrproject-rtos
  projects:
    - name: zephyr
      remote: upstream
      revision: f19d03c78ba70a670e3dadc2121523d33984a5c7
      import:
        name-allowlist: [cmsis_6]
  self:
    path: product
```

将以下内容保存到 `product/zephyr/module.yml`。这份最小描述只登记模块和搜索根，`.` 相对于模块根 `product/` 解析。练习直接使用上游已经支持的 MPS2；以后按 [P002 建板](../P002_为已有SoC新增开发板.md#board-port-files)时才需要自己的板目录。

```yaml
name: p03_product
build:
  settings:
    board_root: .
```

## 用 west 取依赖并构建

在包含 `product/` 的目录执行以下命令。若终端曾给其他工程设置 `ZEPHYR_BASE`，先清除此会话变量，PowerShell 用 `Remove-Item Env:ZEPHYR_BASE -ErrorAction SilentlyContinue`，Bash 用 `unset ZEPHYR_BASE`。`west init -l` 使用已有本地清单，`west build` 从其工作区取得上游。最后一条把应用入口和指定的板目标交给同一套 Zephyr CMake 规则。

```sh
west init -l product
west update
west list -f "{name} {revision} {path}"
west build -b mps2/an386 -d build/tree-out product/app -- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

## 核对编译来自哪个仓库

打开 `build/tree-out/zephyr_modules.txt` 查 `p03_product` 和 `cmsis_6` 对应的绝对路径；在 `compile_commands.json` 的 `file` 字段查 `product/app/src/main.c`；在 `zephyr/.config` 查 `CONFIG_SOC_AN386=y`，在同目录查 `reader.elf`。一份记录验证模块发现，一份记录验证源码归属，最后两项验证选中的芯片和链接产物。交付产品时从 `product/` 提交应用、模块描述和清单。复现该版本的人只需取这份清单，再运行 `west update`。

[返回树外下游的工作区布局](../P005_树外下游与树内贡献工程.md#downstream-workspace) · [返回专题大纲](../大纲.md)
