# 테스트 순서

저장소 루트에서 실행합니다. Python 3 모의 테스트는 게임 엔진 없이 실행합니다.

```bash
python3 -B -m unittest discover -s tests -v
python3 tools/doctor.py
./tests/build_all.sh
./tools/build.sh settings_demo 0.1.0
python3 tools/validate.py settings_demo --version 0.1.0
```

1. 모의 테스트는 생성 충돌, 설정 등록·이전·변경, 잘못된 패키지, 비교 도구를 검사합니다. 게임 DB가 없으면 해당 조회 테스트는 건너뜁니다.
2. Linux 빌드 테스트는 임시 폴더에서 네 템플릿을 Python 2.7로 컴파일합니다. 저장소에 이미 있는 다른 모드는 빌드하지 않습니다.
3. `validate.py NAME`은 소스 구조를 검사합니다. `--version`을 추가하면 dist의 ZIP 항목, 압축 방식, CRC, 메타데이터와 바이트코드 헤더도 확인합니다. 헤더 검사만으로 최신 소스와 일치하는지 보장할 수 없으므로 먼저 빌드하세요.
4. Windows에서는 [README](../README.md)의 Python 2.7 빌드 명령에서 hello_world를 settings_demo로 바꿉니다. 검증 도구는 Python 3으로 실행합니다.
5. 게임 테스트는 별도입니다. [설정창 테스트](05-modssettings-api.md)에 따라 로딩, 저장, 재시작, 해제와 제거를 확인합니다. 성공하지 않은 항목은 미확인으로 남깁니다.
