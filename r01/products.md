# R01-A / G　产品指纹、费用与前瞻边界

## 原规则有精确匹配，入口仍待确认

[Predict.fun 五分钟 BTC 实例](https://predict.fun/market/btc-updown-5m-1797327000) 与任务书转录的全部关键条件一致。BTC/USDT 严格升、降分别兑付 Up、Down，平分时每份 .5。规则指向 [Chainlink BTC/USDT Top of Book](https://data.chain.link/streams/btc-usdt-topofbook-datalink)，取 Binance 最优买卖中点，数据不可用时按可靠来源共识。数据流网站本轮 403，来源依据为产品规则。不能以此证明截图来自特定 App，或用户此前见过的所有市场都使用该规则。

[Binance Wallet FAQ](https://www.binance.com/en/support/faq/detail/cfdb4d8b27b545119e66f68c54ef04ec) 明列主要提供方 Predict.Fun，钱包入口是合理解释，允许提前卖、市价和限价、撤销未成交部分。费用由供应商收取并在确认页展示。未核实每个路由、地区、活动折扣或钱包附加成本。未见费用字段不能推出免费。[币安接入说明](https://developers.binance.com/docs/w3w_prediction/websocket-api/integration-guide) 有权限要求。

### 手续费证据

- [Predict 开发文档](https://dev.predict.fun/trading/fees) 和 [产品费表](https://docs.predict.fun/the-basics/predict-fees-and-limits)。真实挂单留簿后 maker 为零，立即匹配的限价单也可能是 taker。成交费等值 F = 份数 × min(p,1−p) × bps/10000。买入少收 F/p 份，提前卖出少收 F USDT。挂撤服务免费，链上取消或赎回仍需 gas，未证实另收持仓费或结算佣金。费表列 10% 折扣可能性，不默认享受。服务费独立扣，买卖价差另计。
- [12 月 9 日样本](https://predict.fun/market/btc-updown-5m-1796774400) 及连续 288 场回查，makerFeeBps=0、takerFeeBps=200、decimalPrecision=2。二元 0–1，样本按 .01，最小 1 USDT，最小份数未知。例：买 5 份、单价 .90，价款 4.50，费等值 .01，实收约 4.98889 份。报价内未扣这笔费用。费率可逐市场不同，未取得历史全量变更表或个人实扣。
- [Binance Event Contracts](https://www.binance.com/en/support/faq/detail/172247f1c4b8401ab106fb63900f3825) 是另一个产品。10/30 分钟、1 小时、1 天。Price Index，平价退 premium，最低 5 USDT，确认时固定支付。FAQ 明示无额外费用和保证金，赔率内的经济成本无法拆分。没有可核实的限价 tick、提前卖出或 maker/taker 费表，不套用 Predict。
- [Event Rush](https://www.binance.com/en/support/announcement/detail/bb5001e852e94ce39f0e8856f26d9be3) 的 [Event Meme 规则](https://www.binance.com/en/support/faq/detail/88dd8ae662924b23a283025c0587b9df) 是 42.space 曲线、按比例分池，随事件结算。钱包买卖服务费 .5%，另有报价已考虑的协议费、卖出动态 Exit Contribution、链上 gas。未证实统一周期、最小量、限价 tick、平价规则或额外赎回费。
- [Gate 官方公告 API](https://github.com/gate/gateapi-python/blob/master/docs/AnnouncementApi.md) 无需认证，gate.py 用只读查询 POST。公告 [100686](https://www.gate.com/announcements/article/100686) 确认 BTC/ETH 方向事件合约，[101164](https://www.gate.com/announcements/article/101164) 的 SOL/XRP 明列 5、15 分钟、1、4 小时，[102373](https://www.gate.com/announcements/article/102373) 新增合约指数价格市场，[103321](https://www.gate.com/announcements/article/103321) 区分事件市场与事件合约。证据来自接口标题和摘要，网页及帮助中心 403。公开 SDK 未找到该产品匿名历史盘口，尝试 /api/v4/prediction/markets 返回 400 要求 Timestamp，不能证明该路径是真实市场端点。未核实 BTC 具体指数或 Chainlink、平价、限价范围、tick、起订量、maker/taker、持仓、结算、卖出和隐含成本，全部未知。不用现货或永续费率代替。
- [Polymarket 费用](https://docs.polymarket.com/trading/fees.md)、[变更日志](https://docs.polymarket.com/changelog)、[真实市场](https://gamma-api.polymarket.com/events/slug/btc-updown-5m-1779847200)。国际 BTC/USD 5m 以 Chainlink 终值≥初值判 Up。二元价 0–1，样本最少 5 份，常见 tick .01/.001，统一美元最小值未核实。maker 0，taker 买卖均可能扣费，独立于价差。Gamma 回查 3/27–29 为 (.25,2)，3/30 起所取春夏及 10 月批次 (.01,1)，11–12 月 (.05,1)，括号为系数及指数。按 n×rate×[p(1−p)]^exponent 做情景。当前 BTC 5m 文档 .05，历史数据卡有 .07；回查不证明生效日或当时实扣，不能把 .07 说成已知费率。持仓、结算、桥和转账费用没有逐事件凭证。Kalshi 独立 BRTI 规则见上级 docs/products.md，本轮不拼入。

## 只读前瞻可行性

- Polymarket：live.log 实测 Gamma 当前 slug、两个 token 的 REST book 均 200，公开 WS 收到 book、price_change、last_trade_price。单次 HTTP 分别 323/301 ms，接收墙钟减消息时间约 55–65 ms，包含时钟差，不能直接当作撮合延迟。样例未见 seq；[官方频道](https://docs.polymarket.com/market-data/websocket/market-channel.md) 版本演进中。持久化时逐消息记源时间、单调到达时间、校时偏移、会话、token、tick、哈希、原始类型及可用序列；有 epoch/seq 才做连续性断言。连接失活或不一致立即失效，退避重连、重订阅和新快照后才恢复，定期用 REST 校验。不得跨断点沿用盘口。
- Predict：[WS](https://dev.predict.fun/websocket) 需要 API key，匿名 /v1/markets 实测 401。未连接认证频道。[订单簿](https://dev.predict.fun/websocket/how-tos/stream-an-order-book) 为完整 Yes 簿，No 交换两边取 1−p。未来若获合规只读条件，依文档响应心跳、记录重连，首个完整簿前不报价，匹配消息保留重发标识。公开结算网页可核对，当前不能承诺匿名连续行情。Gate 同样未验证。
- 建议独立 forward/UTC日期/连接 分区，先落不可变消息并做校验摘要，单独生成盘口和逐笔索引。每日统计期望事件、心跳缺口、重复、交叉、延迟分位和标签缺失。模拟账本键为产品/事件/参数/版本，记录决策时可见盘口、预算占用、到达、部分量、费用币种、取消、官方结算、净现金和释放时刻，不足额跳过。前瞻数据永不回填旧留出集。只做过一次短测，没有后台任务。
