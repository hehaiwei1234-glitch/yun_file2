# hh 01-01：第11集当前这个镜头做完后先停；插入“雪原夜景 航拍 V2”（4 个任务，按顺序、上一个采用再跑下一个）；
# 做完马上接着做第11集（失败的镜头马上补）。复用 yz3.py 里的函数。
import collections, hashlib, json, os, time, urllib.parse, urllib.request, uuid
src = open('/root/dfm_v1/yz2/yz3.py', encoding='utf-8').read()
exec(src[:src.index('try:\n    main()')])

W = '/root/dfm_v1/xy2'
NAME = '雪原夜景_航拍_V2_贴大晋篇那部剧.json'
MD5 = '4f3b877c994aa1a0a2e7467323819ee6'
SHA = '0de17f610c09a3bd03bcfbacfd4288496e75cba7'
PATH = urllib.parse.quote('凡人修仙传/雪原夜景_航拍/' + NAME)


def download():
    for url in ('https://gh-proxy.com/https://raw.githubusercontent.com/hehaiwei1234-glitch/yun_file2/' + SHA + '/' + PATH,
                'https://cdn.jsdelivr.net/gh/hehaiwei1234-glitch/yun_file2@' + SHA + '/' + PATH):
        for k in range(3):
            try:
                d = urllib.request.urlopen(url, timeout=60).read()
                if hashlib.md5(d).hexdigest() == MD5:
                    return d
            except Exception:
                pass
            time.sleep(5)
    raise RuntimeError('稿子下载不下来')


def ep9_params():
    s = call('series/' + SID)
    p = call('projects/' + EP9)
    out, keys = {}, ('width', 'height', 'steps', 'turbo', 'upscale', 'upscale_factor', 'image_width', 'image_height')
    bid = p.get('series_batch_id') or 'initial'
    layers = [s.get('video_params') or {}] + [b.get('video_params') or {} for b in s.get('batches') or [] if b.get('id') == bid] + [p.get('video_params') or {}]
    for layer in layers:
        out.update({k: v for k, v in layer.items() if k in keys and v not in (None, '')})
    out['voice_sample'] = True
    return out


def main():
    ep11 = find('黄沙阵')
    os.makedirs(W, exist_ok=True)
    d = download()
    open(W + '/' + NAME, 'wb').write(d)
    text = d.decode('utf-8-sig')
    # 1. 第11集当前镜头做完后先停
    p = call('projects/' + ep11)
    if p.get('status') in ('running', 'queued'):
        call('projects/' + ep11 + '/pause', {})
    log('hh：插雪原夜景航拍V2。第11集当前这个镜头做完后先停')
    p = wait_idle(ep11, 60)
    done = sum(1 for c in p['clips'] if c.get('status') == 'complete')
    call('tasks/skip', {'key': 'ep:' + ep11, 'skip': True})
    log(f'第11集停在 {done}/68，先设成“不执行”，雪原夜景做完再放回')
    # 2. 追加雪原夜景 V2
    s = call('series/' + SID)
    if not [e for e in s.get('episodes') or [] if '雪原夜景' in (e.get('title') or '') and 'V2' in (e.get('title') or '')]:
        rows = call('production-draft/assets', {'text': text, 'series_id': SID})['rows']
        log('雪原夜景V2 素材核对：', dict(collections.Counter(x['state'] for x in rows)))
        bad = [x for x in rows if x['state'] not in ('matched', 'inherited', 'override')]
        if bad:
            for x in bad:
                log('  提示原文：', x['key'], '｜', x['state'], '｜', x.get('message'))
            raise RuntimeError('雪原夜景V2 有图找不到，没贴')
        body = {'input_type': 'production_draft', 'text': text, 'series_id': SID, 'asset_overrides': {}, 'batch_kind': 'test',
                'episode_count': 0, 'video_params': ep9_params(),
                'voice_sample_params': {'width': 288, 'height': 160, 'steps': 20, 'speed': 1.1},
                'request_id': uuid.uuid4().hex, 'expected_revision': s['revision']}
        pv = call('production-draft/preview', body)
        log('雪原夜景V2 预检：', pv.get('episodes'), '集', pv.get('tasks'), '个任务；要现画的图', pv.get('new_images'), '；提醒', pv.get('warnings'))
        if pv.get('episodes') != 1 or pv.get('new_images'):
            raise RuntimeError('雪原夜景V2 预检不对，没贴')
        a = call('series/' + SID + '/append', body)
        log('=== 雪原夜景V2 已追加，没报错 ===', a.get('phase') or '')
        time.sleep(20)
        try:
            call('series/' + SID + '/start', {})
        except RuntimeError as e:
            log('整剧开始没成功：', e)
    xid = None
    for _ in range(40):
        xid = find('雪原夜景')
        if xid and xid != ep11:
            break
        time.sleep(15)
    run_episode(xid, '雪原夜景V2')
    log('=== 雪原夜景V2 4 个都做完了 ===')


try:
    main()
except Exception as ex:
    log('雪原夜景V2 停下了：', ex)
finally:
    try:
        ep11 = find('黄沙阵')
        call('tasks/skip', {'key': 'ep:' + ep11, 'skip': False})
        log('第11集放回，接着做')
        time.sleep(20)
        run_episode(ep11, '第11集')
        log('=== 第11集 都做完了 ===')
    except Exception as ex:
        log('第11集 盯的脚本停下了：', ex)
