---
id: learning.west.labs.readme
title: west 配套材料
kind: reference
status: maintained
domains: [documentation]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# west 配套材料

P001 至 P007 用 prepare.py 生成仓库，用 show_manifest.py 对照 YAML、Manifest、Project 和 Git。P008 使用 Zephyr 工作区。P009 至 P013 的团队工程使用下表材料。本目录提供原件与准备工具，不要求初学者先执行一套包含后续知识的综合实验。

| 材料 | 用途 |
| --- | --- |
| [prepare.py](prepare.py) | 为前七章准备两套独立的产品清单及本地 Git 源 |
| [show_manifest.py](show_manifest.py) | 对照原始清单与项目成员。第 4 章用 `--imports top`、`--imports self`、`--imports all` 三次查询分开核对导入范围 |
| [test_manifest_layers.py](test_manifest_layers.py) | 从源码根执行 `python learning/P05_west_workspace/labs/test_manifest_layers.py`，在临时工作区核对完整导入与路径过滤 |
| seed_workspace.py | 准备本地源仓库及版本，不执行 west |
| init_workspace.py | 处理学习资料位于外层工作区中的初始化条件，内部调用真正的 west init |
| templates/west-basic.yml | P009 正文的两个项目清单，不带分组和扩展 |
| templates/west.yml.in、west-v2.yml | 包含后续分组与扩展的完整配置参考；P009 正文只启用两个必要项目 |
| templates/west-commands.yml、commands/inventory.py | P012 的命令注册与完整实现 |
| solutions/inventory_count.py | P012 添加计数选项后的对照实现 |
| templates/commands/repo_audit.py | P012 完整展示并逐段解释的团队策略扩展；默认不登记，由读者增加 userdata 和描述文件条目后调用 |
| verify_release.py | P013 的发布检查，沿 Manifest → Project → Git 核对活动项目、路径、标签、提交与应用行为 |
| test_workspace.py | P013 的维护回归参考，检查工作区定位、下载、版本及应用。第 9 至 12 章可分别运行自己的实验 |
| test_policy.py | 维护者回归，验证标准字段与 userdata 的规则差异、Git 执行、自定义策略成功与失败、命令登记、内建查询及发布组合。附加参数 `PolicyTest.test_13_release` 可单独检查双版本实验及 `python -O` 下的失败分支 |

实验目录是 build/learning-tools/west/textbook-01，工具环境另放 west-textbook-tools。材料生成器拒绝覆盖已有同名实验，请换名复练。原件不保存读者的临时提交和本机配置。

维护者从学习资料根目录运行 `python learning/P05_west_workspace/labs/test_policy.py`，解释器须已安装 west 1.5.0。完整源码按调用阶段注释：unittest 先调用 setUpClass，创建唯一 policy-* 实验、执行真实 init/update，再复制基础声明；每项测试的 setUp 写本次配置和命令登记，command 用固定 cwd/environment 启动真实子进程并记录输出；断言同时核对退出码和错误内容；tearDown 恢复该新副本的库文件和暂存状态。整个过程不写读者的 textbook-01，测试目录与 policy-evidence.log 保留。用例中的 reset 只撤销这次隔离副本对 arithmetic.py 的暂存，不改变提交。此脚本用于维护回归，不能替代逐章实验和读者理解。

[第 9 章](../P009_建立第一个多仓库工作区.md) · [大纲](../大纲.md)
