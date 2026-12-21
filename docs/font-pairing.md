# 제목과 본문·표 글꼴 선택

저장소 루트에서 실행합니다.

```sh
python -m pip install -r requirements.txt
python .claude/skills/ppt-master/scripts/gallery.py
```

1. 양식을 선택하면 아래에 **글꼴 조합**이 보입니다. 왼쪽 표지는 원본이며 오른쪽 예시는 가상 수치로 작성했습니다. 기본값 **원본 글꼴 유지**는 양식과 기존 제작 경로의 서체 규칙을 따릅니다.
2. PE 재무(Pretendard), 이사회(Noto Serif KR와 Noto Sans KR), 경영진 발표(G마켓 산스와 Pretendard), 공식 보고(본명조와 본고딕) 중 하나를 고르거나 설치 목록에서 직접 조합합니다. 제목에는 굵게를 요청합니다. 실제 굵기와 한글 지원은 서체에 따라 다릅니다.
3. 미설치 경고가 뜨면 해당 칸에서 대체 글꼴을 직접 선택하거나 원본으로 복귀하세요. 글꼴이 필요하면 [디자인뉴스 글꼴](https://designnews.kr/fonts)과 [보고서용 모음](https://designnews.kr/collections/resume-report-fonts)에서 배포처를 확인하고 라이선스를 검토한 뒤 운영체제에서 직접 설치하세요. 갤러리 서버를 다시 시작합니다. Windows는 GDI, 그 외 환경은 fontconfig의 fc-list를 사용합니다. 브라우저와 생성기를 같은 PC에서 사용하세요.
4. **확인** 후 터미널에 표시된 결과 경로와 제작 자료를 에이전트에 전달합니다. 편집용 원본 다운로드는 선택을 적용하지 않습니다. 글꼴 파일은 자동 설치·전송·임베딩하지 않습니다. 배포와 임베딩 권한, 수신자 환경에서의 대체 및 줄바꿈을 별도로 확인하세요.

## 생성 경로

`confirm_ui/result.json`에서 `status`가 `confirmed`일 때만 선택을 사용합니다. 예를 들어 `"font_pair":{"title":"Noto Serif KR","body":"Noto Sans KR"}`이며 원본은 null입니다. 갤러리 선택으로 문안이나 제작 승인을 대신하지 않습니다.

- 네이티브 PPTX에서는 선택값을 `analysis/fill_plan.json` 최상위에 복사합니다. 없으면 해당 프로젝트의 최종 확인값을 읽습니다. 새로 쓸 replacements 항목에 `"font_role":"title"` 또는 `"font_role":"body"`를 넣습니다. 수정하는 table_edits 셀은 본문 서체를 사용합니다. old_text와 같은 셀은 명시적으로 body를 지정할 때만 변경합니다. 고정 문구·로고·차트는 편집 목록에서 제외합니다. 계획 승인 후 기존 template_fill_pptx.py apply 명령으로 새 파일을 만듭니다.
- SVG에서는 새 프로젝트의 `recommend.font_pair`로 전달하고 최종 확인합니다. 새로 작성한 svg_output의 text 요소에 `data-font-role="title"`, `"body"`, `"table"` 중 하나를 지정합니다. 고정 양식은 표시하지 않습니다. 글꼴 속성은 인라인 CSS 대신 SVG 속성으로 작성합니다. 아래 첫 명령은 표시한 프로젝트 SVG를 직접 수정합니다. 원본 양식 폴더에서는 실행하지 마세요. 이후 원본으로 복귀하려면 변경 전 SVG에서 다시 생성합니다.

```sh
python .claude/skills/ppt-master/scripts/font_pair.py <project>
# 글자 폭, 잘림, 고정 영역과 표 숫자를 검사한 뒤 내보냅니다.
python .claude/skills/ppt-master/scripts/svg_to_pptx.py <project> --no-merge
```

내보낼 때 지정된 글꼴과 SVG가 다르면 중단합니다. SVG 표는 text로 작성한 셀에 적용됩니다. 이미지 안 글자, 차트 자체의 축·범례, 마스터와 레이아웃은 일괄 교체하지 않습니다. 원본 양식과 개별 글꼴의 사용 조건은 각각 확인하세요.
