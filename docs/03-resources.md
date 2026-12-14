# 참고 자료

> English summary: Links used or found while building the mods. "Read" = I read it while working; "Found" = surfaced by web search and not reviewed in depth.

## 저장소 안에서 시작하기

| 작업 | 준비물 | 네트워크 사용 |
|---|---|---|
| [예제 빌드](../mods/hello_world) | Python 2.7과 [build.py](../tools/build.py) | 준비된 환경에서 로컬 실행 |
| [설치된 게임 분석](../tools/wot-index/README.md) | 로컬 `scripts.pkg`, Linux, Wine, Python 2.7과 3.11 이상 | 로컬 실행 |
| [참고 소스 부분 복제](../tools/fetch-client-source.ps1) | Git과 PowerShell | 외부 저장소 접속 |
| [Python 2.7 준비](../tools/setup-python27.ps1) | PowerShell | NuGet 다운로드 |

아래 링크는 기존 프로젝트의 참고 기록입니다. 이번 로컬 인덱스 검증에서는 외부 링크의 현재 내용과 접근 가능 여부를 확인하지 않았습니다.

## 기존 작업에 사용한 자료 (Read)
- [izeberg/wot-src](https://github.com/izeberg/wot-src): WoT 클라이언트 Python/AS3 소스(EU 브랜치). 기존 EU 사례의 훅 위치 조사에 사용. ASIA 설치본과 차이가 있을 수 있습니다.
- [izeberg/modssettingsapi](https://github.com/izeberg/modssettingsapi): 게임 설정창에 모드 패널을 추가하는 모드. `examples/`의 코드를 참고. 설정창을 열려면 ModsList도 필요하다고 안내돼 있습니다.
- [공식 금지 모드 안내(Fair Play)](https://worldoftanks.com/content/guide/fair_play/prohibited_mods): 배포 전에 확인.
- [NuGet python2 2.7.18](https://www.nuget.org/packages/python2/2.7.18): 설치 없이 쓰는 Python 2.7 (`tools/setup-python27.ps1`).

## 검색에서 발견 (Found, 깊이 검토하지 않음)
- [Wargaming Wiki: Modifications](https://wiki.wargaming.net/en/Modifications): 모드 일반 안내.
- [Tey/wotmods](https://github.com/Tey/wotmods): Python만으로 만든 WoT 모드 모음.
- [PTwr/WoT_Vanillifer](https://github.com/PTwr/WoT_Vanillifer): WoT 모드 예시 저장소.
- [wg-mod (lib.rs)](https://lib.rs/crates/wg-mod): WoT 모드 CLI 도구.
- [Mod Hub 소개(EU)](https://worldoftanks.eu/uk/news/community/mod-hub-spotlight/): 공식 Mod Hub 관련 기사. 등록 규칙은 직접 확인하지 못했습니다.
- [mods-list (GitLab)](https://gitlab.com/wot-public-mods/mods-list): 설정창 모드가 요구하는 의존 모드.

## 이 자료로 만든 모드
- [caffentrager/wot-ramming-fx](https://github.com/caffentrager/wot-ramming-fx): KR-1 램밍 체력바 이펙트 / 충돌 이펙트 모드(실제 적용 예).

## 사용 시 주의
- 링크 내용과 라이선스는 바뀔 수 있으니 사용 전에 직접 확인하세요.
- 다른 사람의 모드를 포함해 재배포하기 전에는 라이선스를 확인해야 합니다.
