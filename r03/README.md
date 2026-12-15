# Event Lab R03 ｜数据与结算规则核验

[上轮结项](../R02-CLOSE.md) · [输入锁定](lock.md) · [数据清单](inventory.log) · [补充检索](more.log) · [时标和端点](btc.log) · [完整性](checks.log) · [记录器及 Windows 验收](storage.md)

研究协议为 event-lab a40aac7ecd1c2a6b3df3f77ddb5e8244744b8e62。数据冻结 0990b3b 的完整标识见实验仓 r03/inputs.sha。UTC 2026-12-15 读取公开资料，未申请密钥、访问交易权限或购买数据。文件重建依赖原供应方继续开放，云端缓存不保证长期保留。

## 新增 BTC 价格与旧数据的匹配

- 新增 [Binance 公共现货存档](https://data.binance.vision/) BTCUSDT 一秒 K 线 63 个日包，149920979 压缩字节，已按官方 CHECKSUM 逐日复算 SHA-256。覆盖春季 3/27–29、4/11–5/24，冬季 11/28–12/13。5443200 秒，缺秒 0，其中 715900 秒无交易打印。close 是供方秒收盘代理，无打印秒不假设有可执行订单。单位从微秒校验为秒。另核验 12/9 现货逐笔压缩包 49844932 字节、7170179 行及两端微秒时标。aggTrades 摘要与即时报价 bookTicker 返回 200，12/9 现货历史 bookTicker 同路径摘要 404。未据此断言不存在其他历史报价源。逐笔未冒充盘口，实时 BBO 不回填历史。
- [R01 原始清单](../r01/files.json) 和 [R02 规范输入](../r02/inputs.sha256) 保留。170 whodisidk 采样时标不等于接收时标，235 estradax 以接收时间排序。sizes.py 重新读取两套公开原档，在 k=78、198 按方向 token、观测毫秒、买卖价和卖量回连卖出所需的买量。67570 个唯一键，11 个多匹配取最小买量，非正量 0。只在通过 R02 有效性筛选的信号侧用于现金流，逐项断言时标匹配。[按日计数](sizes.log)。不使用 V0 异常量。
- 182 Sigrex 提供春季开始与结束价参考，匹配 13532 个标识，交易所代理端点与参考价的绝对差中位约 23.51 和 23.62 美元。不是逐事件官方原始消息存证。跨 UTC 连续日期允许取已知前秒，遇缺日不补。用交易所开始前最后一秒及结束前最后一秒的收盘价按各平台平价规则推算方向，春季 13530 场可比，483 场不同；冬季 4392 场中 539 场不同；Predict 288 场中 1 场不同。代理相同价分别有 16、1、0 场。上述核验不进入预测标签选择。
- 999 Ligengxin96 / OutcomeTick 的两个平台流只覆盖 12/9。逐秒时标、服务器接收记录按 [R01 数据说明](../r01/README.md) 使用。Polymarket TWAP 接收减发布中位 999 ms，99 分位 1661 ms；Predict 为 962、1577 ms。各缺 1、167 秒，均无负时差。未从网络端点事后回填当时不可见的报价。计算过去 300 个一秒收益平方均值之根作为实现波动率代理；没有可直接观察的未来波动率。

## 产品机制及错误来源

|项目|Polymarket|Predict.fun|Gate|
|---|---|---|---|
|BTC 5分钟结算|春季 Chainlink BTC/USD 瞬时流，冬季 Chainlink BTC/USD 60 秒 TWAP|Chainlink BTC/USDT Top of Book，参考 Binance 买卖中点|产品线公告可查，未核实这一对应合约的指数与时钟|
|相等|Up|各 .5，须核验两侧 WON|未知|
|价格、数量|二元份额，常见 .01/.001，Gamma 最低委托 5 份|归档样本精度 2，最小价款 1 USDT，最小份数未知|未知|
|费用|公开 maker 0，现行指定 BTC 产品 taker 系数 .05|maker 0，12/9 样本 taker 200 bps，买入扣实收份额|完整费表未知|

**本轮核实的规则断点。** 21968 条旧 Gamma 规则中，17276 条未使用 TWAP，4692 条指定 60 秒 TWAP，后者包含冬季全部 4392 场。只确认样本覆盖期的规定，不推定切换的精确日期。[冬季实例](https://gamma-api.polymarket.com/events/slug/btc-updown-5m-1796774400) 明确指定 BTC/USD 60 秒 TWAP。Chainlink 三个产品网页由当前环境访问均返回 403，故依据市场规则、公开采集流及结果交叉验证，未独立审计预言机。

12/9 误用普通 BTC/USD 流会使 288 个起始参考价全部不匹配、287 场具备双端价格的事件中 38 场支付不符。改按题面取 TWAP，288 个 strike_value 换算后都与开始价相符（容差 0.00001 美元），287 场方向全部吻合。未取得独立的全量终值数值字段，不能将方向一致说成逐笔终值验证。[Predict 实例](https://predict.fun/market/btc-updown-5m-1796774400) 的配对流有 285 个精确起点、284 个终点与页面价格吻合，281 场双端齐全，支付差异 0。R02 另外 864 个标签仍无对应簿，含七个平价。Polymarket 与 Predict 在同日 288 个窗口中有 38 个最终方向不一致。

[Polymarket 费表](https://docs.polymarket.com/trading/fees.md) 与 [Predict 费表](https://dev.predict.fun/trading/fees.md) 复查 200。Predict 吃单费为份数 × min(p,1−p) × 市场 bps/10000，买入从实收份额扣除，Gas 和渠道费待核。Polymarket .07 为可比情景，.05 亦不代表全部历史实扣。普通限价可主动撮合，Post-only 需平台接受并实际排队。Maker 零费不消除等待、逆向选择或错失成交风险。没有订单回执。

## 数据访问调查

原始链接见 urls.txt 与 more.txt，日志依次列出本地名、URL、HTTP 状态、字节、SHA-256。动态网页及搜索摘要只代表访问当时。Predict 主网匿名 markets 401，[开发者说明](https://dev.predict.fun/introduction.md) 要求应用密钥。HF 多拼写、Kaggle、GitHub 代码仓及 release 查询均未发现新增可核验免费配对日，OutcomeTick 仅一个 12/9 release。Zenodo 两条命中为推广资料。当前仍为 1152 场标签、288 场配对，无新增配对盘口。未申请可能带交易权限的访问。

Gate 官网费页、API 文档和公告 100686、103321 为 403。官方 Python、Go SDK 目录 200，未定位独立事件合约匿名行情。复用 R02 公共公告查询，29 个非空分页、去重 1235 条摘要，标题未发现同时明确产品与费用的记录。未确认实时盘口、逐笔、历史市场结算、平台费率或可比价格规则。不套用其他产品费率，不作经济或同步价差研究。

## 复现

使用 Python 3.12，安装 ../requirements.txt，另装 websocket-client==1.9.2 和 zstandard==0.25.0。在 r03 目录运行，D 为 R01 已校验缓存绝对路径，N 为全新外部目录。源文件见 ../r01/README.md。保留输出，避免与旧缓存混写。

```bash
mkdir -p "$N"
python fetch.py "$N/raw" > "$N/inventory.log"
python more.py "$N/raw" > "$N/more.log"
python ../r02/gate02.py "$N/raw"
python btc.py "$D" "$N/raw" "$N/btc"
python sizes.py "$D" "$N/sizes"
python verify03.py "$N/raw" "$N/btc" "$N/sizes"
```

不要用当前网页响应替换仓内历史摘要。verify03.py 校验市场原始压缩包、官方摘要文件和重建表计数，DuckDB 行哈希异或供同版本比对，非密码学证明。受访问限制时不得绕过。未重分发第三方原始行情。
