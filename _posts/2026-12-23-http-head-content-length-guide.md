---
title: "HTTP HEAD 요청: 본문이 없는데 Content-Length가 6인 이유"
description: "GET과 HEAD 응답을 Python 로컬 서버로 비교하고, HEAD의 Content-Length가 실제 수신 본문 길이와 다른 이유와 구현 시 주의점을 설명합니다."
date: 2026-12-23 17:23:06 +0900
categories: [Development, Network]
tags: [http, head, content-length, python]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-23-http-head-content-length-guide-handwritten-hero.png
  alt: "같은 자원의 GET은 본문을 보내고 HEAD는 헤더만 보내는 비교"
---

서버에 `HEAD` 요청을 보냈더니 `200 OK`와 `Content-Length: 6`이 돌아왔습니다. 그런데 응답 본문을 읽으면 빈 바이트열입니다. 여섯 바이트를 덜 받은 것일까요?

**HEAD 응답의 Content-Length는 같은 요청을 GET으로 했을 때 보냈을 본문의 길이를 나타낼 수 있습니다.** HEAD 자체는 응답 본문을 보내지 않습니다. 따라서 두 숫자는 서로 다른 대상을 가리킵니다.

## HEAD는 GET의 메타데이터를 본문 없이 확인한다

같은 URL에 대해 GET은 내용과 그에 대한 정보를 받고, HEAD는 본문을 전송받지 않고 정보를 확인하는 데 사용합니다. 예를 들어 파일의 형식이나 길이처럼 헤더로 제공되는 값을 살펴볼 수 있습니다.

[RFC 9110의 HEAD 정의](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.3.2)는 서버가 HEAD 응답에 본문을 보내면 안 된다고 정합니다. GET과 같은 헤더 필드를 보내는 것이 원칙이지만, 본문을 생성해야만 계산할 수 있는 일부 필드는 생략할 수 있습니다.

아래는 본문이 `hello`와 줄바꿈 한 글자로 이루어진 작은 자원을 비교한 예입니다. 이 데이터는 ASCII 기준으로 6바이트입니다.

| 비교 항목 | GET | HEAD |
| --- | --- | --- |
| 이 예제의 상태 코드 | `200` | `200` |
| 이 예제의 Content-Length | `6` | `6` |
| 실제 응답 본문 | `b'hello\n'` | `b''` |
| 실제 응답 본문 바이트 수 | `6` | `0` |

![GET은 길이 정보와 6바이트 본문을 보내고 HEAD는 길이 정보만 보내는 응답 비교](/assets/img/2026-12-23-http-head-content-length-guide-response-envelope.png)
_HEAD의 본문이 0바이트여도 상태 줄과 헤더는 전송됩니다._

`Content-Length: 6`은 헤더나 상태 줄까지 포함한 전체 통신량도 아닙니다. 이 비교에서는 GET으로 받을 표현 데이터의 길이입니다.

## HEAD에 Content-Length를 넣는다면 GET의 길이와 맞춘다

[RFC 9110의 Content-Length 규칙](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.6)은 HEAD 응답에 이 필드를 보낼 수 있다고 설명합니다. 보낸다면 값은 같은 요청을 GET으로 했을 때 응답 본문으로 보냈을 바이트 수와 같아야 합니다.

따라서 6바이트 자원의 HEAD 응답에서 '본문을 안 보내니 0으로 바꿔야 한다'고 생각하면 잘못된 길이 정보를 전달하게 됩니다. 반대로 모든 HEAD 응답에 반드시 `Content-Length`가 있어야 하는 것도 아닙니다. 길이를 알려주지 않는 응답을 0바이트 파일로 해석해서는 안 됩니다.

문자열을 직접 제공하는 서버에서는 문자 수와 바이트 수도 구분해야 합니다. 예를 들어 `len("한")`은 1이고 `len("한".encode("utf-8"))`은 3입니다. 아래 프로그램은 실제로 보낼 `bytes`의 길이를 계산합니다.

## Python 로컬 서버로 GET과 HEAD 비교하기

[전체 실행 파일 다운로드](/assets/code/http-head-content-length-guide/head_demo.py)를 저장한 폴더에서 실행합니다. Python 표준 라이브러리만 사용하며, 서버는 `127.0.0.1`의 자동 할당 포트에 잠깐 열렸다가 두 요청을 처리한 뒤 종료됩니다.

```console
python head_demo.py
```

실행 결과는 다음과 같습니다.

```text
GET status=200 Content-Length=6 body_bytes=6 body=b'hello\n'
HEAD status=200 Content-Length=6 body_bytes=0 body=b''
```

핵심은 두 메서드가 헤더를 만드는 코드는 공유하고, 본문을 쓰는 단계만 구분하는 것입니다. 다운로드 파일의 핸들러는 다음과 같습니다.

```python
class Handler(BaseHTTPRequestHandler):
    payload = b"hello\n"

    def do_GET(self):
        self.respond(send_body=True)

    def do_HEAD(self):
        self.respond(send_body=False)

    def respond(self, send_body):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(self.payload)))
        self.send_header("Connection", "close")
        self.end_headers()
        if send_body:
            self.wfile.write(self.payload)

    def log_message(self, format, *args):
        pass
```

`BaseHTTPRequestHandler`는 `from http.server import BaseHTTPRequestHandler`로 가져옵니다. 메서드 이름에 따라 `do_GET()`과 `do_HEAD()`가 호출되며, `send_header()` 뒤에는 `end_headers()`로 헤더를 마무리합니다. 관련 API는 [Python http.server 문서](https://docs.python.org/3/library/http.server.html#http.server.BaseHTTPRequestHandler)에 정리되어 있습니다.

이 서버는 차이를 확인하기 위한 고정 응답 예제입니다. 모든 경로에 같은 데이터를 반환하며 인증·파일 배포 같은 기능은 구현하지 않습니다. Python 문서도 `http.server`를 운영 환경용 서버로 권장하지 않습니다.

클라이언트 쪽에서는 `urllib.request.Request(url, method="HEAD")`로 요청 방식을 지정합니다. 응답의 `headers`에서 길이 정보를 읽고 `read()` 결과의 길이를 별도로 비교합니다. 이 사용법은 [urllib.request 문서](https://docs.python.org/3/library/urllib.request.html#urllib.request.Request)에서 확인할 수 있습니다.

## HEAD 확인이 다운로드 검증을 대신하지는 않는다

HEAD는 큰 본문을 받지 않고 서버가 제공한 헤더를 확인할 때 유용합니다. 다만 그 응답이 성공했다는 사실만으로 GET 본문까지 정상이라고 판단할 수는 없습니다. 실제 다운로드 내용의 확인이 필요하면 GET으로 받아야 합니다.

동적으로 계산한 길이나 일부 헤더가 생략될 수 있고, HEAD와 뒤이은 GET 사이에 자원이 변경될 수도 있습니다. 두 요청을 비교할 때는 같은 URL뿐 아니라 인증 정보와 표현을 선택하는 요청 헤더도 맞춰야 합니다.

HEAD의 빈 본문은 메서드 자체의 동작입니다. 캐시 재검증에 성공해서 본문을 생략하는 `304 Not Modified`와는 구분해서 읽으면 좋습니다. 해당 흐름은 [ETag와 304 응답 예제](/posts/http-etag-304-guide/)에서 이어서 확인할 수 있습니다.
