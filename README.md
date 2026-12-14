# wot-modding-with-ai

월드 오브 탱크 클라이언트 모드를 만들 때 쓴 예제와 도구를 모았습니다. 처음이라면 **Hello World로 로딩을 확인**하세요. 게임에서 본 동작을 코드에서 찾으려면 **로컬 인덱스**로 시작하세요.

**English summary** — Build a sample WoT mod with Python 2.7 or index an installed client's `scripts.pkg` on Linux with Wine. The index supports function search, disassembly and static call analysis. Game files and generated databases stay local.

## AI와 시작하기

[AGENTS.md](AGENTS.md)의 순서를 따릅니다. Linux에서 [환경 준비](tools/wot-index/README.md)를 마쳤다면 아래 명령으로 새 모드를 만들 수 있습니다. my_demo는 원하는 고유 이름으로 바꾸세요.

```bash
python3 tools/doctor.py
python3 tools/create_mod.py my_demo --template settings
./tools/build.sh my_demo 0.1.0
```

생성기는 기존 폴더를 덮어쓰지 않습니다. `basic`은 로그, `settings`는 설정창, `hotkey`는 F8 입력, `ui`는 로비 알림 예제입니다. 게임 동작은 별도 확인이 필요합니다.

## 무엇부터 할까요?

| 목적 | 시작점 |
|---|---|
| 설정창 붙이기 | [ModsSettings API](docs/05-modssettings-api.md) · [예제](mods/settings_demo) |
| 기능과 이벤트 찾기 | [API 사전](docs/api/README.md) · [훅 패턴](docs/06-hook-patterns.md) |
| 문제 해결 | [오류별 조치](docs/07-debugging.md) · [테스트](docs/08-testing.md) |
| 첫 모드 만들기 | [Hello World](mods/hello_world) · [빌드 스크립트](tools/build.py) |
| AI와 함께 훅 후보 조사하기 | [작업 순서와 프롬프트](docs/01-ai-workflow.md) |
| 체력바와 충돌 효과 이해하기 | [클라이언트 구조와 버전별 확인 범위](docs/02-client-internals.md) |
| 함수와 호출자 찾기 | [검색 실습](docs/04-local-index.md) · [설치와 갱신](tools/wot-index/README.md) |
| 외부 소스와 선택 의존성 확인하기 | [참고 자료](docs/03-resources.md) |

## 예제 빌드 · Windows PowerShell

저장소 루트에서 실행합니다. 첫 명령은 NuGet에서 Python 2.7.18을 받아 `tools/py27`을 교체합니다. 이미 준비했다면 두 번째 명령만 실행하세요.

```powershell
.\tools\setup-python27.ps1
.\tools\py27\tools\python.exe tools\build.py hello_world 0.1.0
```

`dist/example.HelloWorld_0.1.0.wotmod`를 실제 실행하는 게임의 `mods/<버전>/`에 복사합니다. 게임을 시작한 뒤 `python.log`에서 `[HelloWorld] loaded`를 찾으세요. 같은 모드의 이전 버전은 함께 두지 마세요.

## 로컬 인덱스 · Linux와 Wine

Bash, Python 3.11 이상, Wine과 `tools/py27/tools/python.exe`가 필요합니다. [환경 준비](tools/wot-index/README.md) 후 아래 경로를 실제 게임 설치 위치로 바꾸세요.

```bash
./tools/wot-index/update.py "/게임폴더/res/packages/scripts.pkg"
python3 tools/wot-index/lookup.py find VehicleMarkerPlugin._updateHealthMarker
```

패치 후 같은 명령으로 갱신합니다. 패키지와 결과가 일치하면 재구축을 생략합니다. 분석에는 참고 소스 다운로드가 필요 없습니다. DB와 생성 파일은 Git에서 제외합니다.

## 확인 범위와 출처

- **EU 2.4.2**에서 조사한 [램밍 효과 모드](https://github.com/caffentrager/wot-ramming-fx) 사례와 **ASIA 2.4.2.1**에서 검증한 로컬 분석 절차를 구분해 기록했습니다. 다른 빌드에서는 함수와 인자를 다시 확인하세요.
- Claude Code 사용자에게는 [wot-mod-dev](.claude/skills/wot-mod-dev/SKILL.md) 작업 지침이 있습니다. 다른 프로젝트에 옮길 때는 `docs/`와 필요한 도구도 가져가세요.
- 작성자 **cowboy0416** · [MIT License](LICENSE). Wargaming과 무관한 비공식 프로젝트입니다. 게임 파일과 외부 프로젝트에는 각자의 라이선스가 적용됩니다.
