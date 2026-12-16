"""Only public endpoints. Never log response bodies or credentials."""
import json
import re
import time
import urllib.request

SITE = 'https://ngolenghia16022006-jpg.github.io/hanngu36vn/'
API = 'https://vordkhxzgvpmuumfiyul.supabase.co'


HEADERS = {'apikey': 'sb_publishable_yrVp1roJ7tdSqV8NO9gVRw_Vz_uJ4ny'}


def get(url, headers=None):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=12) as r:
        return r.read(2000000).decode()


def website():
    html = get(SITE + '?health=' + str(int(time.time())))
    asset = re.search(r'src="/hanngu36vn/(assets/index-[\w-]+\.js)"', html)
    if not asset or 'id="root"' not in html or len(get(SITE + asset[1])) < 100:
        raise ValueError()


def probe():
    def auth():
        if 'external' not in json.loads(get(API + '/auth/v1/settings', HEADERS)):
            raise ValueError()

    def data():
        if not isinstance(json.loads(get(SITE + 'hsk6.json')), (dict, list)):
            raise ValueError()

    results = []
    for label, fn in [('Website', website), ('Từ vựng HSK 6', data), ('Dịch vụ đăng nhập', auth)]:
        for attempt in range(2):
            start = time.monotonic()
            try:
                fn()
                state = 'OK'
                break
            except Exception as exc:
                state = 'HTTP ' + str(exc.code) if hasattr(exc, 'code') else 'Lỗi kết nối hoặc nội dung'
                if not attempt:
                    time.sleep(2)
        results.append(dict(name=label, status=state, ms=round((time.monotonic()-start)*1000)))
    return results


if __name__ == '__main__':
    results = probe()
    for row in results:
        print(row['name'], row['status'], row['ms'], 'ms')
    raise SystemExit(int(any(row['status'] != 'OK' for row in results)))

