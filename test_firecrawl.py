"""Проба Firecrawl (бесплатно 1000 стр./мес): отдаёт ли наши сайты с данными.
Печатает только коды и счётчики; ключ в env FIRECRAWL_API_KEY."""
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

KEY = os.environ.get('FIRECRAWL_API_KEY', '').strip()
SITES = [
    ('halo-list', 'https://www.halooglasi.com/nekretnine/izdavanje-poslovnog-prostora/'
     'beograd?page=2', r'QuidditaEnvironment\.serverListData'),
    ('halo-detail', 'https://www.halooglasi.com/nekretnine/izdavanje-lokala/lokal-u-prizemlju-povrsine-97m2/5425644940528', r'"ValidTo"'),
    ('nek-detail', 'https://www.nekretnine.rs/poslovni-objekti/komercijalni-prostori/izdajem-lokal-od-200m2-u-prometnoj-ulici/NkJ3hhZFyTj/', r'__NEXT_DATA__'),
    ('imobiliare', 'https://www.imobiliare.ro/inchirieri-spatii-comerciale/judetul-cluj/'
     'cluj-napoca', r'/oferta/'),
]


def probe(site):
    name, url, marker = site
    t0 = time.time()
    try:
        r = requests.post('https://api.firecrawl.dev/v2/scrape', timeout=150,
                          headers={'Authorization': f'Bearer {KEY}'},
                          json={'url': url, 'formats': ['rawHtml'], 'maxAge': 0,
                                'timeout': 120000, 'proxy': 'auto'})
        d = r.json()
    except Exception as e:
        return f'{name}: {type(e).__name__}'
    x = d.get('data') or {}
    m = x.get('metadata') or {}
    html = x.get('rawHtml') or ''
    return (f'{name}: api={r.status_code} site={m.get("statusCode")} kb={len(html) // 1024} '
            f'marker={len(re.findall(marker, html))} challenge={"Just a moment" in html[:3000]} '
            f'proxy={m.get("proxyUsed")} credits={m.get("creditsUsed")} '
            f'sec={time.time() - t0:.0f} err={str(d.get("code") or d.get("error"))[:80]}')


if __name__ == '__main__':
    if not KEY:
        sys.exit('FIRECRAWL_API_KEY empty')
    with ThreadPoolExecutor(2) as ex:
        for line in ex.map(probe, SITES):
            print(line, flush=True)
