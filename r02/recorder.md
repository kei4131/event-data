# 匿名行情记录器 · 基础验收与 Windows 操作

仅 Polymarket BTC 五分钟。无账户、密钥、签名或订单连接。Predict 和 Gate 适配器直接拒绝连接。未开启常驻进程，也未修改用户电脑。以下 PowerShell 是未来短时复核说明，Windows 端尚无实机验证。使用 Python 3.12，先校准系统时钟，并确认磁盘、网络及当地访问许可。进入已检出的 event-data 的 r02 目录，数据放仓外。

```powershell
py -3.12 -m venv ..\..\ev02-venv
$P = "..\..\ev02-venv\Scripts\python.exe"
& $P -m pip install requests==2.34.2 websocket-client==1.9.2
$R = "D:\EventLab\public-btc"
& $P -m unittest -v
& $P recorder.py $R --seconds 15 --exercise --previous
& $P recorder.py $R --verify
& $P recorder.py $R --seconds 8
& $P settle.py $R
& $P recorder.py $R --verify
& $P inspect_run.py $R
```

- 每次 1–3600 秒，默认 15。网络超时与收尾可延长墙钟。正常到时或 Ctrl+C 会关闭并封存。exercise 仅首次同步后主动断开一次，previous 附加一场较早市场确认结算读通。正式采样去掉两项。同目录单写者。禁止自动排程。每次重启先 verify，若文件损坏或未封存暂停该目录使用并备份原件。正常重启读取已封存索引，重新订阅双侧，无跨断线延续。
- Gamma events/slug/btc-updown-5m-起始秒 给出市场及两侧 token，校验方向和窗口。公开 WS market 频道只订阅这两个 token，保留服务器附带的其他市场通知并标记 foreign。断开、序号缺口或五秒无数据时清状态并重连，异常退避 1 至 30 秒，等待双侧完整 book。参照 [按资产的序列语义](https://docs.polymarket.com/nex/market-feed-sequencing.md)，无序号时只能尽力识别，不证明无丢包。首次订阅或换窗间隔均视为缺口。
- 待结算由封存索引 markets 减 resolved 得到。运行中定期在连接边界处理最早四场。停止后待闭市再用 settle.py，逐次最多检查前一百场，不开启 WS。事件页可能落后，另查官方 markets 的 id 和 closed=true，严格核对条件、时窗、token，只接受 closed 且结果为 1/0。未确认的标记 unresolved 或 lookup_error 并保留待查，不能用最后报价替代。
- 文件为接收日 UTC/YYYY-MM-DD 下唯一命名的 gzip JSONL，最多 20000 行，每 100 行 flush，独占创建且永不追加已封存段。每段 .jsonl.seal 含压缩字节数、行数、SHA-256、市场与结算起始秒索引。verify 复算摘要并逐行解析，报告 rows、bytes、unsealed、pending。空目录也会报零，须确认有实际 frame 和 restored。写入层面只增，不能防止有磁盘权限的人替换文件与摘要。应复制整目录及独立清单到只读备份，保留旧段；断电可能损失最后缓冲，未封段不自动拼回，不修写原件。文件整段丢失需要外部清单检测。禁止并发核验在写段。
- 每行有 session、kind、utc_ns、monotonic_ns。market 携带 connection、t/end（UTC 秒）、market、condition、tokens、tick 和 fees。frame 存原始文本 raw、SHA-256、duplicate、逐事件 flags。心跳 PONG 不作行情。消息包括全量 book、price_change 价量、last_trade_price 等。source_ms 保留源值；entries 顺序记录资产、epoch、seq、处理状态。忽略 duplicate、old_snapshot、await_snapshot 更新。gap 整帧隔离。duplicate 是每进程最近至多一万个不同帧摘要的提示，重启不继承，重新同步的快照仍须采用。stale 指缺时标、落后超 2 秒或超前超过 500 ms。book_aged 指任一侧缺新鲜可用更新或静默超 2 秒。usable 仅表示消息所在时点同步、时间和归属检查通过，消费时还要排除重复、非行情、坏档和缺失。该程序未重建完整撮合簿或校验交易所簿哈希，不推断真实深度与成交。
- start、connected、restored、silence、disconnect、malformed、boundary、stop 记录会话及故障。resolution 单独落盘。inspect_run.py 按文件重播状态机、复算每帧摘要，长时间跨机时钟跳变需另审。没有逐笔唯一回执，不将价格更新次数解读为成交量。

## 2026-12-15 UTC 云端测试

早期 [日志一](initial.log) 和 [日志二](mirror-test.log) 发现镜像序号及其他市场通知引起误判，修复为按 token 管理，并区分外部通知与订阅簿。[最终日志](tech.log) 与 [封存重放](replay.log) 保留计数和各段摘要，原文保存在本轮云端临时缓存。两轮限时 15 秒与 8 秒，42090 帧，220 条快照、41436 条价格变化、188 条成交价消息，16 帧摘要重复提示，33 条其他市场通知。三次连接均恢复，含一次主动断线和一次进程重启。最终运行中 gap 和 stale 均为 0，不能由此推断连续可靠性。

市场 7814535 事件页三次未确认，增加已闭市索引复核后成功补录。另有 7814303 旧窗结算。42112 行、7427459 压缩字节（不含索引），未封存与待查均 0。逐帧重放与记录标记一致。修正结算路径后实际测试了补录和重放，未另开新长连接。五项离线测试覆盖缺口与重置、无序号、过期、跨日滚动、重启补录幂等、摘要损坏、未封段及禁用适配器。仅基础功能通过。短测流量随行情变化，不能按此承诺长期容量、断电完整性或数据可交易性。
