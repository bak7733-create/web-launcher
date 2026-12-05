"""바로가기(홈 화면에 추가 › 바로가기 만들기)용 페이지·아이콘 생성기.
사용: python3 tools/make_shortcut.py [키 ...]   (키 생략 시 a/*-open.html 전부)
- a/<키>-s180/192/512.png : 투명 모서리 없는 꽉 찬 정사각 아이콘(런처가 모양을 깎음)
- a/<키>-sc.html          : manifest 없는 바로가기 전용 페이지 → Chrome이 apple-touch-icon/아이콘을 그대로 사용
- a/<키>.html             : '바로가기 만들 화면으로' 링크를 <키>-sc.html로 연결
"""
import glob, re, sys, os, time
V = time.strftime('%y%m%d%H%M')  # 캐시·실패 기록 무효화용 버전
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'a')
keys = sys.argv[1:] or [os.path.basename(f)[:-10] for f in sorted(glob.glob(os.path.join(A, '*-open.html')))]
for k in keys:
    p = lambda n: os.path.join(A, n)
    src = Image.open(p(f'{k}-p512.png')).convert('RGBA')
    # 아이콘 배경색 = 위쪽 가장자리 안쪽 첫 불투명 픽셀
    y0 = next(y for y in range(0, 200) if src.getpixel((256, y))[3] == 255)
    bg = src.getpixel((256, y0 + 8))
    full = Image.new('RGBA', src.size, bg)
    full.alpha_composite(src)
    full = full.convert('RGB')
    for s in (180, 192, 512):
        full.resize((s, s), Image.LANCZOS).save(p(f'{k}-s{s}.png'), optimize=True)
    h = open(p(f'{k}-open.html'), encoding='utf-8').read()
    h = re.sub(r'<link rel="manifest"[^>]*>', '', h)
    h = re.sub(r'<link rel="apple-touch-icon"[^>]*>', f'<link rel="apple-touch-icon" sizes="180x180" href="{k}-s180.png?v={V}"><link rel="apple-touch-icon-precomposed" sizes="180x180" href="{k}-s180.png?v={V}">', h)
    h = re.sub(r'<link rel="icon" type="image/png" sizes="192x192"[^>]*>', f'<link rel="icon" type="image/png" sizes="192x192" href="{k}-s192.png?v={V}">', h)
    h = re.sub(r'<link rel="icon" type="image/png" sizes="512x512"[^>]*>', f'<link rel="icon" type="image/png" sizes="512x512" href="{k}-s512.png?v={V}">', h)
    h = h.replace(f'<img src="{k}-p512.png"', f'<img src="{k}-s512.png?v={V}"')
    h = h.replace('<meta name="mobile-web-app-capable" content="yes">', '')
    assert 'manifest' not in h and f'{k}-s180.png' in h, k
    open(p(f'{k}-sc.html'), 'w', encoding='utf-8').write(h)
    m = open(p(f'{k}.html'), encoding='utf-8').read()
    m2 = re.sub(f'id="sc" href="{k}-(open|sc)\\.html[^"]*"', f'id="sc" href="{k}-sc.html?v={V}"', m)
    open(p(f'{k}.html'), 'w', encoding='utf-8').write(m2)
    print(k, bg[:3], 'link 변경' if m2 != m else '링크 이미 연결')
