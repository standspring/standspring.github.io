---
title: "GCC -fno-common 이해하기: 전역 변수 중복 정의와 extern 사용법"
description: "-fno-common과 -fcommon이 C의 잠정적 정의를 처리하는 차이를 살펴봅니다. GCC 10의 기본값 변경, multiple definition 재현, nm의 B·C 심볼, extern으로 고치는 방법을 설명합니다."
date: 2026-12-19 02:09:19 +0900
categories: [Development, C]
tags: [C, GCC, Clang, 컴파일옵션, 링커, extern]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-19-gcc-fno-common-guide-handwritten-hero.png
  alt: "헤더에는 extern 선언을 두고 한 C 파일에서만 전역 변수를 정의하는 구조"
---

C 프로젝트를 새 GCC로 빌드했더니 예전에는 없던 `multiple definition of count` 오류가 나타날 수 있다. 여러 `.c` 파일에서 포함하는 헤더에 `int count;`를 넣었다면 `-fno-common`과 관련이 있는지 살펴볼 만하다.

**`-fno-common`은 C의 초기화 없는 전역 변수 정의를 COMMON 심볼로 내보내지 않게 하는 컴파일 옵션이다.** 같은 이름의 정의가 여러 오브젝트 파일에 생기면 일반적인 링커는 중복 정의 오류를 낸다. 원인은 컴파일 단계에서 만들어지지만, 오류는 여러 파일을 합치는 링크 단계에서 드러난다.

## 왜 GCC를 바꾸자 오류가 생겼을까?

