"""행복한동산교회 설교 영상 목록 만들기 (GitHub Actions에서 6시간마다 실행).

교회 유튜브 채널의 공개 피드(RSS)에서 최근 영상 10개를 읽어 sermons.json 에 저장합니다.
피드는 API 키가 필요 없습니다. 쇼츠(#shorts)는 뺍니다.
"""
import datetime
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

CHANNEL_ID = 'UCYBPo148AIYyqjFaSJeOIJg'  # @행복한동산교회-z6y
FEED = f'https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sermons.json')
TOP = 10
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015',
      'media': 'http://search.yahoo.com/mrss/'}


def split_title(t):
    """'설교 제목 – 부제｜2026.12.06 주일2부예배' → (제목, 부제, 날짜, 예배)"""
    head, _, tail = t.partition('｜') if '｜' in t else t.partition('|')
    head, tail = head.strip(), tail.strip()
    m = re.match(r'(\d{4})[.\-/](\d{1,2})[.\-/](\d{1,2})\s*(.*)', tail)
    date, service = ('', tail)
    if m:
        date = f'{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}'
        service = m.group(4).strip()
    parts = re.split(r'\s+[–—-]\s+', head, maxsplit=1)
    title = parts[0]
    sub = parts[1] if len(parts) > 1 else ''
    return title, sub, date, service


def main():
    req = urllib.request.Request(FEED, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    items = []
    for e in root.findall('a:entry', NS):
        vid = e.findtext('yt:videoId', default='', namespaces=NS)
        full = (e.findtext('a:title', default='', namespaces=NS) or '').strip()
        link = e.find('a:link', NS)
        href = link.get('href', '') if link is not None else ''
        if not vid or '#shorts' in full.lower() or '/shorts/' in href:
            continue
        title, sub, date, service = split_title(full)
        published = e.findtext('a:published', default='', namespaces=NS)
        items.append({'id': vid, 'title': title, 'subtitle': sub, 'date': date or published[:10],
                      'service': service, 'full': full})
        if len(items) >= TOP:
            break
    if not items:
        print('영상을 찾지 못해 기존 파일을 그대로 둠')
        sys.exit(0)
    data = {
        'updated': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d %H:%M'),
        'channel': '행복한동산교회',
        'items': items,
    }
    old = None
    if os.path.exists(OUT):
        with open(OUT, encoding='utf-8') as f:
            old = json.load(f)
    if old and old.get('items') == items:
        print('새 설교 없음')
        return
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f'설교 {len(items)}개 저장: {items[0]["title"]}')


if __name__ == '__main__':
    main()
