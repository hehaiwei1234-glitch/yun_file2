# hh 12-31：① 第10集 H3 画图 V2 取消、删掉，不再画；② 追加“第9集 爱妃换声音重拍”（12 个任务：1 个试音＋11 句重拍），
# 用和第 9 集正片一样的分辨率和设置（试音开关开着），追加报错就原样记下；然后做这一集，失败的镜头马上补。
# 复用 yz3.py 里的函数（call / log / redo_bad / run_episode ...）。
import collections, hashlib, json, os, subprocess, time, urllib.parse, urllib.request, uuid
src = open('/root/dfm_v1/yz2/yz3.py', encoding='utf-8').read()
exec(src[:src.index('try:\n    main()')])

W = '/root/dfm_v1/ep09b'
NAME = '大晋篇_第09集_R2_V3_爱妃换声音重拍_V1_贴大晋篇那部剧'
URL = 'https://raw.githubusercontent.com/hehaiwei1234-glitch/yun_file2/main/' + urllib.parse.quote('凡人修仙传/第09集/' + NAME + '.json')
MD5 = '680604c72903a4e360d2a38f72ec6aaa'
MARK = '爱妃换声音重拍'
PARAM_KEYS = ('width', 'height', 'steps', 'turbo', 'upscale', 'upscale_factor', 'seed', 'image_width', 'image_height', 'image_seed')


def cancel_draw():
    for t in call('draw').get('tasks') or []:
        if t.get('name') != '第10集V3_H3画图V2' or t.get('status') == 'done':
            continue
        if t.get('status') == 'running':
            call('draw/stop', {'id': t['id']})
            log('第10集画图V2：点了停止')
            t0 = time.time()
            while time.time() - t0 < 600:
                time.sleep(10)
                x = next((y for y in call('draw').get('tasks') or [] if y['id'] == t['id']), None)
                if not x or x.get('status') != 'running':
                    break
        call('draw/remove', {'id': t['id']})
        log('第10集画图V2：已删掉（画好的', t.get('done'), '张图留着）')
    if os.path.exists('/root/dfm_v1/yz2/draw_h3_task_原设置.json'):
        p = subprocess.run(['python3', '/root/dfm_v1/yz2/draw_h3_task.py', '--back'], capture_output=True, text=True, timeout=300)
        log('画图设置换回原来的：', (p.stdout + p.stderr).strip().replace('\n', '｜'))


def ep9_params():
    s = call('series/' + SID)
    p = call('projects/' + EP9)
    out = {}
    layers = [s.get('video_params') or {}]
    bid = p.get('series_batch_id') or 'initial'
    layers += [b.get('video_params') or {} for b in s.get('batches') or [] if b.get('id') == bid]
    layers.append(p.get('video_params') or {})
    for layer in layers:
        out.update({k: v for k, v in layer.items() if k in PARAM_KEYS and v not in (None, '')})
    out.pop('seed', None); out.pop('image_seed', None)   # 种子不照搬（每个镜头自己的）
    out['voice_sample'] = True                          # hh：这一集的试音开关不要关
    return out


def append():
    os.makedirs(W, exist_ok=True)
    data = urllib.request.urlopen(URL, timeout=300).read()
    if hashlib.md5(data).hexdigest() != MD5:
        raise RuntimeError('下载的稿子校验不对')
    open(W + '/' + NAME + '.json', 'wb').write(data)
    d = data.decode('utf-8-sig')
    s = call('series/' + SID)
    old = [e.get('title') for e in s.get('episodes') or [] if MARK in (e.get('title') or '')]
    if old:
        log('插件里已经有爱妃换声音重拍：', old, '，不再追加'); return
    rows = call('production-draft/assets', {'text': d, 'series_id': SID})['rows']
    over = {x['key']: x['suggested'] for x in rows if x['state'] == 'generate' and x.get('suggested')}
    if over:
        rows = call('production-draft/assets', {'text': d, 'series_id': SID, 'asset_overrides': over})['rows']
    log('爱妃换声音：素材核对', dict(collections.Counter(x['state'] for x in rows)))
    bad = [x for x in rows if x['state'] not in ('matched', 'inherited', 'override')]
    if bad:
        for x in bad:
            log('  报错原文：', x['key'], '｜', x['state'], '｜', x.get('message'))
        raise RuntimeError('有素材找不到，没追加')
    vp = ep9_params()
    log('爱妃换声音：照第9集正片的设置', vp)
    s = call('series/' + SID)
    body = {'input_type': 'production_draft', 'text': d, 'series_id': SID, 'asset_overrides': over, 'batch_kind': 'reshoot',
            'episode_count': 0, 'video_params': vp,
            'voice_sample_params': {'width': 288, 'height': 160, 'steps': 20, 'speed': 1.1},
            'request_id': uuid.uuid4().hex, 'expected_revision': s['revision']}
    p = call('production-draft/preview', body)
    log('爱妃换声音预检：', p.get('episodes'), '集', p.get('tasks'), '个任务，约', round((p.get('seconds') or 0) / 60, 1), '分钟；提醒', p.get('warnings'))
    if p.get('episodes') != 1:
        raise RuntimeError('预检不是 1 集，没追加')
    a = call('series/' + SID + '/append', body)
    log('=== 爱妃换声音重拍 已追加，没报错 ===', a.get('phase') or '', a.get('status') or '')


def main():
    try:
        cancel_draw()
    except Exception as e:
        log('取消第10集画图出问题：', e)
    try:
        append()
    except Exception as e:
        log('爱妃换声音 追加报错（原文）：', e)
        return
    time.sleep(30)
    pid = None
    for _ in range(40):
        pid = find(MARK)
        if pid:
            break
        time.sleep(15)
    if not pid:
        log('追加后找不到这一集'); return
    run_episode(pid, '第9集爱妃换声音重拍')
    log('=== 第9集爱妃换声音重拍 12 个都做完了 ===')


try:
    main()
except Exception as ex:
    log('爱妃换声音 停下了：', ex)
