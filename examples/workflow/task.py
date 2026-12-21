import re
import time

NAME = 'channels-subtitles'
COLUMNS = 'sequence text_file subtitle_file'.split()


def plan(c):
    if not isinstance(c['urls'], list) or not all(re.fullmatch(r'https://weixin\.qq\.com/sph/[A-Za-z0-9_-]+', u)
                                                   for u in c['urls']):
        raise ValueError('Expected clean Channels share links')
    return [('wechat_channels/videos/transcript/get', {'url': url}, '0.191429')
            for url in dict.fromkeys(c['urls'])]


def consume(job, response, state, config):
    item = response['data']['item']
    if item.get('status') == 'processing':
        delay = item['retry_after_seconds']
        if not item.get('job') or type(delay) is not int or not 1 <= delay <= 300:
            raise ValueError('Missing task or invalid poll delay')
        state.update(job=item['job'], after=time.time() + delay)
        return False
    if not item.get('text'):
        raise ValueError('No transcript to export')
    name = f"video-{state['index'] + 1:03}"
    srt = (item.get('ext') or {}).get('srt')
    state.setdefault('texts', {})[name + '.txt'] = item['text']
    if srt:
        state['texts'][name + '.srt'] = srt
    state['rows'][name] = dict(sequence=state['index'] + 1, text_file=name + '.txt',
                               subtitle_file=name + '.srt' if srt else '')
    return True


def files(folder, state, save):
    for name, text in state.get('texts', {}).items():
        if not re.fullmatch(r'video-\d+\.(txt|srt)', name):
            raise ValueError('Invalid output name')
        save(folder / name, text)
