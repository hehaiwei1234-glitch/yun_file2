# hh 12-31：追加第 10 集 V5（凡人修仙传·大晋篇 第 10 集 火熔晶，69 个任务）进“凡人修仙传_大晋篇_第3集开始”。
# 插件里已经有第 10 集 V3/V4 就停下不贴；87 张图＋3 条声音全部放进 H3_import（同名覆盖）；一键关联（只这份稿子）；
# 素材有找不到的（要本地生成的）就停下、原样记下提示；没问题就追加、开始，失败的镜头马上补。
# 复用 yz3.py 里的函数（call / log / redo_bad / run_episode ...）。
import collections, hashlib, json, os, shutil, time, urllib.parse, urllib.request, uuid
src = open('/root/dfm_v1/yz2/yz3.py', encoding='utf-8').read()
exec(src[:src.index('try:\n    main()')])

W = '/root/dfm_v1/e12'
SHA = 'db65671876f4573a2c1c2f6c5ccfb8e5c95f58b4'   # yun_file2 的这一版（文件都在这一版里）
IMG_DIR = 'Dajin_EP12_R2V1_20270101/H3_import/'     # 87 张图（和 yun_file 大晋篇_第10集_V5/H3_import 里的一字不差）
NEW_DIR = '凡人修仙传/第12集/'                    # 稿子＋3 条声音
DRAFT = '大晋篇_第12集_R2_V1_贴大晋篇那部剧.json'
DRAFT_MD5 = '0da41df0fba34ae8f08e8248599b9051'
NEW = ()
MANI = json.load(open(W + '/manifest.json'))
MARK = '第12集'


def gh(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def fetch(path, md5, hf=None):
    hf = hf or (lambda x: hashlib.md5(x).hexdigest())
    q = urllib.parse.quote(path)
    for url in ('https://gh-proxy.com/https://raw.githubusercontent.com/hehaiwei1234-glitch/yun_file2/' + SHA + '/' + q,
                'https://cdn.jsdelivr.net/gh/hehaiwei1234-glitch/yun_file2@' + SHA + '/' + q,
                'https://raw.githubusercontent.com/hehaiwei1234-glitch/yun_file2/' + SHA + '/' + q):
        for k in range(3):
            try:
                data = urllib.request.urlopen(url, timeout=120).read()
                if hf(data) == md5:
                    return data
            except Exception:
                pass
            time.sleep(5)
    raise RuntimeError('下载不下来：' + path)


def main():
    s = call('series/' + SID)
    old = [e.get('title') for e in s.get('episodes') or [] if MARK in (e.get('title') or '').split('：', 1)[-1] or '万年尸焰' in (e.get('title') or '')]
    if old:
        log('第12集：插件里已经有第10集，没贴，等 hh：', old)
        return
    os.makedirs(W + '/H3_import', exist_ok=True)
    d = fetch(NEW_DIR + DRAFT, DRAFT_MD5)
    open(W + '/' + DRAFT, 'wb').write(d)
    def one(item):   # 10 路同时下
        name, md5 = item
        f = W + '/H3_import/' + name
        if os.path.exists(f) and gh(open(f, 'rb').read()) == md5:
            return
        open(f, 'wb').write(fetch(IMG_DIR + name, md5, gh))
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(10) as ex:
        list(ex.map(one, MANI.items()))
    log('第12集：稿子和', len(MANI), '个文件都下载好了，校验对')
    cnt = collections.Counter()
    for name in MANI:
        dst = os.path.join(DST, name)
        if os.path.exists(dst):
            same = gh(open(dst, 'rb').read()) == MANI[name]
            cnt['一样' if same else '覆盖'] += 1
            if same:
                continue
        else:
            cnt['新放'] += 1
        shutil.copy2(W + '/H3_import/' + name, dst)
    log('第12集：放进 H3_import', dict(cnt))
    text = d.decode('utf-8-sig')
    r = call('assets-link', {'folder': 'H3_import', 'replace': True, 'draft_text': text})
    json.dump(r, open(W + '/link_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    log('第12集 一键关联：', {k: len(r.get(k) or []) for k in ('created', 'replaced', 'skipped', 'kept', 'collisions', 'missing')}, '；missing：', r.get('missing'))
    rows = call('production-draft/assets', {'text': text, 'series_id': SID})['rows']
    json.dump(rows, open(W + '/asset_rows.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    log('第12集 素材核对：', dict(collections.Counter(x['state'] for x in rows)))
    bad = [x for x in rows if x['state'] not in ('matched', 'inherited', 'override')]
    if bad:
        for x in bad:
            log('  提示原文：', x['key'], '｜', x['state'], '｜', x.get('message'))
        log('第12集：有图找不到，没贴，等 hh')
        return
    vp = ep9_params()
    log('第12集：照第9集正片的设置', vp)
    s = call('series/' + SID)
    body = {'input_type': 'production_draft', 'text': text, 'series_id': SID, 'asset_overrides': {}, 'batch_kind': 'main',
            'episode_count': 0, 'video_params': vp,
            'voice_sample_params': {'width': 288, 'height': 160, 'steps': 20, 'speed': 1.1},
            'request_id': uuid.uuid4().hex, 'expected_revision': s['revision']}
    p = call('production-draft/preview', body)
    log('第12集 预检：', p.get('episodes'), '集', p.get('tasks'), '个任务，约', round((p.get('seconds') or 0) / 60, 1), '分钟；跑的时候要现画的图', p.get('new_images'), '；提醒', p.get('warnings'))
    if p.get('episodes') != 1 or p.get('new_images'):
        log('第12集：预检不对（不是 1 集，或有要现画的图），没贴，等 hh')
        return
    a = call('series/' + SID + '/append', body)
    log('=== 第12集 已追加，没报错 ===', a.get('phase') or '', a.get('status') or '')
    ep11 = find('黄沙阵')
    log('第12集：排在第11集后面，等第11集做完再开始')
    while call('projects/' + ep11).get('status') != 'complete':
        time.sleep(60)
    time.sleep(60)
    try:
        call('series/' + SID + '/start', {})
        log('第11集做完了，点了整剧“开始”')
    except RuntimeError as e:
        log('整剧开始：', e)
    pid = None
    for _ in range(40):
        pid = find('万年尸焰') or find('：第12集')
        if pid:
            break
        time.sleep(15)
    if not pid:
        log('追加后找不到第10集'); return
    run_episode(pid, '第12集')
    log('=== 第12集 69 个都做完了 ===')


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


try:
    main()
except Exception as ex:
    log('第12集 停下了：', ex)
