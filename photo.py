"""Conservative editorial-photo retrieval from Wikimedia Commons.
No scraping of club websites, news-site thumbnails, or Google Images.
Metadata is a screening mechanism, not a guarantee of legal clearance.
"""
import html
import re
from io import BytesIO
from urllib.parse import urlparse
import requests
from PIL import Image

API = "https://commons.wikimedia.org/w/api.php"
UA = "8HaberFutbol/3.0 (editorial Wikimedia Commons photo attribution)"
LIMIT = 8 * 1024 * 1024
# Deliberately exclude ShareAlike, noncommercial, NoDerivatives, unclear PD tags.
LICENSES = {
    "https://creativecommons.org/licenses/by/4.0/": "CC BY 4.0",
    "https://creativecommons.org/licenses/by/3.0/": "CC BY 3.0",
    "https://creativecommons.org/licenses/by/2.5/": "CC BY 2.5",
    "https://creativecommons.org/licenses/by/2.0/": "CC BY 2.0",
    "https://creativecommons.org/publicdomain/zero/1.0/": "CC0 1.0",
}

def plain(value):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", str(value or ""))).split())

def normal(value):
    return " ".join(re.findall(r"\w+", plain(value).casefold()))

def has_subject(subject, text):
    subject = normal(subject)
    return bool(subject) and f" {subject} " in f" {normal(text)} "

def host_is(url, host):
    try:
        p = urlparse(url)
        return p.scheme == "https" and p.hostname == host and not p.username and not p.password
    except ValueError:
        return False

def candidates(subject):
    # The search term is supplied from the source news or match team list.
    q = '"' + subject.replace('"','') + '" football'
    params = {
        'action':'query','format':'json','generator':'search','gsrsearch':q,
        'gsrnamespace':6,'gsrlimit':16,'prop':'imageinfo',
        'iiprop':'url|mime|size|extmetadata','iiurlwidth':1200,
    }
    r = requests.get(API, params=params, headers={'User-Agent':UA}, timeout=15)
    r.raise_for_status()
    data = r.json()
    for page in sorted(data.get('query',{}).get('pages',{}).values(), key=lambda x: x.get('index',999)):
        ii = (page.get('imageinfo') or [{}])[0]
        meta = ii.get('extmetadata', {})
        get = lambda k: plain(meta.get(k,{}).get('value',''))
        title = page.get('title','')
        desc = get('ImageDescription')
        if not has_subject(subject, title+' '+desc): continue
        if re.search(r'\b(logo|crest|badge|icon|map|flag|poster|screenshot|kit design|illustration|signature|emblem|coat of arms)\b', title, re.I): continue
        if ii.get('mime') != 'image/jpeg' or ii.get('width',0) < 450 or ii.get('height',0) < 400: continue
        if get('Restrictions') or get('NonFree').lower() in ('true','1','yes'): continue
        license_url = get('LicenseUrl').replace('http://','https://',1).rstrip('/')+'/'
        if license_url not in LICENSES: continue
        artist = get('Artist')
        if not artist or len(artist)>95 or artist.casefold() in ('unknown','anonymous','unbekannt','n/a','-'): continue
        # Honor special attribution text rather than silently omit it. Skip
        # candidates with an extra credit requirement that cannot fit the card.
        attribution = get('Attribution')
        if attribution and attribution.casefold() != artist.casefold():
            if len(attribution) > 100: continue
            artist = attribution
        file_url = ii.get('descriptionurl','')
        image_url = ii.get('thumburl') or ii.get('url','')
        if not host_is(file_url,'commons.wikimedia.org') or not host_is(image_url,'upload.wikimedia.org'): continue
        yield {'url':image_url,'file_url':file_url,'license_url':license_url,
               'license':LICENSES[license_url],'artist':artist,'subject':subject}

def find_photo(subject):
    subject = plain(subject)
    if not (2 <= len(subject) <= 80): return None
    try:
        for info in candidates(subject):
            try:
                with requests.get(info['url'],headers={'User-Agent':UA},stream=True,timeout=20,allow_redirects=False) as r:
                    if r.status_code != 200: continue
                    if not r.headers.get('Content-Type','').lower().startswith('image/jpeg'): continue
                    buf = bytearray()
                    for chunk in r.iter_content(64*1024):
                        buf.extend(chunk)
                        if len(buf)>LIMIT: break
                    if len(buf)>LIMIT: continue
                with Image.open(BytesIO(buf)) as im:
                    if im.format != 'JPEG' or im.width*im.height>20_000_000: continue
                    im.verify()
                info['data']=bytes(buf)
                print(f"Fotoğraf seçildi: {subject} / {info['license']}")
                return info
            except Exception:
                continue
    except (requests.RequestException, ValueError, TypeError) as ex:
        print(f"Commons fotoğraf araması: {type(ex).__name__}")
    print(f"Uygun lisanslı arşiv fotoğrafı bulunamadı: {subject}")
    return None

def credit_text(info):
    return f"Arşiv fotoğrafı: {info['artist']} · {info['license']} · Wikimedia Commons"

def credit_caption(info):
    return (f"Arşiv fotoğrafı: {info['subject']} ile ilgili görsel; bu haberin/maçın çekimi değildir.\n"
            f"Fotoğraf: {info['artist']} ({info['license']}, Wikimedia Commons). "
            f"Yeniden boyutlandırıldı/kırpıldı.\n{info['file_url']}\n{info['license_url']}")
