# 이벤트와 훅

먼저 이벤트를 찾습니다. 이벤트가 있으면 [로비 예제](../templates/ui.py.in)처럼 init에서 한 번만 구독하고 fini에서 같은 콜백을 해제합니다. 인스턴스가 바뀔 수 있으면 [키 입력 예제](../templates/hotkey.py.in)처럼 등록한 객체를 보존합니다.

기존 함수의 반환값을 관찰해야 할 때는 다음 패턴을 사용합니다. original은 교체 전에 저장한 함수입니다. 실제 함수 이름과 인자는 `inspect`로 확인합니다.

```python
def wrapped(self, *args, **kwargs):
    result = original(self, *args, **kwargs)
    try:
        observe(result)
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return result
```

- 원본은 한 번만 호출합니다. 원본에서 발생한 예외와 모드가 추가한 처리의 예외를 구분합니다.
- 공유 데이터를 잠시 바꾸면 finally에서 복원합니다. 종료할 때 현재 함수가 자신의 래퍼인지 확인하고 다른 모드가 나중에 설치한 래퍼를 덮어쓰지 않습니다.
- Python 2.7에서 클래스에 접근하면 메서드로 감싸질 수 있습니다. 일반 메서드, 정적 메서드, 프로퍼티를 구별하세요.
- 콜백이 `in`에 없어도 등록되지 않았다고 단정하지 않습니다. [검색 예시](04-local-index.md)를 참고하세요.
