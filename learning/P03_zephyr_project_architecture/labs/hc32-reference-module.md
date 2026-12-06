---
id: zephyr-project-architecture-lab-hc32-reference-module
title: 对照 HC32 参考模块，核验每一组移植文件
kind: lab
status: maintained
domains: [zephyr, hardware, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 对照 HC32 参考模块，核验每一组移植文件

这条路线用于已有 HC32 教材原件、需要还原并检查完整移植的人。要自己写新的 SoC 描述，从[空目录组装芯片支持](hc32-soc.md)开始；要直接构建原有适配，使用 [P02 的 HC32 构建操作](../../P02_zephyr_make_project/labs/p015/组装并验证HC32支持.md)。三条路线各有自己的输入，选择与你手头材料一致的一条。

![一个适配模块怎样提供板、SoC 和设备树搜索根](../assets/hc32-module-roots.svg)

从上一节自行组装模块的读者，已经有 `my-hc32-port/`。这里另外还原教学快照到 `p003/hc32_port/`，供拿到现成移植包的人对照。两份模块分别用于各自的构建目录，选一份即可。图里的三个字段都写 `.`，构建系统却分别在模块根下查找 `boards/`、`soc/` 和 `dts/`。第四步加入的驱动实现通过模块构建规则选入。

## 准备源码、原件与工作副本

在 Windows UCRT64 Bash 打开 Zephyr 实验源码根。下面第一行是实验目录示例；请换成实际含 `VERSION`、`scripts/list_boards.py` 和 `.venv/Scripts/python.exe` 的目录。第二个路径指向[教学适配原件](../../board/labs/hc32_port)，根据自己存放教材的位置替换。

```bash
cd /g/zephyr_practice/zephyr-main &&
test -f VERSION && test -f scripts/list_boards.py &&
source .venv/Scripts/activate &&
export ZEPHYR_BASE="$(cygpath -am .)" &&
export HC32_PORT_SOURCE='/g/zephyr_practice/course-materials/learning/board/labs/hc32_port' &&
test -f "$HC32_PORT_SOURCE/zephyr/module.yml" &&
printf '源码根 %s；原件 %s\n' "$ZEPHYR_BASE" "$HC32_PORT_SOURCE"
```

保持该终端打开。下面四组复制共用 `build/learning-tools/p003/hc32_port`。第一次运行时从不存在的目标目录开始。如果已有 P014 建好的完整模块，跳到[末尾的只读比较](#section-15-6-5)。中断后先检查差异；已有且改过的文件保留在原处，补齐时逐项核对。

逐文件比较和板查询只使用源码与项目 Python。此后要编译固件，再检查[已注册的 SDK、west 工作区与 CMSIS_6](../../P02_zephyr_make_project/labs/p015/构建AN386基准.md#section-15-2-1)，并在同一终端[选定并核对 HAL_XHSC_DIR](../../P02_zephyr_make_project/P015_用同一应用核验不同板目标.md#section-15-5-1)。厂商库内应有 `zephyr/module.yml` 和 `hc32_ddl/hc32f4a0/soc/hc32f4a0.h`。

<a id="section-15-6-1"></a>

## 登记模块和 SoC 身份

第一组文件登记模块名、硬件搜索根和 SoC 名称。此时构建规则还会引用后续步骤才加入的启动文件与驱动，等四组输入都就位、第五步文件比对通过，再配置应用。

```bash
# Windows UCRT64；源码根；已按本页准备步骤设置 HC32_PORT_SOURCE。
(
set -eu
cd "$ZEPHYR_BASE"
if test -e build/learning-tools/p003/hc32_port; then
  printf '%s\n' '工作模块已存在；若由 P014 创建，跳过以下四组复制，先运行末尾的只读比较。' >&2
  exit 1
fi
for path in zephyr/module.yml Kconfig CMakeLists.txt soc/xhsc/hc32f4a0/{soc.yml,Kconfig.soc,Kconfig,Kconfig.defconfig}; do
  test -f "$HC32_PORT_SOURCE/$path" || { printf '原件缺少 %s\n' "$path" >&2; exit 1; }
done
mkdir -p build/learning-tools/p003
mkdir build/learning-tools/p003/hc32_port
mkdir -p build/learning-tools/p003/hc32_port/soc/xhsc/hc32f4a0
cp -R "$HC32_PORT_SOURCE"/zephyr build/learning-tools/p003/hc32_port/
cp "$HC32_PORT_SOURCE"/Kconfig "$HC32_PORT_SOURCE"/CMakeLists.txt \
  build/learning-tools/p003/hc32_port/
cp "$HC32_PORT_SOURCE"/soc/xhsc/hc32f4a0/{soc.yml,Kconfig.soc,Kconfig,Kconfig.defconfig} \
  build/learning-tools/p003/hc32_port/soc/xhsc/hc32f4a0/
)
```

**对应复制块中的两端目录：** `learning/board/labs/hc32_port` 是教材原件，`build/learning-tools/p003/hc32_port` 是本次工作副本；前三条 `cp` 把模块入口与 SoC 身份文件复制到后者。接下来逐个打开的是工作副本中的文件。根 Kconfig/CMake 引用的驱动稍后才加入，**此时不要运行完整配置**：

| 新增文件 | 与已有示例对应的职责 | 读者应检查的内容 |
| --- | --- | --- |
| zephyr/module.yml | 向原生构建系统提供额外搜索根 | name=hc32_port；cmake/kconfig 入口；board_root/soc_root/dts_root 都为模块内的 . |
| soc.yml | 对照 `soc/arm/soc.yml` 的 AN386 登记 | family=xhsc、series=hc32f4a0、SoC=hc32f4a0pitb |
| Kconfig.soc | 对照 MPS2 的 SoC 身份登记 | SOC_HC32F4A0PITB、SOC_SERIES_HC32F4A0、所属 family 一致 |
| SoC Kconfig | 对照 SOC_AN386 选内核 | 选择 ARM、CPU_CORTEX_M4、芯片能力，不强制应用产物格式 |
| Kconfig.defconfig | SoC 默认配置 | 早期实验系统时钟 12000000 Hz，与下一步硬件描述一致 |

<a id="section-15-6-2"></a>

## 描述芯片资源，再描述 PCB 连接

`soc.yml` 现在能给出型号，`Kconfig.soc` 也有相应符号。试着只靠这两个文件找 USART1 的地址，会发现里面根本没有外设节点。下面先把芯片的资源描述放回 `dts/`，再沿板文件里的 `&usart1` 找回它引用的节点。

```bash
# UCRT64；源码根；工作模块已由第一组复制创建。
(
set -eu
cd "$ZEPHYR_BASE"
test -f build/learning-tools/p003/hc32_port/zephyr/module.yml
for name in dts boards; do
  test -d "$HC32_PORT_SOURCE/$name" || { printf '原件缺少目录 %s\n' "$name" >&2; exit 1; }
  if test -e "build/learning-tools/p003/hc32_port/$name"; then
    printf '目标已存在，停止复制：%s\n' "$name" >&2
    exit 1
  fi
done
cp -R "$HC32_PORT_SOURCE"/dts build/learning-tools/p003/hc32_port/
cp -R "$HC32_PORT_SOURCE"/boards build/learning-tools/p003/hc32_port/
cat build/learning-tools/p003/hc32_port/dts/bindings/vendor-prefixes.txt
cat build/learning-tools/p003/hc32_port/boards/uyup/uyup_rpi_a/board.yml
)
```

SoC 的 `dts/arm/xhsc/hc32f4a0.dtsi` 定义片上资源，型号文件 `hc32f4a0pitb.dtsi` 约束具体容量和引脚，板级 DTS 再选择控制台、LED 和实际 PCB 连线。这与 AN386 的“公共硬件描述 + 目标 DTS”对应，但数值必须来自 HC32 手册。

本模块在 `dts/bindings/vendor-prefixes.txt` 补充 `uyup` 和 `xhsc` 两个前缀。选板时，Zephyr 的板查询脚本读取 `boards/uyup/uyup_rpi_a/board.yml`，得知这块板声明了 SoC `hc32f4a0pitb`。Kconfig 再按 `Kconfig.uyup_rpi_a` 选中对应的 SoC 符号，并合并板目标的 `*_defconfig` 默认设置。[本例的板声明](../../board/labs/hc32_port/boards/uyup/uyup_rpi_a/board.yml) · [板目标的 Kconfig 规则](../../board/labs/hc32_port/boards/uyup/uyup_rpi_a/Kconfig.uyup_rpi_a)

同一次配置还要给 USART1 生成驱动能用的参数。SoC 设备树把节点的 `compatible` 写为 `xhsc,hc32-uart`，板 DTS 给它设置 `current-speed = <115200>`。Zephyr 的设备树工具按 `compatible` 匹配 `dts/bindings/serial/xhsc,hc32-uart.yaml`。这份绑定要求节点提供 `current-speed`。工具校验节点后生成头文件，驱动编译时用 `DT_INST_PROP(inst, current_speed)` 得到板上设置的波特率。[官方设备树绑定的用途](https://docs.zephyrproject.org/latest/build/dts/bindings-intro.html#what-the-build-system-does-with-bindings) · [HC32 串口绑定](../../board/labs/hc32_port/dts/bindings/serial/xhsc,hc32-uart.yaml) · [USART1 的板级设置](../../board/labs/hc32_port/boards/uyup/uyup_rpi_a/uyup_rpi_a_hc32f4a0pitb.dts)

板目录中另有 `uyup_rpi_a_hc32f4a0pitb.yaml`，供测试工具 Twister 读取。`identifier` 对应已有板目标，`supported` 列出 `gpio`、`uart`，用于与测试用例要求的能力匹配。要改控制台波特率，请改上一段的板 DTS。要告诉测试工具这块板支持哪些功能，则改这份平台元数据。[Twister 的 Board Configuration](https://docs.zephyrproject.org/latest/develop/twister/index.html#board-configuration) · [本例的测试平台元数据](../../board/labs/hc32_port/boards/uyup/uyup_rpi_a/uyup_rpi_a_hc32f4a0pitb.yaml)

本例实装 12 MHz 晶振，USART1 为 PA9/PA10，蓝 LED3 为 PD10。内存、ICG 和封装约束须按 P014 指出的 HC32F4A0 文档核对；<span style="color:var(--typora-code-color-b54708, #b54708)">不能复制 F460 的启动/烧录资料</span>。完成身份登记后可查询：

```bash
cd "${ZEPHYR_BASE:?请先准备源码根}" &&  # UCRT64；源码根；查询只检查发现关系，不编译驱动。
.venv/Scripts/python.exe scripts/list_boards.py --board-root build/learning-tools/p003/hc32_port \
  --soc-root build/learning-tools/p003/hc32_port \
  --board uyup_rpi_a --cmakeformat '{NAME};{DIR};{QUALIFIERS}'
```

**对应查询的分号分隔输出：** `{NAME}` 应为 `uyup_rpi_a`，`{DIR}` 应指向工作副本的板目录，`{QUALIFIERS}` 应含 `hc32f4a0pitb`。此时身份可发现，但仍缺启动与驱动源文件，不把这一结果称为移植完成。

<a id="section-15-6-3"></a>

## 接入复位、时钟和链接布局

上面的查询已经打印出工作副本的板目录。现在设想镜像刚复位，CPU 要在能发送第一个字符之前建立时钟。板的 `current-speed` 记录了目标波特率，却不能执行一次时钟切换。下面在 SoC 目录找出上电时真正会执行的代码，以及使它进入镜像的构建规则。

```bash
# UCRT64；源码根；保留原 SPDX 和版权。
(
set -eu
cd "$ZEPHYR_BASE"
test -f build/learning-tools/p003/hc32_port/soc/xhsc/hc32f4a0/soc.yml
for name in CMakeLists.txt soc.c soc.h reset_hook.S icg.ld hc32_ll_conf.h hc32f4xx_conf.h; do
  test -f "$HC32_PORT_SOURCE/soc/xhsc/hc32f4a0/$name" || { printf '原件缺少 %s\n' "$name" >&2; exit 1; }
  if test -e "build/learning-tools/p003/hc32_port/soc/xhsc/hc32f4a0/$name"; then
    printf '目标已存在，停止复制：%s\n' "$name" >&2
    exit 1
  fi
done
cp "$HC32_PORT_SOURCE"/soc/xhsc/hc32f4a0/{CMakeLists.txt,soc.c,soc.h,reset_hook.S,icg.ld,hc32_ll_conf.h,hc32f4xx_conf.h} \
  build/learning-tools/p003/hc32_port/soc/xhsc/hc32f4a0/
)
```

`reset_hook.S` 负责芯片早期入口需要的处理，`soc.c` 完成当前 12 MHz 晶振直驱初始化，`icg.ld` 放置芯片配置字；它们不是把 AN386 文件改名得到的。保留 Zephyr 的向量/复位框架，不重复链接厂商 startup。SoC CMake 使用原生生成的 `ZEPHYR_HAL_XHSC_MODULE_DIR` 引用 P014 准备并在本次终端核验的 HAL，编译所需 system 与 DDL 源文件，并提供设备头 include；此变量由模块名产生，不需要读者 export。

HAL 仓库来源、上游申请与清单尚未收录的原因见 [P014 HAL 来源与下载](../../P02_zephyr_make_project/labs/p014/核验厂商HAL.md#section-14-3)。本系列没有启用 HAL 根 CMake 的 `CONFIG_HAS_HC32_DDL` 分支，而由这里的 SoC CMake 显式选择 DDL 源文件；模块发现与源文件选择是两个阶段，不能同时启用两条路径造成重复编译。`ZEPHYR_HAL_XHSC_MODULE_DIR` 仍是 Zephyr 根据模块名生成的原生变量，定位的就是本次已识别的 HAL 模块实际根目录。

检查 CMake 中的 `XTAL_VALUE=12000000UL`、HAL 的 hc32f4a0 目录和链接入口，再对照 `soc.c` 的等待周期与时钟切换。此快照尚不含后续 PLL、USB/HWINFO 实验；相同板名不表示所有阶段外设能力都相同。

<a id="15631_设备头与通用-core-在这里接起来"></a>

### 设备头与通用 Core 在这里接起来

先打开刚复制到工作模块的 `soc/xhsc/hc32f4a0/soc.h` 与同目录 `CMakeLists.txt`。它们是**本系列的 SoC 适配文件**，不是芯片厂商包原有的 Zephyr 文件。`soc.h` 包含 `hc32f4a0.h` 和 `system_hc32f4a0.h`；SoC CMake 把 P014 下载并已核验的 HAL 中 `hc32_ddl/hc32f4a0/soc` 加到头文件路径，并按需编译 `system_hc32f4a0.c` 与 DDL。厂商设备头引用的 `core_cm4.h` 则由 Zephyr 当前 CMSIS 模块提供。

![从 soc.h 的包含关系找到两个头文件搜索目录](../assets/hc32-device-headers.svg)

从 `soc.h` 可追到厂商设备头，再由设备头追到 `core_cm4.h`。打开一条 SoC 源文件的编译记录，可以分别查到厂商目录和 CMSIS Core 目录。

如果手中只有厂商设备包、没有现成 Zephyr 模块，先保留一份包含许可证的厂商源码，再为它写模块入口和 CMake 头文件路径，并在自己的 SoC 适配中引用设备头。**`zephyr/module.yml` 与对应 CMake/Kconfig 是移植者新增的接入文件，厂商包里找不到是正常的。** 它们不属于主源码根的官方 `west.yml`，也不能通过覆盖官方清单生成 SoC 支持。构建时用 `EXTRA_ZEPHYR_MODULES` 将这两个模块追加到 west 发现的 CMSIS_6 之外，模块入口的写法可对照[为自定义组件声明 CMake 与 Kconfig 入口](../../P02_zephyr_make_project/P013_自定义源码模块与配置开关.md#section-13-1-2)。

设备头的 IRQ 编号、`__FPU_PRESENT`、`__NVIC_PRIO_BITS` 等要与当前芯片及 Zephyr 配置一致。system 文件中的时钟/存储初始化须结合板上晶振审查；保留 Zephyr 的复位和向量框架，不能同时链接厂商裸机 `Reset_Handler`。本例实际有 DDL，所以按前面的已验证 CMake 源文件表接入；不能删掉 DDL 后宣称这套 HC32 驱动还能编译。若换成只有 CMSIS 设备头的其他芯片，下一节的 UART/GPIO 驱动需要自行实现寄存器操作，这属于另一项芯片移植工作。

<a id="section-15-6-4"></a>

## 把 HAL 能力接成 Zephyr 驱动

此时能从头文件找到 USART 寄存器，也知道厂商函数由哪一份源码编译。可应用只调用 Zephyr 的 UART 接口，谁把它接到厂商的发送函数？把下面的驱动加入模块后，打开 `uart_hc32.c`，从 `poll_out` 沿一次调用追到 DDL。

```bash
# UCRT64；源码根。
(
set -eu
cd "$ZEPHYR_BASE"
test -f build/learning-tools/p003/hc32_port/zephyr/module.yml
test -d "$HC32_PORT_SOURCE/drivers" || { printf '%s\n' '原件缺少 drivers 目录。' >&2; exit 1; }
if test -e build/learning-tools/p003/hc32_port/drivers; then
  printf '%s\n' '驱动目录已存在；停止复制，先只读核对已有文件。' >&2
  exit 1
fi
cp -R "$HC32_PORT_SOURCE"/drivers build/learning-tools/p003/hc32_port/
cat build/learning-tools/p003/hc32_port/Kconfig
cat build/learning-tools/p003/hc32_port/CMakeLists.txt
cat build/learning-tools/p003/hc32_port/drivers/serial/Kconfig.hc32
)
```

MPS2 的 CMSDK UART 和 HC32 的 USART 使用不同的外设寄存器。对 HC32，Kconfig 决定是否启用 `UART_HC32`，模块的 CMakeLists.txt 按求值结果加入 `drivers/serial/uart_hc32.c`。编译这份源文件时，驱动用设备树宏把 USART1 基址和波特率写进实例配置。运行固件时，Zephyr UART 接口才通过这个驱动调用厂商 DDL 操作寄存器。GPIO 也有自己的配置与适配源文件。[模块的条件选源](../../board/labs/hc32_port/CMakeLists.txt) · [HC32 串口实例与驱动实现](../../board/labs/hc32_port/drivers/serial/uart_hc32.c)

本快照只声明已经实现的 GPIO 与轮询 UART，未实现的中断/DMA/USB 不登记为支持。平台 YAML、板文档和默认配置随材料一起维护；runner 尚未接入，本章不进行烧录。

<a id="section-15-6-5"></a>

## 检查工作模块与配套材料是否一致

到这里工作副本应当同时具备身份、硬件描述、启动实现与驱动。先把这四组文件和原件逐一比较。这样若下一步构建失败，能够先排除漏复制、路径放错或误改一行这几种原因。

```bash
# UCRT64；源码根；完成前四步后运行，只读比较，不修改文件。
cd "${ZEPHYR_BASE:?请先准备源码根}" &&
.venv/Scripts/python.exe - "${HC32_PORT_SOURCE:?请先设置教材适配目录}" <<'PY'
from pathlib import Path
from sys import argv
a = Path(argv[1])
b = Path('build/learning-tools/p003/hc32_port')
for root in (a, b):
    if not (root / "zephyr/module.yml").is_file():
        raise SystemExit(f"缺少模块入口 {root}/zephyr/module.yml")
def project_files(root):
    return {p.relative_to(root) for p in root.rglob('*')
            if p.is_file() and p != root / 'README.md'}
expected = project_files(a)
extra = [str(p) for p in sorted(project_files(b) - expected)]
missing = [str(p) for p in sorted(expected) if not (b/p).is_file()]
changed = [str(p) for p in sorted(expected) if (b/p).is_file() and (a/p).read_bytes() != (b/p).read_bytes()]
print('missing:', missing, 'changed:', changed, 'extra:', extra)
if missing or changed or extra:
    raise SystemExit(1)
PY
```

脚本先确认原件和工作副本各自含有模块入口，再逐个比较原件中的工程文件。`missing: []` 表示文件齐全，`changed: []` 表示对应内容一致，`extra: []` 表示副本没有额外的工程文件。教材根的 `README.md` 不参与比较。修改练习板参数后，`changed` 会列出这些改动涉及的文件。

模块文件对照一致后，[使用同一应用构建并核对固件](../../P02_zephyr_make_project/labs/p015/组装并验证HC32支持.md#hc32-build)。[返回 P03 的 SoC 文件分工](../P003_把新SoC接入已有架构.md)。
