# 거리 측정 앱

OpenStreetMap Nominatim API를 사용하여 출발지와 도착지를 검색하고 두 지점 간 총 거리를 계산하는 웹앱입니다.

## 주요 기능

- 출발지와 도착지 입력
- Nominatim 지오코딩으로 장소 검색
- 두 지점 간 거리를 계산하여 표시
- `지도에서 보기` 버튼으로 OpenStreetMap 길찾기 페이지로 이동
- 로컬 프록시 서버를 통해 CORS 문제를 회피

## 실행 방법

1. `c:\vscodepro\map` 디렉터리로 이동
2. `python server.py` 실행
3. 브라우저에서 `http://127.0.0.1:8000` 열기

## 배포

이 앱은 Netlify에 정적 사이트로 배포할 수 있습니다. `netlify.toml` 파일이 포함되어 있습니다.

## 파일

- `index.html`: 웹앱 UI
- `styles.css`: 스타일
- `script.js`: 거리 계산 및 API 호출 로직
- `server.py`: Nominatim 프록시 서버
- `netlify.toml`: Netlify 배포 설정
