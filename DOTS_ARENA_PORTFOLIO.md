<!--
BookStack 등록 구성

챕터 제목: [Unity] Dots Arena - 모바일 전략 보드게임
챕터 설명: 순수 C# 게임 규칙과 선택·확정 방식의 보드 조작, 로컬 2인 및 실시간 1:1 플레이를 구현한 Android 전략 보드게임입니다.

아래 PAGE START / END 사이의 내용을 각각 별도 페이지로 복사합니다.
1. 프로젝트 개요
2. 게임 규칙 설계
3. 보드 데이터와 좌표 구조
4. 선택과 확정 기반 보드 조작
5. 로컬·온라인 공통 플레이 흐름
6. MVP UI와 모바일 최적화
7. 문제 해결과 검증
-->

<!-- PAGE 1 START: 프로젝트 개요 -->

# 1. 프로젝트 개요

> 점과 점 사이에 선을 그어 영역을 완성하고, 상대보다 더 많은 영역을 차지하는 모바일 전략 보드게임입니다.

**Dots Arena**는 간단한 규칙 안에서 선을 선택하는 순서와 연속 득점 기회를 판단하는 전략성을 중심으로 제작했습니다.

한 번의 잘못된 터치가 경기 결과에 큰 영향을 줄 수 있는 모바일 보드게임의 특성을 고려해 **선을 선택한 뒤 확정하는 입력 방식**을 적용했습니다. 같은 규칙과 화면 구조로 로컬 2인 대전과 실시간 1:1 대전을 지원하도록 구성했습니다.

