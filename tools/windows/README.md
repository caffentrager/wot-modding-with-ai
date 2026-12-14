# Windows PowerShell

저장소 안에 Python 2.7.18 (`tools/py27/tools/python.exe`)과 Python 3.12
(`tools/.wot-local/py312/python.exe`, 표준 라이브러리와 SQLite 포함)을 준비한다.
아래 명령은 저장소 루트에서 실행한다. 자동 다운로드는 없다.

```powershell
.\tools\windows\build_all.ps1
.\tools\windows\build.ps1 settings_demo 0.1.0 -NoDeploy
.\tools\windows\update.ps1 'D:\Games\WoT\res\packages\scripts.pkg'
.\tools\windows\update.ps1 --check
```

- `tests/build_all.sh`에 대응하는 `build_all.ps1`은 임시 폴더에서만 네 템플릿을 빌드하고 검증한다.
- `tools/build.sh`에 대응하는 `build.ps1`은 소스와 완성된 패키지를 검증한다.
- `update.ps1`은 공통 `wot-index/update.py`를 실행한다. Windows에서는
  `build_index.py`가 Wine 없이 추출, 분류, 호출 관계 분석과 보고서 생성을 진행한다.
  경로를 생략하려면 `tools/.wot-local/scripts.path`에 패키지의 절대 경로 한 줄을
  UTF-8(BOM 없음)으로 저장한다. 경로 인자는 자동 저장되지 않는다.

## 개별 모드 자동 설치

`tools/.wot-local/scripts.path`에 게임 패키지 경로를 설정하면 `build.ps1 NAME VERSION`이 검증 후 해당 클라이언트에 설치한다.
`version.xml`과 `paths.xml`의 활성 버전이 일치해야 한다. 같은 모드 ID의 이전 파일은 `tools/.wot-local/backup-*`에 보관한다.
설치를 생략하려면 `-NoDeploy`를 붙인다. `build_all.ps1`은 설치하지 않는다. 실행 중인 클라이언트는 재시작해야 한다.
