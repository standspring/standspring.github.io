---
title: "Python with 문은 무엇을 보장할까? 파일 닫기와 예외 처리 구분하기"
description: "임시 파일 예제로 with 블록에서 예외가 나도 파일이 닫히는지 확인합니다. 이미 쓴 내용이 남는 이유, contextmanager의 yield와 finally, 예외 전달 및 억제의 차이를 살펴봅니다."
date: 2026-12-18 17:22:15 +0900
categories: [Development, Python]
tags: [Python, with, contextmanager, 파일처리, 예외처리, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-18-python-with-contextmanager-guide-handwritten-hero.png
  alt: "with 블록에서 파일을 정리하는 동작과 바깥에서 예외를 처리하는 동작을 구분하는 장면"
---

파일을 열 때 `with open(...) as f:`를 사용하면 알아서 닫아 준다고 배웠다. 그렇다면 파일에 쓰다가 예외가 나면 어떻게 될까? 오류도 사라지고, 중간에 쓴 내용도 취소되는 것일까?

**파일 닫기, 예외 처리, 작업 취소는 서로 다른 동작이다.** 파일 객체의 `with` 사용은 블록을 빠져나갈 때 파일을 닫아 준다. 예외를 없애거나 이미 쓴 데이터를 되돌리는 기능까지 자동으로 더해지는 것은 아니다. 임시 파일과 짧은 실행 기록으로 확인해 보자.

## 예외가 나도 파일은 닫힌다

다음 예제는 새 임시 폴더의 파일만 사용한다. Python 3.10 이상에서 실행할 수 있다.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory(prefix="with-example-") as folder:
    path = Path(folder) / "note.txt"
    try:
        with path.open("w", encoding="utf-8") as handle:
            handle.write("first\n")
            raise ValueError("demo failure")
    except ValueError:
        print("caught: ValueError")

    print("closed:", handle.closed)
    print("content:", repr(path.read_text(encoding="utf-8")))
```

출력은 다음과 같다.

```text
caught: ValueError
closed: True
content: 'first\n'
```

`ValueError`는 파일을 연 다음 블록 안에서 발생한다. 파일을 닫는 정리가 먼저 이루어진 뒤, 바깥의 `except ValueError`가 예외를 받는다. 그래서 `handle.closed`는 `True`다. 파일을 다룰 때 `with`를 권장하는 이유도 정상 종료뿐 아니라 예외가 발생한 경로에서 닫기를 빠뜨리지 않도록 해 주기 때문이다. [Python 파일 입출력 튜토리얼](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files)

![정상 종료와 예외 발생 모두에서 파일이 닫히고 예외는 바깥 except로 전달되며 쓴 내용은 남는 과정](/assets/img/2026-12-18-python-with-contextmanager-guide-cleanup.png)
_파일을 닫는 정리와 예외를 처리하는 코드는 역할이 다르다. 예제에서는 파일을 닫은 뒤 바깥에서 ValueError를 받는다._

## 닫았다고 이미 쓴 내용이 취소되지는 않는다

위 출력에서 중요한 부분은 `content: 'first\n'`이다. 예외가 났어도 먼저 기록한 내용은 파일에 남았다. `with`는 이 파일 쓰기 작업을 트랜잭션으로 바꾸지 않는다.

`"w"` 모드로 기존 파일을 열면 기존 내용이 먼저 잘린다는 점도 생각해야 한다. 실제 설정 파일을 바꾸는 작업에서 “실패하면 원래 내용으로 복구된다”고 가정하면 안 된다. 위 실험은 새 임시 파일에만 쓰므로 기존 파일에는 영향을 주지 않는다.

닫힌 파일 객체를 다시 사용하려고 해도 쓰기가 이어지지 않는다.

```python
handle.write("later\n")
# ValueError: I/O operation on closed file.
```

변수 `handle`이 남아 있다는 것과 그 변수가 가리키는 파일이 열려 있다는 것은 다르다. 다시 읽어야 한다면 `path.read_text(...)`처럼 새로 열어 읽는 방법을 사용한다. [닫힌 파일 객체의 동작](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files)

## with는 컨텍스트 매니저에 진입과 종료를 맡긴다

`with`가 모든 객체에 똑같은 `close()`를 호출하는 것은 아니다. 컨텍스트 매니저가 정의한 진입·종료 동작을 사용한다.

| 단계 | 역할 |
| --- | --- |
| `__enter__()` | 블록에 들어갈 준비를 하고 `as`에 전달할 값을 반환한다 |
| 블록 실행 | 사용자가 작성한 작업을 수행한다 |
| `__exit__()` | 블록을 나가는 상황을 전달받아 종료 처리를 수행한다 |

진입 메서드가 오류 없이 반환하면 종료 메서드 호출이 보장된다. 진입 자체가 실패한 경우까지 같은 객체의 종료 메서드가 실행된다고 가정하지는 말자. 파일 열기 자체가 실패하면 블록에 들어가지 못한다. 또한 종료 코드에서 발생한 오류나 프로세스 강제 종료까지 `with`가 해결해 주는 것은 아니다. [Python with 문 명세](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement)

정리의 구체적인 의미는 객체마다 다르다. 파일은 닫기를 수행하고, 다른 컨텍스트 매니저는 잠금을 해제하거나 임시 상태를 복구할 수 있다. 사용 중인 객체의 종료 동작을 문서에서 확인해야 한다.

## contextmanager로 정리 순서를 직접 확인하기

클래스에 진입·종료 메서드를 직접 만들지 않고도 `contextlib.contextmanager`로 같은 구조를 표현할 수 있다.

```python
from contextlib import contextmanager

@contextmanager
def managed(events):
    events.append("enter")
    try:
        yield "resource"
    finally:
        events.append("cleanup")

events = []
try:
    with managed(events) as value:
        events.append("body")
        assert value == "resource"
        raise ValueError("demo failure")
except ValueError:
    events.append("caught ValueError")

print(events)
```

기록 순서는 `enter → body → cleanup → caught ValueError`다. `yield`에서 넘긴 `"resource"`가 `value`에 연결되고, 그동안 `with` 블록이 실행된다. 블록을 빠져나오면 제너레이터가 이어서 처리된다. 이 예제는 `finally`에 정리를 두어 예외가 생겨도 `cleanup`을 기록한다. 이 방식의 함수는 값을 정확히 한 번 `yield`해야 한다. [contextmanager 공식 문서](https://docs.python.org/3/library/contextlib.html#contextlib.contextmanager)

`yield` 뒤에 정리 문장만 놓고 `try`·`finally`를 생략하면, 블록에서 발생한 예외 때문에 그 문장을 실행하지 못할 수 있다. 정리 코드를 어느 경로에서 실행할지 명시하는 것이 핵심이다.

## 예외를 없애는지는 별도의 선택이다

컨텍스트 매니저는 예외를 억제하도록 구현할 수도 있다. 클래스 방식에서는 `__exit__()`의 참인 반환값이 예외 억제를 뜻한다. `@contextmanager` 방식에서는 `yield`에서 전달된 예외를 잡고 다시 던지지 않으면 처리된 것으로 간주된다. [with의 예외 전달 규칙](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement), [contextmanager의 예외 처리](https://docs.python.org/3/library/contextlib.html#contextlib.contextmanager)

따라서 로그를 남기려고 예외를 잡았다면, 호출자에게도 실패를 알려야 하는 경우에는 다시 `raise`해야 한다. 위 `managed()`는 예외를 잡아 없애지 않으므로 정리 후 바깥 `except`까지 전달된다.

## 전체 예제로 결과 비교하기

[실행 예제 다운로드](/assets/code/python-with-contextmanager-guide/with_demo.py)를 저장하고 실행한다. 별도 패키지는 필요하지 않다. 예제는 임시 폴더를 정리하기 전에 파일 내용을 확인하며, 작업이 끝나면 해당 임시 폴더도 제거한다.

```powershell
python with_demo.py
```

```text
normal closed: True
caught: ValueError
error closed: True
saved content: 'first\n'
write after close: ValueError
events: ['enter', 'body', 'cleanup', 'caught ValueError']
```

`with`를 읽을 때는 **진입 때 준비하는 것, 종료 때 정리하는 것, 예외를 전달하는 방식**을 나누어 보자. 파일이 닫혔는지 확인하는 검사와, 작업이 끝까지 성공했는지 확인하는 검사는 서로 다른 질문에 답한다.
