---
id: computer-architecture-017-model
title: DMA缓冲所有权与缓存交接
kind: tutorial
status: maintained
domains: [computer-architecture, embedded]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 1 章　DMA 缓冲所有权与缓存交接

CPU 刚在发送缓冲里改了像素，DMA 却可能读到旧画面。CPU 可以在缓存里持有新值，DMA 沿自己的路径访问 RAM。先跟一幅图从绘制到发送的所有权变化，再把数据方向反过来，判断接收时该处理哪一份副本。

<a id="opening-model"></a>

## 1.1 从 CPU 绘图到 DMA 读取同一块缓冲

```mermaid
%%{init: {"markdownAutoWrap": false, "flowchart": {"wrappingWidth": 280}, "themeVariables": {"fontSize": "16px"}}}%%
flowchart LR
 subgraph CPUOWN["阶段一<br/>CPU拥有发送缓冲"]
  FILL["CPU生成像素"] --> CACHE["D-cache<br/>已修改的缓存行"]
  CACHE -->|"clean：写回修改"| RAM["DMA可达的RAM<br/>发送缓冲区"]
 end
 RAM --> ORDER["按平台规则<br/>完成维护与同步"]
 ORDER --> START["配置并启动<br/>DMA"]
 subgraph DMAOWN["阶段二<br/>DMA读取<br/>CPU不再修改"]
  START --> READ["DMA 从 RAM<br/>读取像素"]
  READ --> DEVICE["交给显示接口"]
  DEVICE --> DONE["核对DMA完成<br/>及所需外设条件"]
 end
 DONE -->|"归还缓冲<br/>所有权"| FILL
 classDef control fill:#f3e8ff,stroke:#9333ea,color:#172b4d
 classDef storage fill:#fff7ed,stroke:#c2410c,color:#172b4d
 classDef default fill:#eff6ff,stroke:#2563eb,color:#172b4d
 class ORDER,START,DONE control
 class CACHE,RAM storage
```

**图例**　先区分橙色的两个位置，即 CPU 缓存行与 DMA 可达的 RAM。紫色节点依次完成同步、启动和完成条件检查。实线是数据或所有权交接顺序；两个阶段共享同一缓冲，不是复制出两份应用数组。

- **D-cache**（Data Cache，数据缓存），保留 CPU 数据访问的缓存副本。
- clean 将需要写回的修改送向内存。
- invalidate 丢弃缓存副本，使后续读取重新获得内存内容。

发送方向是 CPU 写、DMA 读。如果 CPU 只改了缓存，RAM 仍可能保留旧像素。正确交接需要让 DMA 可见的数据先到达内存，再发布启动动作；<span style="color:var(--typora-code-color-b54708, #b54708)">启动后 CPU 不能在 DMA 尚未读取完时修改同一缓冲</span>，否则一帧可能混入两个版本。单独执行缓存维护不能代替所有权纪律。

接收方向是 DMA 写、CPU 读。DMA 完成后，CPU 还可能读到旧缓存，所以需要按接收协议失效相关缓存行。接收前也必须处理可能存在的脏行，防止它们稍后写回覆盖 DMA 新数据；开始前、完成后各自的维护与同步需按平台要求安排。不能只记住“DMA之后invalidate”这一句口号。

M7 数据缓存行按32字节组织。维护 API 的范围扩展可能涉及缓冲两侧同一行的邻居；如果邻居保存别的重要脏数据，失效可能破坏它。**对齐缓冲首地址还不够，分配长度与相邻对象也要隔离。** 不可缓存区域可以简化一致性，却仍需可达性、顺序与所有权保证。

<a id="section-1"></a>

## 1.2 缓存维护之前先约定谁可以碰缓冲

设 CPU 在可缓存的 SRAM 中画好一帧，再由 DMA 送往显示器。发送缓冲在三个时刻分别归谁使用？

| 时刻 | CPU 对这块缓冲的操作 | 交接条件 |
| --- | --- | --- |
| 准备像素 | 可以写 | 像素、长度和传输描述均准备完毕 |
| 提交给 DMA | 对需要维护的缓存行完成 clean 与同步，再启动传输 | DMA 能从其访问路径读到新像素 |
| 传输中至完成 | 保持这段源数据稳定 | 确认 DMA 已结束读取，才交回绘图者 |

若需要另一帧，同时写另一块缓冲。即使每次都 clean，覆盖 DMA 尚未读取的半幅图也会使一帧包含两个版本。

举例：DMA 已读完前半幅图，CPU 此时覆盖整个缓冲并写回缓存，DMA 随后读到后半幅新图。所有字节都可能来自有效内存，显示结果仍是混合帧。这个错误属于所有权交接，而不是“缓存没有刷新干净”。双缓冲的意义正是让 CPU 与 DMA 在不同对象上工作，并在明确完成点交换角色。

接收方向同理。DMA 正在写入期间 CPU 不应读取半成品；完成后还需按缓存协议取得新数据。完成通知只证明控制器声明的那件事完成，队列中的缓冲引用还要指向没有被下一轮接收重新占用的对象。要把“搬完”“可读”“可以归还”分别定义，才能组合连续采样与异步处理。

---

[← 嵌套异常的栈地址推演](../P016_exception_context/P003_嵌套异常的栈地址推演.md) · [本专题目录](大纲.md) · [可达性缓存维护与缓存行边界 →](P002_可达性缓存维护与缓存行边界.md)
