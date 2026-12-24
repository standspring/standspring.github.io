---
title: "Redis는 어떤 DB일까? 캐시·TTL·영속성부터 Docker 실습까지"
description: "Redis의 메모리 기반 키-값 저장 방식과 관계형 DB와의 차이를 알아봅니다. 캐시 미스·히트, TTL, RDB·AOF를 이해하고 Docker에서 기본 명령을 실행하는 입문 가이드입니다."
date: 2026-12-25 00:32:20 +0900
categories: [Development, Database]
tags: [redis, database, cache, docker, ttl]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-25-redis-database-cache-basics-handwritten-hero.png
  alt: "Redis의 메모리 자료구조, 캐시 만료 시간, 디스크 영속성의 역할"
---

서비스 구조도에서 MySQL 옆에 Redis가 그려져 있으면 이런 의문이 듭니다. “DB가 있는데 왜 DB를 또 쓰지?” 상품 상세 정보처럼 같은 데이터를 반복해서 읽는 상황을 생각하면 이유가 보입니다. 매번 원본을 조회하는 대신, 자주 사용하는 결과를 가까운 저장소에서 꺼내 쓸 수 있습니다.

**Redis는 메모리를 중심으로 데이터를 다루는 자료구조 저장소입니다.** 데이터베이스로 사용할 수 있고, 캐시나 메시지 처리에도 활용합니다. 따라서 “Redis는 캐시인가, DB인가?”라는 질문에는 **DB로 사용할 수 있으며, 캐시는 대표적인 사용 방식**이라고 답할 수 있습니다. [Redis 공식 시작 문서](https://redis.io/docs/latest/develop/get-started/)도 여러 활용 목적을 안내합니다.

## 키로 찾고, 자료구조로 다룬다

관계형 DB에서 테이블의 행을 SQL로 조회하는 데 익숙하다면, Redis에서는 먼저 **키와 그 키에 연결된 값**을 떠올리면 됩니다.

```text
키: product:42:name
값: Keyboard
```

`product:42:name`이라는 이름의 키에 `Keyboard`를 저장하고, 같은 키로 다시 읽습니다. 콜론은 관련 키를 구분하기 위한 이름 규칙일 뿐, 자동으로 테이블이나 폴더를 만들지는 않습니다.

값은 문자열에 한정되지 않습니다. [공식 자료형 문서](https://redis.io/docs/latest/develop/data-types/)에서 설명하는 핵심 자료구조 중 일부를 골라 보면 다음과 같습니다.

| 자료형 | 저장·처리하는 대상 | 활용 예 |
| --- | --- | --- |
| String | 문자열·바이트 값, 정수 증가 연산 | 캐시된 응답, 조회수 |
| Hash | 한 키 안의 필드와 값 | 상품의 이름·가격 |
| List | 순서가 있는 원소 | 최근 이벤트 목록 |
| Set | 중복 없는 원소 | 방문한 사용자 집합 |
| Sorted Set | 점수가 붙은 원소 | 점수별 순위 |
| Stream | ID를 가진 이벤트 기록 | 소비자가 읽고 처리하는 이벤트 흐름 |

처음에는 String과 Hash부터 익히고, 순위나 이벤트 처리처럼 필요한 기능이 생길 때 다른 자료구조를 선택하면 이해하기 쉽습니다.

## MySQL·PostgreSQL과 어떤 점이 다를까?

아래 표는 이 글에서 다루는 **일반적인 관계형 DB 사용 방식과 Redis의 기본 키 기반 명령**을 비교한 것입니다. 각 제품의 모든 확장 기능을 비교하는 표는 아닙니다.

| 비교점 | 관계형 DB의 일반적인 사용 | Redis의 기본 사용 |
| --- | --- | --- |
| 데이터 모델 | 테이블·행·열과 관계 | 키와 자료구조 |
| 접근 방법 | SQL 조건 조회, 조인, 집계 | 키 조회와 자료구조별 명령 |
| 저장 관점 | 디스크 영속 저장과 메모리 버퍼 | 메모리 중심 처리와 선택한 영속성 설정 |
| 흔한 역할 | 주문·결제 등 업무 원본 관리 | 반복 조회 캐시, 만료 데이터, 카운터 |
| 설계할 부분 | 스키마·인덱스·트랜잭션 경계 | 키 설계·자료형·만료·메모리 용량 |

관계형 DB도 메모리를 적극 활용합니다. “디스크 DB는 느리고 Redis는 무조건 빠르다”로 구분하면 실제 병목을 놓치기 쉽습니다. Redis에도 네트워크 왕복, 큰 값 전송, 명령의 처리 비용이 있고, 메모리 사용량도 고려해야 합니다. 키 이름과 자료형에 따른 비용은 [메모리 최적화 문서](https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/memory-optimization/)를 참고할 수 있습니다.

처음 도입할 때는 주문 원본을 기존 DB에 두고, 다시 만들 수 있는 조회 결과를 Redis에 저장하는 구성이 이해하기 쉽습니다. Redis를 원본 DB로 쓰려면 뒤에서 설명할 복구와 데이터 손실 허용 범위부터 정해야 합니다.

## 캐시 미스와 캐시 히트: 누가 원본 DB를 읽을까?

상품 42번을 조회하는 앱이 Redis를 먼저 확인한다고 가정해 봅시다. 이 방식은 흔히 **cache-aside**라고 부릅니다.

1. 앱이 Redis에서 `cache:product:42`를 읽습니다.
2. 값이 없으면 **캐시 미스**입니다. 앱이 원본 DB에서 상품을 조회합니다.
3. 앱이 결과의 복사본을 Redis에 저장하고 사용자에게 응답합니다.
4. 이후 요청에서 복사본이 남아 있으면 **캐시 히트**입니다. 앱이 Redis 값을 사용합니다.

![캐시 미스에서는 앱이 원본 DB를 조회해 복사본을 채우고, 캐시 히트에서는 Redis의 복사본을 읽는 비교](/assets/img/2026-12-25-redis-database-cache-basics-cache-flow.png)
_미스일 때 원본을 읽고 캐시를 채우는 일은 이 구성의 애플리케이션이 담당합니다._

이 예제에서 Redis가 MySQL을 자동 조회하거나 두 저장소를 자동 동기화하는 것은 아닙니다. 캐시를 조회하고 채우는 코드를 앱에 작성합니다.

그렇다면 원본 상품 가격이 바뀌면 어떻게 할까요? DB를 갱신한 뒤 해당 캐시를 지우거나 새 값으로 바꾸는 정책이 필요합니다. TTL만 두면 만료 전까지 이전 가격이 보일 수 있습니다. 특히 결제 시점의 가격처럼 정확성이 중요한 값은 원본과 업무 규칙에 따라 다시 검증해야 합니다.

## TTL은 복사본의 유효 기간이다

TTL(Time To Live)은 키가 만료되기까지 남은 시간입니다. 예를 들어 `SET cache:product:42 Keyboard EX 60`은 값을 저장하면서 만료 시간을 60초로 지정합니다. `EX`는 초 단위입니다. [SET 명령 문서](https://redis.io/docs/latest/commands/set/)

TTL은 오래된 복사본을 계속 사용하는 일을 줄여 줍니다. 다만 **원본이 바뀌는 순간을 알아내는 기능은 아니므로 최신성을 즉시 보장하지 않습니다.** 캐시가 만료되면 다음 요청에서 앱이 다시 원본을 읽어 채웁니다.

| `TTL key`의 결과 | 뜻 |
| --- | --- |
| 0 이상의 정수 | 남은 시간(초) |
| `-1` | 키는 있지만 만료 시간이 없음 |
| `-2` | 키가 없음 |

결과의 의미는 [TTL 명령 문서](https://redis.io/docs/latest/commands/ttl/)에 정의되어 있습니다. 만료 시간이 있는 키를 옵션 없이 `SET`으로 덮어쓰면 기존 TTL은 제거됩니다. 갱신 시에도 `EX`를 지정하거나, 목적에 맞게 `KEEPTTL` 옵션을 검토해야 합니다. [SET의 만료 옵션](https://redis.io/docs/latest/commands/set/)

## 메모리에 저장하면 재시작할 때 전부 사라질까?

Redis에는 디스크로 데이터를 남기는 **영속성(persistence)** 기능이 있습니다. 메모리에서 주로 처리한다는 사실과 재시작 후 복구할 수 있다는 사실은 함께 성립할 수 있습니다.

![메모리의 데이터를 RDB는 시점별 사진으로, AOF는 쓰기 기록으로 디스크에 남기는 비교](/assets/img/2026-12-25-redis-database-cache-basics-persistence.png)
_복구할 수 있는 범위는 선택한 기록 방식과 저장 주기, 장애 상황에 따라 달라집니다._

| 방식 | 남기는 내용 | 판단할 점 |
| --- | --- | --- |
| RDB | 특정 시점의 데이터 스냅샷 | 마지막 스냅샷 이후 변경은 복구하지 못할 수 있음 |
| AOF | 데이터 변경을 재현할 쓰기 기록 | 디스크 동기화 정책에 따라 성능과 손실 가능 범위가 달라짐 |
| 영속성 비활성화 | 복구용 기록을 남기지 않음 | 재생성 가능한 캐시인지 확인해야 함 |

RDB와 AOF를 함께 사용할 수도 있습니다. AOF를 매초 디스크에 동기화하는 구성에서도 장애 시 최근 쓰기를 잃을 수 있습니다. **영속성 설정, 백업, 실제 복구 검증을 함께 계획**해야 합니다. [Redis 영속성 문서](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)

컨테이너에서는 저장 위치도 중요합니다. AOF를 켜도 파일이 컨테이너 내부에만 있다면 컨테이너 삭제 시 잃을 수 있으므로, 유지할 데이터는 볼륨에 저장해야 합니다.

## Docker로 기본 명령 실행하기

아래는 **독자가 로컬에서 따라 할 수 있는 실습 절차**입니다. 작성 환경에서는 Docker 데몬에 연결할 수 없어 컨테이너 실행 결과를 확인하지 못했습니다. 아래 응답은 명령 의미를 설명하는 예상 응답입니다.

Docker가 실행 중이어야 하며, Windows의 Docker Desktop은 Linux 컨테이너 모드여야 합니다. 다음 예제는 최신 버전을 뜻하지 않는 `redis:8.0` 계열 태그를 사용합니다. 패치 버전은 태그 갱신에 따라 달라질 수 있으므로 재현성이 필요한 배포에서는 검토한 패치 태그나 digest를 고정하세요. 실행 방식은 [공식 Docker 설치 문서](https://redis.io/docs/latest/operate/oss_and_stack/install/install-stack/docker/)를 따릅니다.

다음 명령은 PowerShell·Bash에서 각각 한 줄로 실행할 수 있습니다.

```sh
docker run -d --name redis-learning -p 127.0.0.1:6379:6379 -v redis-learning-data:/data redis:8.0 redis-server --appendonly yes --appendfsync everysec
docker exec redis-learning redis-cli PING
```

`PING`의 예상 응답은 `PONG`입니다. 호스트 포트는 `127.0.0.1`에 바인딩하고, `/data`에는 이름 있는 볼륨을 연결했습니다. AOF와 매초 동기화 정책을 명시한 학습용 구성입니다. 이 인증 없는 예제를 서버에 그대로 배포하지 마세요. 운영 환경에서는 접근 네트워크를 제한하고 ACL·TLS 등 요구 사항을 적용합니다. [Redis 보안 문서](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)

### 문자열 저장과 조회

```sh
docker exec redis-learning redis-cli SET greeting hello
docker exec redis-learning redis-cli GET greeting
```

예상 응답은 차례로 `OK`, `"hello"`입니다. `greeting`은 만료 시간을 설정하지 않은 키입니다.

### TTL이 있는 캐시

```sh
docker exec redis-learning redis-cli SET cache:product:42 Keyboard EX 60
docker exec redis-learning redis-cli TTL cache:product:42
docker exec redis-learning redis-cli GET cache:product:42
```

저장 응답은 `OK`입니다. 60초 안에 조회하면 `TTL`은 보통 0~60 범위의 남은 시간을, `GET`은 `"Keyboard"`를 반환합니다. 실행 간격에 따라 값은 달라집니다. 저장 후 60초가 지난 뒤 두 조회 명령을 다시 실행하면 각각 `-2`, `(nil)`이 예상됩니다.

### Hash로 상품 필드 저장

```sh
docker exec redis-learning redis-cli HSET product:42 name Keyboard price 49000
docker exec redis-learning redis-cli HGET product:42 name
docker exec redis-learning redis-cli HGETALL product:42
```

새 키라면 `HSET`은 추가된 필드 수 `2`를, `HGET`은 `"Keyboard"`를 반환합니다. `HGETALL`은 필드와 값의 쌍을 반환하며, 표시 순서에 의존하는 코드를 작성하지 않습니다. Hash는 앞의 캐시 키와 다른 키이므로 각각 별도로 만료 정책을 정합니다. [HSET 명령 문서](https://redis.io/docs/latest/commands/hset/)

### 카운터와 종료

```sh
docker exec redis-learning redis-cli INCR views:product:42
docker exec redis-learning redis-cli INCR views:product:42
docker stop redis-learning
```

없는 키에서 시작하면 두 `INCR`의 예상 결과는 `1`, `2`입니다. [INCR 명령 문서](https://redis.io/docs/latest/commands/incr/) 실습을 이어갈 때는 `docker start redis-learning`을 실행하면 됩니다. `docker stop`은 컨테이너와 볼륨을 삭제하지 않습니다.

### 실행이 안 될 때

| 증상 | 확인할 점 |
| --- | --- |
| Docker daemon 연결 실패 | Docker Desktop 또는 Docker Engine 실행 상태 |
| 컨테이너 이름 중복 | `docker ps -a`로 기존 `redis-learning` 확인 후 시작 |
| 6379 포트 사용 중 | 호스트 포트를 `127.0.0.1:6380:6379`로 바꿔 새 컨테이너 실행 |
| `WRONGTYPE` | 같은 키를 String과 Hash 등 다른 자료형으로 혼용했는지 확인 |
| `GET`이 `(nil)` 반환 | TTL 만료, 키 이름 오타, 접속 대상 확인 |

호스트 포트를 6380으로 바꿔도 위의 `docker exec ... redis-cli`는 컨테이너 안에서 접속하므로 기본 포트 6379를 계속 사용합니다.

## 처음 도입할 때 정할 세 가지

첫째, **사라져도 다시 만들 수 있는 데이터인지** 결정합니다. 상품 조회 캐시는 원본에서 복구할 수 있지만, 유일하게 보관한 업무 기록은 복구 정책 없이 잃어서는 안 됩니다.

둘째, **얼마나 오래된 값을 허용할지** 정합니다. TTL과 원본 변경 시 캐시 삭제 정책을 연결하고, 많은 키가 동시에 만료되면 원본 DB로 요청이 몰릴 수 있다는 점도 고려합니다.

셋째, **자료구조와 전달 보장이 요구 사항에 맞는지** 확인합니다. 예를 들어 Redis Pub/Sub은 연결이 끊긴 구독자에게 지난 메시지를 다시 전달하지 않습니다. 재처리와 확인 응답이 필요한 이벤트에는 Streams 등의 기능과 그 처리 방식을 따로 검토해야 합니다. [Pub/Sub 전달 의미](https://redis.io/docs/latest/develop/pubsub/)

실습에서는 `SET → GET → TTL` 순서로 저장과 만료를 확인해 보세요. 그다음 실제 서비스에서 반복 조회되는 데이터 하나를 골라 캐시 적중률, 원본 DB 부하, 허용 가능한 오래된 값의 범위를 함께 측정하면 Redis를 사용할 이유가 더 구체적으로 드러납니다.
