# 기능별 API 사전

저장소 루트에서 `python3 tools/wot-index/lookup.py find 검색어 --json -n 5`를 실행합니다. 원하는 경로를 찾으면 find 검색어를 inspect ID로 바꿉니다. 아래 검색어는 ASIA 2.4.2.1에서 확인한 정의 또는 조사 시작점입니다. 이벤트 속성은 함수 검색에 나오지 않을 수 있습니다.

| 기능 | 검색어 또는 참조 | 적용 예시와 주의점 |
|---|---|---|
| 로그 | `LOG_NOTE` | `scripts/common/debug_utils.pyc`. [최소 예제](../../mods/hello_world/res/scripts/client/gui/mods/mod_hello_world.py) |
| 로비 | `pushMessage` | `scripts/client/gui/SystemMessages.pyc`와 Scaleform 메서드를 구분합니다. [알림](../../templates/ui.py.in) |
| 설정 | `getPreferencesDirPath` | `scripts/client/helpers/__init__.pyc`. 외부 [설정창](../05-modssettings-api.md)은 별도 DB입니다 |
| 입력 | `gui.InputHandler.g_instance.onKeyDown` | EU 사례의 이벤트입니다. [F8 예제](../../templates/hotkey.py.in) |
| 소리 | `SoundGroups.playSound2D` | `scripts/client/SoundGroups.pyc`. 이벤트 이름과 사운드 뱅크 로드는 게임에서 확인합니다 |
| 마커 | `VehicleMarkerPlugin._updateHealthMarker` | [호출자 조사](../04-local-index.md) |
| 이벤트 | `PlayerEvents.g_playerEvents.onAccountShowGUI` | 같은 이름의 메서드가 여럿입니다. [구독과 해제](../06-hook-patterns.md)를 확인합니다 |

인덱스의 parameters에는 기본값이 표시되지 않습니다. 인자 수를 결정하려면 실제 호출 예시와 해당 빌드의 소스를 대조하세요.
