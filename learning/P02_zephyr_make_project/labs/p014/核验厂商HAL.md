<!-- SPDX-License-Identifier: Apache-2.0 -->

<a id="section-14-3"></a>

# 取得 HC32 厂商 HAL 并核验来源

本实验给 UYUP-RPI-A-2.5 的 HC32F4A0PITB 准备厂商库。先在 UCRT64 确认活动清单与已有目录，按条件复用或下载 HAL，最后核对模块入口、器件头和修订。

## 查询当前工作区的清单

CMSIS 已在 P005 下载。现在使用同一 west 工作区核对 HC32 HAL 是否在清单中；以下只读查询不下载、不修改清单：

本块附件：[复制完整命令](../../commands/current/P014_HC32与外部源码模块接入/001-bash.txt)。

```bash
# P014 14.3：只读确认当前清单是否声明 hal_xhsc
# 起点为当前终端 ZEPHYR_BASE 指向的 Zephyr 源码根。
# Windows UCRT64；P006 工作区与 .venv 已就绪；只读、不下载。
cd "$ZEPHYR_BASE"
source .venv/Scripts/activate
west list --all -f '{name}' | grep -x 'hal_xhsc'
west list hal_xhsc
```

CMSIS 的已声明项目已在 P005 核验。这里 HAL 的精确匹配无输出，单项查询报告 unknown project。在整个 `west list --all` 成功的前提下，这证明当前清单缺该项，不是网络故障。若 list 本身失败，先处理工作区或清单解析。独立 HAL 查询原件为 [核对清单是否收录 HAL](../../commands/current/P014_HC32与外部源码模块接入/complete/query-hal-project.txt)。

## 选择源码目录并核验版本

