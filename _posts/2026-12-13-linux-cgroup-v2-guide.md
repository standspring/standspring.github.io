---
title: "리눅스 cgroup이란? cgroup v2로 이해하는 CPU·메모리 제한"
description: "리눅스 커널의 cgroup이 프로세스를 계층적으로 묶고 자원을 관리하는 원리를 설명합니다. cgroup v2 파일, CPUQuota와 memory.max, namespace와의 차이, systemd 임시 서비스 확인 방법을 정리합니다."
date: 2026-12-13 00:37:49 +0900
categories: [Linux, Kernel]
tags: [Linux, cgroup, cgroupv2, systemd, CPU, 메모리, 컨테이너]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-13-linux-cgroup-v2-guide-handwritten-hero.png
  alt: "하나의 Linux 커널에서 프로세스 그룹의 CPU 시간과 메모리 사용을 관리하고 설정 파일로 확인하는 과정"
---

서버에서 배치 작업이 CPU를 오래 사용하거나 메모리를 많이 차지하면, 같은 서버의 웹 서비스도 영향을 받는다. 프로그램 하나의 PID만 살펴봐서는 그 프로그램이 만든 여러 프로세스를 함께 관리하기 어렵다.

**cgroup은 프로세스를 그룹으로 묶고, 그룹 단위의 자원 사용을 계측하고 제어하는 리눅스 커널 기능**이다. 컨테이너 전용 기능은 아니며 일반 서비스나 사용자 세션에도 활용된다. 이 글은 통합 계층을 사용하는 **cgroup v2**를 중심으로 설명한다.

아래 Linux 명령은 공식 문서에 근거한 실행 절차다. 작성 환경은 Windows이므로 Linux 커널에서 제한을 실제로 걸어 측정한 결과로 제시하지 않는다. 함께 제공하는 읽기 전용 Python 조회 도구는 임시 파일 자료로 동작을 확인했다.

## 프로세스를 묶는 core와 자원을 다루는 controller

cgroup은 크게 두 부분으로 생각할 수 있다. core는 그룹의 계층과 프로세스 소속을 관리하고, controller는 CPU·메모리 같은 특정 자원을 다룬다. 파일과 디렉터리처럼 보이는 cgroupfs가 사용자 공간 인터페이스다.

