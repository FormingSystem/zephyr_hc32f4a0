---
id: west-manifest-topic
title: west 工作区与清单入口
kind: tutorial
status: maintained
domains: [west, git]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 1 章　west 工作区与清单入口

两个人拿到同一份应用，其中一人更新了底层库，另一人仍在用旧版。要让他们获得同一套源码，需要共同约定仓库的地址、修订和本地位置。把这些约定写进 Git 管理的清单，west 就可以据此组织多个仓库。即使仓库里没有任何 Zephyr 文件，这套机制也能独立工作。

## 1.1 哪个文件在决定什么

![从工作区选择到清单解析、项目选择、Git 检出与下游使用](assets/west-manifest-map.svg)

沿总图先找 `path`。工作区根下 `.west/config` 的 `manifest.path` 找到**清单仓库**，`manifest.file` 在里面选文件，文件名默认 `west.yml`。进入这个文件后，`manifest.projects[].path` 决定**其他项目**在工作区中的位置。两个起点都在工作区根，却回答两个不同的问题。

再沿 `revision` 看。`west list` 展示清单要求的修订。`west update` 才让 Git 获取并检出相应提交。清单能规定项目放在哪里，项目里是否有构建规则仍要由下一层判断。沿图右侧的项目目录接到 [Zephyr 模块发现](../P03_zephyr_project_architecture/P003_自定义源码模块与配置开关.md#section-3-1-2)，就能看清两个工具交接的值。

## 1.2 west.yml 支持哪些写法

以下按 [west 1.5.0 的清单结构](https://github.com/zephyrproject-rtos/west/blob/v1.5.0/src/west/manifest-schema.yml)与[实际解析程序](https://github.com/zephyrproject-rtos/west/blob/v1.5.0/src/west/manifest.py)讲解。键名下的点表示向内走一级，`[]` 表示列表中的一项。写文件时用空格缩进表达层次。工具版本可用 `west --version` 查询。

| `manifest` 下的键 | 类型、缺省与使用时机 |
| --- | --- |
| `version` | 可选。建议用带引号的字符串声明所需清单格式。此版支持 `"0.6.99"`、`"0.7"`、`"0.8"`、`"0.9"`、`"0.10"`、`"0.12"`、`"0.13"`、`"1.0"`、`"1.2"`。省略时按工具支持的当前规则解析。旧格式的组过滤语义有差异 |
| `remotes`、`defaults` | 可选的来源列表、默认值映射。仅对各自所在清单中的项目生效。[第 2 章](P002_项目来源与检出路径.md#sources) |
| `projects` | 项目对象列表，可以省略。每个项目由 `name` 标识，必须能解析出来源。[地址、版本与路径](P002_项目来源与检出路径.md#sources) · [获取选项](P003_项目分组与更新策略.md#project-options) |
| `group-filter` | 可选的带正负号的组名列表。省略表示本文件不增加组过滤规则。[第 3 章](P003_项目分组与更新策略.md) |
| `self` | 可选映射。描述装着本清单的仓库，可设 `path`、`import`、`west-commands`、`userdata`。[第 4 章](P004_清单导入与版本固定.md#self-fields) |

最小文件可以只写 `manifest: {}`。这时没有额外项目可取。`version: "1.2"` 描述文件格式，`revision: v1` 指一个项目的 Git 修订，`west --version` 显示工具版本。三个值可以各自变化。

<a id="setup"></a>

## 1.3 实验准备　给 west 几个可以真实检出的本地仓库

准备 Python 3、Git 和已安装 west 的终端。用 `python --version`、`git --version`、`west --version` 分别确认命令可执行。若还没有 west，可以在一个独立 Python 虚拟环境中执行 `python -m pip install west==1.5.0`，这一步需要可用的软件包来源。选一个**位于所有现有 west 工作区之外**的空目录。若 `west topdir` 在那里仍能找到其他工作区，先换目录。如果是 `ZEPHYR_BASE` 引起的回退，换用未设置该变量的终端并激活所需的 Python 环境。已有工作区的 `.west` 应当保留。

把 [prepare.py](labs/prepare.py) 和 [show_manifest.py](labs/show_manifest.py) 保存到同一空目录，两个脚本与生成的 west-lab 平级。前者用 Git 创建五个有标签的本地源仓库和两份独立的产品清单，使用当前目录生成 `file:///…` 地址。脚本只准备输入，初始化、解析和检出由你接下来运行的 west 命令完成。也可以先打开脚本，查看 `seed` 怎样把文件提交并打上 `v1` 标签。

```shell
# PowerShell、UCRT64 或 Linux，在保存 prepare.py 的空目录执行
python prepare.py
```

```text
west-lab/
├── sources/                 本地 Git 来源，地址取脚本打印的 URI
│   ├── BusCore/             标签 v1、v2 各有一份 version.txt
│   ├── trace/               用于观察组过滤
│   ├── catalog/west.yml     提供另外一份项目清单
│   ├── codec/               允许导入
│   └── bench/               排除在允许名单外
├── basic/product/west.yml   第 1、2、3、5 章
└── combined/product/        第 4 章
    ├── west.yml
    └── pins.yml
```

本章终端命令在上述三种终端通用。`python` 若对应其他环境，请改用安装 west 的解释器。准备只做一次，已有 `west-lab` 时脚本会停止。若更换存放位置，请在新的空目录重新准备，保证清单中写入的源地址仍有效。

## 1.4 初始化工作区，核对当前清单

`west init` 把一个目录登记为工作区。若已经有清单仓库，`-l` 后传现成目录。若从远端开始，`west init -m <清单仓库地址> --mr <分支或标签> <新工作区>` 先获取清单仓库。使用不同文件名时可以加 `--mf` 指定。这里采用本地方式。现在从保存 `prepare.py` 的目录执行。

```shell
# PowerShell、UCRT64 Bash 或 Linux，从保存 prepare.py 的目录进入实验区
cd west-lab/basic
# 仅当此处还没有 .west/config 时执行，已有工作区直接做下方查询
west init -l product
```

```shell
# 终端在 basic/。先查工作区和配置，再让 west 加载当前清单
west topdir
west config manifest.path
west config manifest.file
west manifest --path
```

比较四个结果。第一个是 `basic` 的绝对路径，记为 `W`。中间两项分别是 `product` 和 `west.yml`。最后一个应指向 `W/product/west.yml`。此时 `W/.west/config` 的相关部分如下。

```ini
[manifest]
path = product
file = west.yml
```

从 `product` 内再运行 `west topdir`，仍会回到 `W`。原因是 west 从当前目录向上找 `.west`，在这里读本地配置。未命中时还可能沿环境中的 `ZEPHYR_BASE` 回退。因此先查 `west topdir`，不要用终端所在目录猜测工作区。`west config --local` 操作当前工作区的配置。系统级、用户级、工作区级的同名配置通常由后者覆盖前者，查询各层可以分别使用 `--system`、`--global`、`--local`。

打开 `product/west.yml` 后可以读到 `bus`，磁盘上还没有它的工作副本。先确认这份清单是怎样定位的。

## 1.5 为什么改了 self.path，清单仍在原处

保留刚才的 `basic/` 工作区。在 `product/west.yml` 的 `manifest:` 下与 `projects:` 平级添加两行。

```yaml
  self:
    path: example
```

```bash
# basic/。前两条问 west 当前正在读哪里，第三条同时打印文件声明与已解析对象
west config manifest.path
west manifest --path
python ../../show_manifest.py manifest
```

会看到 `m.yaml_path = 'example'`，同时 `m.repo_path = 'product'`，名叫 `manifest` 的项目仍有 `p.path = 'product'`。练习后撤去这两行，重跑最后一条，只有声明值退回 `None`。

**先后关系决定了这两个值的用途。** 从地址执行 `init -m` 时，工具先取得清单仓库，可用 `self.path` 确定其落点。这里用 `init -l product` 登记已有目录。后续命令必须先由 `.west/config` 找到文件，才能读到里面的 `self`。改文件中的声明不会替你搬迁已登记的仓库。若入口另取名为 `product.yaml`，必须在初始化或 `manifest.file` 中明确指定，工具不会遍历相邻的 YAML 文件。

### 1.5.1 追到 Manifest 与代表清单仓库的那个项目

打开 [show_manifest.py](labs/show_manifest.py)。它先用 west 读工作区，再用 PyYAML 单独显示**最外层文件的字段**，这样可以比较两种结果。后续每章沿用 `m` 表示整个清单，`p` 表示其中一个项目。

```python
# 在 basic/ 中启动同一环境的 python
from west.manifest import Manifest
m = Manifest.from_file()
p = m.projects[0]
print(m.relative_path, m.yaml_path, m.repo_path)
print(type(p).__name__, p.name, p.path)
```

| 从哪里取 | west 1.5.0 在哪里处理 | 在脚本中看哪里 |
| --- | --- | --- |
| 当前目录和 `.west/config` 的 `manifest.path`、`manifest.file` | `Manifest.from_file()` 无参数时寻找工作区，初始化时以配置路径打开文件 | `m.topdir` 是工作区根，`m.repo_path` 是仓库相对路径，`m.relative_path` 包含文件名，`m.abspath` 指向完整文件 |
| 顶层 `manifest` 与 `version` | `validate()` 对照模式并检查格式版本，`_load_validated()` 取出内层映射，版本也影响组过滤合并 | `m` 是解析结果。查询文件声明要读原文，不能用工具版本或某个项目的修订替代 |
| `self.path`、`self.userdata` | `_load_self()` 取出声明，顶层 `_load_validated()` 创建 `ManifestProject` | `m.yaml_path`、`m.userdata`。`m.projects[0]` 固定代表清单仓库，`p.userdata` 随之传入 |
| `projects` 列表 | `_load_projects()` 逐项建立普通 `Project` | `m.projects[1:]` 还可包含导入项目。`m.get_projects(["bus"])[0]` 按标识查找 |

复查顺序是先看 [manifest-schema.yml](https://github.com/zephyrproject-rtos/west/blob/v1.5.0/src/west/manifest-schema.yml) 允许哪些键，再在 [manifest.py](https://github.com/zephyrproject-rtos/west/blob/v1.5.0/src/west/manifest.py) 搜表中的方法名。带下划线的方法用于读这一版源码，自己开发优先使用公开的 `Manifest` 与 `Project` 接口。终端执行 `python -c "import west.manifest as w; print(w.__file__)"` 就能定位当前版本。

### 1.5.2 同一个仓库怎样改用另一份清单

假设要临时验证一份只包含调试工具的产品组合，保留 `product/west.yml`。在它旁边新建 `product/debug.yaml`。这里沿用本地来源，把下面的 `url-base` 一整行替换成 `product/west.yml` 中同名的那一行，保留缩进。创建文件后先不要切换。

```yaml
manifest:
  remotes:
    - name: local
      url-base: "S"  # 用 product/west.yml 中的 url-base 原行替换
  projects:
    - name: trace
      remote: local
      revision: v1
      path: debug/trace
```

用下面的命令对照默认入口和明确选定的入口。本次只解析，不运行 `west update`。

```shell
# PowerShell、UCRT64 Bash 或 Linux，位于 basic/。先确认入口仍是 west.yml
west config manifest.file
python ../../show_manifest.py --summary
# 文件名从 manifest.path 指定的 product 仓库根计算
west config --local manifest.file debug.yaml
west manifest --path
python ../../show_manifest.py trace
# 实验结束必须恢复第 2 章使用的入口。即使 debug.yaml 写错也先执行这一行
west config --local manifest.file west.yml
west manifest --path
```

第一次查询仍能看到 `bus`。切换后 `m.relative_path` 指向 `product/debug.yaml`，`m.repo_path` 仍为 `product`，`trace` 的 `p.path` 变成 `debug/trace`。路径分隔符随系统显示。仅把另一份 YAML 放在旁边不会触发合并，选中的文件也不会自动继承 `west.yml` 的默认值。要把两份文件放进同一次解析，见[第 4 章的导入实验](P004_清单导入与版本固定.md)。

`west config --local` 将 `manifest.file` 写进工作区的 `.west/config`，关闭终端后仍生效。已经有入口文件的仓库也可以在首次初始化时选用 `west init -l --mf debug.yaml product`。两种情况都只需要登记一次工作区。

对照阅读 [安装west](https://docs.zephyrproject.org/latest/develop/west/install.html)、[工作区](https://docs.zephyrproject.org/latest/develop/west/workspaces.html)、[west的PythonAPI](https://docs.zephyrproject.org/latest/develop/west/west-apis.html)。

[下一章　项目来源与检出路径](P002_项目来源与检出路径.md) · [专题大纲](大纲.md) · [本版清单规范](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/doc/develop/west/manifest.rst)
