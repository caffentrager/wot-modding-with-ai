# 클라이언트 구조 메모 (2.4.2 EU 소스에서 확인한 것)

> English summary: Client scripts run on Python 2.7. A `.wotmod` is an uncompressed zip with `meta.xml` and compiled `.pyc` files under `res/scripts/client/gui/mods/`; the game calls `init()`. Below are the code paths verified in the 2.4.2 source while building two mods. Version-specific; re-check on other clients.

출처: [izeberg/wot-src](https://github.com/izeberg/wot-src) EU 브랜치(클라이언트 2.4.2). 줄 번호는 버전마다 달라서 적지 않았습니다. 필요하면 함수 이름으로 검색하세요.

## 모드 파일 형식
- 확장자 `.wotmod` = **압축하지 않은(ZIP_STORED) zip**.
- 안에 들어가는 것:
  - `meta.xml` (`<id>`, `<version>`, `<name>`, `<description>`)
  - `res/scripts/client/gui/mods/mod_*.pyc` (Python 2.7으로 컴파일한 바이트코드)
- 게임이 `mod_*` 모듈을 불러오고 `init()`을 호출, 종료 시 `fini()`를 호출합니다.
- 설치 위치: `<게임폴더>\mods\<게임버전>\`. 로그는 게임 폴더의 `python.log`.
- 바이트코드는 Python 버전에 민감해서 **반드시 2.7로 컴파일**해야 합니다. (`tools/build.py`는 2.7이 아니면 종료합니다.)

## 유용한 함수와 위치 (client scripts)
| 하고 싶은 일 | 위치 |
|---|---|
| 로그 남기기 | `debug_utils.LOG_NOTE`, `LOG_CURRENT_EXCEPTION` |
| 내 차량 정보 | `BigWorld.player().getVehicleDescriptor()` (Avatar.py) |
| 키 입력 받기 | `gui.InputHandler.g_instance.onKeyDown += handler` (`event.key == Keys.KEY_F8`) |
| 전투 채팅에 메시지 | `messenger.MessengerEntry.g_instance.gui.addClientMessage(text)` |
| 로비 알림 | `gui.SystemMessages.pushMessage(text)` |
| 로비 진입 이벤트 | `PlayerEvents.g_playerEvents.onAccountShowGUI` |
| 설정 폴더 경로 | `helpers.getPreferencesDirPath()` |
| 2D 소리 재생 | `SoundGroups.g_instance.playSound2D(eventName)` |
| 전차 데이터 조회 | `items.vehicles.g_list.getIDsByName('ussr:R228_KR_1')`, `g_cache.vehicle(nationID, typeID)` |
| 포탄 피해(알파) | `descriptor.gun.shots[i].shell.armorDamage[0]` (포탄별 일반 피해 최소/최대 쌍의 첫 값) |

## 체력바(머리 위 표식) 이펙트
- 흐름: `VehicleMarkerPlugin._updateVehicleHealth` → `_updateHealthMarker(vehicleID, handle, newHealth, *args)`
  - `args = (damageType, attackReason, improvedRammingAnimationDamage)`
- ActionScript `VehicleMarker.updateHealth`가 아래 조건일 때 램밍 이펙트를 재생합니다.
  - `animDamage >= 0` 이고 `damageType == FROM_PLAYER` 이고 `reason == "ramming"` 이고 `피해량 >= animDamage`
- 그래서 Python에서 `attackReason`을 램밍으로, `animDamage`를 원하는 최소 피해로 바꿔 넘기면 SWF를 고치지 않고 이펙트를 낼 수 있습니다. (RammingFxAll)
- 피해량은 마커가 받는 새 체력과 직전 체력의 차이로 직접 계산해야 소리/기준 판단에 쓸 수 있습니다.

## 전차 충돌 이펙트
- 경로: `Avatar.handleVehicleCollidedVehicle` / `onCollisionWithVehicle` → `Vehicle.showVehicleCollisionEffect` → `Vehicle.showCollisionEffect(name, ...)`
- `showCollisionEffect`는 `self.typeDescriptor.type.effects[name]`에서 이펙트를 찾습니다.
- 일반 충돌 이름: `collisionVehicleLight`, `collisionVehicleHeavy1/2/3`. KR-1에는 전용 `rammingCollisionLight/Heavy`가 있고, 파티클은 `particles/tank/mechanics/improved_ramming_light/heavy.eff`, 소리는 `abl_improv_ram` / `collision_tank_pc`입니다.
- Light/Heavy 선택은 속도 차(KR-1은 `effectSpeedThreshold` 30)로 게임이 정합니다. 모드는 이 선택을 건드리지 않고 이름만 바꿔치기합니다.
- `showRammingEffect`는 서버가 호출하는 경로라서 클라이언트 모드로 바꾸기 어렵습니다(Python 호출처 없음).

## 설정창 (modsSettingsApi, 선택 의존성)
- 예제 코드 기준: `from gui.modsSettingsApi import g_modsSettingsApi`, `setModTemplate(linkage, template, onChanged, onButton)`, `getModSettings(linkage, template)`, `registerCallback(...)`. 컨트롤 종류: `Slider`, `Dropdown`, `CheckBox`, `HotKey`.
- **미확인**: 로드 순서(우리 모드가 먼저 로드될 수 있음), 슬라이더 음수 범위 표시, 2.4.2에서의 실제 동작. 로비 진입 시 한 번 더 등록을 시도하는 방식으로 대비했습니다.

## 한계
- 화면(SWF/AS3) 자체를 바꾸려면 별도 Flash 제작 도구가 필요합니다. Python만으로는 입력값을 바꾸거나 기존 UI를 호출하는 정도가 현실적입니다.
- 서버가 정하는 값(피해량, 이벤트)은 바꿀 수 없고, 바꾸려는 시도는 공정 플레이 규정 위반이 될 수 있습니다.
- 다른 모드가 같은 함수를 후킹하면 서로 영향을 줄 수 있습니다.