**准备 HC32F4A0 主线时才执行本节；只进行 MPS2 对照构建时跳过这次下载。** 14.2 已确认当前官方清单没有 `hal_xhsc`，因此不能直接写 `west update hal_xhsc`。这与 CMSIS 已有清单项不同。先在 [hal_xhsc 固定提交](https://github.com/zephyrproject-rtos/hal_xhsc/tree/a84e04900616f68097d80cda2e89eaa8af3afadd) 核对 `hc32_ddl/hc32f4a0/soc/hc32f4a0.h` 和 `drivers/inc/hc32_ll_usart.h`，确认芯片和 API 与本次移植匹配。

首次获取时，将 HAL 克隆到与 Zephyr 源码根同级的 `hal_xhsc` 目录。已有 `hal_xhsc-zephyr` 的读者可直接使用原目录。两者的模块名都由 `zephyr/module.yml` 声明；许可证和 DDL 源码随厂商库提供。

本块附件：[复制完整命令](../../commands/current/P014_HC32与外部源码模块接入/002-bash.txt)。

```bash
# P014 14.3：没有可复用 HAL 时下载固定修订
# 起点为当前终端 ZEPHYR_BASE 指向的 Zephyr 源码根。
# Windows UCRT64；仅准备 HC32 且没有可复用 HAL 根时下载。
# 已有 hal_xhsc-zephyr 等完整目录时跳过此块，不再克隆第二份。
cd "$ZEPHYR_BASE"
test ! -e ../hal_xhsc && \
  git clone --no-checkout https://github.com/zephyrproject-rtos/hal_xhsc \
    ../hal_xhsc && \
  git -C ../hal_xhsc checkout --detach \
    a84e04900616f68097d80cda2e89eaa8af3afadd
```

本例采用提交 `a84e04900616f68097d80cda2e89eaa8af3afadd`。Git 副本可用 HEAD 核对修订，源码归档则依据发布记录或摘要核对。下面的文件检查用来确认模块入口和器件支持是否齐全。

已有目录时先核对原来的来源和内容，不删除重下。若是之前按同一固定修订解压的完整 ZIP，可继续复用；它没有 `.git`，应以原下载记录核对基线。下面从同一源码根选择实际 HAL 根：优先使用已经存在的 `../hal_xhsc`，否则使用已有 `../hal_xhsc-zephyr`，把选择存进当前终端的 `HAL_DIR`。两种来源都先检查模块入口，再检查芯片与 DDL 文件；任一 `test` 失败，后续检查就停止，不能把最后的成功提示当成已有结果。

本块附件：[复制完整命令](../../commands/current/P014_HC32与外部源码模块接入/003-bash.txt)。

```bash
# P014 14.3：选择已有 HAL 根并核对模块入口及器件文件
# 起点为当前终端 ZEPHYR_BASE 指向的 Zephyr 源码根。
# Windows UCRT64；从主线源码根选择实际 HAL 根，不创建或移动目录。
cd "$ZEPHYR_BASE"
HAL_DIR=../hal_xhsc
if [ ! -d "$HAL_DIR" ]; then
  HAL_DIR=../hal_xhsc-zephyr
fi
printf '检查实际 HAL 根：%s\n' "$HAL_DIR"
test -f "$HAL_DIR/zephyr/module.yml" &&
cat "$HAL_DIR/zephyr/module.yml" &&
test -f "$HAL_DIR/hc32_ddl/hc32f4a0/soc/hc32f4a0.h" &&
test -f "$HAL_DIR/hc32_ddl/hc32f4a0/drivers/inc/hc32_ll_usart.h" &&
printf 'HAL file checks OK\n'
```

只有最后打印 `HAL file checks OK`，才表示这里列出的三个文件均存在。若入口文件缺失，检查所打印的实际根是否正确；不继续配置应用。有 `.git` 的目录再核对 HEAD，没有 `.git` 则保留原归档来源记录：

本块附件：[复制完整命令](../../commands/current/P014_HC32与外部源码模块接入/004-bash.txt)。

```bash
# P014 14.3：选择实际 HAL 根并核对 Git 或原归档版本依据
# 起点为当前终端 ZEPHYR_BASE 指向的 Zephyr 源码根。
# Windows UCRT64；先选择已有实际 HAL 根，再判断是否有 Git 版本证据。
cd "$ZEPHYR_BASE"
HAL_DIR=../hal_xhsc
if [ ! -d "$HAL_DIR" ]; then
  HAL_DIR=../hal_xhsc-zephyr
fi
if [ -e "$HAL_DIR/.git" ]; then
  git -C "$HAL_DIR" rev-parse HEAD
else
  printf '当前目录无 .git；请依据原归档/导入记录核对版本。\n'
fi
```

完成文件核验后，接下来说明这个主线目录交给谁、在哪里引入，以及怎样核对接入结果。

<a id="section-14-3-1"></a>

## 14.3.1　已有目录优先的获取分支

以下命令会先检查两个常用目录。已有任一目录时直接返回，两个目录均不存在时才获取配套修订。它与上一节的首次下载命令任选其一。[HAL 固定修订](https://github.com/zephyrproject-rtos/hal_xhsc/tree/a84e04900616f68097d80cda2e89eaa8af3afadd)

本块附件：[复制完整命令](../../commands/current/P014_HC32与外部源码模块接入/005-bash.txt)。

```bash
# P014 14.3.1：检查两个常用目录后才下载 HAL 的分支
# 起点为当前终端 ZEPHYR_BASE 指向的 Zephyr 源码根。
# 仅HC32分支；尚无本系列配套HAL目录时执行；Windows UCRT64；有网络访问。
# 已有目录保留原位，版本按原下载记录核对；本块不会覆盖或改名。
(
set -eu
cd "$ZEPHYR_BASE/.."
if test -e hal_xhsc || test -e hal_xhsc-zephyr; then
  printf '%s\n' '发现已有HAL目录；先核对来源、版本和内容，直接复用真实根。'
  exit 0
fi
git clone --no-checkout https://github.com/zephyrproject-rtos/hal_xhsc hal_xhsc
git -C hal_xhsc checkout --detach a84e04900616f68097d80cda2e89eaa8af3afadd
test -f hal_xhsc/zephyr/module.yml
test -f hal_xhsc/hc32_ddl/hc32f4a0/soc/hc32f4a0.h
)
```

完整块为 [当前命令索引](../../commands/current/P014_HC32与外部源码模块接入/README.md)。两种获取方式都不创建板、设备树或驱动。

[辨认厂商包中的设备头、启动代码与 DDL](../../P014_HC32与外部源码模块接入.md#section-14-4)。
