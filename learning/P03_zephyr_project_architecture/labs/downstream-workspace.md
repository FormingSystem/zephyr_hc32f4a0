---
id: zephyr-project-architecture-lab-downstream-workspace
title: 用自己的清单仓库构建树外应用
kind: lab
status: maintained
domains: [zephyr, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 用自己的清单仓库构建树外应用

同一个 `mps2/an386` 应用可以由自己的 Git 仓库独立交付。本实验将代码放进 `product/app/`，用 `product/west.yml` 取回固定修订的 Zephyr 和 CMSIS_6。构建完成时，用编译数据库辨认代码来自哪个仓库。

先准备 [P02 的 west、Python 环境、SDK 和构建工具](../../P02_zephyr_make_project/大纲.md)。

```mermaid
flowchart TD
    P["product/ · 自己提交的仓库"] --> W["west.yml 固定 Zephyr 修订"]
    P --> A["app/ 保存问候程序"]
    W --> U["west update 取回 zephyr/ 和 modules/"]
    U --> C["将 app/ 构建给 mps2/an386"]
    A --> C
    C --> E["编译清单内的 main.c 来自 product/app/"]
```

建好目录后应能单独进入 `product/` 查看 Git 状态。在它的同级查找 Zephyr 和 CMSIS，稍后再从编译清单核对这个边界。

## 组装自己的 product 仓库

在已有 west 工作区以外新建空目录 `workspace/`。进入它，执行 `git init product`；然后在这个新仓库中准备下列五个文件。`zephyr/module.yml` 直接放在 `product/` 下，与官方树外应用实例的布局相同。west 提供工作区项目列表后，Zephyr 可以在该项目根下找到模块描述。[官方树外应用实例](https://github.com/zephyrproject-rtos/example-application) · [Zephyr Modules](https://docs.zephyrproject.org/latest/develop/modules.html)

| 新建文件 | 直接读取者 | 在练习中提供什么 |
| --- | --- | --- |
| `product/west.yml` | west 清单解析器 | 固定 Zephyr 的来源和版本，从这版上游清单导入 AN386 所需的 `cmsis_6` |
| `product/zephyr/module.yml` | Zephyr CMake 调起的 `scripts/zephyr_module.py` | 命名可发现的模块，为将来放到 `product/boards/` 下的板登记搜索根 |
| `product/app/CMakeLists.txt` | CMake | `find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})` 加载构建系统，`target_sources(app PRIVATE src/main.c)` 登记自己的源码 |
| `product/app/prj.conf` | Zephyr 的 Kconfig 配置步骤 | `CONFIG_KERNEL_BIN_NAME="reader"` 让最终 ELF 采用可辨认的名字 |
| `product/app/src/main.c` | 构建后端调起的 C 编译器 | 用 `printf` 打印 `P03 application on ...`；完整的三个应用文件见 [P001 第 1.4 节](../P001_从应用到固件的工程分工.md#first-standalone-app) |

<a id="product-files"></a>

## 用两份 YAML 连接取源码和配置构建

### 用 west.yml 固定依赖版本

将以下内容保存到 `product/west.yml`。`revision` 固定具体提交，`import.name-allowlist` 只导入这一块板需要的依赖。更换芯片时，应根据所用板和驱动把必需模块加入清单。`self.path` 决定从远端初始化时把这个清单仓库放在哪里。[本地 Zephyr 的 west.yml](../../../zephyr/west.yml) · [West manifest imports](https://docs.zephyrproject.org/west/latest/manifest.html#manifest-imports)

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

### 用 zephyr/module.yml 登记目录

将以下内容保存到 `product/zephyr/module.yml`。这份最小描述只登记模块和搜索根，`.` 相对于模块根 `product/` 解析。练习直接使用上游已经支持的 MPS2；以后按 [P002 建板](../P002_为已有SoC新增开发板.md#board-port-files)时才需要自己的板目录。

```yaml
name: p03_product
build:
  settings:
    board_root: .
```

## 用 west 取依赖并构建

回到包含 `product/` 的 `workspace/`。如果当前终端曾为其他工程设置 `ZEPHYR_BASE`，先清除此会话变量。PowerShell 使用 `Remove-Item Env:ZEPHYR_BASE -ErrorAction SilentlyContinue`，Bash 使用 `unset ZEPHYR_BASE`。

前两条命令让 west 读取现有的本地清单并取回依赖。第三条列出实际选中的项目。最后一条把板目标和应用目录交给 Zephyr CMake。

```sh
west init -l product
west update
west list -f "{name} {revision} {path}"
west build -b mps2/an386 -d build/tree-out product/app -- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

## 核对编译来自哪个仓库

以下路径均相对于 `build/tree-out/`。可以按自己要验证的问题选择记录。

| 要核对的问题 | 在构建目录中查找 |
| --- | --- |
| 两个模块来自哪里？ | `zephyr_modules.txt` 中 `p03_product`、`cmsis_6` 对应的绝对路径 |
| 哪个仓库提供了 main.c？ | `compile_commands.json` 的 `file` 指向 `product/app/src/main.c` |
| 目标和应用配置是否生效？ | `zephyr/.config` 含 `CONFIG_SOC_AN386=y`，`zephyr/` 下生成 `reader.elf` |

在 `product/` 提交应用、模块描述和清单。另一台机器取得该仓库后，west 可以按同一清单复原依赖版本。

[返回树外下游的工作区布局](../P005_树外下游与树内贡献工程.md#downstream-workspace) · [返回专题大纲](../大纲.md)
