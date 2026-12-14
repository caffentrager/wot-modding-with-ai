# WoT 로컬 함수 인덱스

설치한 게임의 `res/packages/scripts.pkg`를 읽어 이 디렉터리에 검색 DB를 만듭니다. 모듈을 실행하지 않고 Python 2.7 코드 객체를 읽습니다. 신뢰하는 로컬 패키지만 사용하세요.

## 첫 실행

Linux에서 Bash, Wine, Python 3.11 이상과 저장소의 Windows용 Python 2.7.18을 사용합니다. [PowerShell 준비 스크립트](../setup-python27.ps1)로 준비한 `tools/py27/` 폴더를 그대로 사용할 수 있습니다. 이미 가지고 있는 NuGet 패키지를 쓸 때는 저장소 루트에서 `python3 -m zipfile -e /경로/python2.zip tools/py27`로 풉니다. 실행 파일이 `tools/py27/tools/python.exe`에 있는지 확인하세요.

```bash
# 저장소 루트에서 실행
export WOT_SCRIPTS_PKG="/게임폴더/res/packages/scripts.pkg"
./tools/wot-index/update.py
python3 tools/wot-index/lookup.py find VehicleMarkerPlugin._updateHealthMarker
```

경로 우선순위는 명령행 인자, `WOT_SCRIPTS_PKG`, `tools/.wot-local/scripts.path` 순입니다. 매번 경로를 지정하고 싶지 않다면 아래처럼 절대 경로를 한 줄로 저장하세요.

```bash
mkdir -p tools/.wot-local
printf '%s\n' "$WOT_SCRIPTS_PKG" > tools/.wot-local/scripts.path
```

`runtime.sh`는 `tools/.wot-local/bin`을 PATH 앞에 추가합니다. Wine을 별도로 설치했다면 그 자리에 Wine의 bin 디렉터리를 심볼릭 링크로 연결할 수 있습니다. Wine 환경은 `WINEPREFIX`, `tools/.wot-local/prefix`, `tools/.wot-wine` 순으로 선택합니다. Windows 경로 `Z:`가 Linux 루트에 연결된 환경을 전제로 합니다. 로컬 설정과 생성물은 Git에서 제외합니다.

## 분석 범위

| 단계 | 결과 | ASIA 2.4.2.1 #1014 예시 |
|---|---|---|
| 1. 정의 추출 | 파일, 클래스, 이름 있는 함수 | 파일 8,686개, 클래스 20,531개, 함수 125,511개 |
| 2. 이름 추출 | 인자, 지역 및 참조 이름 | `functions.sqlite` |
| 3. 디스어셈블 | 모듈·클래스·람다 등을 포함한 코드 객체 | 160,045개 객체, 명령어 5,066,946개 |
| 4. 정적 호출 분석 | `relations.sqlite` | 호출 지점 437,521개 중 단일 대상 추정 106,195개 |

Python 소스 복원과 실행 시간 측정은 포함하지 않습니다. [호출 경로 검색 실습](../../docs/04-local-index.md)에서 실제 예를 확인하세요.

## 함수 카탈로그

summary.md에 입력 패키지의 해시와 집계가 있습니다. functions.sqlite의 functions와 classes 테이블에서 각각 함수와 클래스 정의를 검색할 수 있습니다. CSV는 UTF-8 BOM 형식입니다. battle.csv는 primary.csv 안의 전투·차량·리플레이 항목만 담습니다.

- path와 line은 패키지 내부 경로와 코드 객체의 시작 줄입니다. qualified_name은 중첩 함수까지 포함한 이름입니다.
- parameters는 선언 순서의 인자 이름입니다. 기본값과 타입은 추출하지 않았습니다.
- names는 co_names입니다. 전역 이름, 속성, 저장 대상과 가져온 이름 등이 섞여 있어 호출 여부나 읽기·쓰기를 확정할 수 없습니다.
- locals는 인자를 뺀 지역 이름입니다. freevars와 cellvars는 각각 바깥 스코프에서 참조한 이름과 내부 함수가 공유하는 이름입니다.
- raw.jsonl의 배열 순서는 path, line, class_name, qualified_name, name, parameters, names, freevars, cellvars, locals입니다. classes.jsonl은 path, line, qualified_name, names 순서입니다.
- 이름 있는 중첩 함수와 메서드를 포함합니다. 모듈, 람다, 생성식 등은 제외합니다. 클래스는 Python 2.7 클래스 본문의 이름 테이블을 기준으로 분리했습니다.
- 분류는 classify.py의 경로 규칙으로 정합니다. secondary에도 UI 연결에 필요한 코드가 있습니다. 실제 실행 빈도나 사용 여부를 측정한 결과는 아닙니다.

분류만 변경하려면 이 폴더에서 python3 classify.py /경로/scripts.pkg 를 같은 패키지로 실행합니다. `./rebuild.sh`는 1~2단계만 수행합니다. 전체 갱신에는 `./update.py`를 사용하세요. 기존 결과를 교체하므로 이전 버전을 보관하려면 먼저 복사합니다.

## 3~4단계 디스어셈블과 호출 관계

`tools/wot-index/` 안에서 다음 명령으로 검색합니다. ID는 이번 패키지 기준이며 업데이트하면 바뀔 수 있습니다.

```bash
python3 lookup.py find ArmorFlashlightBattleController._setSettings
python3 lookup.py in 34611
python3 lookup.py out 34611
python3 lookup.py asm 34611
python3 lookup.py symbol getConfig
python3 lookup.py candidates 34611 -n 20
```

