# 설정창 하나 만들기

게임에 ModsList API와 ModsSettings API를 설치해야 창을 열 수 있습니다. 예제 빌드에는 두 모드가 필요 없습니다. [실행 예제](../mods/settings_demo/res/scripts/client/gui/mods/mod_settings_demo.py)는 설정을 저장하고 로그로 확인합니다. 실제 HUD를 변경하지 않습니다.

```bash
./tools/build.sh settings_demo 0.1.0
```

게임을 다시 열고 설정창에서 Opacity를 42로 바꾼 뒤 적용하세요. `python.log`에서 `[settings_demo]`와 `opacity=42`를 확인하고 재시작 후 값이 유지되는지 봅니다. API가 없으면 기본값과 설치 안내 로그를 사용합니다. 이 절차는 게임에서 아직 검증하지 않았습니다.

## 게임 DB에서 찾지 못할 때

`scripts.pkg`에는 외부 모드의 정의가 없습니다. 다음은 설치된 1.7.1 패키지로 검증한 명령입니다. 신뢰하는 로컬 파일만 지정하세요. 각 모드마다 다른 이름을 씁니다.

```bash
./tools/wot-index/update.py --mod settings "/게임폴더/mods/버전/izeberg.modssettingsapi_1.7.1.wotmod"
python3 tools/wot-index/lookup.py --mod settings find setModTemplate --json
python3 tools/wot-index/lookup.py --mod settings inspect _ModsSettingsApi.setModTemplate --json
```

공개 래퍼는 `gui/modsSettingsApi/__init__.pyc` 52행에 있습니다. `api.pyc` 109행의 구현과 `skeleton.pyc`의 인터페이스를 구별합니다. 다른 버전에서는 행 번호가 달라질 수 있습니다.

## 연결 규칙

- `from gui.modsSettingsApi import g_modsSettingsApi, templates`로 가져옵니다. `setModTemplate(KEY, template, changed)`는 설정을 반환하고 콜백도 등록합니다. 반환값이 None이면 실패입니다. 같은 콜백을 `registerCallback`으로 중복 등록하지 마세요.
- `changed(linkage, values)`는 먼저 자기 KEY인지 확인합니다. `enabled`는 전체 스위치입니다. 컨트롤은 `column1`과 `column2`에 넣습니다. 각 varName은 고유해야 합니다.
- `templates.createSlider(text, varName, value, min, max, interval)`는 단위를 명시합니다. `createDropdown(text, varName, options, value)`의 값은 0부터 시작하는 인덱스입니다.
- `createCheckbox(text, varName, value)`에는 불리언, `createColorChoice`에는 6자리 HEX 문자열, `createHotkey`에는 키 코드 목록을 전달합니다. 색상 앞의 # 유무를 정규화합니다.

## 업데이트로 인한 초기화 방지

API의 `compareTemplates`는 두 템플릿에 settingsVersion이 모두 있으면 새 값이 더 클 때 교체합니다. 한쪽에 없으면 직렬화한 템플릿 전체를 비교합니다. 교체하면 설정이 기본값으로 돌아갈 수 있습니다. KEY와 표시 이름을 안정적으로 유지하고 구조 변경 때만 settingsVersion을 올립니다. 새 버전의 설정을 구버전으로 덮어쓰지 마세요.

예제는 버전 1에서 alpha를 쓰던 경우를 가정합니다. 등록 전에 `getModSettings`로 기존 값을 읽고, 등록 후 opacity로 옮겨 `updateModSettings`로 저장합니다. 버전 필드가 없는 기존 모드는 이전 템플릿 전체가 필요합니다. 별도 KEY를 쓰는 다른 모드의 값은 가져오지 않습니다.
