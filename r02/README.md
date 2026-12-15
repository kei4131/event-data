# EV-01-R02 数据核验与产品调查

2026-12-15 UTC。只读、零新增费用。归档见 [结项与恢复索引](../EV01-CLOSE.md)。研究协议固定在 event-lab d995c4588cd887120598c689433be513adbcaf3d，数据冻结 7d2309e3066523022c326f6fa717adf9946c3458。最终版本由实验仓 r02/data.sha 指回。另见 [Windows 与短测](recorder.md)。

## 历史数据保全

[固定来源、许可、重建命令](../r01/README.md) · [逐文件版本](../r01/files.json) · [本轮输入字节摘要](inputs.sha256)。复用 R01 缓存，重新执行 inventory.py 和 quality.py，与 R01 两份日志逐字节相同。1547 个归档文件约 21.18 GB，未另行整批下载。规范表依赖 DuckDB 写入顺序，重新生成时若字节不一致，仍须用 R01 的逐表计数、行哈希异或与官方 CSV 摘要复核，不能将异或等同密码学验证。未修改 V0、R01 输入和历史结果。云端临时盘不保证常驻，未把第三方整簿推至 Git。

2026 年 UTC 口径。170 whodisidk 3/27–5/24 排除 3/30–4/10 的全部日期，主日历 13532，另取旧窗 3355。235 estradax 11/28 18 时起至 12/14 零时前 4392。RabbitGo777 编号 12 与 188 分别为 10/20 全天和 8/7 11 时共 288 与 12。999 Ligengxin96 / OutcomeTick 的 Predict 12/9 全天 288。Gamma 以 slug、市场、条件、token、窗口核对并取终局支付，Predict 取双方方向、Chainlink 起止价、官方结算与归档对齐。各自独立。官方 5 分钟窗口结束用于决策时钟，无法从上述归档恢复全部提前停盘点、交易通道或实际接单截止。旧 V0 异常卖量未回用。

[history.log](history.log) 按原始档案计数，含跨窗消息。235 BTC 12776201 条中接收减源时间中位 131 ms，360921 条超过 2 s，2012 条为负。999 的 1863700 条中 5 条超过 2 s，负值 0。两秒仅是数据质量提示，不能由年龄判定传输延迟成因，不以收益修改筛选。

[flags.log](flags.log) 按源给出全日历秒侧总数、缺失、年龄超 2 s、年龄未知、负时差、非正价差。sidecar.py 从 R01 原档重建本地 Parquet。每行 panel、市场 id、开始 t、秒 k、Up 标志 u、Up 结算 up_pay、可见时标 stamp、毫秒 src_ms 与 recv_ms、千分报价 a/b（卖/买）、spread、卖量 z（百分份）、归一前同秒记录 n、年龄 age_ms 与 Rabbit 的 book_ms、missing/stale/clock_reverse。缺行覆盖整个日历，不补档；缺时钟为 null，不能作新鲜。wh 包括旧日期，只有采样代理，接收时间未知。Rabbit 为秒末代理，使用供方年龄，两年龄在 0–999 ms 且有效且有更新才入规范表。235 同收包毫秒取最大 seq，1999676 个实有秒侧中 46602 超两秒，472 负时差。999 同接收毫秒取最大更新时间，窗内秒尾超两秒为零，双侧共用同一原始簿。保留原始归档复核更细时间与全部档位。描述统计维持冻结的接收时钟或采样代理，未利用质量标记增添策略变量。研究仓 coverage.csv 另报无效、双边冲突与宽价差。

## 新增结果与访问边界

[查询 URL](probes.txt) 与 [HTTP 状态、字节、SHA-256](public.log) 对应。动态响应摘要有时效。沿用 [R01 产品调查及原始引文](../r01/products.md)。

- Predict.fun 免费公开 [首场](https://predict.fun/market/btc-updown-5m-1796860800) 200。新增 12/10–12/12 共 864 场，逐场检查唯一 ID、起止发布时间、Chainlink BTCUSDT、结算状态、规则与两侧结果。三天 Up / Down / 平价分别为 133/155/0、138/143/7、147/141/0，合计 418/439/7。起止发布时间偏移全为 0。[逐场清单](labels.csv) 的 URL 用首场链接末尾替换为 start_utc_s，摘要针对 labels.py 提取的 JSON。**单看 resolution.name 会将七场平价误标为 Up**。[12/11 08:00 UTC 起](https://predict.fun/market/btc-updown-5m-1796976000) 连续七场起止均为 46280.615，两边均标 WON，依规则各付 .5。未独立验证链上转账，也不推断价格连续相同的原因。连同 12/9 共 1152 场标签，仍只有 288 场具匹配历史盘口和逐笔。其余未进行经济研究。
- HF 三种拼写、Kaggle、GitHub 公开仓和 [OutcomeTick manifest](https://raw.githubusercontent.com/outcometick/predict.fun-data-samples/main/samples/manifest.json) 未发现额外可核验的免费配对日。清单明确仅 12/9。一轮检索无法证明不存在其他来源。[开发者说明](https://dev.predict.fun/introduction.md) 与 [限制](https://dev.predict.fun/resources/rate-limits.md) 200，独立 authentication.md 路径 404。主网匿名 markets 401，REST、WS 需应用密钥，[控制台](https://developers.predict.fun) 可创建应用密钥，未确认可免费限定只读。订单簿与报价等 500 次/分、搜索 120、一般 250，依应用共享，旧密钥另计。测试网可匿名，不能替代主网。未申请密钥。
- Gate 官方公告只读查询见 gate02.py，29 个非空分页，按 id 去重 1235 条摘要（含无关结果）。确认已有事件合约产品线，不能据摘要确认完整收费或历史簿。官网公告 100686、fee、API 文档均 403。官方 Python/Go SDK 目录 200，未定位专属行情。试探性路径 prediction/markets 400 提示缺 Timestamp，不能认定为有效接口。历史市场、逐笔、结算、匿名实时行情、最小量、报价范围、平价及实际费表均待核实。没有绕开限制或以其他产品补费率，未开展 Gate 经济模拟。

## 订单与费用证据

[Polymarket 费表](https://docs.polymarket.com/trading/fees.md) 当前 BTC 5/15 分钟 taker 系数 .05、maker 0。R01 .07 现金扣费是固定可比情景。Gamma 逐市场历史元数据有 .25（指数 2）、.01、.05，均无法替代当时的成交回执。 [Predict 费表](https://dev.predict.fun/trading/fees.md) 与逐场参数一致，精度 2，maker 0，taker 200 bps。名义费用为份数乘 min(p,1−p) 乘 .02，买方实收份额扣掉费用除以价格。不假设返佣、渠道费或 Gas 已知。普通限价可能先吃后挂，可立即成交限价与市价主动穿越均可能付 taker。Post-only 的目的在避免立即撮合，能否入簿及拒单规则须看具体平台。仅触价无法推定排队优先、撤单竞争、实收数量或返佣，maker 免费也有价差、选择及未成交成本。

## 复核

Python 3.12，见 ../requirements.txt。工作目录 r02。D 指向已下载并按 R01 重建的缓存，N 使用新建的独立目录。原始抓取须遵守现行条款，出现访问限制即停止对应接口。只需回归时不用刷新网络。

```bash
(cd "$D" && sha256sum -c /absolute/path/to/event-data/r02/inputs.sha256)
python ../r01/inventory.py "$D"
python ../r01/quality.py "$D"
python history.py "$D"
python sidecar.py "$D" "$N/quality"
python public_check.py
python gate02.py "$N"
python labels.py "$N"
python audit_labels.py "$N"
```
