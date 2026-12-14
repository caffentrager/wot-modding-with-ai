# 증상별 첫 확인

| 증상 | 확인할 것 | 다음 행동 |
|---|---|---|
| doctor가 MISSING 출력 | Python 3.11 이상, Wine, Python 2.7 경로 | [준비 절차](../tools/wot-index/README.md)를 따릅니다 |
| scripts.pkg를 못 찾음 | 패치 완료 및 드라이브 연결 | `update.py`에 실제 패키지 절대 경로를 전달합니다 |
| DB 없음 또는 불일치 | 게임과 외부 모드 중 어느 쪽인지 확인 | 같은 인덱스를 `--force`로 갱신합니다 |
| find 결과가 0건 | 함수 이름·버전·인덱스 확인 | 부분 이름이나 `symbol`로 검색합니다. 설정 API는 `--mod settings`가 필요합니다 |
| inspect 후보가 여러 개 | rows의 path와 qual 확인 | 같은 인덱스의 숫자 id로 inspect를 다시 실행합니다 |
| 등록 후 값이 초기화됨 | KEY, settingsVersion, 기존 템플릿 확인 | [설정 이전](05-modssettings-api.md)을 검토합니다 |
| 로그가 전혀 없음 | 실행 중인 클라이언트의 mods 폴더와 버전 확인 | 이전 패키지를 분리하고 Hello World만 테스트합니다 |
| 설정창이 없음 | 두 의존 모드와 python.log 확인 | 먼저 API 로드 오류를 해결하고 게임을 재시작합니다 |
| 빌드는 됐는데 동작하지 않음 | python.log의 첫 Traceback과 모드 접두어 확인 | 원본 이벤트가 발생하는 화면인지 확인하고 변경을 한 개씩 되돌립니다 |

로그 공유 전 계정과 개인 경로를 가립니다. DB 오류와 게임 런타임 오류를 구분해 재현 명령, 버전, 기대 결과, 실제 결과를 기록하세요.
