# 数据约定

- 两份大文件为 BTC 5m 分区。orderbook 的 ts_ms 为接收毫秒，market_id、token_id、outcome 标识方向，best_bid/ask 为美元每份，size 为份。ticks 的 timestamp_ms、side、source、price、size_usdc 分别表示来源时间、主动方向、来源、价格与名义额。onchain 与 websocket 不去重拼接。
- 三份小文件为多币 5m/15m。slots 以 condition_id 对应 Gamma，yes/no_token_id 映射 Up/Down，resolved_side 是标签；book_snapshots 含 ts_ms、双侧盘口及 ladder；pm_trades 用 token_id、ts_ms、price、size、taker_buy。只核查 BTC 5m。
- labels.csv 为全部官方投影，t 是 UTC 开始秒，id、cid、up、down 均作字符串，win=1 表 Up，rate 和 tick 为回查值。窗口 [t,t+300)，不读最终价格构造信号。
- seconds.parquet 每 (t,k,u) 一行，k 为自开始起第几秒，u=true 为 Up，ms 为该秒中最后时间偏移，a/b 为卖/买价千分之一美元，z 为卖量百分份，最大截到 9999.99 份，n 为组内原记录数，ok 表示 token 一致。重复更新不代表成交。同毫秒固定排序见实验规范。缺行不填。原始 size 转整数前仅补 0.0001 百分份浮点误差。
- 增量前瞻设计：每窗口预取成对 token、规则和费用，订阅公开 book、增量、tick 及成交。保留服务器和本地单调接收时序，断线或序列缺口作废至重新快照。单独记录每个模拟决策的可见深度、穿价、延迟、撤余和结算；不接用户频道。按日封存校验并对照 Gamma，队列不可见时继续报告上下界。
