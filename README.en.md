# WeChat Channels MCP and batch subtitle export

[简体中文](README.zh-CN.md) · [OneFeedAPI](README.md)

### [Why did two videos produce just one subtitle file?](https://onefeedapi.com/tools/wechat-channels-transcript/?utm_source=github&utm_medium=readme&utm_campaign=wechat-channels-mcp)

Row 1 includes video-001.srt. Row 2 has only video-002.txt because the response lacks timed segments. Keep the transcript and leave the subtitle column blank. Resubmitting the original link can start another paid job.

<!-- task-install -->

## Cut a transcript without paying for a second transcription

[Review instructions](https://github.com/onefeedapi/skills/tree/main/channels-cut-sheet)

```sh
npx skills add onefeedapi/skills --skill channels-cut-sheet
```

Use the cut sheet for an existing transcript. For A at 1–4 s and B at 3.5–6.2 s, the merged clip lasts 5.2 s. Keep both segment IDs. Use the transcript skill only when you need text or an existing job result.

<details>
<summary>Other tasks — choose one command</summary>

[wechat-channels-transcript](https://github.com/onefeedapi/skills/tree/main/wechat-channels-transcript)

`npx skills add onefeedapi/skills --skill wechat-channels-transcript`

[caption-review](https://github.com/onefeedapi/creator-desk/tree/main/caption-review)

`npx skills add onefeedapi/creator-desk --skill caption-review`

[wechat-series-index](https://github.com/onefeedapi/skills/tree/main/wechat-series-index)

`npx skills add onefeedapi/skills --skill wechat-series-index`

[wechat-replay-schedule](https://github.com/onefeedapi/skills/tree/main/wechat-replay-schedule)

`npx skills add onefeedapi/skills --skill wechat-replay-schedule`

</details>

<!-- /task-install -->

## [Batch Channels interviews to text and SRT](examples/workflow/README.md)

Put authorized public share links in editing order in `urls`. Exact duplicates run once. This Python companion runs independently of an MCP client.

```sh
python3 examples/workflow/runner.py
```

Use search to discover interviews or transcript for an authorized share link. Give poll the private job reference and omit it from the final report. Check a quoted interval against the recording before publishing it.

## Try the example and check the result

Run from the repository root.
```sh
node --test server.test.mjs
```
Keep the job private while processing. The placeholder below cannot retrieve a task. Read subtitles from ext.srt when available.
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
Edit the script path in the [client configuration](claude_desktop_config.json) to an absolute path. Restart the client and inspect the transcript operation first.

## Endpoint reference

- [WeChat Channels video search](https://onefeedapi.com/apis/wechat_channels/videos/search/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=reference_en)
- [WeChat Channels video transcript](https://onefeedapi.com/apis/wechat_channels/videos/transcript/get/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=reference_en)

Use only public data you are authorized to process. Sample records are fictional. Live calls may incur charges. Review the price and set a budget before requesting another page.

[Sign up for trial credit](https://onefeedapi.com/en/console/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=guide_en&capability=wechat_channels.videos.transcript.get) · [Pricing](https://onefeedapi.com/pricing/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=guide_en)
