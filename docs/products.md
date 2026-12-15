# E0 产品与证据索引

按本次回访的官方页面及样本记录，页面可能更新。原产品身份未确认。未核实的字段不作默认假设。只访问公开 GET，无认证、无交易。未核实不等于不存在。

## Binance

[Event Contracts 官方 FAQ](https://www.binance.com/en/support/faq/detail/172247f1c4b8401ab106fb63900f3825)（2026-10-28 更新）为固定支付型。BTCUSDT、ETHUSDT，10/30 分钟、1 小时、1 日。逐步切换到下单下一秒的 Price Index 作为行权价，到期比较指数，严格 Higher/Lower，平价退 premium。最小 5 USDT，命中支付确认时锁定金额，未中损失 premium，无额外交易费或保证金。FAQ 列每日亏损上限 10,000 USDT，仓位上限查应用规则。未见用户设置限价、提前卖出、按份 tick、maker/taker 或公开历史赔率、逐笔、盘口与结果 API。App 持仓和本人交易历史不能构成公共样本。

[Event Rush 公告](https://www.binance.com/en/support/announcement/detail/bb5001e852e94ce39f0e8856f26d9be3) 与 [Event Meme FAQ](https://www.binance.com/en/support/faq/detail/88dd8ae662924b23a283025c0587b9df)。42.space 在 BNB Chain 上按 bonding curve 动态定价，体育、加密目标等多结果事件，USDT 买入，可提前卖，赢家按持有占比分池，输方归零。钱包服务费 0.5%，另有链上协议费、gas、卖出动态 Exit Contribution。不得当作固定 1 美元兑付。具体时窗、平局、裁决源依事件；未证实 5 分钟序列、限价、份额上下限/精度或免费可重建历史。

[Wallet Prediction Markets](https://www.binance.com/en/support/faq/detail/cfdb4d8b27b545119e66f68c54ef04ec) 是另一入口，聚合 Predict.Fun 等，支持市场单、限价改善、部分成交和撤单，胜方按单位兑付，费用查提供方。[API 公告](https://www.binance.com/en/support/announcement/detail/1cfffee40a0d49c182e0b4366ea3f374) 指向 [接入指南](https://developers.binance.com/docs/w3w_prediction/websocket-api/integration-guide)，有资格和权限要求。本轮未证实免认证长期盘口、统一标的周期/相等裁决、数量限制或费率。币安三者均无本轮可用事件级历史集，未评级，实时接口与配额未核实。检索路径为支持中心衍生品分类 305 和公开 CMS 公告 catalogId=49 第 1–50 页，每页 20，公告标题再回查正文。

## Polymarket 国际市场，EV-01 独立代理

[真实样本](https://gamma-api.polymarket.com/events/slug/btc-updown-5m-1779847200) 与采集器的 /markets?closed=true&slug=...。开盘接受订单可早于判定窗口，研究仅用 eventStartTime 到 endDate 前的 300 秒。Chainlink [BTC/USD](https://data.chain.link/streams/btc-usd) 终值≥初值 Up，否则 Down。按 outcomes 顺序绑定 token 和 outcomePrices，胜份 1 美元，败份 0。可提前卖。 [下单规范](https://docs.polymarket.com/trading/place-orders.md) 允许部分成交、FAK、GTC、post-only，样本最小 5 份，价格步长 .01 或 .001，数量向下两位，金额分别 4/5 位。无统一固定美元门槛或最大量的历史证据，不推断。 [市场频道](https://docs.polymarket.com/market-data/websocket/market-channel.md) 可跟踪 book、price_change、tick_size_change，历史末态 tick 不当作整场规则。

[费用](https://docs.polymarket.com/trading/fees.md) 每次撮合 taker=n×f×p×(1−p)，五位小数，maker 0。当前 BTC 5m/15m 系数 .05，Gamma 回查 .01，kinzikdza 非空历史记录 .07，三者不能相互证明，历史实扣未知。未计返利、转账、builder 或提现。 [限流](https://docs.polymarket.com/api-reference/rate-limits.md) 每 10 秒 Gamma events 500、markets 300、Data v2 trades 300、prices-history 200，受更新和地域条款约束。旧 trades 与 CLOB prices-history 实测 410，迁移 v2 后样本逐笔首 100 行可读，60 秒历史桶本例空，已关闭 token /book 404。见 probes.txt，无历史队列保证。

## Kalshi KXBTC15M，独立 D2 抽样

[系列](https://external-api.kalshi.com/trade-api/v2/series/KXBTC15M) 与 [历史市场](https://external-api.kalshi.com/trade-api/v2/historical/markets?series_ticker=KXBTC15M&limit=1000) 首 1000 条。KXBTC15M-26OCT151945-45 的 23:30–23:45 UTC 窗口（2026-10-15）比较两个端点前 60 秒 CF Benchmarks BRTI 均值，末≥初 Yes，实结 No。面值 $1，样本两端 0–.10、.90–1 步长 .001，中段 .01。支持限价订单和反向平仓。[历史逐笔](https://external-api.kalshi.com/trade-api/v2/historical/trades?ticker=KXBTC15M-26OCT151945-45&limit=1000) 首 1000 行带 cursor，数量见小数，未核实历史最小量及上限。[费表](https://kalshi.com/docs/kalshi-fee-schedule.pdf) 通用 taker 0.07×M×份数×p(1−p)，按价款加费用向上至万分之一美元，系列 M=1，maker 除列明例外通常免费，未追溯历史特例。[索引](https://docs.kalshi.com/llms.txt) 提供 historical candlesticks、实时市场与订单簿、WebSocket，未取得完整历史簿。[分层限流](https://docs.kalshi.com/getting_started/rate_limits.md) Basic Predictions 读 200 tokens/s，按端点扣减，匿名额度未确认。周期和结算均不同，不合并。
