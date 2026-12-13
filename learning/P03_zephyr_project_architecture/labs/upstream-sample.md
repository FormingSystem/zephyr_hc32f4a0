---
id: zephyr-project-architecture-lab-upstream-sample
title: 在 Zephyr 树内添加示例并用 Twister 验证
kind: lab
status: maintained
domains: [zephyr, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 在 Zephyr 树内添加示例并用 Twister 验证

产品仓库已经能交付自己的问候程序。要把它交给 Zephyr 的维护者审查，第一件事是改变补丁所属的仓库。功能继续使用第 2 章的三个文件；在新的 Zephyr 分支中，还要让以后下载示例的人知道怎样运行，让持续集成能判断问候语是否按预期输出。最后从编译数据库和待提交的 Git 差异中分别核对这两件事。

动手前准备能构建 `mps2/an386` 的环境、QEMU、自己的 Zephyr fork，以及 [第 2 章 问候程序的三个源文件](../P002_从应用到固件的工程分工.md#first-standalone-app)。下面假设三个文件位于 `workspace/product/app/`，配置将固件命名为 `reader.elf`。

```mermaid
%%{init: {"markdownAutoWrap": false, "flowchart": {"wrappingWidth": 240}}}%%
flowchart LR
    P["zephyr/samples/basic/<br/>下的示例目录"] --> C["CMakeLists.txt<br/>prj.conf<br/>src/main.c"]
    P --> R["README.rst"]
    P --> T["tests.yaml"]
    C --> E["CMake 与编译器<br/>生成 ELF"]
    R --> S["Sphinx<br/>生成样例说明"]
    T --> Q["Twister<br/>选择并运行测试"]
```

先沿固件这条线证明应用可以运行；然后用测试场景比较实际输出，并检查同一份补丁是否带上读者所需的说明。

## 准备贡献工作区和主题分支

要把改动送给 Zephyr，上游需要审查 **Zephyr 仓库内的补丁**。在浏览器中 fork 官方 Zephyr，在单独的贡献工作区准备带 `.git` 的 fork 检出。可按官方流程从自己的 fork 初始化 west 工作区；将 `YOUR_ACCOUNT` 替换为 fork 的实际所有者，`zephyr-contrib` 选用未使用的目录。下面的 Git 操作只影响这个贡献工作区。[官方贡献流程与 DCO](https://docs.zephyrproject.org/latest/contribute/guidelines.html)

```sh
west init -m https://github.com/YOUR_ACCOUNT/zephyr --mr main zephyr-contrib
cd zephyr-contrib
git -C zephyr remote -v
git -C zephyr remote add upstream https://github.com/zephyrproject-rtos/zephyr.git
git -C zephyr fetch upstream main
git -C zephyr switch -c samples/p03-hello upstream/main
west update
```

`remote -v` 中的 `origin` 应是自己的 fork，`upstream` 指向官方仓库；已有正确的 `upstream` 时跳过添加命令。新分支从 `upstream/main` 建立，审查时便能看出它比该基线多了哪些改动。切换基线之后再同步依赖，因为 west 必须按当前分支的清单选模块。学习时可从 `f19d03c7…` 重现本章，正式投稿以目标分支的样例约定为准。

## 按上游目录约定放置文件

接下来只搬运应用的输入，把 `CMakeLists.txt`、`prj.conf`、`src/main.c` 放到独立贡献工作区的 `zephyr/samples/basic/p03_hello/`。下面的复制命令适用于 `product/app/` 只含这三个文件、目标目录尚不存在的情形；若里面还留有其他板的 overlay 或生成目录，就只复制上述三个输入。假设 `workspace/` 与 `zephyr-contrib/` 同级，从 `zephyr-contrib/` 按终端执行一条。

- PowerShell 使用 `Copy-Item ../workspace/product/app zephyr/samples/basic/p03_hello -Recurse`。
- UCRT64 Bash 使用 `cp -r ../workspace/product/app zephyr/samples/basic/p03_hello`。

现在目录变化了，源文件里的 `target_sources(app PRIVATE src/main.c)` 却不用改，它从新的样例目录解析 `src/main.c`。构建时把应用路径改为 `zephyr/samples/basic/p03_hello` 即可。这样已经能编译示例，但单有这三个文件，新读者还不知道应该看到什么，Twister 也没有场景可以运行。下面分别补齐这两个入口。

## 给 Sphinx 和 Twister 各写一份输入

### README.rst 让 Sphinx 生成示例页面

对照固定修订 `f19d03c7…` 的 `samples/hello_world`，在新样例旁写 `README.rst`，用 `.. zephyr:code-sample:: p03_hello` 声明示例，给出命令和预期串口输出。移入文件保留原有版权说明，新增文件遵循上游许可证与 SPDX 约定。[官方示例文档源文件](../../../zephyr/samples/hello_world/README.rst)

```rst
.. zephyr:code-sample:: p03_hello
   :name: P03 board target

   Print the board target selected at build time.

Building and Running
********************

.. zephyr-app-commands::
   :zephyr-app: samples/basic/p03_hello
   :board: mps2/an386
   :goals: run

The console prints ``P03 application on mps2/an386``.
```

### tests.yaml 让 Twister 收集并判定测试

先想想什么结果才算通过。如果程序只链接成功，仍可能把问候语发到无人接听的串口。这里让 `console` 测试工具读取实际输出，用 `one_line` 的正则匹配带有 `P03 application on ` 前缀的一行。`sample` 描述样例，`tests` 下的唯一键 `sample.basic.p03_hello` 让 Twister 可以列出这一场景。本规则允许板名变化；要核对这次具体选的是 `mps2/an386`，在运行日志里查看完整行。[官方示例测试元数据](../../../zephyr/samples/hello_world/tests.yaml)

```yaml
# SPDX-FileCopyrightText: Copyright The Zephyr Project Contributors
# SPDX-License-Identifier: Apache-2.0
sample:
  name: P03 board target
  description: Print the selected board target.
common:
  harness: console
  harness_config:
    type: one_line
    regex:
      - "P03 application on (.*)"
tests:
  sample.basic.p03_hello: {}
```

## 构建、运行测试并审查补丁

从 `zephyr-contrib/` 先做一次普通构建。在 `build/tree-in/compile_commands.json` 搜索 `p03_hello/src/main.c`，记录要落在 `zephyr/samples/basic/` 下。即使输出仍叫 `reader.elf`，这条记录也能将它同产品目录里的那份程序区分开。

```sh
west build -b mps2/an386 -d build/tree-in zephyr/samples/basic/p03_hello -- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

下一步只让 Twister 枚举场景。若能看到 `sample.basic.p03_hello`，说明它读到了刚写的 `tests.yaml`；此时还没有得到串口输出。再用第二条命令运行这个场景。它使用自己的输出目录编译并执行测试，需要可用的 QEMU 或适合该目标的硬件。[Twister 用法与测试报告](https://docs.zephyrproject.org/latest/develop/test/twister.html)

```sh
python zephyr/scripts/twister -T zephyr/samples/basic/p03_hello -p mps2/an386 --list-tests --outdir build/twister-list
python zephyr/scripts/twister -T zephyr/samples/basic/p03_hello -p mps2/an386 --outdir build/twister
```

运行通过后，换一个角度看交付物。`build/` 在 Zephyr 仓库外，新加的样例在仓库内。先用 `status` 定位改动，只暂存这个样例目录。`--check` 检查暂存差异中的空白问题，`--stat` 列出补丁的文件范围，最后阅读实际内容。

```sh
git -C zephyr status --short -- samples/basic/p03_hello
git -C zephyr add -- samples/basic/p03_hello
git -C zephyr diff --cached --check
git -C zephyr diff --cached --stat
git -C zephyr diff --cached -- samples/basic/p03_hello
```

| 核对哪件事 | 查看哪里 |
| --- | --- |
| 样例来自树内 | `build/tree-in/compile_commands.json` 的 `file` 指向 `zephyr/samples/basic/p03_hello/src/main.c`，构建目录下生成 `zephyr/reader.elf` |
| Twister 收集到正确场景 | `--list-tests` 列出 `sample.basic.p03_hello` |
| 固件实际输出了问候语 | 完整 Twister 命令生成的报告及控制台日志 |

在本章已记录的 `f19d03c7…` 和 SDK 1.0.1 实验中，树内、树外和显式指定包位置的三次构建均生成了 `reader.elf`。树内用例经 Twister 在 MPS2/AN386 的 QEMU 上运行，串口记录为 `P03 application on mps2/an386`，对应的一个测试场景通过。

审过实际差异后，按官方 DCO 规则用自己的作者身份 `git -C zephyr commit -s`，在正文交代动机和测试结果；将主题分支推到自己的 fork，再以官方仓库的目标分支为 base 创建 PR。这里的问候程序只用于练习，真正投稿时选择对上游有独立价值的功能。对日常产品交付，`git -C product status` 才是核对本次改动的入口；对上游贡献，`git -C zephyr diff --cached` 才是审查者将要读到的补丁。

## 提交其他类型的上游补丁时放在哪里

问候程序落在 `samples/basic/`。如果要贡献的是板、芯片或驱动，就从下表查它在 Zephyr 树内的入口和对应工具。

| 要向上游交付的功能 | 路径与直接读者 | 作者需要提供的内容 |
| --- | --- | --- |
| 可复用的功能示例 | `samples/<类别>/<名称>/CMakeLists.txt`、`prj.conf`、`src/` 供构建使用；同目录 `README.rst` 供 Sphinx，`tests.yaml` 供 Twister | 选择与已有示例匹配的类别；写清所需板、构建方法和预期输出，给测试一个唯一场景名。回归测试放 `tests/<子系统>/…` |
| 一块新 PCB | `boards/<vendor>/<board>/`；`board.yml` 给板发现脚本，`*.dts` 给设备树流程，`Kconfig.<board>` 给 Kconfig，板文档给 Sphinx | 板标识、SoC、真实接线、默认能力及验证方法。够用时复用已有 SoC；完整文件清单见 [P006](../P006_为已有SoC新增开发板.md#board-port-files) |
| 上游尚未支持的芯片 | `soc/<vendor>/…/soc.yml`、`Kconfig.soc` 等分别给 SoC 发现脚本及 Kconfig；`dts/<arch>/<vendor>/…dtsi` 给设备树流程 | 系列和型号、内核、片上地址、中断与初始化。按硬件实际情况增补 binding、驱动、厂商 HAL；见 [P007](../P007_把新SoC接入已有架构.md#soc-port-assemble) |
| 一项新外设驱动 | `dts/bindings/<类别>/*.yaml` 给设备树绑定解析器；`drivers/<类别>/` 的 Kconfig、CMakeLists 和 `*.c` 分别给配置系统、构建系统及编译器 | 描述兼容串与属性，接入所属子系统的 Kconfig 与 CMake 条件，使驱动随配置被选入，并给出可执行的验证 |

[返回仓库归属与上游贡献](../P010_树外下游与树内贡献工程.md#upstream-contribution) · [返回专题大纲](../大纲.md)
