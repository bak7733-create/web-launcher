"""새 웹앱 런처 페이지 일괄 생성 (설치 페이지 + 바로가기 페이지 + 아이콘).
사용: python3 tools/new_app.py <키> "<앱 이름>" "<짧은 이름>" "#RRGGBB" "<소속 · 앱 설치 화면>" <아이콘1024.png> [템플릿키=yt]
- 아이콘1024.png: 1024×1024, 둥근 사각 배경 포함(모서리 투명 가능) — 설치용 <키>-p*.png, 바로가기용 <키>-s*.png 둘 다 만듦
- 끝나면 a/index.html 목록에 타일을 직접 추가하고, 개인 설치 링크 = …/web-launcher/a/<키>.html#k=<배포ID>
"""
import sys, os, re, subprocess
from PIL import Image
k, name, short, color, sub, icon = sys.argv[1:7]
t = sys.argv[7] if len(sys.argv) > 7 else 'yt'
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'a')
p = lambda n: os.path.join(A, n)
src = Image.open(icon).convert('RGBA').resize((1024, 1024), Image.LANCZOS)
for s in (180, 192, 512):
    src.resize((s, s), Image.LANCZOS).save(p(f'{k}-p{s}.png'))
    src.resize((s, s), Image.LANCZOS).save(p(f'{k}-{s}.png'))
tc = re.search(r'theme-color" content="([^"]+)', open(p(f'{t}-open.html'), encoding='utf-8').read()).group(1)
tn = re.search(r'"name":"([^"]+)","short_name":"([^"]+)"', open(p(f'{t}-p.webmanifest'), encoding='utf-8').read())
tsub = re.search(r'<p>([^<]*앱 설치 화면)</p>', open(p(f'{t}.html'), encoding='utf-8').read()).group(1)
def conv(s):
    s = s.replace(f'{t}-', f'{k}-').replace(f'_{t}"', f'_{k}"').replace(f'/a/{t}"', f'/a/{k}"')
    s = s.replace(tn.group(1), name).replace(tn.group(2), short).replace(tc, color).replace(tsub, sub)
    return s
for f in ('', '-open', '-go'):
    open(p(f'{k}{f}.html'), 'w', encoding='utf-8').write(conv(open(p(f'{t}{f}.html'), encoding='utf-8').read()))
for f in ('-p', ''):
    open(p(f'{k}{f}.webmanifest'), 'w', encoding='utf-8').write(conv(open(p(f'{t}{f}.webmanifest'), encoding='utf-8').read()))
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_shortcut.py'), k], check=True)
print('완료:', k, '→ a/index.html 타일 추가 후 업로드')
