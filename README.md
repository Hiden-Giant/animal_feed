# 사료나라 사료원료 사이트 (운영: 주식회사 빅블루웨이브)

축산농가(자가배합)용 단미사료 유통 사이트입니다. 서버가 필요 없는 정적 사이트라서 `index.html`을 브라우저로 열면 바로 볼 수 있습니다.

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 홈 (견적 요청 폼 포함) |
| `catalog.html` | 원료 도감 목록 (분류·벌크 필터) |
| `products/*.html` | 원료별 상세 페이지 20장 |
| `news.html`, `news/*.html` | 출고 소식 목록과 글 |
| `quote-done.html` | 견적 요청 완료 화면 |
| `privacy.html` | 개인정보처리방침 (초안) |
| `data/ingredients.json` | 원료 20종 내용 |
| `data/site.json` | 회사 정보 (전화, 주소, 사업자번호 등) |
| `assets/` | 스타일(`style.css`), 동작(`app.js`), 사진(`img/`) |
| `build.py` | 위 데이터로 모든 페이지를 다시 만드는 스크립트 |

## 내용 고치는 방법

1. `data/site.json`의 대괄호 값(대표번호, 대표자명, 사업자등록번호, 주소 등)을 실제 값으로 바꿉니다.
   - `phoneTel`에 숫자만 넣으면(예: `0311234567`) 전화 버튼이 바로 전화 걸기로 바뀝니다.
2. 원료 설명을 고치려면 `data/ingredients.json`을 수정합니다. `[확인]` 표시는 공급사 확인이 필요한 칸입니다.
3. 터미널에서 `python build.py`를 실행하면 모든 페이지가 다시 만들어집니다. HTML을 직접 고치면 다음 실행 때 덮어쓰이니 데이터 파일만 고치세요.

## 사진 넣기

`assets/img/` 폴더에 아래 이름으로 사진을 넣으면 자동으로 표시됩니다. `.jpg`나 `.png` 모두 됩니다. 사진이 없으면 무늬 배경이 대신 나옵니다.

Figma 시안의 "임시 이미지 (나중에 교체)" 영역에 같은 이름의 임시 사진 17장이 있습니다. 실제 사진이 준비되기 전까지는 그 사진을 내보내 아래 이름으로 넣어도 됩니다.

| 파일명 | 들어가는 곳 |
|---|---|
| `truck` | 홈 첫 화면, 출고 소식 대표 사진 |
| `danbaekpi` | 단백피 |
| `danbaekpi-import` | 단백피(수입) |
| `daedu` | 대두박 |
| `sobaekpi` | 소맥피 |
| `ddgs` | DDGS |
| `beet` | 비트펄프펠렛 |
| `cornfiber` | 콘화이버펠렛 |
| `homa` | 호마박(깻묵) |
| `myeonsil` | 면실 |
| `almond` | 아몬드피 |
| `wine` | 와인박 |
| `hand` | 단백피 상세 — 손에 쥔 근접 사진 |
| `bag` | 원료 상세 — 포대 외관 |
| `loading` | 원료 상세 — 상차 모습, 출고 소식 |
| `bag-stack` | 출고 소식 — 포대 적재·재고 |
| `two-pellets` | 출고 소식 — 두 펠렛 비교 |

다른 원료 사진을 추가하려면 `data/ingredients.json`의 해당 원료 `img` 값에 파일명을 적고 `build.py`를 실행합니다.

## 이번 주 수급 현황 바꾸기

홈 첫 화면의 "이번 주 수급 현황"과 원료 상세 페이지의 수급 표시는 `data/supply.json`에서 바꿉니다. 원료마다 `slug`(원료 주소 이름)와 `status`(원활 / 보통 / 빠듯), 필요하면 `note`(한 줄 메모)를 적고 `build.py`를 실행합니다. 지금 들어 있는 값은 `[예시]`입니다.

## 링크 미리보기 이미지 · 파비콘 · 모바일용 사진

`python tools/make_images.py`를 실행하면 링크를 보낼 때 뜨는 안내 이미지(`assets/og.jpg`), 파비콘(`favicon.ico`와 아이콘 2개), 휴대폰용으로 줄인 사진(`assets/img/sm/`)을 만듭니다. Pillow가 필요합니다(`pip install pillow`). 사진을 바꾸거나 `data/site.json`의 사이트 이름(`brand`, `brandEn`)·주소(`domain`)를 바꾼 뒤에는 이 스크립트와 `build.py`를 차례로 실행합니다.

## 견적 요청 접수

폼을 제출하면 내용이 `data/site.json`의 `quoteEndpoint` 주소로 JSON(POST) 전송됩니다. 지금은 FormSubmit(`https://formsubmit.co/ajax/받는이메일`)을 써서 대표 이메일로 전달합니다. 받는 이메일을 처음 쓰거나 바꾸면, 첫 견적 요청 때 그 이메일로 오는 확인 메일의 활성화 링크를 한 번 눌러야 이후 요청이 전달됩니다. 주소를 바꾼 뒤에는 `build.py`를 실행합니다. `quoteEndpoint`를 비우면 전송 없이 완료 화면만 보여 줍니다.

## 공개 전 확인할 것

- `data/site.json`의 `domain`을 실제 도메인으로 바꾸고 `build.py`를 실행합니다. `sitemap.xml`과 `robots.txt`가 함께 갱신됩니다.
- 네이버 서치어드바이저에 사이트를 등록하고 `sitemap.xml`을 제출합니다.
- `privacy.html`은 초안입니다. 실제 운영 방식에 맞게 검토합니다.
- 출고 소식의 글은 `[예시]`입니다. 실제 글로 교체합니다.
