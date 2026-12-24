# Batch Channels interviews to text and SRT

Put authorized public share links in editing order in `urls`. Exact duplicates run once. This Python companion runs independently of an MCP client.

The first clip returns `processing`. A restart keeps its private job reference and waits for the requested interval before polling with `job` alone. Open `video-001.srt` and check the first cue ends at 2.300 seconds. Clip two has text but no timecodes. Its blank subtitle column is intentional.

Allow $0.191429 per input including the duration check. A successful lookup normally costs $0.02, even when length or balance prevents transcription. Same-account cache hits within 24 hours are free. Stopping the script does not cancel server settlement. Retrieve within 24 hours.

[wechat_channels/videos/transcript/get](https://onefeedapi.com/apis/wechat_channels/videos/transcript/get/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=channels-subtitles) · [wechat_channels/videos/transcript/get](https://onefeedapi.com/apis/wechat_channels/videos/transcript/get/?utm_source=github&utm_medium=referral&utm_campaign=wechat-channels-mcp&utm_content=channels-subtitles)

## Reproduce a stop and restart

Run from the repository root with Python 3.9+ and the standard library. The first command stops after one step. The second resumes it.

```sh
cd examples/workflow
python3 runner.py --steps 1
python3 runner.py
python3 -m unittest -q
```

Compare the [synthetic responses](responses.json) and [expected CSV](expected.csv). No customer data is included. Local mode never sends requests, even if a key is set.

`~/.onefeedapi-examples/channels-subtitles/demo/results.csv`

## Optional paid use

Copy [input.json](input.json) to `my-input.json` in your home folder. Replace the sample values and supply the key through the environment variable `ONEFEED_API_KEY`.

```sh
python3 runner.py --live --input "$HOME/my-input.json" --budget 0.40 --run review01
```

The budget is a cumulative USD ceiling for this run, not the invoice. Successful empty pages may use credits. Failed requests are free. Increase the total with the same run name, input and key to continue. Replace demo in the output path with your run name. Keep state.json private. Resume after interruption with the identical command. Unconfirmed requests reuse the same idempotency key for up to 23 hours. Reconcile older requests before proceeding.
