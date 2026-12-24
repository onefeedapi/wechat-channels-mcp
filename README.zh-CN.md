# 视频号搜索与转文字 MCP、批量字幕导出

[English](README.en.md) · [OneFeedAPI](README.md)

### [为什么两条视频只导出一个字幕文件？](https://onefeedapi.com/zh/tools/wechat-channels-transcript/?utm_source=github&utm_medium=readme&utm_campaign=wechat-channels-mcp)

清单第 1 行包含 video-001.srt，第 2 行只有 video-002.txt。第二条没有分段时间戳。先保留文字，别虚构字幕时间，也别重复提交原链接。

<!-- task-install -->

## 从逐字稿到剪辑点

[查看技能说明](https://github.com/onefeedapi/skills/tree/main/channels-cut-sheet)

```sh
npx skills add onefeedapi/skills --skill channels-cut-sheet
```

已有逐字稿时直接选剪辑单。仅用样本，A 为 1–4 秒，B 为 3.5–6.2 秒。合并重叠区间后算总时长，保留原片段编号。

<details>
<summary>其他任务，按需选择一条命令</summary>

[视频号转文字与时间戳](https://github.com/onefeedapi/skills/tree/main/wechat-channels-transcript)

`npx skills add onefeedapi/skills --skill wechat-channels-transcript`

[视频号字幕时间轴验收](https://github.com/onefeedapi/creator-desk/tree/main/caption-review)

`npx skills add onefeedapi/creator-desk --skill caption-review`

[视频号合集课程目录](https://github.com/onefeedapi/skills/tree/main/wechat-series-index)

`npx skills add onefeedapi/skills --skill wechat-series-index`

[视频号直播回放排期复盘](https://github.com/onefeedapi/skills/tree/main/wechat-replay-schedule)

`npx skills add onefeedapi/skills --skill wechat-replay-schedule`

</details>

<!-- /task-install -->

## [批量转写视频号访谈，导出文字和 SRT 字幕](examples/workflow/README.zh-CN.md)

剪两段访谈时，最怕把等待中的任务当成失败，再交一次链接。这个 Python 工具可以单独运行，无需安装 MCP 客户端。把有权处理的公开分享短链按剪辑顺序放入 `urls`，完全相同的链接只处理一次。

```sh
python3 examples/workflow/runner.py
```

查找访谈用 search，已获授权的分享链接可直接交给 transcript。等待时只把任务凭据交给 poll，别放进最终报告。完成后抽查一句话的时间范围和原始音频是否一致。

## 示例与结果核对

在仓库根目录运行。
```sh
node --test server.test.mjs
```
处理中保存 job，示例中的占位符不能用于查询。完成后从 ext.srt 读取字幕。
```json
{
  "data": {
    "item": {
      "status": "processing",
      "job": "<PRIVATE_JOB>",
      "retry_after_seconds": 5
    }
  }
}
```

```json
{
  "data": {
    "item": {
      "text": "先把咖啡豆磨成粗粉。",
      "ext": {
        "srt": "1\n00:00:00,000 --> 00:00:02,500\n先把咖啡豆磨成粗粉。"
      }
    }
  }
}
```
把 [客户端配置](claude_desktop_config.json) 中的脚本路径改为本地绝对路径。重启客户端，先执行 inspect，operation 选 transcript。

## 相关接口与参数

- [微信搜一搜视频号视频搜索](https://onefeedapi.com/zh/apis/wechat_channels/videos/search/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=reference_zh)
- [视频号视频转文字（逐字稿）](https://onefeedapi.com/zh/apis/wechat_channels/videos/transcript/get/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=reference_zh)

仅使用已授权的公开数据。样例中的记录是虚构的。实时请求可能计费，翻页前请查看单次费用并设置预算。

[免费注册并领取试用额度](https://onefeedapi.com/console/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=guide_zh&capability=wechat_channels.videos.transcript.get) · [查看定价](https://onefeedapi.com/zh/pricing/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=guide_zh)
