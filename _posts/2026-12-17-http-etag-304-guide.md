---
title: "HTTP ETag와 304 Not Modified: 본문을 다시 받지 않고 변경 확인하기"
description: "ETag와 If-None-Match로 저장한 응답을 재확인하는 과정을 살펴봅니다. 로컬 Python 예제로 200·304·변경 후 200을 비교하고, no-cache와 no-store의 차이 및 빈 본문 처리 방법을 설명합니다."
date: 2026-12-17 17:18:43 +0900
categories: [Development, Network]
tags: [HTTP, ETag, 캐시, 조건부요청, Python, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-17-http-etag-304-guide-handwritten-hero.png
  alt: "서버에 저장된 응답의 버전을 확인하고 304 응답을 받으면 기존 본문을 재사용하는 과정"
---

웹 페이지를 다시 열었는데 개발자 도구에는 `304 Not Modified`가 보인다. 응답 본문은 비어 있는데 화면에는 글과 이미지가 정상적으로 나온다. 데이터가 어디에서 온 것일까?

이 경우 클라이언트는 **이미 저장한 본문을 계속 사용해도 되는지 서버에 확인**한 것이다. 서버가 같은 버전이라고 판단하면 본문을 다시 보내지 않는다. [HTTP 상태 코드 소개](/posts/http-status-codes-guide/)에서 한 걸음 더 나아가, ETag를 이용한 GET 요청 세 번으로 이 과정을 살펴보자.

## ETag는 서버가 붙이는 버전 식별자다

`ETag`는 응답의 특정 표현을 구별하는 식별자다. 예를 들어 첫 응답을 다음과 같이 받았다고 하자. 아래 헤더의 `"v1"`은 흐름을 설명하기 위한 짧은 예시 값이다.

```http
HTTP/1.1 200 OK
Content-Type: application/json
Cache-Control: no-cache
ETag: "v1"

{"message":"v1"}
```

클라이언트는 본문과 ETag를 함께 보관한다. ETag의 생성 방법이 해시 하나로 고정된 것은 아니다. 서버는 적절한 버전 번호나 콘텐츠 해시 등을 사용할 수 있으며, 클라이언트는 그 문자열을 해석해서 버전을 추측할 필요가 없다. 큰따옴표도 헤더 값의 일부로 유지한다. [MDN ETag 문서](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/ETag)

## 다시 확인할 때는 If-None-Match

저장한 응답을 재확인할 때 클라이언트가 다음 요청을 보낸다.

```http
GET /message HTTP/1.1
Host: localhost
If-None-Match: "v1"
```

`If-None-Match`는 클라이언트가 가진 ETag를 전달하는 요청 헤더다. GET 요청에서 현재 표현의 ETag가 일치하면 서버는 `304`를, 일치하지 않으면 새 본문을 담은 `200`을 보낼 수 있다. 실제 `If-None-Match` 비교에는 약한 비교 규칙이 사용되므로 `W/`가 붙은 태그도 만날 수 있다. 이 글의 실행 예제에서는 하나의 강한 ETag만 주고받는다. [MDN If-None-Match 설명](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/If-None-Match)

![처음에는 200 응답으로 본문과 ETag를 저장하고 재확인에서는 304 응답을 받은 뒤 저장한 본문을 사용하는 과정](/assets/img/2026-12-17-http-etag-304-guide-revalidation.png)
_304 응답에는 새 본문이 없다. 화면이나 프로그램에서 사용할 데이터는 앞서 저장한 본문이다._

내용이 같다면 응답의 핵심은 다음과 같다.

```http
HTTP/1.1 304 Not Modified
Cache-Control: no-cache
ETag: "v1"
```

`304`는 콘텐츠나 트레일러를 담을 수 없다. 응답은 헤더 구역에서 끝나며, 클라이언트는 해당 저장 응답을 재사용한다. ETag와 캐시 정책 같은 헤더 정보는 이때도 중요하다. [RFC 9110 §15.4.5](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.4.5)

## no-cache는 저장 금지와 다르다

이 예제에는 `Cache-Control: no-cache`가 있다. 이름 때문에 캐시가 전혀 작동하지 않는다고 생각하기 쉽지만, 이 지시어는 저장한 응답을 다른 요청에 사용하기 전에 성공적으로 재확인하도록 요구한다.

| 응답의 캐시 지시어 | 이 글에서 구분할 점 |
| --- | --- |
| `no-cache` | 저장할 수 있지만 재사용 전 재확인이 필요하다 |
| `no-store` | 해당 요청·응답을 캐시에 저장하지 않도록 지시한다 |
| `max-age=600` | 응답 나이를 기준으로 600초의 신선도 수명을 지정한다 |

ETag는 버전을 비교하고, 캐시 지시어는 저장·재사용 정책을 정한다. 따라서 **ETag가 있다고 매 요청마다 반드시 304를 주고받는 것은 아니다.** 다른 캐시 조건도 허용하고 응답이 아직 신선하다면 서버에 재확인하지 않고 사용할 수도 있다. [RFC 9111 캐시 재사용 조건](https://www.rfc-editor.org/rfc/rfc9111.html#section-4), [응답 지시어](https://www.rfc-editor.org/rfc/rfc9111.html#section-5.2.2)

## 로컬에서 200 → 304 → 200 확인하기

[전체 예제 다운로드](/assets/code/http-etag-304-guide/etag_demo.py)를 저장한 뒤 실행한다. Python 3.10 이상을 사용하며 별도 패키지는 필요하지 않다.

```powershell
python etag_demo.py
```

예제는 `127.0.0.1`에만 연결되는 임시 HTTP 서버를 시작한다. 운영체제가 빈 포트를 배정하므로 고정 포트를 직접 정할 필요가 없다. 외부 사이트에 요청하거나 디스크 파일을 제공하지 않으며, 세 요청이 끝나면 서버를 종료한다.

클라이언트는 `http.client`로 직접 GET을 보내고, 응답 본문과 ETag를 Python 변수에 보관한다. **자동 캐시 기능을 시험하는 대신, 저장·재확인·재사용을 코드에서 직접 수행한다.** 서버는 응답 바이트의 SHA-256 값을 큰따옴표로 감싸 ETag로 사용한다.

실행하면 다음 결과를 확인할 수 있다.

```text
first: status=200, body_bytes=17, cached=v1
unchanged: status=304, body_bytes=0, reused=v1
changed: status=200, body_bytes=17, cached=v2
```

| 요청 | 서버 상태와 요청 조건 | 응답 | 클라이언트의 처리 |
| --- | --- | --- | --- |
| 최초 | 본문 v1, 조건 헤더 없음 | 200, 본문 17바이트 | 본문과 ETag 저장 |
| 재확인 | 본문 v1 유지, 저장한 ETag 전송 | 304, 본문 0바이트 | 저장한 v1 재사용 |
| 변경 후 | 서버가 v2로 변경, 이전 ETag 전송 | 200, 본문 17바이트 | 새 본문과 ETag로 교체 |

본문은 `{"message":"v1"}` 또는 `{"message":"v2"}` 뒤에 줄바꿈 한 바이트가 붙은 값이다. 두 본문의 길이는 같지만 바이트 내용이 달라 ETag도 달라진다. 단순히 파일 크기만 비교해서 변경 여부를 판단하면 이 차이를 놓친다.

예제의 `body_bytes=0`은 **HTTP 응답 본문 길이**다. 요청과 응답 헤더는 여전히 네트워크를 오가므로 전체 통신량이나 왕복 시간이 0이라는 뜻은 아니다. 서버의 ETag 계산 비용까지 없어지는 것도 아니다.

이 서버 코드는 단일 강한 ETag를 사용하는 세 번의 GET 흐름에 범위를 한정한다. 여러 태그를 나열하는 헤더 등의 전체 조건부 요청 문법은 구현하지 않았다. 서비스에 적용할 때는 사용하는 웹 서버나 프레임워크의 조건부 요청·캐시 기능을 확인하자. Python의 `http.server`도 학습과 로컬 실험에 적합하며, 공식 문서는 운영 배포용으로 권장하지 않는다. [Python http.server 문서](https://docs.python.org/3/library/http.server.html)

## 304 응답을 처리할 때 확인할 것

응답마다 무조건 JSON을 파싱하면 304의 빈 본문에서 오류가 날 수 있다. 직접 캐시를 구현하는 코드라면 상태 코드에 따라 다음처럼 구분한다.

1. **200:** 받은 본문과 새 ETag를 함께 저장한다.
2. **304:** 해당 요청에 대응하는 저장 본문을 사용한다. 필요한 캐시 메타데이터도 갱신한다.
3. **저장 본문이 없음:** ETag만으로 데이터를 복원할 수 없다. 이 단순 GET 예제라면 조건 헤더 없이 다시 요청해 본문을 받는다.

ETag 문자열 하나만 저장하고 본문을 버리면 304를 받은 뒤 사용할 데이터가 없다. 반대로 200으로 새 본문을 받았는데 ETag를 갱신하지 않으면 다음 재확인에도 오래된 값을 보낸다.

문제를 확인할 때는 **요청의 `If-None-Match`, 응답의 상태 코드와 `ETag`, `Cache-Control`, 저장된 본문 유무**를 함께 보자. 304라는 숫자만으로 캐시 흐름 전체가 정상이라고 판단하기보다, 어느 응답을 재사용하는지까지 확인하는 편이 정확하다.
