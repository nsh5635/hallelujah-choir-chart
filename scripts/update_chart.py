"""할렐루야 성가대 찬양듣기 차트 만들기 (매주 GitHub Actions에서 실행).

유튜브 데이터 API로 'CCM'과 '성가' 검색 결과를 조회수 순으로 모아
1~20위를 praise_chart.json 에 저장합니다.
API 키는 저장소의 Secrets(YOUTUBE_API_KEY)에서만 읽습니다.
다른 앱에서 재생이 막힌 영상은 처음부터 빼고 고릅니다.
"""
import datetime
import json
import os
import sys
import urllib.parse
import urllib.request

API = 'https://www.googleapis.com/youtube/v3/'
KEY = os.environ.get('YOUTUBE_API_KEY', '').strip()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'praise_chart.json')

CHARTS = [
    {'key': 'ccm', 'title': 'CCM', 'query': 'CCM 찬양'},
    {'key': 'choir', 'title': '성가', 'query': '성가대 찬양'},
]
TOP = 20


def call(path, **params):
    params['key'] = KEY
    url = API + path + '?' + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def views_label(n):
    if n >= 100_000_000:
        return f'{n / 100_000_000:.1f}억'.replace('.0억', '억')
    if n >= 10_000:
        return f'{n // 10_000}만'
    return f'{n:,}'


def build(chart):
    found = call('search', part='id', q=chart['query'], type='video', order='viewCount',
                 regionCode='KR', relevanceLanguage='ko', videoEmbeddable='true',
                 safeSearch='moderate', maxResults=50)
    ids = [it['id']['videoId'] for it in found.get('items', []) if it.get('id', {}).get('videoId')]
    if not ids:
        return []
    info = call('videos', part='snippet,statistics,status', id=','.join(ids), maxResults=50)
    rows = []
    for v in info.get('items', []):
        st = v.get('status', {})
        if not st.get('embeddable', True) or st.get('privacyStatus') != 'public':
            continue
        n = int(v.get('statistics', {}).get('viewCount', 0))
        sn = v['snippet']
        rows.append((n, {
            'id': v['id'],
            'title': sn.get('title', ''),
            'channel': sn.get('channelTitle', ''),
            'views': views_label(n),
        }))
    rows.sort(key=lambda r: r[0], reverse=True)
    return [r[1] for r in rows[:TOP]]


def main():
    if not KEY:
        sys.exit('YOUTUBE_API_KEY 가 없어요. 저장소 Settings > Secrets 에 넣어 주세요.')
    kst = datetime.timezone(datetime.timedelta(hours=9))
    charts = []
    for c in CHARTS:
        items = build(c)
        print(c['title'], len(items), '곡')
        if len(items) < 10:
            # 이상한 결과로 기존 차트를 덮어쓰지 않음
            sys.exit(f"{c['title']} 차트 결과가 너무 적어요 ({len(items)}곡). 이번 주는 그대로 둡니다.")
        charts.append({**c, 'items': items})
    data = {
        'updated': datetime.datetime.now(kst).strftime('%Y-%m-%d'),
        'basis': '유튜브 한국 검색 결과 조회수 순',
        'charts': charts,
    }
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('저장:', os.path.normpath(OUT))


if __name__ == '__main__':
    main()
