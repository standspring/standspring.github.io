---
title: "Windows 포트 사용 프로세스 확인: Get-NetTCPConnection과 netstat로 PID 찾기"
description: "포트 사용 중 오류가 날 때 TCP 리스너와 소유 프로세스를 확인하는 방법을 설명합니다. 로컬 연습 서버로 충돌과 다른 포트 실행을 비교하고, LocalPort·RemotePort와 Listen·TIME_WAIT 차이를 정리합니다."
date: 2026-11-29 17:29:03 +0900
categories: [Development, Windows]
tags: [Windows, PowerShell, TCP, 포트, netstat, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-11-29-windows-port-process-guide-handwritten-hero.png
  alt: "로컬 TCP 포트의 리스너와 소유 프로세스를 찾고 다른 포트로 실행하는 과정"
---

개발 서버를 실행했는데 `Address already in use`나 `WinError 10048`이 나타난다. 이전에 띄운 서버가 남아 있을 수도 있고, 다른 프로그램이 같은 접점을 사용 중일 수도 있다. 먼저 **어떤 로컬 주소와 포트를 누가 사용 중인지** 확인해 보자.

이 글은 Windows PowerShell에서 TCP 리스너를 조회하고 PID를 실행 프로그램과 연결한다. 직접 띄운 작은 로컬 서버로 충돌을 비교하며, 관련 없는 프로세스를 강제로 종료하지 않는다.

## 포트 번호만으로는 충분하지 않다

네트워크 포트는 물리적인 구멍이 아니라 통신을 구분하는 번호다. 서버는 주소와 포트에 바인딩하고 연결을 기다린다. 예를 들어 `TCP 127.0.0.1:8767`에서는 프로토콜, 로컬 주소, 포트가 함께 의미를 가진다.

![같은 TCP 주소와 포트에서 두 프로그램이 충돌하는 경우와 다른 포트로 나누어 실행하는 비교](/assets/img/2026-11-29-windows-port-process-guide-conflict.png)
_포트 충돌의 기본 상황을 비교한 것이다. 실제 공유 가능 여부에는 바인딩 주소와 소켓 옵션도 영향을 준다._

같은 번호라도 TCP와 UDP는 구분해서 조회해야 한다. IPv4와 IPv6의 바인딩 관계도 확인한다. Windows에서는 소켓 재사용·독점 옵션에 따라 같은 포트의 바인딩 결과가 달라질 수 있다. 자세한 조건은 [Microsoft의 소켓 옵션 설명](https://learn.microsoft.com/en-us/windows/win32/winsock/using-so-reuseaddr-and-so-exclusiveaddruse)에 있다.

## 1. 연습용 서버 실행하기

[연습 서버 다운로드](/assets/code/windows-port-process-guide/demo_server.py)를 새 연습 폴더에 `demo_server.py`로 저장한다. Python이 설치되어 있고 `python --version`이 동작하는 환경을 기준으로 한다.

```powershell
python --version
python demo_server.py --port 8767
```

이 창은 서버가 실행된 상태로 둔다. 서버는 `127.0.0.1`에서 고정된 짧은 응답만 반환하고, 로컬 문서나 폴더 목록을 제공하지 않는다. Windows에서는 `SO_EXCLUSIVEADDRUSE`를 설정해 같은 접점의 충돌을 일관되게 실습하도록 했다.

기반으로 사용한 [Python http.server](https://docs.python.org/3/library/http.server.html)는 운영 서비스용으로 권장되지 않는다. 이 파일도 내 PC 안에서 확인하기 위한 연습 서버다. 시작부터 오류가 나면 다른 프로그램이 해당 포트를 사용하는지 다음 절로 확인하거나, 예제 전체의 번호를 다른 포트로 바꾼다.

## 2. Listen 상태에서 로컬 포트 찾기

두 번째 PowerShell 창을 열고 실행한다.

```powershell
$targetPort = 8767
$listenerRows = @(
    Get-NetTCPConnection -State Listen -ErrorAction Stop |
        Where-Object { $_.LocalPort -eq $targetPort }
)
$listenerRows |
    Select-Object LocalAddress, LocalPort, State, OwningProcess |
    Format-Table -AutoSize
```

[Get-NetTCPConnection](https://learn.microsoft.com/en-us/powershell/module/nettcpip/get-nettcpconnection)은 TCP의 로컬·원격 주소와 포트, 상태, 소유 프로세스 정보를 조회한다. 위 코드는 그중 연결을 기다리는 `Listen` 상태를 선택한 뒤 로컬 포트가 맞는 항목만 남긴다.

| 열 | 읽는 방법 |
|---|---|
| `LocalAddress` | 내 PC에서 바인딩한 주소 |
| `LocalPort` | 내 PC 쪽 포트 |
| `State` | 현재 TCP 상태 |
| `OwningProcess` | 이 항목을 소유한 프로세스의 PID |

`RemotePort`가 8767인 항목을 찾는 것은 다른 질문이다. 클라이언트가 원격 서버의 8767 포트에 접속한 기록일 수 있어, 내 PC에서 8767을 열고 기다리는 프로그램과 혼동하면 안 된다.

결과가 없다면 조회 시점에 이 조건과 맞는 리스너를 찾지 못한 것이다. **그 포트를 반드시 사용할 수 있다는 보장은 아니다.** 주소·프로토콜·조회 권한·프로그램이 종료되었는지 등을 확인한다. 명령 자체가 오류를 냈다면 그 오류부터 해결하고, 빈 결과로 취급하지 않는다.

## 3. PID를 프로그램 이름과 연결하기

앞에서 조회한 값을 그대로 사용한다.

```powershell
$ownerProcessIds = $listenerRows |
    Select-Object -ExpandProperty OwningProcess -Unique

foreach ($ownerProcessId in $ownerProcessIds) {
    Get-Process -Id $ownerProcessId -ErrorAction Stop |
        Select-Object Id, ProcessName
}
```

[Get-Process](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/get-process)은 이름이나 PID로 실행 중인 프로세스를 조회할 수 있다. 이 연습에서는 Python 서버에 대응하는 프로세스를 찾는다. PID는 실행할 때마다 달라질 수 있으므로 인터넷 예제의 숫자를 그대로 사용하지 않는다.

하나의 프로그램이 여러 포트를 사용할 수도 있다. 같은 포트에 여러 주소의 항목이 보일 수도 있으므로 행 개수만으로 프로그램 개수를 판단하지 않는다. 조회 사이에 프로세스가 종료되면 `Get-Process`가 찾지 못할 수 있고, PID는 이후 재사용될 수 있다.

PowerShell의 `$PID`는 현재 PowerShell 프로세스의 자동 변수다. 예제에서는 이를 덮어쓰지 않고 `$ownerProcessId`라는 별도 이름을 사용했다.

## 4. 같은 포트로 한 번 더 실행해 보기

첫 서버가 실행 중일 때 두 번째 창도 서버 파일을 저장한 폴더로 이동한 뒤 같은 파일을 다시 실행한다.

```powershell
python demo_server.py --port 8767
$serverExitCode = $LASTEXITCODE
Write-Output "exit: $serverExitCode"
```

독점 바인딩을 사용하는 이 예제에서는 두 번째 서버가 시작하지 못하고 `Could not start server`와 운영체제 오류를 표시한다. 해당 오류 경로의 종료 코드는 1이다. 기존 서버는 그대로 실행 중이다. 세부 문구는 운영체제 언어와 오류 원인에 따라 달라질 수 있다.

포트를 공유하도록 설정된 다른 서버는 같은 방식으로 실행해도 결과가 다를 수 있다. 따라서 ‘두 번째 명령이 실행됐다’는 사실만으로 충돌 가능성이 없다고 단정하지 않는다.

## 5. 다른 포트로 실행하거나 직접 띄운 서버 정리하기

다른 프로그램이 사용 중인 포트를 꼭 빼앗을 필요는 없다. 다른 포트가 비어 있다면 예제의 실행 옵션을 바꿀 수 있다.

```powershell
python demo_server.py --port 8768
```

이번에는 `http://127.0.0.1:8768/`로 접속한다. 클라이언트나 테스트 명령에 적은 URL의 포트도 함께 바꿔야 한다. 포트 변경은 권한이나 방화벽 문제를 해결하는 설정과 같은 뜻은 아니다.

연습을 마치면 **각 서버를 직접 실행한 창에서 `Ctrl+C`**를 눌러 종료한다. 새로 조회했을 때 해당 포트의 `Listen` 항목이 사라지는지 확인한다. 프로그램 이름과 역할을 모르는 PID부터 종료하면 다른 작업을 중단시킬 수 있으므로 소유 프로그램 확인을 먼저 한다.

## netstat로도 확인할 수 있다

```powershell
netstat -ano -p tcp | Select-String ':8767\s'
```

[netstat 공식 문서](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netstat)에서 `-a`는 연결·대기 포트 표시, `-n`은 주소와 포트의 숫자 표시, `-o`는 PID 표시를 뜻한다. 위 검색은 빠르게 후보를 좁히기 위한 것으로, **로컬 주소 열과 상태를 다시 읽어야 한다.** 원격 주소 열의 같은 포트도 검색될 수 있다.

`LISTENING`과 `TIME_WAIT`가 함께 보일 수도 있다. `TIME_WAIT`는 연결 종료 과정과 관련된 상태이며, 실행 중인 리스너와 같은 뜻이 아니다. PID 0이 보인다는 이유로 종료할 프로그램을 찾으려 하지 말고, 현재 서버의 `LISTENING` 항목과 구분한다.

## 주소와 접근 범위도 같이 읽기

| 표시된 주소 | 해석할 때 확인할 점 |
|---|---|
| `127.0.0.1` | IPv4 루프백, 같은 PC에서 접근하는 구성 |
| `0.0.0.0` | 모든 로컬 IPv4 인터페이스에 대한 바인딩 |
| `::1` | IPv6 루프백 |
| `::` | IPv6의 모든 로컬 주소에 대한 바인딩, IPv4 처리 여부는 별도 설정에 따름 |

리스너가 있다는 것과 다른 PC에서 접속할 수 있다는 것은 별개다. 외부 접근에는 바인딩 범위 외에도 방화벽과 네트워크 경로 등이 영향을 준다. 이 실습은 방화벽이나 공유기 설정을 바꾸지 않는다.

포트를 사용 중인 프로그램을 찾았는데 웹 요청이 실패한다면, 다음에는 [HTTP 상태 코드와 연결 오류 구분하기](/posts/http-status-codes-guide/)로 응답 여부를 살펴보자. 프로세스가 실행 중인지, 연결을 기다리는지, HTTP 요청을 정상 처리하는지는 각각 다른 확인 단계다.
