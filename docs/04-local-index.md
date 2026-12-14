# 설치된 클라이언트에서 체력바 호출 경로 찾기

[환경 준비와 첫 갱신](../tools/wot-index/README.md)을 마쳤다면 저장소 루트에서 시작합니다. 아래 숫자는 **ASIA 2.4.2.1 #1014**의 예시입니다. 다른 빌드에서는 첫 검색 결과의 ID를 사용하세요.

## 1. 이름에서 정의로

```bash
python3 tools/wot-index/lookup.py find VehicleMarkerPlugin._updateHealthMarker
```

이 빌드에서는 ID `14686`, 시작 줄 `304`가 나옵니다. 경로는 `scripts/client/gui/Scaleform/daapi/view/battle/shared/markers2d/vehicle_plugins.pyc`입니다. 이름 일부만 입력해도 되지만 여러 결과가 나오면 경로와 클래스까지 비교하세요.

## 2. 호출한 쪽과 호출받은 쪽 구분하기

```bash
python3 tools/wot-index/lookup.py in 14686
python3 tools/wot-index/lookup.py out 14705
python3 tools/wot-index/lookup.py asm 14686
```

`in` 결과에서 `VehicleMarkerPlugin._updateVehicleHealth`의 ID는 `14705`입니다. 이 함수가 571번째 줄, 바이트 오프셋 199에서 `self._updateHealthMarker`를 호출합니다. `out`으로 호출자 쪽에서 같은 위치를 확인하고, `asm`으로 대상의 명령어를 읽을 수 있습니다.

`same_class`는 같은 클래스의 정의를 후보 하나로 좁혔다는 뜻입니다. 상속이나 다른 모드가 실행 중에 동작을 바꾸면 실제 대상은 달라질 수 있습니다.

## 3. 이름은 있는데 연결이 없을 때

```bash
python3 tools/wot-index/lookup.py symbol _updateHealthMarker
python3 tools/wot-index/lookup.py candidates 14705 -n 10
```

`symbol`은 마지막 이름으로 호출 지점을 찾습니다. `candidates`는 지정한 호출자의 `name_only` 지점에 대해 같은 이름의 정의를 나열합니다. 빈 결과만으로 미사용 함수라고 판단할 수 없습니다. 이벤트 콜백, 엔진 호출, 프로퍼티 접근은 명시적 함수 호출 목록에서 빠질 수 있습니다.

## 4. 패치 전후에 무엇을 비교할까?

- `summary.md`의 패키지 해시와 분석 파일 수를 확인합니다.
- 이전 결과가 있으면 `previous-*/`에서 같은 경로와 함수명을 찾습니다. 숫자 ID는 빌드 간 비교 키로 쓰지 않습니다.
- `functions.sqlite`의 `parameters`와 `lookup.py asm` 결과로 인자와 분기 변화를 확인합니다.
- `relations.md`의 호출자 수는 코드 구조를 설명합니다. 프레임당 실행 횟수나 성능 비용을 알려면 별도 런타임 측정이 필요합니다.

이 실습은 Python 호출 경로까지만 확인합니다. 실제 화면 효과는 [테스트 절차](01-ai-workflow.md)에 따라 게임에서 확인하세요.
