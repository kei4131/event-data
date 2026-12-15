# EV-01-R01 数据验收

[产品、费用与实时调查](products.md) · [文件及版本](files.json) · [下载时间及二次校验](inventory.log) · [原始诊断](audit.log) · [归一化](normalization.log) · [质量测试](quality.log)

## 新来源及边界

UTC 2026 年。文件清单逐行是编号、相对路径、字节、LFS SHA-256（小文件为 Git blob SHA-1）、数据集名、固定 revision，直链为 https://huggingface.co/datasets/{数据集名}/resolve/{revision}/{相对路径} 。共 1547 个文件，约 21.18 GB。均公开下载；署名、修改说明见下，未分发原始数据。未列明确许可的仅作本轮内部核验，不推断再分发权。inventory.log 的 API 摘要按文件名排序，对每个“文件名 空格 SHA256 换行”串接后再做 SHA256。动态响应可变，Gamma 和 Predict 规范化投影另有强校验。日期以实际窗口为准，各来源有重叠，不能相加为独立证据。

- [170 whodisidk](https://huggingface.co/datasets/whodisidk/polymarket-btc-updown-market-data)，3/27–5/24 连续 59 个日包。包含多周期，books_100ms 实际不规则约 125 ms，时间是采样代理，缺少收包、序号和逐笔。336307496 次样本，提取 5m、按 Gamma 的市场号/条件/方向 token 严格关联，16986 场有记录，77983315 次窗内更新压至 9439647 个秒侧。未观察到第一档非最佳的乱序列表。Gamma 日历 16992 中闭市可核验 16988，4 缺失原因未知。剔除 V0 全部 12 个日期后 13532 场，13530 有有效盘口，7429755 有效秒侧。D3 快照，不保证来源连续。旧日期只作同窗对照。
- [235 estradax](https://huggingface.co/datasets/estradax/polymarket-5m-updown)，11/28 18:00 至 12/14 00:00。只取 markets、connections、book_snapshots、trades。4392 个官方事件，4389 个能配对两侧并有数据。12327744 条 BTC 完整簿压到 1999676 秒侧，1858777 有效；6169839 条窗内成交消息。按 recv、seq 排序，完整簿数组从远到近。连接日志含 593 条 down，含多币及多会话，不能换算为 BTC 缺失时长。缺口不延续。未下载 39 GB 增量和链上重复来源，D3 离散完整簿。
- [12](https://huggingface.co/datasets/RabbitGo777/polymarket.btc_20261020.v4.1s.parquet) 与 [188](https://huggingface.co/datasets/RabbitGo777/polymarket.btc.5m_20260807T1100.v4.1s.parquet)，RabbitGo777 CC BY 4.0。10/20 全日及 8/7 11 UTC 一小时的秒聚合，原始跨窗 273372/11390 行，成交计数字段之和 424307/16750，无独立逐笔。按有效簿、更新数、双年龄、token、窗口过滤，288/12 场全部有记录，132222/6118 有效秒侧。以秒末为可见代理。8 月原始有 310 行来自未配对窗口，实际匹配标签无冲突。D3 聚合，单日无日期推断。
- [999 Ligengxin96 / OutcomeTick](https://huggingface.co/datasets/Ligengxin96/polymarket-predict-fun-tick-data)，CC BY 4.0。12/9 免费样本。Predict.fun 288 场官方结算、起止价及归档一致，157 Up、131 Down，平价 0。1863700 整簿消息，按接收时钟窗内取秒尾，双侧共 172352 行，152513 有效，双侧由同一个 Yes 簿生成，n 不可重复加总。接收减更新中位 51 ms，最大 75786 ms；无负值，仍可能陈旧。1061093 成交消息，窗内 Bid 902846 条，只做存在性，不把重发当独立成交。D3。另有 Polymarket 同日完整簿 908397、成交 453821、增量 4375282 行，与 235 重合不重复检验。Kalshi 同日 5744117 成交消息，未取 1.65 GB 盘口，D2。其他价格文件不替代合约报价。无付费订阅。
- [153 marketlens](https://huggingface.co/datasets/marketlens/polymarket-btc-5m-l2-depth)，CC BY 4.0，6/15 已观察标签日期，288/288 与 Gamma 一致，3889 快照、41591670 增量、680994 成交。单一 Yes 合成簿，采集时间与平台时标不同，D3 原料，未作新留出。[182 Sigrex](https://huggingface.co/datasets/Sigrex/polymarket_btc_up_down_5m_251218_260909)，MIT，2025/12/18–2026/09/09，71602 个独立条件，17288 与此次官方标签重叠且无差异；D0 结算资料，缺连续盘口和逐笔，不使用其衍生指标。
- official.py 从 Gamma 按日历枚举取 21968 个已结算 Polymarket 窗口（包含旧日期），Data API v2 每千场抽一场、每场前 100 条，共 2200 条，未假作完整回放。Kalshi historical 读取 6 页 6000 个独立 KXBTC15M 市场（8/13 17:30–10/15 23:45，首 1000 与上轮重叠），各页末场抽 1000 条，共 6000 不同 trade_id。未与其他平台合池。各端点 URL 在 official.py。

## V0 盘口语义审计

原始为接收时间的事件驱动 BBO 行，没有完整消息类别、连续序号或断线日志，不能证明没有新消息时订单仍有效。12005 个 Parquet 行组中 109 个时间范围与前组回退或重叠。按市场、毫秒及方向归并，不能以物理行序定先后。1497497 个已记录秒侧中，766144 个末毫秒有多条，54530 个同毫秒卖价冲突，420429 个量冲突；重复行未必是重复订单。对齐的 748740 双侧秒中 737860 同毫秒，323 概率和越界（含 113 同毫秒），294 单侧交叉或锁定。未强制补齐一侧。V0 有效双侧冲突按原规则只弃 10 秒。

2013000 日历秒侧中，515503 无行；其中 479469 在另一来源有合法单侧快照，27013 在旧逐笔中仍有打印（可重叠）。还有 903767 行卖量为零，其中 803234 在另一来源有可用快照。主要问题是零量字段及源记录稀疏。不能把剩余缺行精确分为静默、中断、暂停和丢包，全部保持未知。独立快照不用于填补 V0。

原始 best_ask_size 数据卡单位为份，读取后最大 11111430.08，实际仅 182 条恰为 9999.99。V0 乘 100 取整再封顶 999999，单侧有效 569023 中 327697 被截断，截前中位 10692.41。封顶不是百万份的来源。两源时间差≤100 ms 且卖价相同的 401005 个单侧中，旧量中位 10813.52，新量 169.82，只有 1498 个量差小于 .01。既无可靠固定缩放系数，也不能证明原字段是累计量、占位或陈旧值中的哪一种。V0 降为参考报价 D1 加独立逐笔 D2，禁止据此断言能吃足一档。原始文件及异常不删除。

## 重建

Python 3.12，安装上一层 requirements.txt。建议全新环境至少 40 GB 可用盘，按上层 README 重建 V0 至 /workspace/work/cache。工作目录本文件所在位置，旧新缓存分开。下列命令逐项运行，成功后保留日志。不要将已冻结的目录用于刷新动态接口。

```
D=/workspace/work/rcache
O=/workspace/work/cache
python fetch.py "$D" 170 153 12 188 182 235 999
python official.py "$D"
python predict.py "$D"
python gate.py "$D"
python inventory.py "$D"
python daily.py "$D"
python audit.py "$O" "$D"
python normalize.py "$D" rabbit pred es wh
python cross.py "$D"
python quality.py "$D"
```

fetch 有限并发、等待、分文件复用和 Range 续传。daily 按天解压，一天一文件；中途磁盘不足曾暂停，保留已校验输入，恢复至 59 天。es 改为先抽顶档再排序，避免全深度窗口溢写。live.py 是独立短测，另需 websocket-client，结果随时刻改变。过往失效端点及费用未知项见 products.md。缓存为临时云盘，结束后可能消失。实验端为 kei4131/event-lab 的 research/ev-01-r01，协议 563fa96，最终 SHA 单向锁在实验端。
