# 템플릿 선택 화면 검증

저장소 루트에서 의존성을 설치한 뒤 실행합니다. 첫 실행에는 원천 파일을 받을 인터넷 연결이 필요합니다.

```sh
python .claude/skills/ppt-master/scripts/sync_codex_stubs.py --check
python .claude/skills/ppt-master/scripts/pack_assets.py
python .claude/skills/ppt-master/scripts/check_gallery.py
python .claude/skills/ppt-master/scripts/gallery.py
```

## 확인 결과

- API와 Chrome에서 자유 설계 1개를 제외한 고유 ID 66개를 확인했습니다. 내장 덱 6개, 외부 팩 60개가 각 색인과 일치했고 표지 66개가 응답했습니다. 외부 PPTX의 슬라이드 수, 편집 가능한 텍스트, 화면 비율과 팩별 브랜드 사양 생성을 검사했습니다.
- 내장 덱 6개는 모두 구조화된 마스터와 레이아웃으로 내보냈습니다. Apple 13장, exec_report 10장, halifax_mmr 8장, jangpm 4장, mckinsey 10장, naver_ir 7장입니다.
- Chrome에서 아래 ID를 검색하고 카드를 선택해 편집용 파일을 내려받았습니다. 확인 후 `confirm_ui/result.json`의 선택값을 검증했습니다. 자유 설계 선택도 별도로 확인했습니다.
- 각 양식의 첫 두 장에 가상 문구를 넣어 `template_fill_pptx.py`의 analyze, scaffold, apply를 거쳤습니다. XML에서 제목 변경과 아래 객체 수를 확인한 뒤 `officecli view <file.pptx> screenshot --render html --page 1-2 --grid 2 -o preview.png`로 시각 검토했습니다. 데스크톱 PowerPoint와 폰트별 렌더링 차이는 검증 범위에 포함하지 않았습니다.

| ID | 선택 결과 | 실제 크기(EMU) | 도형 p:sp | 텍스트 a:t |
|---|---|---|---:|---:|
| exec_report | ppt43 | 9753600 × 7315200 | 8 | 8 |
| halifax_mmr | ppt43 | 9753600 × 7315200 | 56 | 46 |
| ppt-dark-tech | P1, pack:ppt-dark-tech | 12191695 × 6858000 | 176 | 53 |

## 기존 설치

기존 `.agents/skills/ppt-master` 또는 `.agents/skills/ppt-template-fill`에 독립 복사본이 있으면 로컬 수정분을 보존한 채 스킬 검색 경로 밖으로 옮긴 뒤 동기화합니다. `.claude/skills`가 기준이며 `.codex/skills`와 `.agents/skills`의 PPT 진입 파일은 `sync_codex_stubs.py`가 만듭니다. 그 후 새 세션에서 저장소를 여세요.
