# event-data

Event Lab 独立事件合约研究。维护产品规则、采集程序及版本化质量证据。

只用免费公开数据，禁止账户、实盘和付费服务。Git 仅保存代码、小样本、清单与衍生结果。

## E0–E1 | BTC 五分钟

[产品与接口](docs/products.md) · [质量与样本](docs/quality.md) · [数据字典](docs/schema.md)

Python 3.12，建议至少 10 GB 可用磁盘和 16 GB 内存，使用独立空缓存目录。

```
python -m pip install -r requirements.txt
DELAY=0.35 python collectors/get.py ../cache
python collectors/prepare.py ../cache
python tests/check.py ../cache
```

失败重跑复用已完成文件及 Gamma 分页，两个大文件支持 Range 续传，服务不支持则重新取整文件。原始文件或标签校验失败保留旧目录，另建版本并审查差异，禁止静默替换。Gamma 可回改，manifests/labels.sha256 固定规范化字段，非完整 JSON。prepare 重建衍生缓存。数据仅存本次 /workspace/work/cache，环境结束后可能丢失。

来源与归属：[BrockMisner](https://huggingface.co/datasets/BrockMisner/polymarket-btc-updown) 数据卡标 MIT，[kinzikdza](https://huggingface.co/datasets/kinzikdza/polymarket-updown-microstructure) CC BY 4.0，及 Polymarket Gamma。仅输出研究统计，按时间、市场、token 筛选和秒级压缩，未分发原始行情。Git 不含凭据。EV-01-V0 消费端在 kei4131/event-lab 的 research/ev-01-v0，初始锁 b757702，最终绑定由消费端 handoff/data.sha 指向本仓确切提交。
