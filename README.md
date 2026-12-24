# 노부나가의 야망 전국판 (PS1) 비공식 한글패치

PS1 일본판 **信長の野望 全国版 (SLPS-01210)** 비공식 한국어 패치입니다. 모든 문장을 직접 번역했습니다. (v1.0, 2026-12-24)

**[패치 다운로드](../../releases/latest)** · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈에는 패치 파일 `Nobunaga_no_Yabou_Zenkokuban_PS1_KO_v1.0.xdelta` (약 11MB, 무압축) 하나만 있습니다. 게임 원본과 완성 이미지는 제공하지 않습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『노부나가의 야망 전국판』(信長の野望・全国版)은 코에이(光栄)의 역사 시뮬레이션 「노부나가의 야망」 시리즈의 초기작으로, 처음으로 무대를 **일본 전국**으로 넓힌 작품입니다. PS1판은 1998년 1월 22일 일본에서 발매되었습니다.

전국시대의 다이묘가 되어 내정·외교·닌자·전쟁으로 천하통일을 노립니다. 중부 17개 나라를 다투는 시나리오 1개와 전국 50개 나라를 무대로 한 시나리오 4개가 있고, 최대 8명이 돌아가며 즐길 수 있습니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 원본 Track 1 크기 | 81,195,744 바이트 |
| 원본 Track 1 MD5 | `b1110339d575fa4976548e803136d12c` |
| 원본 Track 1 SHA-1 | `429e6a859ff55ba53dc4f0450b7ba6f31ff91dc8` |
| 원본 Track 1 SHA-256 | `93c1c3f48173a4a4b2caa9dd972d0c15978bea3233cc337a7fe1df4e158c3633` |
| xdelta 크기 | 11,791,785 바이트 |
| xdelta SHA-256 | `ca23038fc096cbc7268fc46e8f58df51ec7b91d3365ce70b6106c1d6009e2baf` |
| 결과 Track 1 크기 | 81,195,744 바이트 (원본과 같음) |
| 결과 Track 1 MD5 | `95b0418890cb4136af65be4d599c49c5` |
| 결과 Track 1 SHA-256 | `980275339809966d74d7c0b9e5db5b56bcaf723b067a292e47bcb2181f2f2cbe` |

## 적용 방법
1. 위 해시와 일치하는 **원본 `.bin`/`.cue`** (트랙 2개)를 준비합니다. CHD·PBP·ECM 등으로 변환한 이미지에는 적용할 수 없습니다.
   ```powershell
   Get-FileHash -Algorithm MD5 -LiteralPath '.\Nobunaga no Yabou - Zenkokuban (Japan) (Track 1).bin'
   ```
2. xdeltaUI 같은 도구로 **Track 1** 에 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 Track 1 BIN, Output File = 새 파일명)
   ```
   xdelta3 -d -s "Nobunaga no Yabou - Zenkokuban (Japan) (Track 1).bin" Nobunaga_no_Yabou_Zenkokuban_PS1_KO_v1.0.xdelta "Nobunaga no Yabou - Zenkokuban (Korean) (Track 1).bin"
   ```
3. Track 2(음악)는 원본을 그대로 씁니다. 결과 파일을 원본과 같은 폴더에 두세요.
4. 원본 `.cue` 를 복사해 이름을 바꾸고, 첫 번째 `FILE "..."` 줄만 새 Track 1 파일명으로 고칩니다.
5. 만들어진 `.cue` 를 DuckStation 등 PS1 에뮬레이터에서 실행합니다.

원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 이어 하기는 게임 안 메모리 카드 저장을 쓰세요.

## 한글화 범위
- 명령·보고·외교·전투·재해·결말 문구 전체 직접 번역 (문장 약 1,150개, 기계 번역 사용하지 않음)
- 사투리 모드: 지방마다 다른 말투 7가지를 우리말 사투리풍으로 번역
- 다이묘와 나라 이름, 다이묘 프로필
- 이름 뒤의 조사(은/는, 이/가, 을/를, 과/와, 으로/로)를 받침에 맞게 자동으로 고름
- 다이묘의 성과 이름을 바꾸는 화면에서 한글 선택
- 명령 단추·이름표 등 그림 글자 (원본 글자의 위치·크기를 재서 다시 그림)
- 오프닝의 「아쓰모리」 시구와 엔딩 스태프롤 한글 자막
- 글꼴: 갈무리. 늘리거나 줄이지 않고 원래 크기로만 사용

### 그대로 둔 것
- 타이틀 로고는 가리지 않고, 아래쪽에 작게 「노부나가의 야망 전국판」을 넣었습니다.
- 영상 속 일본어 글자는 지우지 않고 자막을 넣었습니다.
- 음악, 영문 표기와 저작권 표기는 원본 그대로입니다.
- 메모리 카드 관리 화면(본체)에 보이는 저장 파일 이름은 본체가 한글을 표시하지 못해 원래 글자로 두었습니다.

## 확인 범위와 알려진 한계
- 원본 → xdelta → 결과가 바이트 단위로 같고, 바뀐 섹터의 오류 검사도 통과했습니다.
- 번역문 약 1,150개를 게임의 메시지 창에 하나씩 띄워 글자 깨짐과 창 넘침을 자동 검사했습니다.
- 에뮬레이터에서 치트를 써 가며 시나리오 5개의 시작, 각 명령, 전투, 재해, 저장과 불러오기, 이름 변경, 여러 명 플레이 설정, 패배, 천하통일과 엔딩 영상을 확인했습니다. 통일 장면은 조건을 강제로 맞춰 띄웠습니다.
- **처음부터 끝까지 정상적으로 이어서 플레이하지는 않았습니다.** 일부 사건은 실제 상황이 아니라 문구만 확인했습니다.
- 위 해시와 같은 이미지에만 적용하세요.
- **PS1 실기에서는 확인하지 않았습니다.**

문제를 발견하면 Issues에 상황과 화면을 함께 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![시작 메뉴](docs/images/02_menu.png)<br>시작 메뉴 | ![시나리오 선택](docs/images/03_scen.png)<br>시나리오 선택 |
| ![다이묘 능력 정하기](docs/images/04_abil.png)<br>다이묘 능력 정하기 | ![50개 나라 지도](docs/images/05_map50.png)<br>50개 나라 지도 |
| ![다이묘 프로필](docs/images/06_prof.png)<br>다이묘 프로필 | ![군사 명령](docs/images/07_mil.png)<br>군사 명령 |
| ![출병](docs/images/08_war.png)<br>출병 | ![상인](docs/images/09_mer.png)<br>상인 |
| ![동맹 교섭](docs/images/10_ally.png)<br>동맹 교섭 | ![전투 배치](docs/images/11_m2.png)<br>전투 배치 |
| ![전투](docs/images/12_bat.png)<br>전투 | ![양군 비교](docs/images/13_cmp.png)<br>양군 비교 |
| ![천하통일](docs/images/14_uni.png)<br>천하통일 | ![오프닝 자막](docs/images/15_op35.png)<br>오프닝 자막 |
| ![엔딩 자막](docs/images/16_ed08.png)<br>엔딩 자막 |  |

## 재빌드
번역문(`text/ko`)과 제작 도구(`tools`)를 공개합니다. 방법은 [docs/BUILD.md](docs/BUILD.md), 글꼴은 [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md)를 보세요. 게임 원본·일본어 원문·글꼴 파일은 넣지 않았습니다.