| 항목 | 내용 |
| --- | --- |
| 프로젝트명 | Dots Arena |
| 장르 | 캐주얼 전략 보드게임 |
| 플랫폼 | Android |
| 개발 환경 | Unity `6000.3.20f1`, C# |
| 버전 | `1.0.2` |
| 플레이 방식 | 실시간 1:1 / 로컬 2인 |
| 화면 구성 | 1080×1920 세로 화면 |
| 저장소 | [GitHub Repository](https://github.com/IIBluEll/Dots-Boxes) |

## 핵심 구현 영역

- 4×4 Dots & Boxes 게임 규칙 구현
- 선과 영역의 인접 관계를 계산하는 보드 구조
- 선 선택 후 확정하는 모바일 입력 방식
- 영역 획득, 연속 턴과 최종 승패 판정
- 로컬 2인 및 실시간 1:1 플레이
- MVP 패턴 기반 로비·게임·결과 UI
- 기기별 Safe Area 대응
- 게임 진행에 맞춘 BGM 및 효과음 피드백

## 구현 목표

단순히 규칙이 동작하는 보드게임을 넘어, 다음 세 가지를 주요 목표로 설정했습니다.

- 게임 규칙을 Unity 화면 코드와 분리해 독립적으로 검증할 수 있도록 구성합니다.
- 로컬과 온라인 플레이가 같은 보드 UI와 조작 방식을 사용하도록 합니다.
- 작은 모바일 화면에서도 현재 턴과 선택 상태를 명확하게 파악할 수 있도록 합니다.

<!-- 대표 이미지 권장: Google Play 피처 그래픽 또는 실제 게임 보드 화면 -->

<!-- PAGE 1 END -->

---

<!-- PAGE 2 START: 게임 규칙 설계 -->

# 2. 게임 규칙 설계

게임 규칙은 Unity 오브젝트나 UI에 의존하지 않는 **순수 C# 구조**로 분리했습니다.

```text
DotsBoard
├─ Edge와 Box 소유 상태
├─ 현재 플레이어
├─ 플레이어별 점수
└─ 게임 종료 및 결과

DotsRule
└─ 선 확정 → 영역 획득 → 턴 변경 → 종료 판정
```

## 한 번의 선 확정 흐름

```text
선 확정 요청
→ 현재 턴인지 확인
→ 유효한 Edge인지 확인
→ 이미 확정된 선인지 확인
→ Edge 소유자 기록
→ 인접한 Box 확인
→ 네 변이 완성된 Box 획득
→ Box를 획득했다면 연속 턴
→ 획득하지 못했다면 상대 턴으로 변경
→ 모든 Box가 완성되면 승패 판정
```

`DotsRule.TryConfirmEdge()`가 한 번의 이동에 필요한 판정을 담당합니다. 결과는 `MoveResult`로 반환하며, 확정된 Edge, 완성된 Box, 연속 턴 여부와 게임 종료 여부를 함께 전달합니다.

## 규칙과 데이터 변경 제한

Edge와 Box의 소유권 변경은 규칙 처리 과정에서만 실행할 수 있도록 제한했습니다.

화면이나 다른 시스템이 임의로 점수나 소유권을 변경하지 않고, 항상 같은 규칙을 거쳐 상태가 변경되도록 구성했습니다. 점수와 최종 결과도 별도의 값으로 중복 저장하지 않고 Box 소유 상태를 기준으로 계산합니다.

## 주요 코드

| 코드 | 책임 |
| --- | --- |
| [`DotsBoard`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/Shared/Board/DotsBoard.cs) | 보드 상태, 턴, 점수와 결과 관리 |
| [`DotsRule`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/Shared/Rules/DotsRule.cs) | 선 확정부터 영역 획득까지의 규칙 처리 |
| [`MoveResult`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/Shared/Rules/MoveResult.cs) | 한 번의 이동으로 발생한 결과 전달 |

<!-- 이미지 권장: 선 확정 → 영역 획득 → 턴 결정 흐름도 -->

<!-- PAGE 2 END -->

---

<!-- PAGE 3 START: 보드 데이터와 좌표 구조 -->

# 3. 보드 데이터와 좌표 구조

Dots & Boxes의 규칙을 안정적으로 처리하려면 화면에 배치된 오브젝트와 게임 규칙이 같은 선과 영역을 가리켜야 합니다. 이를 위해 모든 Edge와 Box에 고유 ID를 부여하고, 행과 열을 이용해 관계를 계산하도록 구성했습니다.

## 보드 구성

4×4개의 영역을 만들기 위해 5×5개의 점과 총 40개의 선을 사용합니다.

| 구성 요소 | 개수 |
| --- | ---: |
| Dot | 25개 |
| 가로 Edge | 20개 |
| 세로 Edge | 20개 |
| 전체 Edge | 40개 |
| Box | 16개 |

```text
4×4 Box 보드
├─ 5×5 Dot
├─ 가로 Edge 20개
├─ 세로 Edge 20개
└─ Box 16개
```

## ID 기반 좌표 계산

`BoardTopology`은 행과 열을 기준으로 가로 Edge, 세로 Edge와 Box의 ID를 계산합니다. 가로 Edge를 먼저 배치하고 세로 Edge가 그 뒤의 ID를 사용하도록 구분했습니다.

```text
행·열 입력
→ 가로 또는 세로 Edge 구분
→ 고유 Edge ID 계산
→ 연결된 Box ID 계산
→ Box를 구성하는 네 Edge 확인
```

화면에서는 Edge ID를 이용해 선택한 선을 찾고, 규칙에서는 같은 ID로 보드 데이터를 조회합니다. 화면의 배치 순서에 게임 규칙이 직접 의존하지 않기 때문에 보드 상태를 코드에서 일관되게 다룰 수 있습니다.

## 인접 영역 계산

하나의 Edge는 위치에 따라 한 개 또는 두 개의 Box와 연결됩니다.

- 보드 바깥쪽 Edge는 한 개의 Box와 연결됩니다.
- 보드 안쪽 Edge는 양쪽의 두 Box와 연결됩니다.
- 선을 확정하면 연결된 Box만 확인합니다.
- 각 Box의 위·아래·왼쪽·오른쪽 Edge가 모두 확정되면 영역을 획득합니다.

한 번의 선으로 두 영역이 동시에 완성될 수 있으므로, 인접한 두 Box를 모두 검사하고 완성된 Box ID를 결과에 함께 담도록 구현했습니다.

## 주요 코드

| 코드 | 책임 |
| --- | --- |
| [`BoardTopology`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/Shared/Board/BoardTopology.cs) | Edge·Box ID와 인접 관계 계산 |
| [`EdgeData`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/Shared/Board/EdgeData.cs) | 개별 선의 ID와 소유 상태 관리 |
| [`BoxData`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/Shared/Board/BoxData.cs) | 개별 영역의 Edge 구성과 소유 상태 관리 |

<!-- 이미지 권장: Edge ID와 Box ID가 표시된 4×4 보드 구조도 -->

<!-- PAGE 3 END -->

---

<!-- PAGE 4 START: 선택과 확정 기반 보드 조작 -->

# 4. 선택과 확정 기반 보드 조작

모바일 환경에서는 작은 선을 한 번 잘못 터치하는 것만으로도 경기 결과가 달라질 수 있습니다. 이를 줄이기 위해 터치와 확정을 분리한 **선택 → 미리보기 → 확정** 방식을 적용했습니다.

## 입력 흐름

```text
선 터치
→ 선택한 선을 미리보기 색상으로 표시
→ 같은 선을 다시 누르면 선택 취소
→ 확인 버튼으로 최종 확정
→ 영역 완성 여부 확인
→ 점수·턴·보드 갱신
```

선택 단계에서는 실제 보드 상태를 변경하지 않습니다. 확인 버튼을 눌러 정상적으로 처리된 경우에만 선의 소유권과 점수, 현재 턴을 갱신합니다.

이미 확정된 선이거나 현재 선택할 수 없는 상태라면 입력을 차단해 잘못된 상태 변경을 방지했습니다.

## 로컬과 상대 선택 구분

게임 보드에는 다음 네 가지 선 상태를 구분해 표시합니다.

| 상태 | 표시 목적 |
| --- | --- |
| 선택 가능한 선 | 현재 선택할 수 있는 위치 |
| 내 미리보기 | 확정하기 전에 선택한 선 |
| 상대 미리보기 | 상대가 현재 선택 중인 선 |
| 확정된 선 | 실제 보드에 반영된 선 |

온라인 대전에서는 상대가 선택 중인 선을 반투명한 색상으로 표시합니다. 상대가 어느 위치를 고려하고 있는지 확인할 수 있어 대기 중에도 경기 흐름을 파악할 수 있습니다.

## 게임 상태에 따른 UI 갱신

선이 확정되면 화면은 현재 상태를 기준으로 다음 요소를 함께 갱신합니다.

- 플레이어별 선 색상
- 획득한 영역
- 현재 점수
- 현재 플레이어의 턴
- 남은 턴 시간
- 연속 턴 여부
- 최종 승리·패배·무승부 결과

게임 진행 정보는 `GameBoard_Model`, 화면 출력은 `GameBoard_View`, 입력과 갱신 흐름은 `GameBoard_Presenter`가 담당하도록 분리했습니다.

## 주요 코드

| 코드 | 책임 |
| --- | --- |
| [`GameBoard_Model`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/GamePlay/UI/Board/GameBoard_model.cs) | 보드 상태와 미리보기 정보 관리 |
| [`GameBoard_Presenter`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/GamePlay/UI/Board/GameBoard_presenter.cs) | 입력 처리와 화면 갱신 |
| [`GameBoard_View`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/GamePlay/UI/Board/GameBoard_view.cs) | 선·영역·점수·턴 표시 |
| [`BoardEdgeButton`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/GamePlay/UI/Board/BoardEdgeButton.cs) | 개별 Edge 터치 입력 |

<!-- 이미지 권장: 선택 전 → 선 미리보기 → 영역 획득의 3단계 화면 -->

<!-- PAGE 4 END -->

---

<!-- PAGE 5 START: 로컬·온라인 공통 플레이 흐름 -->

# 5. 로컬·온라인 공통 플레이 흐름

Dots Arena는 로컬 2인과 실시간 1:1 대전에서 같은 게임 보드와 규칙을 사용합니다.

플레이 방식에 따라 별도의 게임 화면을 만들지 않고, `IGameSession`을 통해 게임 보드가 동일한 방식으로 경기 상태를 전달받도록 구성했습니다.

```text
로비
├─ 빠른 매칭
└─ 로컬 2인
       ↓
공통 GameBoard UI
       ↓
선 선택 및 확정
       ↓
보드·점수·턴 갱신
       ↓
공통 결과 화면
```

## 로컬 2인 대전

한 대의 기기를 두 명이 번갈아 사용합니다.

- 별도의 매칭 없이 즉시 시작합니다.
- 같은 보드와 선 확정 규칙을 사용합니다.
- 현재 플레이어를 화면에 표시합니다.
- 영역을 완성하면 해당 플레이어가 한 번 더 진행합니다.
- 최종 점수와 승리 플레이어를 함께 표시합니다.

## 실시간 1:1 대전

Google 계정으로 로그인한 뒤 빠른 매칭을 통해 다른 플레이어와 대전합니다.

- 매칭 및 준비 완료 후 게임을 시작합니다.
- 두 플레이어의 선과 영역 상태를 동일하게 표시합니다.
- 상대가 선택 중인 선을 미리 확인할 수 있습니다.
- 현재 턴, 점수, 남은 시간과 연결 상태를 표시합니다.
- 경기가 끝나면 자신의 기준으로 승리·패배·무승부를 보여줍니다.

온라인 통신과 게임 화면의 책임을 분리했습니다. 게임 UI는 전달받은 경기 상태를 표시하는 역할에 집중하기 때문에, 로컬과 온라인에서 동일한 보드 표현과 결과 화면을 재사용할 수 있습니다.

## 공통 구조를 적용한 이유

초기에는 로컬 대전과 온라인 대전의 처리 흐름이 달라질 가능성이 있었습니다. 이를 각각 구현하면 입력, 점수 표시와 결과 처리 코드가 중복될 수 있습니다.

두 모드를 공통 세션 흐름으로 연결해 다음 요소를 재사용했습니다.

- 게임 보드 UI
- 선 선택과 확정 입력
- 점수와 현재 턴 표시
- 영역 획득 연출
- 게임 종료 및 결과 화면
- 효과음 피드백

<!-- 이미지 권장: 로비의 빠른 매칭·로컬 2인 버튼과 공통 게임 화면 -->

<!-- PAGE 5 END -->

---

<!-- PAGE 6 START: MVP UI와 모바일 최적화 -->

# 6. MVP UI와 모바일 최적화

## MVP 기반 UI 구성

로비, 게임 보드, 일시정지와 결과 화면을 Model, View, Presenter 역할로 나누었습니다.

| 구성 | 역할 |
| --- | --- |
| Model | 화면에서 사용할 데이터와 현재 상태 관리 |
| View | 버튼 입력 전달 및 실제 UI 표시 |
| Presenter | 입력을 해석하고 Model과 View의 흐름 연결 |

입력 처리와 화면 표시를 분리해 매칭 상태, 보드 갱신과 결과 출력이 하나의 UI 클래스에 집중되지 않도록 구성했습니다.

## 모바일 화면 대응

1080×1920 세로 화면을 기준으로 UI를 제작하고 `CanvasScaler`를 적용했습니다.

기기의 카메라 홀과 화면 가장자리 때문에 버튼이나 정보가 가려지는 문제는 `SafeAreaFitter`로 대응했습니다. 화면 크기 또는 Safe Area가 변경되면 `RectTransform`의 Anchor를 다시 계산해 실제 표시 가능한 영역 안에 UI가 배치되도록 했습니다.

## 시각·청각 피드백

게임 상태를 작은 화면에서도 빠르게 구분할 수 있도록 행동별 피드백을 나누었습니다.

- 선 선택 미리보기
- 선 확정
- 영역 완성
- 턴 변경
- 제한 시간 경고
- 승리·패배·무승부
- UI 버튼 조작

BGM과 효과음은 각각 켜거나 끌 수 있으며, 설정은 다음 실행에서도 유지됩니다.

## 주요 코드

| 코드 | 책임 |
| --- | --- |
| [`MainLobby_presenter`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/UI/MainLobby/MainLobby_presenter.cs) | 플레이 모드 선택과 로비 상태 처리 |
| [`GameBoard_Presenter`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/GamePlay/UI/Board/GameBoard_presenter.cs) | 보드 입력과 화면 갱신 연결 |
| [`Result_Presenter`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/GamePlay/UI/Result/Result_Presenter.cs) | 로컬·온라인 결과 표시 |
| [`SafeAreaFitter`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/UI/Common/SafeAreaFitter.cs) | 기기별 Safe Area 적용 |
| [`GameBoardAudioFeedback`](https://github.com/IIBluEll/Dots-Boxes/blob/main/Assets/01_Main/02_Scripts/GamePlay/Audio/GameBoardAudioFeedback.cs) | 게임 진행 상황별 효과음 재생 |

<!-- 이미지 권장: Safe Area 적용 전후 또는 로비·게임·결과 UI 모음 -->

<!-- PAGE 6 END -->

---

<!-- PAGE 7 START: 문제 해결과 검증 -->

# 7. 문제 해결과 검증

## 해결한 문제

| 문제 | 적용한 방식 |
| --- | --- |
| 모바일에서 작은 선을 잘못 선택할 수 있음 | 선을 바로 확정하지 않고 미리보기와 확인 단계를 분리 |
| 선 하나가 두 영역을 동시에 완성할 수 있음 | 선택한 Edge에 인접한 최대 두 개의 Box를 모두 검사 |
| 영역 획득 시 턴 규칙이 달라짐 | 완성한 Box가 있으면 현재 턴을 유지하고, 없으면 상대 턴으로 변경 |
| 로컬과 온라인의 UI 코드가 중복될 수 있음 | 공통 게임 세션과 동일한 GameBoard UI 사용 |
| 상태가 여러 UI에 나누어 표시됨 | Presenter가 보드, 점수, 턴과 결과를 현재 상태 기준으로 갱신 |
| 기기마다 사용 가능한 화면 영역이 다름 | Safe Area와 화면 크기 변경을 감지해 UI 영역 재계산 |
| 현재 행동 결과가 명확하지 않음 | 선택·확정·영역 획득·턴 변경마다 별도의 효과음 적용 |

## 검증 범위

보드 좌표, 잘못된 입력, 이미 확정된 선, 영역 완성, 연속 턴, 최종 승패와 무승부, 경기 상태 적용을 Edit Mode 테스트 코드로 구분했습니다.

게임 규칙을 Unity 화면에서 분리해 입력 조건과 결과를 코드 단위로 확인할 수 있도록 구성했습니다.

## 회고

이 프로젝트에서는 보드게임의 규칙 구현뿐 아니라 **플레이어가 자신의 선택과 게임 상태를 얼마나 명확하게 이해할 수 있는가**를 함께 고려했습니다.

규칙, 경기 상태와 UI 역할을 분리하면서 로컬과 온라인 모드가 같은 플레이 경험을 공유할 수 있었고, 선택과 확정 단계를 나누어 모바일 환경에서 발생할 수 있는 입력 실수를 줄였습니다.

<!-- 이미지 권장: Edit Mode 테스트 결과와 문제 해결 전후 비교 -->

<!-- PAGE 7 END -->
