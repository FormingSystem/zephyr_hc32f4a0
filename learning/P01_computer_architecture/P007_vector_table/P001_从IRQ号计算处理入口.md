---
id: computer-architecture-007-model
title: 从IRQ号计算处理入口
kind: tutorial
status: maintained
domains: [computer-architecture, embedded]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 1 章　从 IRQ 号计算处理入口

已知一个外部 IRQ 号，处理器怎样找到处理函数？向量表的每个槽保存四字节入口数据。先按字节地址算出槽位，再读取槽里的入口值；实际芯片的 IRQ 号要从器件头文件与参考手册核对。

<a id="opening-model"></a>

## 1.1 从中断号算出向量槽地址

```mermaid
%%{init: {"markdownAutoWrap": false, "flowchart": {"wrappingWidth": 280}, "themeVariables": {"fontSize": "16px"}}}%%
flowchart LR
 EVENT["外设事件"] --> REQ["中断请求IRQ n"]
 REQ --> NVIC["NVIC 判定<br/>是否可接受"]
 NVIC --> NUM["异常编号<br/>16加n"]
 BASE["VTOR提供表基址"] --> ADDR["表项地址<br/>基址加4乘异常编号"]
 NUM --> ADDR
 ADDR --> WORD["读取32位<br/>入口值"]
 WORD --> CHECK["核对Thumb状态<br/>与可执行地址"]
 CHECK --> HANDLER["执行处理函数机器<br/>指令"]
 STACK["异常进入时<br/>保存的现场"] -.->|"稍后用于返回"| HANDLER
 classDef control fill:#f3e8ff,stroke:#9333ea,color:#172b4d
 classDef storage fill:#fff7ed,stroke:#c2410c,color:#172b4d
 classDef default fill:#eff6ff,stroke:#2563eb,color:#172b4d
 class NVIC,CHECK control
 class BASE,WORD,STACK storage
```

**图例**　紫色节点检查中断资格与入口，橙色节点给出向量表基址、入口值和返回所需的栈帧。实线是选择入口的依赖关系，虚线连接返回所需状态，图没有把向量查找与压栈画成逐周期时序。

- **NVIC**（Nested Vectored Interrupt Controller，嵌套向量中断控制器），管理中断挂起、优先级与接受条件。
- **VTOR**（Vector Table Offset Register，向量表偏移寄存器），提供可重定位向量表的位置。

假设 VTOR 为 `0x08000000`，IRQ 为 40，则异常编号为 56，槽位偏移为 `56×4=224=0xE0`。CPU 要读的地址是 `0x080000E0`。若其中保存 `0x08001235`，它包含 Thumb 入口状态，代码位置对应 `0x08001234`。表项地址与代码地址完全不同；把代码直接放进表项会把机器码误当作指针。

复位入口特殊：初始栈顶在第 0 项，复位处理入口在第 1 项。它不是外设 IRQ=-15 的普通处理过程，也不先替尚不存在的旧线程保存现场。建立初始栈与取复位入口，是从无当前程序现场走向执行的起点。

整表对齐也不同于每项四字节对齐。表基址需满足处理器及所用表规模的要求，不能只保证 `VTOR % 4 == 0`。重新放置向量表时，还需保证表内容完整、存储有效，并按体系结构要求完成更新与同步。

<a id="section-1"></a>

## 1.2 一张正确的表怎样仍然跳进错误处理函数

先在 [labs/startup.S](../labs/startup.S) 找到 `vector_table`。教学镜像把外部中断槽位统一填为：

```asm
.rept 150
.word Default_Handler       /* 本例不使能外部 IRQ。 */
.endr
```

这里由汇编器重复放入入口地址。即使另一个 C 文件里写好了 `EXTI15_10_IRQHandler`，上述槽位仍然引用 `Default_Handler`。在厂商启动文件中，若某个槽位改为引用具名的弱处理函数，应用就能用同名的强定义接管入口；拼写或大小写不同，链接器会把它们当作两个符号。

查证时先从器件定义确认 IRQ 号，再计算向量索引，然后读取链接后表项的实际值；最后把入口值与最终符号地址对应。预处理宏、文件是否参加构建、强弱定义与链接垃圾回收都可能影响结果，所以最终 ELF 比编辑器里看到的文件名更接近实际执行事实。

还要区分表基址错误。即使新表中的槽位和值都正确，处理器若仍使用旧 VTOR，就不会读取新表。调试时同时观察<span style="color:var(--typora-code-color-18794e, #18794e)">“当前表基址”和“该基址加槽位偏移处的内容”</span>，再谈函数是否执行。不要只打开自己以为被使用的那份数组。

---

[← 对象失效与堆碎片推演](../P006_memory_lifetime/P003_对象失效与堆碎片推演.md) · [本专题目录](大纲.md) · [向量槽位复位入口与整表对齐 →](P002_向量槽位复位入口与整表对齐.md)
