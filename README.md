# 할렐루야 성가대 찬양 차트

할렐루야 성가대 앱의 **찬양듣기** 화면이 읽어 가는 차트예요.

- `praise_chart.json`: CCM·성가 TOP 20 (유튜브 한국 검색 결과 조회수 순)
- 매주 월요일 0시(한국 시간)에 GitHub Actions가 자동으로 새로 만들어요.
- 유튜브 API 키는 이 저장소의 **Settings → Secrets and variables → Actions** 에 `YOUTUBE_API_KEY` 이름으로만 보관해요. 앱에는 키가 들어가지 않아요.
- 바로 새로 만들고 싶으면 **Actions → 주간 찬양 차트 갱신 → Run workflow** 를 누르세요.
