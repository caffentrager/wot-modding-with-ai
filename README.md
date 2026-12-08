# wot-modding-with-ai

AI(Claude Code)와 함께 **월드 오브 탱크(WoT) 클라이언트 모드**를 만든 과정에서 정리한 자료와 도구 모음입니다. (작성자: **cowboy0416**, MIT License)

**English summary:** Notes, scripts and a starter template for building World of Tanks client mods with an AI coding assistant: how to get the client's Python source for reference, find hook points, build a `.wotmod` (Python 2.7 bytecode, uncompressed zip), test, and publish. Everything here was learned while making [wot-ramming-fx](https://github.com/caffentrager/wot-ramming-fx). Unofficial; not affiliated with Wargaming.

## 구성
| 위치 | 내용 |
|---|---|
| [docs/01-ai-workflow.md](docs/01-ai-workflow.md) | AI와 모드를 만드는 작업 순서, 프롬프트 예시, 겪은 시행착오 |
| [docs/02-client-internals.md](docs/02-client-internals.md) | 이번에 소스에서 직접 확인한 클라이언트 구조(훅 위치, 모드 형식) |
| [docs/03-resources.md](docs/03-resources.md) | 참고 링크 (클라이언트 소스, 설정창 API, 공식 규정 등) |
| [tools/build.py](tools/build.py) | `.wotmod` 빌드 스크립트 (Python 2.7 필요) |
| [tools/setup-python27.ps1](tools/setup-python27.ps1) | 설치 없이 Python 2.7을 받아 오는 스크립트 (Windows) |
| [tools/fetch-client-source.ps1](tools/fetch-client-source.ps1) | 참고용 클라이언트 소스를 필요한 폴더만 받아 오는 스크립트 |
| [mods/hello_world](mods/hello_world) | 로그 한 줄만 남기는 최소 예제 모드 (빌드 확인용) |
| [.claude/skills/wot-mod-dev](.claude/skills/wot-mod-dev/SKILL.md) | Claude Code용 스킬: 위 작업 순서와 규칙을 AI가 자동으로 따르게 함 |

### Claude Code 스킬로 쓰기
이 저장소를 열고 작업하면 `wot-mod-dev` 스킬이 자동으로 잡힙니다. 다른 프로젝트에서 쓰려면 `.claude/skills/wot-mod-dev` 폴더를 그 프로젝트의 `.claude/skills/`(또는 `~/.claude/skills/`)에 복사하고, `tools/` 폴더도 함께 가져가세요. (English: copy the `wot-mod-dev` skill folder and `tools/` into your project.)

## 빠른 시작 (Windows / PowerShell)
```powershell
# 1) Python 2.7 준비 (한 번만)
.\tools\setup-python27.ps1

# 2) 예제 모드 빌드
.\tools\py27\tools\python.exe tools\build.py hello_world 0.1.0
# -> dist\example.HelloWorld_0.1.0.wotmod

# 3) (선택) 참고용 클라이언트 소스 받기 - 수백 MB
.\tools\fetch-client-source.ps1
```
빌드된 `.wotmod`를 `<게임폴더>\mods\<게임버전>\`에 복사하고 게임을 켠 뒤 `python.log`에서 `[HelloWorld] loaded`가 보이면 환경이 정상입니다.

## 주의
- 클라이언트 소스는 Wargaming의 저작물이라 이 저장소에 **포함하지 않습니다**. 스크립트로 각자 받아서 참고용으로만 쓰세요.
- 이펙트/표시 같은 외형 모드라도 사용 전 공식 [금지 모드 안내](https://worldoftanks.com/content/guide/fair_play/prohibited_mods)를 확인하세요.
- 여기 적은 내용은 클라이언트 **2.4.2 (EU)** 기준으로 확인했습니다. 다른 서버/버전에서는 다를 수 있습니다. 확인하지 못한 내용은 문서에 "미확인"이라고 표시했습니다.
- 비공식 자료이며 Wargaming과 무관합니다.
