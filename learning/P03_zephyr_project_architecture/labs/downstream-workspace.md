---
id: zephyr-project-architecture-lab-downstream-workspace
title: 用自己的清单仓库构建树外应用
kind: lab
status: maintained
domains: [zephyr, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 用自己的清单仓库构建树外应用

第 2 章的问候语能在你的机器上打印。换一位同事，把 `CMakeLists.txt`、`prj.conf`、`src/main.c` 交给他，他拿到了程序，却仍不知道该配哪一版 Zephyr 和 CMSIS。这个实验从这三个文件开始，把构建过它们的依赖版本也记进产品提交。最后请从新工作区的编译记录找出 `main.c` 的绝对路径，验证实际编译的是交给同事的那一份。

先准备 [P02 的 west、Python 环境、SDK 和构建工具](../../P02_zephyr_make_project/大纲.md)。

```mermaid
%%{init: {"markdownAutoWrap": false, "flowchart": {"wrappingWidth": 240}}}%%
flowchart LR
    P["product/<br/>自己提交的仓库"] --> W["west.yml<br/>固定 Zephyr 修订"]
    P --> A["app/<br/>保存问候程序"]
    W --> U["west update<br/>取回 zephyr/<br/>和 modules/"]
    U --> C["为 mps2/an386<br/>构建 app/"]
    A --> C
    C --> E["编译清单中的 main.c<br/>来自 product/app/"]
```

从图的左上角出发，第一次 Git 提交应该能独立保存问候程序；沿另一条支路读完 `west.yml`，才知道随后会在相邻目录取得哪些外部仓库。这两类输入会合的位置是构建目录。

## 组装自己的 product 仓库

在已有 west 工作区以外新建空目录 `workspace/`。进入它，执行 `git init product`；然后在这个新仓库中准备下列五个文件。`zephyr/module.yml` 直接放在 `product/` 下，与官方树外应用实例的布局相同。west 提供工作区项目列表后，Zephyr 可以在该项目根下找到模块描述。[官方树外应用实例](https://github.com/zephyrproject-rtos/example-application) · [Zephyr Modules](https://docs.zephyrproject.org/latest/develop/modules.html)

| 新建文件 | 直接读取者 | 在练习中提供什么 |
| --- | --- | --- |
| `product/west.yml` | west 清单解析器 | 固定 Zephyr 的来源和版本，从这版上游清单导入 AN386 所需的 `cmsis_6` |
| `product/zephyr/module.yml` | Zephyr CMake 调起的 `scripts/zephyr_module.py` | 命名可发现的模块，为将来放到 `product/boards/` 下的板登记搜索根 |
| `product/app/CMakeLists.txt` | CMake | `find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})` 加载构建系统，`target_sources(app PRIVATE src/main.c)` 登记自己的源码 |
| `product/app/prj.conf` | Zephyr 的 Kconfig 配置步骤 | `CONFIG_KERNEL_BIN_NAME="reader"` 让最终 ELF 采用可辨认的名字 |
| `product/app/src/main.c` | 构建后端调起的 C 编译器 | 用 `printf` 打印 `P03 application on ...`；完整的三个应用文件见 [第 2 章 1.4 节](../P002_从应用到固件的工程分工.md#first-standalone-app) |

<a id="product-files"></a>

## 用两份 YAML 连接取源码和配置构建

### 用 west.yml 固定依赖版本

将下面的清单保存到 `product/west.yml`。先看一个条目 `name: zephyr`，它与 `remote` 合起来决定从哪里取源码。只给仓库名，下次取得的源码可能已经改变，所以 `revision` 写到具体提交。这个上游修订自己的 `west.yml` 里又固定了 CMSIS 的修订；`import.name-allowlist` 选出本例所用的 `cmsis_6`。日后换板时，根据实际板与驱动需要再调整列表。`self.path` 则决定从远端初始化时这份清单仓库的目录名。[本地 Zephyr 的 west.yml](../../../zephyr/west.yml) · [West manifest imports](https://docs.zephyrproject.org/west/latest/manifest.html#manifest-imports)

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

清单解决了取源码的问题。若以后在产品仓库中新增板卡，还要让配置过程知道去哪里搜。把下面的描述写进 `product/zephyr/module.yml`。`board_root: .` 的点相对于模块根 `product/`，因此读者以后创建的是 `product/boards/`。眼下使用的 AN386 仍由上游提供；把模块取名为 `p03_product` 的好处是构建后能在 `zephyr_modules.txt` 中直接认出它。[给模块中的已有 SoC 新增板卡](../P009_为已有SoC新增开发板.md#board-port-files)

```yaml
name: p03_product
build:
  settings:
    board_root: .
```

## 用 west 取依赖并构建

回到包含 `product/` 的 `workspace/`。如果当前终端曾为其他工程设置 `ZEPHYR_BASE`，先清除此会话变量。PowerShell 使用 `Remove-Item Env:ZEPHYR_BASE -ErrorAction SilentlyContinue`，Bash 使用 `unset ZEPHYR_BASE`。

先告诉 west 本次采用已有的 `product/west.yml`。`west init -l` 建立外层工作区的 `.west/config`，用 `west config --local manifest.path` 应能读到 `product`。即使上游仓库尚未下载，这个设置也能单独核对；下一步该取哪些仓库正由它指向的清单决定。

```sh
west init -l product
west config --local manifest.path
```

确认路径之后运行 `west update`。它先取得指定修订的 Zephyr，west 这才读得到从上游导入的 CMSIS 项目。下载完成后，`west manifest --path` 应指向 `product/west.yml`，`west list` 应列出 `zephyr` 及 `modules/hal/cmsis_6`。依赖已经就位，再告诉构建命令用哪份应用和板。

```sh
west update
west manifest --path
west list -f "{name} {revision} {path}"
west build -b mps2/an386 -d build/tree-out product/app -- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

## 核对编译来自哪个仓库

最后一行里 `product/app`、`mps2/an386` 都是请求。要判断请求是否真正落到预期的工程上，打开 `build/tree-out/`。从编译数据库找业务源码，从有效配置找芯片，再到链接产物核对输出名；三样都位于同一次构建目录。

| 要核对的问题 | 在构建目录中查找 |
| --- | --- |
| 两个模块来自哪里？ | `zephyr_modules.txt` 中 `p03_product`、`cmsis_6` 对应的绝对路径 |
| 哪个仓库提供了 main.c？ | `compile_commands.json` 的 `file` 指向 `product/app/src/main.c` |
| 目标和应用配置是否生效？ | `zephyr/.config` 含 `CONFIG_SOC_AN386=y`，`zephyr/` 下生成 `reader.elf` |

从 `workspace/` 执行 `git -C product status --short`，应该能看到自有的 `app/`、`west.yml` 和模块描述所在的 `zephyr/`。最后这一个目录属于 `product/`，里面只有模块描述；真正的上游在与 `product/` 同级的 `workspace/zephyr/`，有自己的 Git 根。这样检查过再提交产品文件，另一台机器就能凭同一份清单复原依赖。

[返回树外下游的工作区布局](../P013_树外下游与树内贡献工程.md#downstream-workspace) · [返回专题大纲](../大纲.md)
