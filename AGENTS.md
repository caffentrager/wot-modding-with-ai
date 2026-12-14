# WoT 모드 작업 순서

저장소 루트에서 한 단계씩 실행한다. 명령의 출력과 종료 코드를 확인한 후 다음 단계로 간다. 외부 자료가 필요하면 먼저 사용자의 허락을 받는다.

1. **환경** — Linux에서는 `python3 tools/doctor.py`가 모두 OK인지 확인한다. Windows 빌드는 [README](README.md)를 따른다. 다운로드는 자동으로 실행하지 않는다.
2. **목표** — 표시 위치, 발생 시점, 원하는 변화 중 빠진 정보만 묻는다. [기능별 사전](docs/api/README.md)에서 검색할 이름을 하나 고른다.
3. **근거** — 게임 API를 쓴다면 `python3 tools/doctor.py --index`로 확인한다. 갱신 필요 시 `./tools/wot-index/update.py`를 실행한다. `python3 tools/wot-index/lookup.py find 이름 --json`으로 경로와 ID를 고르고 `inspect ID --json -n 5`로 인자와 호출 관계를 확인한다. 외부 API는 [별도 인덱스](docs/05-modssettings-api.md)를 사용한다. 검색 결과가 없으면 API를 지어내지 않는다. 기본값과 타입은 인덱스가 복원하지 않는다.
4. **생성** — 새 모드는 `python3 tools/create_mod.py my_demo --template settings`로 시작한다. my_demo를 고유한 이름으로 바꾼다. basic은 로그, settings는 설정창, hotkey는 F8 로그, ui는 로비 알림이다. 기존 모드라면 해당 폴더만 수정한다.
5. **구현** — 게임 안에서 실행되는 코드는 Python 2.7 문법을 사용한다. [이벤트와 훅](docs/06-hook-patterns.md)을 따른다. 화면 효과 범위에서 원본 동작을 유지하고 서버 결정값이나 숨겨진 정보를 변경하거나 노출하지 않는다.
6. **검증** — `python3 tools/validate.py my_demo` 후 `./tools/build.sh my_demo 0.1.0`을 실행한다. 마지막 줄의 OK와 dist 파일명을 확인한다. 실패하면 [오류별 조치](docs/07-debugging.md)를 따른다.
7. **보고** — 변경 파일, 확인한 근거 경로와 줄 번호, 패키지 위치, 테스트 결과, 게임에서 확인하지 못한 항목을 구분한다. DB·백업·원본 게임 파일과 다른 작업의 모드를 커밋하지 않는다. 업로드는 사용자가 허가한 경우만 한다.