- find는 전체 이름 부분 검색, in은 들어오는 단일 추정 연결, out은 미확정 포함 전체 명시적 호출, asm은 명령어 목록입니다. symbol은 마지막 이름이 일치하는 호출 위치, candidates는 이름만 일치하는 정의 목록입니다. 기본 40행, -n -1은 전체입니다.
- relations.sqlite의 nodes에는 모든 코드 객체가 있습니다. 함수의 function_id는 같은 분석본 functions.sqlite의 functions.rowid입니다. asm은 zlib 압축한 UTF-8 텍스트이며 긴 상수 표현은 235자에서 줄였습니다.
- sites는 CALL_FUNCTION 계열 명령어별 기록입니다. offset은 바이트 위치, argc와 kwargs는 명시된 위치·키워드 인자 개수입니다. 별표 인자는 op에서 구분됩니다. edges 뷰에는 대상 경로와 이름이 붙습니다. linked.csv에는 단일 추정 연결만 들어 있습니다.
- same_class는 self/cls의 같은 클래스 정의, module은 같은 파일 전역, qualified는 명시한 클래스, import는 가져온 이름, closure는 중첩 범위 일치입니다. 클래스 호출은 클래스 정의에 연결합니다. 동적 재정의나 상속으로 실제 대상은 달라질 수 있습니다.
- builtin은 Python 2.7 내장 이름 추정, name_only는 이름만 일치, ambiguous는 범위 안에 복수 정의, unmapped는 일치 대상 없음, unknown은 호출 표현식 복원 실패입니다. possible은 후보 수입니다. 이름만 일치한 결과에는 무관한 동명 함수도 포함됩니다.
- 분기 합류점에서는 가상 스택을 비웁니다. 이벤트 등록, 연산자, 프로퍼티, 엔진 내부 호출 및 실제 실행 빈도는 이 그래프만으로 판단할 수 없습니다.
- 재생성은 기존 1~2단계와 같은 패키지로 ./relations.sh /경로/scripts.pkg 를 실행합니다. 새 버전이면 먼저 ./rebuild.sh /경로/scripts.pkg 를 실행합니다. Python 2.7로 코드 객체를 읽고 게임 모듈은 실행하지 않습니다. 신뢰하는 로컬 패키지만 사용하세요.

## 게임 패치 후 전체 갱신

게임 런처에서 패치가 끝난 뒤 아래 명령을 한 번 실행합니다. 실행 중 DB를 수정하는 프로그램은 닫아 주세요.

```bash
./update.py
```

- 위 명령은 `tools/wot-index/`에서 실행합니다. 경로를 저장하지 않았다면 `./update.py "/게임폴더/res/packages/scripts.pkg"`로 실행하세요.
- `--check`는 갱신 필요 여부만 검사합니다. 일치하면 종료 코드 0입니다. 갱신 필요와 일부 오류가 모두 1을 반환하므로 출력도 확인하세요. `--force`는 분석 도구를 바꿨거나 결과를 다시 만들고 싶을 때 사용합니다.
- 패키지 SHA-256과 보고서, 결과 파일 존재 여부 및 DB 함수 수를 확인합니다. 게임 버전만 바뀌고 스크립트가 같으면 생략합니다.
- 별도 작업 폴더에서 1~4단계를 실행하고 무결성과 입력 변경 여부를 검증합니다. 검증 후 기존 결과를 previous- 접두사가 붙은 폴더에 보관하고 파일별로 교체합니다. 교체 도중 전원이 꺼지면 재실행하세요.
- 백업은 자동 삭제하지 않습니다. 분석본 한 세트는 현재 약 400MB입니다. 원본 게임과 설치된 모드는 변경하지 않습니다.
- 자동 감시나 정기 실행은 설정하지 않았습니다. 현재 클라이언트의 Python 2.7 형식용이며 형식이 바뀌면 추출기를 수정해야 할 수 있습니다.

## 짧은 조회와 자동화

저장소 루트 기준입니다. `inspect`에는 정확한 qual 또는 숫자 ID를 넣습니다. find는 부분 이름을 받습니다.

```bash
python3 tools/wot-index/lookup.py find _updateHealthMarker --json -n 5
python3 tools/wot-index/lookup.py inspect VehicleMarkerPlugin._updateHealthMarker --json -n 5
python3 tools/wot-index/diff.py tools/wot-index/previous-XXXXXXXX
```

- `node.id`는 조회 명령에 쓰는 ID입니다. `node.function_id`는 함수 카탈로그와 연결할 때만 씁니다. `function.parameters`는 기본값을 제외한 인자 이름입니다. `incoming`과 `outgoing`의 total과 truncated를 확인합니다. `-n`은 목록별 제한이며 asm에는 적용되지 않습니다.
- find·symbol 검색 결과가 없거나 inspect가 한 대상으로 좁혀지지 않으면 종료 코드 1입니다. 잘못된 ID나 누락된 DB는 2입니다. 유효한 ID의 호출 관계가 0건이면 정상 종료합니다.
- diff.py 첫 인자에는 실제 백업 폴더를 넣습니다. 두 번째 인자는 새 인덱스 폴더이며 생략 시 게임 DB를 씁니다. 경로와 전체 함수명 기준으로 추가·삭제·인자·참조 이름을 비교합니다. 같은 이름이 여러 번 정의되면 줄 순서로 비교합니다. 상수나 본문만 바뀌면 감지하지 못할 수 있습니다.
- [외부 모드](../../docs/05-modssettings-api.md)는 `update.py --mod settings 파일.wotmod`로 생성하고 `lookup.py --mod settings find setModTemplate`로 조회합니다. Python 2.7 pyc가 있는 신뢰하는 패키지만 사용합니다. 결과는 `external/settings/`에 보관하며 게임과 모드 사이의 호출은 자동 연결하지 않습니다.