GCC 10부터 C의 기본값이 `-fno-common`으로 바뀌었다. 예전에 `-fcommon` 동작에 기대어 링크되던 코드가 이 변경으로 실패할 수 있다. 공식 이식 가이드는 헤더의 변수 선언에 `extern`을 붙이고, 정의를 한 C 파일에만 두도록 안내한다. [GCC 10 이식 가이드](https://gcc.gnu.org/gcc-10/porting_to.html)

Clang도 11부터 모든 타깃에서 `-fno-common`을 기본값으로 사용한다고 명시했다. 벤더 도구 체인이나 오래된 버전에서는 다를 수 있으므로 사용 중인 컴파일러와 실제 빌드 명령을 함께 확인한다. [Clang 11 릴리스 노트](https://releases.llvm.org/11.0.0/tools/clang/docs/ReleaseNotes.html#modified-compiler-flags)

```sh
gcc --version
gcc -std=c11 -Wall -Wextra -fno-common -c main.c
```

기본값인 환경에서도 옵션을 명시하면 프로젝트의 의도를 드러낼 수 있다. `-Wall`처럼 경고를 추가하는 옵션이 아니라, 컴파일러가 변수 심볼을 생성하는 방식을 바꾸는 옵션이다.

## 선언과 잠정적 정의 구분하기

다음 표는 **C에서 함수 밖에 적은 코드**를 기준으로 한다.

| 코드 | 의미 | 공유 변수 헤더에 적합한가? |
|---|---|---|
| `extern int count;` | 다른 곳에 정의된 변수를 사용하는 선언 | 적합 |
| `int count;` | 외부 연결을 갖는 잠정적 정의(tentative definition) | 부적합 |
| `int count = 0;` | 초기화가 있는 정의 | 부적합 |
| `extern int count = 0;` | `extern`이 있어도 초기화가 있으므로 정의 | 부적합 |
| `static int count;` | 내부 연결을 갖는 잠정적 정의 | 공유 변수 용도로 부적합 |

`int count;`는 단순히 “어딘가에 count가 있다”라고 알리는 코드가 아니다. 해당 번역 단위에 초기화가 있는 정의가 없다면, 번역 단위 끝에서 0으로 초기화되는 정의처럼 취급된다. 번역 단위는 대략 하나의 `.c` 파일에 헤더를 포함하고 전처리를 마친 결과다. 같은 번역 단위 안의 호환되는 잠정적 정의 반복과, 서로 다른 번역 단위에 정의가 생기는 상황은 구분해야 한다. [C11 공개 위원회 초안 N1570, 6.9·6.9.2](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf)

따라서 여기서 “초기화 없는 전역 변수”라고 해도 실행 시 쓰레기 값을 가진다는 뜻은 아니다. 정적 저장 기간을 갖는 변수는 0으로 초기화된다. 이 옵션의 관심사는 초기값보다 **오브젝트 파일에 어떤 종류의 심볼을 내보내는가**에 있다.

## -fcommon과 -fno-common의 차이

| 항목 | `-fcommon` | `-fno-common` |
|---|---|---|
| 외부 연결의 `int count;` | COMMON 심볼로 내보냄 | 보통 BSS의 정의로 내보냄 |
| 서로 다른 파일의 동일한 잠정적 정의 | 링커가 하나로 병합할 수 있음 | 일반적으로 중복 정의 오류 |
| 주된 사용 목적 | 기존 C 코드와의 호환 | 중복 정의를 드러내고 타깃에 따라 접근 효율 개선 |

GCC 문서는 `-fcommon`이 주로 기존 코드의 링크 호환성을 위한 옵션이며, 여러 타깃에서 전역 변수 접근에 속도와 코드 크기 비용이 있을 수 있다고 설명한다. `-fno-common`으로 바꾸면 모든 프로그램이 빨라진다는 뜻은 아니다. [GCC 코드 생성 옵션](https://gcc.gnu.org/onlinedocs/gcc/Code-Gen-Options.html#index-fcommon)

![같은 두 오브젝트 파일의 count가 fcommon에서는 하나로 병합되고 fno-common에서는 중복 정의로 충돌하는 비교](/assets/img/2026-12-19-gcc-fno-common-guide-linking.png)
_비교 대상은 같은 두 파일이다. 옵션에 따라 링커가 받는 심볼의 종류가 달라진다._

COMMON은 최종 실행 파일에 반드시 `.common`이라는 메모리 영역이 생긴다는 의미가 아니다. ELF에서는 보통 특별한 COMMON 심볼로 기록되고, 링크 과정에서 저장 공간이 정해진다. 최종 배치와 섹션 이름은 타깃과 링커 스크립트에 따라 달라진다.

## 작은 예제로 링크 오류 재현하기

다음 명령은 GCC와 GNU binutils가 설치된 Linux 계열 셸을 기준으로 한다. Windows에서는 MSYS2 셸 등 환경에 맞게 실행 파일 이름을 조정한다. 새 연습 폴더에 세 파일을 만든다.

`counter.h`:

```c
#ifndef COUNTER_H
#define COUNTER_H

int count;  /* 문제: 이 헤더를 포함하는 번역 단위마다 잠정적 정의가 생긴다. */
void increment(void);

#endif
```

`counter.c`:

```c
#include "counter.h"

void increment(void)
{
    ++count;
}
```

`main.c`:

```c
#include <stdio.h>
#include "counter.h"

int main(void)
{
    increment();
    printf("%d\n", count);
    return 0;
}
```

먼저 컴파일과 링크를 분리한다.

```sh
gcc -std=c11 -Wall -Wextra -fno-common -c main.c -o main-no.o
gcc -std=c11 -Wall -Wextra -fno-common -c counter.c -o counter-no.o
gcc main-no.o counter-no.o -o demo-no
```

각 `.c` 파일의 컴파일은 성공할 수 있지만 마지막 링크에서 `count`의 중복 정의로 실패한다. 일반적인 GNU 링커의 오류에는 다음 문구가 포함된다. 경로와 상세 형식은 환경에 따라 다르다.

```text
multiple definition of `count'
```

이번에는 두 소스를 모두 `-fcommon`으로 다시 컴파일한다.

```sh
gcc -std=c11 -Wall -Wextra -fcommon -c main.c -o main-common.o
gcc -std=c11 -Wall -Wextra -fcommon -c counter.c -o counter-common.o
gcc main-common.o counter-common.o -o demo-common
./demo-common
```

이 예제는 일반적인 GCC/GNU 링커 환경에서 링크되며 `1`을 출력한다. 그러나 링크가 됐다는 사실만으로 헤더의 정의 방식이 올바르다고 판단해서는 안 된다. `-fcommon`이 기존 코드의 문제를 가려 준 경우다.

### nm으로 심볼을 확인하면

```sh
nm main-no.o counter-no.o
nm main-common.o counter-common.o
```

GNU `nm` 기준으로 `count` 옆의 `B`는 BSS 심볼, `C`는 COMMON 심볼을 뜻한다. 주소·크기·이름 장식은 플랫폼마다 다르므로 앞쪽 숫자보다 심볼 종류를 비교한다. 수정 후 참조만 하는 파일에서는 `U`(그 오브젝트에서 정의되지 않은 심볼)를 볼 수 있다. [GNU nm 문서](https://sourceware.org/binutils/docs/binutils/nm.html)

이 글의 재현 예제는 Windows의 MSYS2 UCRT64 GCC 14.2.0에서도 별도로 검증했다. `-fno-common`의 링크 실패, `-fcommon`의 링크 성공과 출력 `1`, 그리고 아래 수정 후의 출력 `1`을 확인했다. Linux ELF 환경에서 실행한 로그로 해석하지 않도록 구분한다.

## 제대로 고치기: 선언은 헤더에, 정의는 한 곳에

`counter.h`에서 변수 한 줄을 바꾼다.

```c
#ifndef COUNTER_H
#define COUNTER_H

extern int count;
void increment(void);

#endif
```

`counter.c`에는 정의를 하나 둔다. `main.c`는 그대로 사용한다.

```c
#include "counter.h"

int count = 0;

void increment(void)
{
    ++count;
}
```

```sh
gcc -std=c11 -Wall -Wextra -fno-common main.c counter.c -o demo-fixed
./demo-fixed
```

출력은 `1`이다. 헤더를 포함하는 파일들은 같은 `count`를 참조하고, 저장 공간을 제공하는 정의는 `counter.c` 한 곳에만 있다. 정의 파일에서도 자신의 헤더를 포함하면 선언과 정의의 타입 불일치를 컴파일러가 확인하는 데 도움이 된다.

공유 변수가 필요 없다면 `counter.c`에 `static int count;`를 두고 함수로만 접근하게 만드는 설계도 가능하다. 다만 헤더에 `static`을 붙이면 파일마다 별도 변수가 생기므로, 기존 공유 변수에 기계적으로 적용하면 동작이 달라진다.

## 자주 헷갈리는 부분

### 헤더 가드가 있는데도 왜 중복될까?

`#ifndef`나 `#pragma once`는 한 번역 단위 안에서 헤더의 반복 포함을 막는다. `main.c`와 `counter.c`는 별도로 전처리되므로 각 파일에 `int count;`가 한 번씩 들어가는 것까지 막지는 못한다.

### 초기값을 0으로 쓰면 해결될까?

헤더의 코드를 `int count = 0;`으로 바꾸면 오히려 각 파일에 초기화가 있는 정의가 생긴다. `-fcommon`이 주로 병합하는 대상은 초기화 없는 잠정적 정의이므로, 이 방식은 해결책이 아니다. `extern int count = 0;`도 정의라는 점은 같다.

### 링크 명령에만 -fcommon을 붙여도 될까?

일반적인 비-LTO 빌드에서는 이미 만들어진 `.o`의 심볼 종류가 링크 옵션 하나로 되돌아가지 않는다. 옵션을 바꿨다면 관련 소스를 다시 컴파일해야 한다. CMake에서는 예를 들어 C 소스에 다음처럼 적용한다.

```cmake
target_compile_options(my_app PRIVATE
    $<$<COMPILE_LANGUAGE:C>:-fno-common>
)
```

`my_app`은 실제 타깃 이름으로 바꾼다. 이 설정은 GCC·Clang처럼 해당 옵션을 지원하는 도구 체인용이다. 별도 라이브러리 타깃에서 소스를 컴파일한다면 그 타깃에도 필요한 설정을 적용한다.

### C++에서도 같은 방식으로 해결하면 될까?

C++의 `int count;`는 C의 잠정적 정의와 같은 규칙으로 다루지 않는다. `-fcommon`을 C++의 중복 정의 해결책으로 사용해서는 안 된다. C++에서도 `extern` 선언과 한 곳의 정의를 사용할 수 있고, C++17 이상에서는 용도에 따라 `inline` 변수도 검토할 수 있다.

### 급하게 기존 코드를 빌드해야 한다면?

GCC 문서가 안내하는 호환 방법은 `-fcommon`으로 다시 컴파일하는 것이다. 다만 원래 공유해야 할 변수인지 확인하고, 가능한 시점에 헤더는 `extern` 선언으로 정리한다. 이름은 같지만 타입이 다른 정의까지 안전해지는 옵션은 아니다. GNU 링커에서는 `-Wl,--warn-common`으로 COMMON 병합 관련 경고를 추가해 살펴볼 수도 있다. [GNU ld의 --warn-common 설명](https://sourceware.org/binutils/docs/ld/Options.html#index-warn-common)

중복 오류를 만나면 오류에 나온 심볼 이름으로 헤더와 소스를 검색한다. **공유 변수의 선언에는 `extern`, 실제 정의는 한 C 파일에만 둔다**는 기준을 적용한 뒤 관련 오브젝트를 다시 빌드하면 된다.