예를 들어 `web` 그룹에 웹 서비스의 여러 프로세스를, `batch` 그룹에 배치 작업들을 넣을 수 있다. 같은 그룹의 작업은 해당 자원 제한을 함께 받는다. 자식 그룹을 만들더라도 상위 계층의 제한을 벗어날 수 없다. 기본 구조는 [Linux cgroups 매뉴얼](https://man7.org/linux/man-pages/man7/cgroups.7.html)에 설명되어 있다.

![상위 cgroup 아래 web과 batch 프로세스 그룹이 같은 Linux 커널의 CPU 시간, 메모리, 태스크 자원을 관리받는 구조](/assets/img/2026-12-13-linux-cgroup-v2-guide-hierarchy.png)
_그룹을 나눈다고 커널이나 물리 자원이 별도로 생기는 것은 아니다. 공용 자원에 대한 관리 단위가 생긴다._

## cgroup과 namespace는 맡은 일이 다르다

컨테이너 설명에서 두 용어가 함께 나오지만 역할은 구분해야 한다.

| 기능 | 주로 다루는 질문 |
| --- | --- |
| namespace | 프로세스에게 어떤 PID·마운트·네트워크 등의 관점을 보여 줄 것인가? |
| cgroup | 이 프로세스 그룹의 자원 사용을 어떻게 계측하고 제어할 것인가? |

cgroup namespace도 있지만, 이는 cgroup 경로를 바라보는 관점을 가상화한다. 새 cgroup namespace를 만들었다고 CPU나 메모리 한도가 자동으로 설정되는 것은 아니다. 컨테이너 안에서는 `/proc/PID/cgroup`에 보이는 경로도 호스트와 다를 수 있다. 이 차이는 [cgroup_namespaces 매뉴얼](https://man7.org/linux/man-pages/man7/cgroup_namespaces.7.html)을 참고하자.

## v1과 v2부터 확인한다

v1은 controller별로 서로 다른 계층을 사용할 수 있다. v2는 하나의 통합 계층에서 관리한다. 따라서 v1의 `cpu.cfs_quota_us` 같은 파일명을 v2 디렉터리에서 그대로 찾으면 혼란스럽다.

일반적인 Linux 호스트에서 다음과 같이 확인한다.

```bash
findmnt -t cgroup,cgroup2
stat -fc %T /sys/fs/cgroup
cat /proc/$$/cgroup
```

`/sys/fs/cgroup`이 v2 마운트라면 파일시스템 종류가 `cgroup2fs`로 표시된다. `/proc/$$/cgroup`의 v2 소속 행은 `0::/어떤/경로` 형태다. 실제 경로는 서비스·세션·namespace에 따라 달라진다. 이 글의 뒤쪽 명령은 **cgroup v2가 `/sys/fs/cgroup`에 마운트된 systemd 호스트**를 전제로 한다.

## 디렉터리 안의 파일을 읽는 방법

| 파일 | 확인하는 내용 |
| --- | --- |
| `cgroup.procs` | 해당 그룹에 직접 소속된 프로세스의 PID |
| `cgroup.controllers` | 자식 그룹에 활성화할 수 있는 controller |
| `cgroup.subtree_control` | 자식에게 실제 활성화한 controller |
| `cpu.max` | CPU 시간 할당량과 주기 |
| `cpu.stat` | CPU 사용량과 제한 관련 통계 |
| `memory.current` | 해당 그룹과 하위 그룹에 계상된 현재 메모리 사용량 |
| `memory.high`, `memory.max` | 메모리 압박 제어 기준과 상한 |
| `memory.events` | 메모리 제한·OOM 관련 사건 카운터 |
| `pids.current`, `pids.max` | 현재 태스크 수와 태스크 수 제한 |

`cgroup.procs` 하나가 하위 그룹의 모든 PID를 재귀적으로 보여 주는 것은 아니다. 반면 자원 계상과 제한에는 하위 계층이 영향을 준다. 또한 `pids` controller의 태스크에는 스레드도 포함되므로, 프로세스 개수만 세어 `pids.max`와 비교해서는 안 된다. 소속과 controller의 설명은 [cgroups 매뉴얼](https://man7.org/linux/man-pages/man7/cgroups.7.html)에 나와 있다.

controller가 자식에게 전달되지 않았거나 해당 환경에서 지원되지 않으면 파일이 없을 수 있다. `cgroup.subtree_control`은 현재 디렉터리 자체의 한도가 아니라 **자식에게 제공할 controller**를 다룬다. 일반 domain 계층에서는 비루트 그룹의 내부 프로세스 배치에도 제약이 있다. 상세 규칙은 [커널 cgroup v2 문서](https://docs.kernel.org/admin-guide/cgroup-v2.html#enabling-and-disabling)를 참고하자.

systemd가 관리하는 계층이라면 임의로 디렉터리를 만들거나 PID를 옮기기보다, 해당 unit의 자원 설정을 사용하는 편이 관리 주체를 일관되게 유지하기 쉽다.

## CPU 한도는 코어 고정이 아니라 시간 예산이다

`cpu.max`가 다음 값이라고 가정하자.

```text
50000 100000
```

단위는 마이크로초다. 주기 `100000 µs`, 즉 100 ms마다 그룹이 사용할 CPU 시간 예산을 `50000 µs`, 즉 50 ms로 정한다. 한 CPU의 시간 용량을 기준으로 50%에 해당한다. 그룹 안에 프로세스가 여러 개라도 **각각 50%가 아니라 전체가 예산을 공유**한다.

![동일한 cgroup의 두 작업이 CPU 시간 30ms와 20ms를 사용해 100ms 주기의 50ms 예산을 함께 소비하는 예](/assets/img/2026-12-13-linux-cgroup-v2-guide-cpu-budget.png)
_30 ms와 20 ms는 원리를 설명하기 위한 값이다. 특정 워크로드의 측정 결과가 아니다._

공정 스케줄링의 CPU 대역폭 제어에서는 예산을 소진하면 실행이 제한되는 throttling이 발생할 수 있다. 여러 CPU에서 동시에 실행하면 합산 CPU 시간이 더 빠르게 소비될 수도 있다. 기본 quota·period 모델은 [커널 CPU 대역폭 제어 문서](https://docs.kernel.org/scheduler/sched-bwc.html)를 참고하자. 버스트 등 추가 설정에 따른 세부 동작은 여기서 생략한다.

`cpu.weight`는 경쟁하는 형제 그룹 사이의 상대적 가중치다. 고정 상한과 같은 의미가 아니다. 실행할 CPU 번호를 제한하는 `cpuset` 계열과도 구분한다. systemd의 `CPUWeight=`, `CPUQuota=`, `AllowedCPUs=` 차이는 [자원 제어 공식 문서](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)에 정리되어 있다.

## 메모리 high와 max는 같은 제한이 아니다

`memory.high`를 넘으면 회수 압박과 throttling으로 사용량을 낮추도록 유도한다. high 초과 자체가 OOM killer를 호출하는 것은 아니다. 반면 `memory.max`에 도달하고 회수로 해결할 수 없으면 그룹 내부에서 OOM 처리가 발생할 수 있다. `memory.max`도 모든 할당을 정확히 경계에서 차단하는 단순한 선으로 이해해서는 안 된다.

메모리 사용량은 애플리케이션이 보고하는 힙 크기와 같지 않다. 파일 캐시와 커널 메모리 등 계상 항목도 고려해야 하며, swap은 `memory.swap.max`와 구분해서 확인한다. `max`라는 값은 해당 항목에 로컬 상한을 두지 않았다는 뜻이지 상위 제한과 호스트 자원이 무한하다는 뜻이 아니다. 파일별 의미는 [커널 메모리 인터페이스 설명](https://docs.kernel.org/admin-guide/cgroup-v2.html#memory-interface-files)을 참고하자.

## systemd로 임시 서비스를 만들고 설정 확인하기

다음은 systemd가 실행 중인 cgroup v2 Linux 호스트에서 사용할 수 있는 예제다. 관리자 권한과 `systemd-run`이 필요하다. 사용 중인 서비스 대신 `sleep`을 실행하는 임시 unit을 만든다. `/usr/bin/sleep` 경로는 환경에 맞게 확인한다.

같은 Bash 세션에서 순서대로 실행한다.

```bash
unit="cgroup-blog-demo-$(date +%s)-$$"

sudo systemd-run --unit="$unit" \
  --property=Type=exec \
  --property=CPUQuota=50% \
  --property=MemoryMax=128M \
  --property=TasksMax=32 \
  /usr/bin/sleep 180
```

`systemd-run`은 명령을 임시 서비스로 실행한다. 서비스로 생성하면 호출한 셸의 자식 작업을 그대로 유지하는 `--scope` 방식과 차이가 있다. 실행 방식과 옵션은 [systemd-run 공식 문서](https://www.freedesktop.org/software/systemd/man/latest/systemd-run.html)를 참고하자.

`CPUQuota=50%`는 한 CPU 기준의 시간 상한이며, `MemoryMax=128M`은 128 MiB에 해당한다. `TasksMax=32`는 이 unit의 태스크 수 한도를 설정한다. systemd가 해당 controller를 활성화하고 커널 인터페이스에 설정을 반영한다. 속성 대응은 [systemd 자원 제어 문서](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)를 참고하자.

```bash
systemctl show "$unit.service" \
  -p ControlGroup -p CPUQuotaPerSecUSec -p MemoryMax -p TasksMax

cgpath=$(systemctl show "$unit.service" -p ControlGroup --value)
if [ -z "$cgpath" ]; then
  printf '%s\n' 'ControlGroup을 찾지 못했습니다.' >&2
  exit 1
fi
cg="/sys/fs/cgroup$cgpath"

for file in cpu.max cpu.stat memory.current memory.max memory.events pids.current pids.max; do
  if [ -r "$cg/$file" ]; then
    printf '\n%s\n' "$file"
    cat "$cg/$file"
  fi
done
```

위 경로 조합은 앞서 명시한 호스트의 표준 마운트 구성을 전제로 한다. 컨테이너 내부처럼 namespace나 마운트 루트가 다르면 그대로 이어 붙이지 말고 실제 마운트와 소속 경로를 대조해야 한다.

`sleep`은 CPU를 계속 소비하거나 큰 메모리를 할당하지 않는다. 따라서 이 예제는 **설정과 관측 파일을 확인하는 절차**이며, throttling이나 OOM을 재현하는 부하 시험이 아니다. 읽은 값도 상위 계층의 한도와 함께 해석한다.

180초가 지나 이미 종료되었다면 관측 파일이 없어질 수 있다. 다시 실행할 때는 새 unit 이름으로 시작한다. 컨테이너·WSL·배포판에 따라 systemd나 controller 접근 조건도 다를 수 있다.

## 읽기 전용 조회 도구로 값 모아 보기

[cgroup 파일 조회 도구 다운로드](/assets/code/linux-cgroup-v2-guide/read_cgroup.py)는 Python 3.10 이상에서 지정한 디렉터리의 주요 파일을 읽어 JSON으로 보여 준다. 위 임시 서비스가 실행 중일 때, 도구를 저장한 폴더에서 사용할 수 있다.

```bash
python3 read_cgroup.py "$cg"
```

예를 들어 `cpu.max` 파일의 내용이 `50000 100000`이면 결과의 해당 항목은 다음 모양이다.

```json
"cpu.max": {
  "value": "50000 100000"
}
```

파일이 없으면 `missing`, 읽기에 실패하면 `unreadable`로 표시한다. 없는 값을 0으로 바꾸지 않으며, 파일 내용도 임의로 단위 변환하지 않는다. 여러 파일을 순서대로 읽으므로 하나의 원자적 스냅샷은 아니다. 도구는 그룹 생성·PID 이동·한도 변경을 수행하지 않는다.

파일 조회까지 마치면 이 예제에서 만든 unit만 중지한다.

```bash
sudo systemctl stop "$unit.service"
```

cgroup을 이해할 때는 **그룹 소속, controller 활성화, 설정 한도, 실제 사용량**을 차례로 나누어 보자. CPU가 느리다는 이유만으로 quota를 원인으로 단정하거나, 메모리 사용량 하나만 보고 OOM 여부를 판단하는 일을 줄일 수 있다.
