# Toss Front Kit · 토스 프론트 업그레이드 가이드

**결제하던 화면을 책상 위 AI 작업판으로.** 사용을 마친 토스 프론트 한 대를 Android 11에서 13으로 옮긴 기록과, 내 기기가 같은 조건인지 점검하는 도구입니다.

[![시계와 AI 작업 목록, 집중 타이머를 오가는 브라우저 예시](docs/cover.png)](https://kangyunho1221.github.io/toss-front-kit/)

[기기 없이 데모 열기 ↗](https://kangyunho1221.github.io/toss-front-kit/) · [스킬 ZIP 받기](https://github.com/KangYunHo1221/toss-front-kit/releases/latest) · [USB와 백업](docs/guide.md) · [빨간 복구 화면](docs/recovery.md) · [Orca와 홈 설정](docs/desk.md) · [English](#english)

## AI에게 이 문장만 보내세요

```text
https://github.com/KangYunHo1221/toss-front-kit 에서 README.md와 AGENTS.md를 읽고, 내 토스 프론트가 가이드 대상인지 한국어로 안내해 줘. 코드 실행 전에는 소유·결제 사용 여부와 현재 OS부터 물어봐. 처음엔 demo만 사용해. 내가 USB 조회를 요청한 경우에만 inspect 결과를 설명하고, 시리얼·IP·개인 파일은 공유하지 마. 백업·재부팅·설치·초기화는 하지 마.
```

링크를 열 수 없는 AI에는 [진단 지침](skills/toss-front-check/SKILL.md)과 아래 명령의 JSON만 전달하세요. 로컬 터미널이 없는 채팅에서는 기기를 직접 검사할 수 없습니다.

> [!IMPORTANT]
> **검증 범위는 이미 LineageOS 18.1이 설치된 SUNMI p681x / 761 / RK3399 한 대입니다.** 순정 전환, 영업·결제 중이거나 대여한 기기는 다루지 않습니다. 이 사례에서는 초기화로 기기 데이터가 지워졌습니다. 설치된 비공식 ROM에는 Magisk가 포함돼 있습니다. [설치 전 주의사항](docs/guide.md)을 먼저 읽으세요.

## 30초 예시 · Python 3.9 이상

```sh
git clone https://github.com/KangYunHo1221/toss-front-kit.git
cd toss-front-kit
python3 -I front.py demo --json
```

`pip install`이나 기기 연결이 필요 없습니다. 결과의 `source`가 `demo`라면 예시입니다. 실제 USB 조회에는 Android SDK Platform-Tools가 필요합니다.

| 원하는 작업 | 저장소 루트에서 실행 | 결과의 의미 |
| --- | --- | --- |
| 예시만 확인 | `python3 -I front.py demo` | 미리 정한 샘플값 |
| 허용한 USB 기기 한 대 조회 | `python3 -I front.py inspect --json` | 시스템 속성과 참고 사례를 비교 |
| 직접 보유한 이미지 폴더 확인 | `python3 -I front.py rom "/path/to/images" --json` | 크기와 SHA-256 대조 |
| Codex 등에서 반복 사용 | [독립형 스킬 폴더](skills/toss-front-check/) | [스킬 압축 파일과 사용법](https://github.com/KangYunHo1221/toss-front-kit/releases/latest) |

`BASELINE_ONLY`는 출발점 일부만 일치합니다. `TARGET_PRESENT`이면 재설치를 멈추고 홈을 확인하세요. `REVIEW`면 다른 항목부터 확인하세요. `FILES_MATCH`도 설치 허가가 아닙니다. 이 도구는 자동 기록, 초기화, 백업 전송을 하지 않습니다. [결과 해석과 오류 해결](docs/guide.md)

## 첫 기기에서 무슨 일이 있었을까?

| 항목 | 확인한 결과 |
| --- | --- |
| 시스템 | LineageOS 18.1 → 20 · 커뮤니티 빌드 20260928.001 |
| 디스플레이 | 800×1280 유지 · 약 51Hz → 60Hz |
| 기록 후 확인 | super·recovery·boot 전체 해시 3개 일치 |
| 첫 부팅 | 빨간 복구 화면 반복 → 사용자 데이터 초기화 후 부팅 |
| 일상 사용 | 시계 → 별도 Orca 앱 → 뽀모도로. 일반 재부팅 후 기본 홈과 Mac 재연결 확인 |
| 미확인 | 다른 기기 성공률, 실제 Android 11 원복, Android가 켜지지 않을 때의 물리적 복구 |

## 화면 예시

[브라우저에서 바로 열거나](https://kangyunho1221.github.io/toss-front-kit/) [저장소 ZIP](https://github.com/KangYunHo1221/toss-front-kit/archive/refs/heads/main.zip)을 풀고 `docs/index.html`을 브라우저로 열어 보세요. 시계·가상 작업 목록·타이머를 눌러보고 내 상황에 맞는 시작 단계를 선택할 수 있습니다. 예시 화면에 표시된 작업과 타이머는 브라우저 안에서만 동작합니다.

이 저장소에는 가이드, 읽기 전용 점검 코드, 예시 웹 화면만 있습니다. ROM과 APK, 설치용 개인 런처, 백업과 계정 정보는 포함하지 않습니다. [공식 Orca 모바일 앱](https://orca.dev/docs/mobile)만 따로 사용해도 됩니다.

## 내 기기는 달랐다면

[사례 제보](https://github.com/KangYunHo1221/toss-front-kit/issues/new?template=case.yml)에는 모델 계열, 펌웨어 빌드, 시도 단계와 결과만 남겨 주세요. 일련번호, IP, 결제 자료, 계정·인증 정보, 백업, 화면 사진과 전체 로그는 올리지 마세요. 테스트는 `python3 -m unittest discover -s tests -v`로 실행합니다.

## English

An unofficial, read-only reference for repurposing a retired, privately owned Toss Front. One SUNMI p681x / 761 unit was upgraded from LineageOS 18.1 to 20. A factory reset was necessary on that unit. Start with `python3 -I front.py demo --json`. Device checks require local USB ADB. A match is **not** clearance to flash. No firmware, payment functionality or personal backups are distributed.

[MIT](LICENSE) · 직접 만든 코드와 문서에 적용됩니다. 외부 소프트웨어와 상표에는 각각의 조건이 적용됩니다. Toss, SUNMI, LineageOS 및 Orca와 무관한 개인 프로젝트입니다.
