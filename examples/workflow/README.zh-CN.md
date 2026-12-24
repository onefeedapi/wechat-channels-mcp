# 批量转写视频号访谈，导出文字和 SRT 字幕

剪两段访谈时，最怕把等待中的任务当成失败，再交一次链接。这个 Python 工具可以单独运行，无需安装 MCP 客户端。把有权处理的公开分享短链按剪辑顺序放入 `urls`，完全相同的链接只处理一次。

第一段先返回 `processing`。程序把任务凭据写入本机，按 `retry_after_seconds` 等待后只提交 `job` 查询。恢复后看 `video-001.srt`，第一句结束于 2.300 秒。第二段只有 `video-002.txt`，清单中的字幕栏留空。不会用字数推算时间轴。

每条链接按 $0.191429 预留本地预算，包含查询时长的空间。成功查时长通常收 $0.02，同账号 24 小时内命中缓存免费。超长或额度不足也可能产生查询费。服务端会自动结算，停止脚本不会取消任务。请在 24 小时内取回结果。

[wechat_channels/videos/transcript/get](https://onefeedapi.com/zh/apis/wechat_channels/videos/transcript/get/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=channels-subtitles) · [wechat_channels/videos/transcript/get](https://onefeedapi.com/zh/apis/wechat_channels/videos/transcript/get/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=channels-subtitles)

## 先离线跑一次

在仓库根目录执行，Python 3.9 以上，无第三方依赖。首条命令只跑一步，第二条接着跑。

```sh
cd examples/workflow
python3 runner.py --steps 1
python3 runner.py
python3 -m unittest -q
```

对照 [模拟响应](responses.json) 和 [预期 CSV](expected.csv)。全部为虚构样例，不含客户数据。离线模式即使设置了密钥也不联网。

`~/.onefeedapi-examples/channels-subtitles/demo/results.csv`

## 需要真实数据时

以下操作会产生费用。把 [输入样例](input.json) 复制到个人目录的 `my-input.json`，替换成自己的参数。在环境变量 `ONEFEED_API_KEY` 中设置密钥。

```sh
python3 runner.py --live --input "$HOME/my-input.json" --budget 0.40 --run review01
```

同名运行累计按上限分配美元预算，不代表实扣。失败请求不扣费，成功返回空列表可能计费。预算用完后，沿用运行名、输入文件和密钥，提高总预算即可继续。结果和私有进度保存在上面的目录中，子目录名换成运行名。不要分享 state.json。网络中断后用原命令恢复，未确认的请求沿用幂等键，超过 23 小时停止，请先核对账单。
