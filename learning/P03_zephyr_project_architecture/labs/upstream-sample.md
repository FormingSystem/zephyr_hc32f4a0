---
id: zephyr-project-architecture-lab-upstream-sample
title: 在 Zephyr 树内添加示例并用 Twister 验证
kind: lab
status: maintained
domains: [zephyr, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 在 Zephyr 树内添加示例并用 Twister 验证

准备一个能构建 `mps2/an386` 的环境、自己的 Zephyr fork 和 [P001 问候程序的三个源文件](../P001_从应用到固件的工程分工.md#first-standalone-app)。下文假设它们放在 `workspace/product/app/`，其中的配置会把输出固件命名为 `reader.elf`。要运行完整控制台测试，还需可用的 QEMU。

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

核对 `remote -v` 中 `origin` 是自己的 fork；如果已有 `upstream`，核对它的 URL 后直接使用。切换到最新上游基线后，`west update` 按这份基线的清单取得依赖。学习时可用 `f19d03c7…` 重现本章，正式投稿以目标分支当前的样例约定为准。

## 按上游目录约定放置文件

把 `product/app/` 中的三个文件复制到新建的 `zephyr/samples/basic/p03_hello/`。如果前面创建的 `workspace/` 和本节 `zephyr-contrib/` 是同级目录，可在 `zephyr-contrib/` 下用 PowerShell 执行 `Copy-Item ../workspace/product/app zephyr/samples/basic/p03_hello -Recurse`；UCRT Bash 对应 `cp -r ../workspace/product/app zephyr/samples/basic/p03_hello`。现在 CMake 的 `-S` 指向 Zephyr 仓库里的样例。**按功能选上游落点**，才能随上游的发现与检查流程运行。

| 要向上游交付的功能 | 路径与直接读者 | 作者需要提供的内容 |
| --- | --- | --- |
| 可复用的功能示例 | `samples/<类别>/<名称>/CMakeLists.txt`、`prj.conf`、`src/` 供构建使用；同目录 `README.rst` 供 Sphinx，`tests.yaml` 供 Twister | 选择与已有示例匹配的类别；写清所需板、构建方法和预期输出，给测试一个唯一场景名。回归测试放 `tests/<子系统>/…` |
| 一块新 PCB | `boards/<vendor>/<board>/`；`board.yml` 给板发现脚本，`*.dts` 给设备树流程，`Kconfig.<board>` 给 Kconfig，板文档给 Sphinx | 板标识、SoC、真实接线、默认能力及验证方法。够用时复用已有 SoC；完整文件清单见 [P002](../P002_为已有SoC新增开发板.md#board-port-files) |
| 上游尚未支持的芯片 | `soc/<vendor>/…/soc.yml`、`Kconfig.soc` 等分别给 SoC 发现脚本及 Kconfig；`dts/<arch>/<vendor>/…dtsi` 给设备树流程 | 系列和型号、内核、片上地址、中断与初始化。按硬件实际情况增补 binding、驱动、厂商 HAL；见 [P003](../P003_把新SoC接入已有架构.md#soc-port-assemble) |
| 一项新外设驱动 | `dts/bindings/<类别>/*.yaml` 给设备树绑定解析器；`drivers/<类别>/` 的 Kconfig、CMakeLists 和 `*.c` 分别给配置系统、构建系统及编译器 | 描述兼容串与属性，接入所属子系统的 Kconfig 与 CMake 条件，使驱动随配置被选入，并给出可执行的验证 |

## 给 Sphinx 和 Twister 各写一份输入

以固定修订 `f19d03c7…` 的 `samples/hello_world` 为对照，在新样例旁写 `README.rst`，使用 `.. zephyr:code-sample:: p03_hello` 说明示例、命令和串口预期输出。再写 `tests.yaml`，让 Twister 用控制台正则判断示例是否运行成功。`sample` 描述样例，`tests` 下的键是唯一测试场景 ID。保留移入文件的版权说明，新增文件遵循上游许可证与 SPDX 约定。[官方示例文档源文件](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/samples/hello_world/README.rst) · [官方示例测试元数据](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/samples/hello_world/tests.yaml)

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

从 `zephyr-contrib/` 构建，改用独立的输出目录。打开 `build/tree-in/compile_commands.json`，`file` 应落在 `zephyr/samples/basic/p03_hello/src/main.c`，`zephyr/reader.elf` 仍会生成。随后让 Twister 枚举并运行这个测试；运行控制台用例需要为目标板配置可用的模拟器或硬件。`--list-tests` 只检查测试发现。最终的运行结果以完整 Twister 命令生成的报告为准。[Twister 用法与测试报告](https://docs.zephyrproject.org/latest/develop/test/twister.html)

```sh
west build -b mps2/an386 -d build/tree-in zephyr/samples/basic/p03_hello -- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
python zephyr/scripts/twister -T zephyr/samples/basic/p03_hello -p mps2/an386 --list-tests --outdir build/twister-list
python zephyr/scripts/twister -T zephyr/samples/basic/p03_hello -p mps2/an386 --outdir build/twister
git -C zephyr status --short -- samples/basic/p03_hello
git -C zephyr add -- samples/basic/p03_hello
git -C zephyr diff --cached --check
git -C zephyr diff --cached --stat
```

在本章已记录的 `f19d03c7…` 和 SDK 1.0.1 实验中，树内、树外和显式指定包位置的三次构建均生成了 `reader.elf`。树内用例经 Twister 在 MPS2/AN386 的 QEMU 上运行，串口记录为 `P03 application on mps2/an386`，对应的一个测试场景通过。

审过实际差异后，按官方 DCO 规则用自己的作者身份 `git -C zephyr commit -s`，在正文交代动机和测试结果；将主题分支推到自己的 fork，再以官方仓库的目标分支为 base 创建 PR。这里的问候程序只用于练习，真正投稿时选择对上游有独立价值的功能。对日常产品交付，`git -C product status` 才是核对本次改动的入口；对上游贡献，`git -C zephyr diff --cached` 才是审查者将要读到的补丁。

[返回仓库归属与上游贡献](../P005_树外下游与树内贡献工程.md#upstream-contribution) · [返回专题大纲](../大纲.md)
