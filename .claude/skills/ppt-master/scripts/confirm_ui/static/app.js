/* PPT Master - Strategist confirmation stage UI
 * Finite/enumerable fields (canvas, mode, visual style, template adherence,
 * icons, image usage, AI source, formula policy, generation mode) list ALL options from
 * /static/catalogs.json with the AI's recommendation marked. Open/generative
 * fields (color, typography, generated-image style) show >=3 AI candidates. Open fields also expose
 * Custom controls. On confirm the page saves result.json and closes.
 */
(function () {
    "use strict";

    // ---- i18n ------------------------------------------------------------
    var MESSAGES = {
        en: {
            page_title: "PPT Master - Confirm Design",
            topbar_hint: "Pick or type your choices, then click Confirm — the page closes and you return to the chat.",
            stage_anchors: "Stage 1 · Direction",
            stage_design: "Stage 2 · Design system",
            stage_images: "Stage 3 · Images & execution",
            loading: "Loading…",
            load_error: "Could not load recommendations.json. The AI must write it before launch.",
            btn_confirm: "Confirm",
            btn_next: "Next →",
            deriving: "Generating the downstream options from your choices…",
            connection_lost: "Connection to the confirm server was interrupted; retrying. If this keeps failing, return to the chat for confirmation.",
            already_confirmed: "Already confirmed once. Re-submitting overwrites the previous choices.",
            confirmed_title: "✓ Confirmed",
            confirmed_hint: "Your choices are saved. You can close this page and return to the chat.",
            lang_toggle_title: "Switch language",
            sec_canvas: "Canvas format",
            sec_pages: "Page count",
            sec_audience: "Target audience",
            sec_style: "Style objective",
            sec_template: "Template",
            template_locked_note: "Installed at Step 3 — shown for reference; not changeable here",
            sec_color: "Color scheme",
            sec_icons: "Icon usage",
            sec_type: "Typography",
            sec_images: "Image usage",
            sec_mode: "Generation mode",
            sec_refine: "Refine spec first",
            sub_mode: "Narrative mode",
            sub_visual: "Visual style",
            sub_template_adherence: "Template adherence",
            sub_divergence: "Material divergence (how freely to reshape vs. stay close to the source)",
            placeholder_divergence: "In your words — e.g. \"stick closely to the document\" / \"freely restructure and expand within the source\". Leave blank for a balanced default.",
            custom: "Custom",
            custom_placeholder: "Type your own…",
            recommended: "Recommended",
            placeholder_audience: "Who is this deck for?",
            placeholder_pages: "e.g. 12-15",
            hex_override: "Custom HEX override:",
            formula_policy: "Formula rendering policy",
            image_ai_path: "AI image source",
            image_strategy: "Generated image style",
            image_strategy_empty: "No generated-image style candidates were provided.",
            image_strategy_rendering: "Rendering",
            image_strategy_palette: "Palette",
            image_strategy_visual: "Visual",
            image_strategy_color: "Color",
            image_strategy_mood: "Mood",
            image_strategy_manual: "Custom",
            image_strategy_manual_desc: "Choose a rendering and palette manually, or use custom prose.",
            image_strategy_custom_prompt: "Custom prompt notes",
            image_strategy_custom_placeholder: "Describe the exact generated-image direction, subjects, composition, style cues, or things to avoid.",
            image_strategy_reference_hint: "Reference images show rendering / color-behavior only. Final AI images use the color scheme selected above.",
            image_strategy_color_follow: "Uses the color scheme selected above; the palette only controls color behavior.",
            image_strategy_no_reference: "No reference image for this custom choice.",
            image_usage_notes: "Additional image requirements",
            image_usage_notes_placeholder: "e.g. realistic handwashing scenes; avoid cartoon germs; keep product photos untouched.",
            image_usage_required: "Select at least one image usage option.",
            image_usage_none_exclusive: "No images cannot be combined with other image options.",
            font_heading: "Heading",
            font_body: "Body",
            font_body_size: "Body baseline size",
            font_body_size_hint: "All type sizes derive from this body baseline.",
            body_size_unit_relation: "SVG px to PPT pt: 1px = 0.75pt.",
            body_size_pt_hint: "Approximately {pt} pt (1px = 0.75pt; saved as px).",
            role_size_pt_hint: "≈ {pt} pt",
            body_size_hint_canvas: "This canvas suggests ~{lo}–{hi}px (scales with canvas height).",
            body_size_hint_purpose: "This delivery purpose recommends {def}px — one fixed size, not a range.",
            body_size_hint_oor: "(Current value is outside the usual range for this canvas — check the unit is right and that it fits.)",
            delivery_purpose: "Delivery purpose",
            delivery_purpose_hint: "Read-close decks can run smaller; projected decks need larger type.",
            size_override: "Per-role size override:",
            size_override_hint: "Role sizes rescale in proportion when the body baseline changes — values you edited keep their own ratio.",
            size_role_title: "title",
            size_role_subtitle: "subtitle",
            size_role_annotation: "annotation",
            custom_typography: "Custom typography",
            custom_typography_placeholder: "Type your font plan, e.g. Heading: Georgia + KaiTi; Body: Microsoft YaHei + Arial…",
            custom_color: "Custom color",
            custom_color_placeholder: "Describe your colors in words, e.g. deep navy primary, warm orange accent, white background — or paste HEX values…",
            role_background: "bg",
            role_secondary_bg: "2nd bg",
            role_primary: "primary",
            role_accent: "accent",
            role_secondary_accent: "2nd accent",
            role_body_text: "body text",
            cjk: "CJK",
            latin: "Latin",
            sample_heading_cjk: "主题方案标题",
            sample_heading_latin: "Presentation Title",
            sample_body_cjk: "关键信息摘要",
            sample_body_latin: "Key message summary",
            style_preview_label: "Overall impression (color + typography + icons)",
            style_preview_body: "· rough feel only, not the actual slide layout",
            no_icons: "No icons",
            preview_big_title: "Big Title",
            preview_section_title: "Section Title",
            preview_latin_title: "Section Title",
            preview_body_intro: "Body copy shows the baseline text rhythm and contrast.",
            preview_latin_body: "Body text sample for checking Latin typography.",
            preview_point_1_title: "Body content",
            preview_point_1_text: "Use this area to judge paragraph density and line spacing.",
            preview_point_2_title: "Key point",
            preview_point_2_text: "Icons are placed next to real text instead of floating alone.",
            preview_point_3_title: "Conclusion",
            preview_point_3_text: "The combination should stay readable at presentation scale.",
            mode_continuous_desc: "Generate the whole deck in one pass.",
            mode_split_desc: "Stop after the spec; resume SVG generation in a fresh window.",
            refine_off_desc: "Spec is written in one go; the pipeline auto-proceeds.",
            refine_on_desc: "Stop after the spec for review/revision before any generation.",
            off_default: "Off",
            on: "On",
            option_prefix: "Option",
            error_retry: "Error - retry",
            sec_scheme: "Design scheme",
            scheme_hint: "Compare color, typography and visual style as one scheme — every part stays editable below.",
            scheme_kicker: "Scheme",
            scheme_mixed: "Custom mix",
            scheme_mixed_desc: "Keep your own combination from the controls below.",
            scheme_fine_tune: "Adjust each part",
            scheme_fine_tune_note: "visual style · color · icons · typography · sizes",
            scheme_style_locked: "Visual style was confirmed in Stage 1.",
            scheme_shared: "shared",
            scheme_axis_style: "Style",
            scheme_axis_color: "Color",
            scheme_axis_type: "Type",
            template_rescan: "Rescan",
            template_rescanning: "Scanning…",
            template_status_unindexed: "On disk, missing from decks_index.json",
            template_status_index_only: "Listed in the index, folder missing here",
            template_status_empty: "Folder present, no roster shells",
            template_status_other_ref: "Saved on branch {ref}, not in this checkout",
            template_note_unindexed: "Usable — only its index entry is missing, so it carries no summary or defaults.",
            template_note_unusable: "Cannot be used until its roster shells are in this checkout.",
            template_restore_label: "Restore it, then press Rescan:",
            template_notice: "{n} saved deck(s) cannot be offered right now — each card says why.",
            template_path_title: "Or point at a workspace by path",
            template_path_hint: "A deck folder, a project workspace, its templates/ folder, or a deck id from the library.",
            template_path_placeholder: "e.g. D:/decks/my_deck  ·  templates/decks/<id>",
            template_path_check: "Check path",
            template_path_checking: "Checking…",
            template_path_ok: "{name} — {count} roster shells",
            template_path_card: "Path",
            template_roster: "{count} shells",
            probe_err_empty: "Enter a path first.",
            probe_err_not_found: "No folder at that path.",
            probe_err_not_a_directory: "That is a file, not a folder.",
            probe_err_no_roster: "No roster shell SVGs there (or in its templates/ folder).",
            probe_err_unknown: "Could not read that path.",
            btn_chat_handoff: "Take it to chat",
            handoff_note: "Confirm here, or hand the bundle to chat at any point.",
            handoff_title: "Handed to chat",
            handoff_hint: "The page is closed and your current choices were saved as a draft. Finish the confirmation in the chat — paste the bundle below if you want to edit it there.",
            handoff_bundle_label: "Confirmation bundle — your current choices",
            handoff_copy: "Copy",
            handoff_copied: "Copied",
            stage_short_1: "Direction",
            stage_short_2: "Design system",
            stage_short_3: "Images & execution"
        },
        ja: {
            page_title: "PPT Master - デザイン確認",
            topbar_hint: "各項目を選択または入力して「確定」を押してください。ページが閉じたらチャットに戻ります。",
            stage_anchors: "ステージ 1 · 方向性",
            stage_design: "ステージ 2 · デザインシステム",
            stage_images: "ステージ 3 · 画像と実行方法",
            loading: "読み込み中…",
            load_error: "recommendations.json を読み込めませんでした。起動前にAIが書き込む必要があります。",
            btn_confirm: "確定",
            btn_next: "次へ →",
            deriving: "選択内容をもとに後続の選択肢を生成しています…",
            connection_lost: "確認ページのサーバー接続が中断されました。再試行しています。失敗が続く場合はチャットで確認してください。",
            already_confirmed: "すでに一度確定済みです。再送信すると前回の選択を上書きします。",
            confirmed_title: "✓ 確定しました",
            confirmed_hint: "選択内容を保存しました。このページを閉じてチャットに戻ってください。",
            lang_toggle_title: "言語を切り替え",
            sec_canvas: "キャンバス形式",
            sec_pages: "ページ数",
            sec_audience: "想定読者",
            sec_style: "スタイルの狙い",
            sec_template: "テンプレート",
            template_locked_note: "Step 3でインストール済み — 参考表示のためここでは変更できません",
            sec_color: "配色",
            sec_icons: "アイコンの使用",
            sec_type: "タイポグラフィ",
            sec_images: "画像の使用",
            sec_mode: "生成モード",
            sec_refine: "先に設計仕様を精査",
            sub_mode: "ナラティブモード",
            sub_visual: "ビジュアルスタイル",
            sub_template_adherence: "テンプレートの適用方法",
            sub_divergence: "素材からの発散度（どこまで自由に再構成するか、原文に忠実か）",
            placeholder_divergence: "自分の言葉でどうぞ — 例：「文書に忠実に」「元素材の範囲内で自由に再構成・展開」。空欄ならバランス型になります。",
            custom: "カスタム",
            custom_placeholder: "自由に入力…",
            recommended: "おすすめ",
            placeholder_audience: "この資料は誰に向けたもの？",
            placeholder_pages: "例：12-15",
            hex_override: "カスタムHEXで上書き：",
            formula_policy: "数式レンダリング方針",
            image_ai_path: "AI画像の生成元",
            image_strategy: "生成画像のスタイル",
            image_strategy_empty: "生成画像スタイルの候補がまだありません。",
            image_strategy_rendering: "レンダリング",
            image_strategy_palette: "パレット",
            image_strategy_visual: "ビジュアル",
            image_strategy_color: "カラー",
            image_strategy_mood: "ムード",
            image_strategy_manual: "カスタム",
            image_strategy_manual_desc: "レンダリングとパレットを手動で選ぶか、カスタム記述を使います。",
            image_strategy_custom_prompt: "カスタム指示",
            image_strategy_custom_placeholder: "生成画像の方向性、被写体、構図、スタイル要素、避けたい要素を具体的に入力してください。",
            image_strategy_reference_hint: "参照画像はレンダリング／色の使い方だけを示します。最終AI画像の色は上で選んだ配色に従います。",
            image_strategy_color_follow: "上で選んだ配色を使用します。パレットは色の使い方だけを制御します。",
            image_strategy_no_reference: "このカスタム選択には参照画像がありません。",
            image_usage_notes: "画像に関する補足要件",
            image_usage_notes_placeholder: "例：リアルな手洗いシーンを優先、漫画調の菌のイラストは避ける、製品写真はそのまま使う。",
            image_usage_required: "画像の使用方法を少なくとも1つ選択してください。",
            image_usage_none_exclusive: "「画像なし」は他の画像オプションと同時に選択できません。",
            font_heading: "見出し",
            font_body: "本文",
            font_body_size: "本文の基準サイズ",
            font_body_size_hint: "すべての文字サイズはこの本文基準から導出されます。",
            body_size_unit_relation: "SVG px と PPT pt の換算：1px = 0.75pt。",
            body_size_pt_hint: "約 {pt} pt（1px = 0.75pt 換算、保存は px）。",
            role_size_pt_hint: "約 {pt} pt",
            body_size_hint_canvas: "このキャンバスの目安は約{lo}–{hi}px（キャンバスの高さに応じて変化）。",
            body_size_hint_purpose: "この利用シーンの推奨は{def}px — 範囲ではなく固定値です。",
            body_size_hint_oor: "（現在の値はこのキャンバスの通常範囲外です — 単位とサイズ感を確認してください。）",
            delivery_purpose: "利用シーン",
            delivery_purpose_hint: "手元で読む資料は小さめでOK、投影する資料は大きめの文字が必要です。",
            size_override: "役割ごとのサイズ上書き：",
            size_override_hint: "本文基準サイズを変更すると、役割別サイズも比例して自動調整されます — 手動で編集した値もその比率を保ったまま調整されます。",
            size_role_title: "タイトル",
            size_role_subtitle: "サブタイトル",
            size_role_annotation: "注釈",
            custom_typography: "カスタムタイポグラフィ",
            custom_typography_placeholder: "フォント案を入力 — 例：見出し：Georgia + 游明朝 / 本文：游ゴシック + Arial…",
            custom_color: "カスタム配色",
            custom_color_placeholder: "配色を言葉で説明 — 例：濃紺をメインに暖色オレンジのアクセント、背景は白 — またはHEX値を貼り付け…",
            role_background: "背景",
            role_secondary_bg: "第2背景",
            role_primary: "メイン",
            role_accent: "アクセント",
            role_secondary_accent: "第2アクセント",
            role_body_text: "本文文字",
            cjk: "和文",
            latin: "欧文",
            sample_heading_cjk: "プレゼンテーションの表題",
            sample_heading_latin: "Presentation Title",
            sample_body_cjk: "キーメッセージの要約",
            sample_body_latin: "Key message summary",
            style_preview_label: "全体の印象（配色 + タイポグラフィ + アイコン）",
            style_preview_body: "· 雰囲気の確認用で、実際のレイアウトではありません",
            no_icons: "アイコンなし",
            preview_big_title: "大見出し",
            preview_section_title: "章タイトル",
            preview_latin_title: "Section Title",
            preview_body_intro: "本文の基準サイズとコントラストを確認するための文です。",
            preview_latin_body: "Body text sample for checking Latin typography.",
            preview_point_1_title: "本文内容",
            preview_point_1_text: "段落密度と行間の見え方をここで確認します。",
            preview_point_2_title: "要点説明",
            preview_point_2_text: "アイコンは単独ではなく、実際の文章の横に配置します。",
            preview_point_3_title: "結論・提案",
            preview_point_3_text: "投影時にも読みやすい組み合わせかを判断します。",
            mode_continuous_desc: "デッキ全体を一気に生成します。",
            mode_split_desc: "設計仕様の作成後に停止し、別ウィンドウでSVG生成を再開します。",
            refine_off_desc: "設計仕様を一度で書き上げ、パイプラインは自動で進みます。",
            refine_on_desc: "設計仕様の作成後に停止し、生成前にレビュー・修正できます。",
            off_default: "オフ",
            on: "オン",
            option_prefix: "案",
            error_retry: "エラー - 再試行",
            sec_scheme: "デザイン案",
            scheme_hint: "配色・タイポグラフィ・ビジュアルスタイルを一つの案として見比べます。下で各要素を個別に変更できます。",
            scheme_kicker: "案",
            scheme_mixed: "自分で組み合わせ",
            scheme_mixed_desc: "下の個別コントロールで選んだ組み合わせをそのまま使います。",
            scheme_fine_tune: "要素ごとに調整",
            scheme_fine_tune_note: "ビジュアルスタイル · 配色 · アイコン · フォント · サイズ",
            scheme_style_locked: "ビジュアルスタイルはステージ1で確定済みです。",
            scheme_shared: "共通",
            scheme_axis_style: "スタイル",
            scheme_axis_color: "配色",
            scheme_axis_type: "書体",
            template_rescan: "再スキャン",
            template_rescanning: "スキャン中…",
            template_status_unindexed: "ディスクにはあるが decks_index.json に未登録",
            template_status_index_only: "インデックスにはあるがフォルダが見つかりません",
            template_status_empty: "フォルダはあるがロスターシェルがありません",
            template_status_other_ref: "ブランチ {ref} に保存 — 現在のチェックアウトにはありません",
            template_note_unindexed: "使用可能 — インデックス項目だけが無いため、概要とデフォルト値は空です。",
            template_note_unusable: "ロスターシェルがこのチェックアウトに入るまで使えません。",
            template_restore_label: "復元してから「再スキャン」を押してください：",
            template_notice: "保存済みデッキ {n} 件は今は選べません — 各カードに理由を表示しています。",
            template_path_title: "またはワークスペースのパスを直接指定",
            template_path_hint: "デッキフォルダ、プロジェクトのワークスペース、その templates/ フォルダ、またはライブラリのデッキID。",
            template_path_placeholder: "例：D:/decks/my_deck  ·  templates/decks/<id>",
            template_path_check: "パスを確認",
            template_path_checking: "確認中…",
            template_path_ok: "{name} — ロスターシェル {count} 枚",
            template_path_card: "パス",
            template_roster: "シェル {count} 枚",
            probe_err_empty: "先にパスを入力してください。",
            probe_err_not_found: "そのパスにフォルダがありません。",
            probe_err_not_a_directory: "フォルダではなくファイルです。",
            probe_err_no_roster: "そのフォルダ（または templates/ フォルダ）にロスターシェルSVGがありません。",
            probe_err_unknown: "そのパスを読み取れませんでした。",
            btn_chat_handoff: "チャットで確認する",
            handoff_note: "このページで確定しても、いつでもチャットに引き渡せます。",
            handoff_title: "チャットに引き渡しました",
            handoff_hint: "ページを閉じ、現在の選択を下書きとして保存しました。確定はチャットで続けてください — 下のバンドルを貼り付けてチャット上で編集しても構いません。",
            handoff_bundle_label: "確認バンドル — 現在の選択内容",
            handoff_copy: "コピー",
            handoff_copied: "コピーしました",
            stage_short_1: "方向性",
            stage_short_2: "デザインシステム",
            stage_short_3: "画像と実行"
        },
        ko: {
            page_title: "PPT Master - 디자인 확인",
            topbar_hint: "각 항목을 선택하거나 입력한 뒤 확인을 누르세요. 페이지가 닫히면 채팅으로 돌아가세요.",
            stage_anchors: "1단계 · 방향",
            stage_design: "2단계 · 디자인 시스템",
            stage_images: "3단계 · 이미지·실행 방식",
            loading: "불러오는 중…",
            load_error: "recommendations.json을 불러오지 못했습니다. 실행 전에 AI가 먼저 작성해야 합니다.",
            btn_confirm: "확인",
            btn_next: "다음 →",
            deriving: "선택 내용을 바탕으로 다음 단계 옵션을 생성하는 중…",
            connection_lost: "확인 페이지 서버 연결이 끊겨 다시 시도하는 중입니다. 계속 실패하면 채팅으로 돌아가 확인을 진행하세요.",
            already_confirmed: "이미 한 번 확정했습니다. 다시 제출하면 이전 선택을 덮어씁니다.",
            confirmed_title: "✓ 확정됨",
            confirmed_hint: "선택이 저장됐습니다. 이 페이지를 닫고 채팅으로 돌아가세요.",
            lang_toggle_title: "언어 전환",
            sec_canvas: "캔버스 형식",
            sec_pages: "페이지 수",
            sec_audience: "대상 청중",
            sec_style: "스타일 목표",
            sec_template: "템플릿",
            template_locked_note: "Step 3에서 설치됨 — 참고용 표시이며 여기서 변경할 수 없습니다",
            sec_color: "색상 구성",
            sec_icons: "아이콘 사용",
            sec_type: "타이포그래피",
            sec_images: "이미지 사용",
            sec_mode: "생성 모드",
            sec_refine: "설계 스펙 먼저 다듬기",
            sub_mode: "내러티브 모드",
            sub_visual: "비주얼 스타일",
            sub_template_adherence: "템플릿 준수 방식",
            sub_divergence: "소스 발산도 (원문에 충실할지, 얼마나 자유롭게 재구성할지)",
            placeholder_divergence: "자신의 말로 적어주세요 — 예: \"문서에 최대한 충실하게\" / \"소스 범위 안에서 자유롭게 재구성·확장\". 비워 두면 균형형으로 처리합니다.",
            custom: "커스텀",
            custom_placeholder: "직접 입력…",
            recommended: "추천",
            placeholder_audience: "이 덱은 누구를 위한 것인가요?",
            placeholder_pages: "예: 12-15",
            hex_override: "커스텀 HEX로 재정의:",
            formula_policy: "수식 렌더링 정책",
            image_ai_path: "AI 이미지 생성 방식",
            image_strategy: "생성 이미지 스타일",
            image_strategy_empty: "아직 생성 이미지 스타일 후보가 없습니다.",
            image_strategy_rendering: "렌더링",
            image_strategy_palette: "팔레트",
            image_strategy_visual: "비주얼",
            image_strategy_color: "색상",
            image_strategy_mood: "무드",
            image_strategy_manual: "커스텀",
            image_strategy_manual_desc: "렌더링과 팔레트를 직접 고르거나, 커스텀 설명을 사용할 수 있습니다.",
            image_strategy_custom_prompt: "커스텀 프롬프트 메모",
            image_strategy_custom_placeholder: "생성 이미지의 구체적인 방향, 피사체, 구도, 스타일 키워드, 피해야 할 요소를 적어주세요.",
            image_strategy_reference_hint: "참조 이미지는 렌더링·색 사용 방식만 보여줍니다. 최종 AI 이미지 색상은 위에서 선택한 색상 구성을 따릅니다.",
            image_strategy_color_follow: "위에서 선택한 색상 구성을 사용합니다. 팔레트는 색 사용 방식만 제어합니다.",
            image_strategy_no_reference: "이 커스텀 선택에는 참조 이미지가 없습니다.",
            image_usage_notes: "이미지 추가 요구사항",
            image_usage_notes_placeholder: "예: 실제 손 씻는 장면 우선, 만화풍 세균 일러스트 제외, 제품 사진은 원본 그대로 사용.",
            image_usage_required: "이미지 사용 방식을 하나 이상 선택하세요.",
            image_usage_none_exclusive: "\"이미지 없음\"은 다른 이미지 옵션과 함께 선택할 수 없습니다.",
            font_heading: "제목",
            font_body: "본문",
            font_body_size: "본문 기준 크기",
            font_body_size_hint: "모든 글자 크기는 이 본문 기준에서 도출됩니다.",
            body_size_unit_relation: "SVG px ↔ PPT pt 환산: 1px = 0.75pt.",
            body_size_pt_hint: "약 {pt} pt (1px = 0.75pt 환산, 저장은 px).",
            role_size_pt_hint: "약 {pt} pt",
            body_size_hint_canvas: "이 캔버스 권장 범위는 약 {lo}–{hi}px입니다 (캔버스 높이에 따라 조정).",
            body_size_hint_purpose: "이 전달 목적의 권장값은 {def}px — 범위가 아닌 고정값입니다.",
            body_size_hint_oor: "(현재 값이 이 캔버스의 일반 범위를 벗어났습니다 — 단위와 크기를 확인하세요.)",
            delivery_purpose: "전달 목적",
            delivery_purpose_hint: "가까이서 읽는 자료는 작아도 되고, 프로젝터로 발표하는 자료는 큰 글자가 필요합니다.",
            size_override: "역할별 크기 재정의:",
            size_override_hint: "본문 기준 크기를 바꾸면 역할별 크기가 비례해 함께 조정됩니다 — 직접 수정한 값도 자기 비율을 유지한 채 조정됩니다.",
            size_role_title: "제목",
            size_role_subtitle: "부제목",
            size_role_annotation: "주석",
            custom_typography: "커스텀 타이포그래피",
            custom_typography_placeholder: "폰트 계획을 입력하세요. 예: 제목: Pretendard SemiBold / 본문: Pretendard + Arial…",
            custom_color: "커스텀 색상",
            custom_color_placeholder: "색상을 말로 설명하세요. 예: 짙은 남색 메인, 따뜻한 오렌지 강조, 흰색 배경 — 또는 HEX 값을 붙여넣기…",
            role_background: "배경",
            role_secondary_bg: "보조 배경",
            role_primary: "메인",
            role_accent: "강조",
            role_secondary_accent: "보조 강조",
            role_body_text: "본문 글자",
            cjk: "한글",
            latin: "영문",
            sample_heading_cjk: "프레젠테이션 제목",
            sample_heading_latin: "Presentation Title",
            sample_body_cjk: "핵심 메시지 요약",
            sample_body_latin: "Key message summary",
            style_preview_label: "전체 인상 (색상 + 타이포그래피 + 아이콘)",
            style_preview_body: "· 대략적인 느낌 확인용이며 실제 슬라이드 레이아웃이 아닙니다",
            no_icons: "아이콘 없음",
            preview_big_title: "큰 제목",
            preview_section_title: "섹션 제목",
            preview_latin_title: "Section Title",
            preview_body_intro: "본문은 기준 글자 크기와 행간, 대비를 확인하기 위한 문장입니다.",
            preview_latin_body: "Body text sample for checking Latin typography.",
            preview_point_1_title: "본문 내용",
            preview_point_1_text: "문단 밀도와 줄 간격을 이 영역에서 확인합니다.",
            preview_point_2_title: "핵심 포인트",
            preview_point_2_text: "아이콘은 홀로 두지 않고 실제 문장 옆에 배치합니다.",
            preview_point_3_title: "결론",
            preview_point_3_text: "이 조합이 발표 화면에서도 읽기 쉬운지 판단합니다.",
            mode_continuous_desc: "덱 전체를 한 번에 생성합니다.",
            mode_split_desc: "설계 스펙 작성 후 멈추고, 새 창에서 SVG 생성을 이어갑니다.",
            refine_off_desc: "설계 스펙을 한 번에 작성하고 파이프라인이 자동으로 진행됩니다.",
            refine_on_desc: "설계 스펙 작성 후 멈춰서 생성 전에 검토·수정할 수 있습니다.",
            off_default: "끔",
            on: "켬",
            option_prefix: "옵션",
            error_retry: "오류 - 다시 시도",
            sec_scheme: "디자인 안",
            scheme_hint: "색상·타이포그래피·비주얼 스타일을 한 덩어리로 비교하세요. 아래에서 각 요소를 따로 바꿀 수도 있습니다.",
            scheme_kicker: "안",
            scheme_mixed: "직접 조합",
            scheme_mixed_desc: "아래 개별 컨트롤에서 고른 조합을 그대로 둡니다.",
            scheme_fine_tune: "요소별로 조정하기",
            scheme_fine_tune_note: "비주얼 스타일 · 색상 · 아이콘 · 폰트 · 크기",
            scheme_style_locked: "비주얼 스타일은 1단계에서 확정했습니다.",
            scheme_shared: "공통",
            scheme_axis_style: "스타일",
            scheme_axis_color: "색상",
            scheme_axis_type: "글꼴",
            template_rescan: "다시 검색",
            template_rescanning: "검색 중…",
            template_status_unindexed: "디스크에는 있지만 decks_index.json에 없음",
            template_status_index_only: "인덱스에는 있지만 폴더가 없음",
            template_status_empty: "폴더는 있지만 로스터 셸이 없음",
            template_status_other_ref: "{ref} 브랜치에 저장됨 — 현재 체크아웃에는 없음",
            template_note_unindexed: "사용 가능 — 인덱스 항목만 없어서 요약·기본값이 비어 있습니다.",
            template_note_unusable: "로스터 셸이 이 체크아웃에 들어오기 전에는 쓸 수 없습니다.",
            template_restore_label: "복구한 뒤 \"다시 검색\"을 누르세요:",
            template_notice: "저장된 덱 {n}개를 지금은 고를 수 없습니다 — 각 카드에 이유가 적혀 있습니다.",
            template_path_title: "또는 워크스페이스 경로를 직접 지정",
            template_path_hint: "덱 폴더, 프로젝트 워크스페이스, 그 안의 templates/ 폴더, 또는 라이브러리 덱 ID.",
            template_path_placeholder: "예: D:/decks/my_deck  ·  templates/decks/<id>",
            template_path_check: "경로 확인",
            template_path_checking: "확인 중…",
            template_path_ok: "{name} — 로스터 셸 {count}장",
            template_path_card: "경로",
            template_roster: "셸 {count}장",
            probe_err_empty: "경로를 먼저 입력하세요.",
            probe_err_not_found: "그 경로에 폴더가 없습니다.",
            probe_err_not_a_directory: "폴더가 아니라 파일입니다.",
            probe_err_no_roster: "그 폴더(또는 templates/ 폴더)에 로스터 셸 SVG가 없습니다.",
            probe_err_unknown: "경로를 읽을 수 없습니다.",
            btn_chat_handoff: "대화로 받기",
            handoff_note: "이 페이지에서 확정해도 되고, 언제든 번들을 대화로 넘겨도 됩니다.",
            handoff_title: "대화로 넘겼습니다",
            handoff_hint: "페이지를 닫았고 현재 선택은 초안으로 저장했습니다. 확정은 대화에서 이어가세요 — 아래 번들을 복사해 대화에서 고쳐도 됩니다.",
            handoff_bundle_label: "확인 번들 — 현재 선택 내용",
            handoff_copy: "복사",
            handoff_copied: "복사됨",
            stage_short_1: "방향",
            stage_short_2: "디자인 시스템",
            stage_short_3: "이미지·실행"
        },
        zh: {
            page_title: "确认设计方案",
            topbar_hint: "选择或自定义各项后点「确认」；页面会关闭，请回到聊天窗口。",
            stage_anchors: "第一阶段 · 方向确认",
            stage_design: "第二阶段 · 设计系统",
            stage_images: "第三阶段 · 图片与执行方式",
            loading: "加载中…",
            load_error: "无法加载推荐文件，需在启动前写入。",
            btn_confirm: "确认",
            btn_next: "下一步 →",
            deriving: "正在根据你的选择生成下游选项…",
            connection_lost: "确认页服务连接中断，正在重试；如果持续失败，请回到聊天窗口走聊天确认。",
            already_confirmed: "已确认过一次，重新提交会覆盖之前的选择。",
            confirmed_title: "✓ 已确认",
            confirmed_hint: "选择已保存，可关闭此页并回到聊天窗口。",
            lang_toggle_title: "切换语言",
            sec_canvas: "画布格式",
            sec_pages: "页数",
            sec_audience: "目标受众",
            sec_style: "风格目标",
            sec_template: "模板",
            template_locked_note: "已在 Step 3 安装 — 仅供参考，此处不可更改",
            sec_color: "色彩方案",
            sec_icons: "图标使用",
            sec_type: "字体方案",
            sec_images: "图片使用",
            sec_mode: "生成模式",
            sec_refine: "先精修设计规范",
            sub_mode: "叙事模式",
            sub_visual: "视觉风格",
            sub_template_adherence: "模板遵循方式",
            sub_divergence: "材料发散度（多大程度重塑，还是贴近源材料）",
            placeholder_divergence: "用你自己的话写，例如「严格贴着文档来」/「在源材料范围内自由重组并展开」。留空则按平衡处理。",
            custom: "自定义",
            custom_placeholder: "输入自定义内容…",
            recommended: "推荐",
            placeholder_audience: "这份演示文稿面向谁？",
            placeholder_pages: "如：12-15",
            hex_override: "自定义色值覆盖：",
            formula_policy: "公式渲染策略",
            image_ai_path: "生成配图来源",
            image_strategy: "生成图风格",
            image_strategy_empty: "还没有提供生成图风格候选。",
            image_strategy_rendering: "渲染风格",
            image_strategy_palette: "图像调色",
            image_strategy_visual: "视觉",
            image_strategy_color: "色彩",
            image_strategy_mood: "情绪",
            image_strategy_manual: "自定义",
            image_strategy_manual_desc: "手动选择渲染风格和图像调色，也可以使用自定义描述。",
            image_strategy_custom_prompt: "自定义提示要求",
            image_strategy_custom_placeholder: "描述生成图的具体方向、主体、构图、风格关键词或需要避免的内容。",
            image_strategy_reference_hint: "参考图只展示渲染风格 / 用色行为；最终 AI 图片颜色跟随上方色彩方案。",
            image_strategy_color_follow: "使用上方已选色彩方案；图像调色只控制用色比例和行为。",
            image_strategy_no_reference: "自定义选择没有参考图。",
            image_usage_notes: "图片补充要求",
            image_usage_notes_placeholder: "例如：优先真实洗手场景；不要卡通病菌；产品照片保持原样。",
            image_usage_required: "请至少选择一种图片使用方式。",
            image_usage_none_exclusive: "「不使用图片」不能和其它图片选项同时选择。",
            font_heading: "标题",
            font_body: "正文",
            font_body_size: "正文基准字号",
            font_body_size_hint: "所有字号按这个正文基准推导。",
            body_size_unit_relation: "SVG px 与 PPT pt 的换算：1px = 0.75pt。",
            body_size_pt_hint: "约 {pt} pt（按 1px = 0.75pt 换算；提交仍保存 px）。",
            role_size_pt_hint: "约 {pt} pt",
            body_size_hint_canvas: "当前画布建议 ~{lo}–{hi}px（随画布高度缩放）。",
            body_size_hint_purpose: "该交付目的推荐 {def}px（单一固定值，非区间）。",
            body_size_hint_oor: "（当前数值超出该画布的常用范围——请确认单位无误、是否合适。）",
            delivery_purpose: "交付目的",
            delivery_purpose_hint: "近读型可以小一点；投影型需要更大的字。",
            size_override: "逐角色字号覆盖：",
            size_override_hint: "修改正文基准大小时，各角色字号会按比例同步调整 — 你手动修改过的值也会保持其比例一起调整。",
            size_role_title: "标题",
            size_role_subtitle: "副标题",
            size_role_annotation: "注释",
            custom_typography: "自定义字体方案",
            custom_typography_placeholder: "输入字体方案，如：标题用楷体；正文用微软雅黑…",
            custom_color: "自定义配色",
            custom_color_placeholder: "用文字描述配色，如：深蓝主色、暖橙强调、白色背景——或直接粘贴 HEX 值…",
            role_background: "背景",
            role_secondary_bg: "次级背景",
            role_primary: "主色",
            role_accent: "强调",
            role_secondary_accent: "次强调",
            role_body_text: "正文文字",
            cjk: "中文",
            latin: "西文",
            sample_heading_cjk: "主题方案标题",
            sample_heading_latin: "Presentation Title",
            sample_body_cjk: "关键信息摘要",
            sample_body_latin: "Key message summary",
            style_preview_label: "整体形象（配色 + 字体 + 图标）",
            style_preview_body: "· 仅大致形象，非实际版式",
            no_icons: "无图标",
            preview_big_title: "大标题",
            preview_section_title: "章节标题",
            preview_latin_title: "Section Title",
            preview_body_intro: "正文内容用于判断基础字号、行距和颜色对比。",
            preview_latin_body: "Body text sample for checking Latin typography.",
            preview_point_1_title: "正文内容",
            preview_point_1_text: "这里展示普通段落的密度和阅读节奏。",
            preview_point_2_title: "要点说明",
            preview_point_2_text: "图标和文字放在一起，判断真实使用效果。",
            preview_point_3_title: "结论建议",
            preview_point_3_text: "组合效果需要在演示场景下保持清晰可读。",
            mode_continuous_desc: "一次性连续生成整份演示文稿。",
            mode_split_desc: "写完设计规范后停止，另开窗口继续生成页面。",
            refine_off_desc: "设计规范一次写完，流程自动继续。",
            refine_on_desc: "写完设计规范后停下供你审阅或修改，再开始生成。",
            off_default: "关",
            on: "开",
            option_prefix: "方案",
            error_retry: "出错，请重试",
            sec_scheme: "设计方案",
            scheme_hint: "把配色、字体和视觉风格当成一个方案来比较；下面仍可逐项调整。",
            scheme_kicker: "方案",
            scheme_mixed: "自由搭配",
            scheme_mixed_desc: "保留你在下面逐项控件里挑出的组合。",
            scheme_fine_tune: "逐项调整",
            scheme_fine_tune_note: "视觉风格 · 配色 · 图标 · 字体 · 字号",
            scheme_style_locked: "视觉风格已在第一阶段确认。",
            scheme_shared: "共用",
            scheme_axis_style: "风格",
            scheme_axis_color: "配色",
            scheme_axis_type: "字体",
            template_rescan: "重新扫描",
            template_rescanning: "扫描中…",
            template_status_unindexed: "磁盘上有，但 decks_index.json 里没有",
            template_status_index_only: "索引里有，但本地没有对应文件夹",
            template_status_empty: "文件夹存在，但没有骨架页",
            template_status_other_ref: "保存在分支 {ref}，当前检出里没有",
            template_note_unindexed: "可以使用 — 只是缺索引条目，所以没有摘要和默认值。",
            template_note_unusable: "骨架页进入当前检出之前无法使用。",
            template_restore_label: "恢复后再点「重新扫描」：",
            template_notice: "有 {n} 个已保存模板现在无法选择 — 每张卡片都写了原因。",
            template_path_title: "或直接填写工作区路径",
            template_path_hint: "模板文件夹、项目工作区、其中的 templates/ 文件夹，或模板库里的 deck ID。",
            template_path_placeholder: "如：D:/decks/my_deck  ·  templates/decks/<id>",
            template_path_check: "校验路径",
            template_path_checking: "校验中…",
            template_path_ok: "{name} — 骨架页 {count} 张",
            template_path_card: "路径",
            template_roster: "骨架页 {count} 张",
            probe_err_empty: "请先填写路径。",
            probe_err_not_found: "该路径下没有文件夹。",
            probe_err_not_a_directory: "这是文件，不是文件夹。",
            probe_err_no_roster: "该文件夹（或其 templates/ 文件夹）里没有骨架页 SVG。",
            probe_err_unknown: "无法读取该路径。",
            btn_chat_handoff: "交给聊天确认",
            handoff_note: "可以在本页确认，也可以随时把方案交给聊天窗口。",
            handoff_title: "已交给聊天窗口",
            handoff_hint: "页面已关闭，当前选择已存为草稿。请在聊天里完成确认 — 想改的话可以复制下面的方案文本。",
            handoff_bundle_label: "确认方案 — 你当前的选择",
            handoff_copy: "复制",
            handoff_copied: "已复制",
            stage_short_1: "方向确认",
            stage_short_2: "设计系统",
            stage_short_3: "图片与执行"
        }
    };

    var LANG = (function () {
        try {
            var stored = window.localStorage.getItem("ppt_lang");
            if (stored === "zh" || stored === "en" || stored === "ja" || stored === "ko") return stored;
        } catch (e) { /* ignore */ }
        var nav = (navigator.language || navigator.userLanguage || "en").toLowerCase();
        if (nav.indexOf("zh") === 0) return "zh";
        if (nav.indexOf("ja") === 0) return "ja";
        // Default language for this install: Korean (standing user preference).
        // An explicit dropdown pick still wins via localStorage; REC.lang applies
        // only when nothing is stored (soft default from the AI).
        return "ko";
    })();

    function t(key) {
        var dict = MESSAGES[LANG] || MESSAGES.en;
        return dict[key] != null ? dict[key] : key;
    }

    // Fallback stays LANG-relative: zh/en users never see Japanese labels,
    // ja pages fall back ja → en → zh, ko pages fall back ko → en → zh → ja.
    var LANG_FALLBACK = {
        zh: ["zh", "en", "ja", "ko"],
        en: ["en", "zh", "ja", "ko"],
        ja: ["ja", "en", "zh", "ko"],
        ko: ["ko", "en", "zh", "ja"]
    };
    var IMAGE_COMPARISON_LABELS = {
        rendering: {
            "vector-illustration": { zh: "矢量插画", en: "Vector illustration", ja: "ベクターイラスト", ko: "벡터 일러스트" },
            flat: { zh: "扁平插画", en: "Flat illustration", ja: "フラットイラスト", ko: "플랫 일러스트" },
            "3d-isometric": { zh: "3D 等距", en: "3D isometric", ja: "3Dアイソメトリック", ko: "3D 아이소메트릭" },
            "digital-dashboard": { zh: "数字仪表盘", en: "Digital dashboard", ja: "デジタルダッシュボード", ko: "디지털 대시보드" },
            "corporate-photo": { zh: "企业摄影", en: "Corporate photo", ja: "企業写真", ko: "기업 사진" },
            blueprint: { zh: "蓝图线稿", en: "Blueprint", ja: "ブループリント", ko: "블루프린트" },
            editorial: { zh: "编辑杂志", en: "Editorial", ja: "エディトリアル", ko: "에디토리얼" },
            "sketch-notes": { zh: "手绘笔记", en: "Sketch notes", ja: "スケッチノート", ko: "스케치 노트" },
            "ink-notes": { zh: "墨线笔记", en: "Ink notes", ja: "インクノート", ko: "잉크 노트" },
            chalkboard: { zh: "粉笔黑板", en: "Chalkboard", ja: "チョークボード", ko: "칠판" },
            watercolor: { zh: "水彩", en: "Watercolor", ja: "水彩", ko: "수채화" },
            "warm-scene": { zh: "暖调场景", en: "Warm scene", ja: "暖色シーン", ko: "따뜻한 장면" },
            "screen-print": { zh: "丝网印刷", en: "Screen print", ja: "スクリーンプリント", ko: "스크린 프린트" },
            "fantasy-animation": { zh: "幻想动画", en: "Fantasy animation", ja: "ファンタジーアニメ", ko: "판타지 애니메이션" },
            "pixel-art": { zh: "像素艺术", en: "Pixel art", ja: "ピクセルアート", ko: "픽셀 아트" },
            nature: { zh: "自然有机", en: "Nature", ja: "自然・オーガニック", ko: "자연·유기적" },
            "minimalist-swiss": { zh: "瑞士极简", en: "Minimalist Swiss", ja: "スイスミニマル", ko: "스위스 미니멀" },
            glassmorphism: { zh: "玻璃拟态", en: "Glassmorphism", ja: "グラスモーフィズム", ko: "글래스모피즘" },
            "vintage-poster": { zh: "复古海报", en: "Vintage poster", ja: "ヴィンテージポスター", ko: "빈티지 포스터" },
            "paper-cut": { zh: "剪纸拼贴", en: "Paper cut", ja: "ペーパーカット", ko: "페이퍼 컷" }
        },
        palette: {
            "cool-corporate": { zh: "冷静企业色", en: "Cool corporate", ja: "クール企業色", ko: "쿨 코퍼레이트" },
            "warm-earth": { zh: "暖土色", en: "Warm earth", ja: "ウォームアース", ko: "웜 어스" },
            "tech-neon": { zh: "科技霓虹", en: "Tech neon", ja: "テックネオン", ko: "테크 네온" },
            "editorial-classic": { zh: "经典编辑色", en: "Editorial classic", ja: "エディトリアルクラシック", ko: "에디토리얼 클래식" },
            macaron: { zh: "马卡龙", en: "Macaron", ja: "マカロン", ko: "마카롱" },
            "mono-ink": { zh: "单色墨线", en: "Mono ink", ja: "モノインク", ko: "모노 잉크" },
            "vivid-launch": { zh: "高饱和发布", en: "Vivid launch", ja: "ビビッドローンチ", ko: "비비드 런치" },
            "dark-cinematic": { zh: "暗色电影感", en: "Dark cinematic", ja: "ダークシネマティック", ko: "다크 시네마틱" },
            duotone: { zh: "双色调", en: "Duotone", ja: "デュオトーン", ko: "듀오톤" },
            "nature-organic": { zh: "自然有机色", en: "Nature organic", ja: "自然オーガニック色", ko: "내추럴 오가닉" },
            "jewel-tone": { zh: "宝石色", en: "Jewel tone", ja: "ジュエルトーン", ko: "주얼 톤" },
            "frost-ice": { zh: "霜冰浅色", en: "Frost ice", ja: "フロストアイス", ko: "프로스트 아이스" },
            "sunset-gradient": { zh: "日落渐变", en: "Sunset gradient", ja: "サンセットグラデーション", ko: "선셋 그라데이션" },
            "earthy-dusty": { zh: "尘土大地色", en: "Earthy dusty", ja: "ダスティアース", ko: "더스티 어스" }
        }
    };

    function localized(obj, base) {
        if (!obj) return "";
        var langKey = base + "_" + LANG;
        if (obj[langKey] != null) return obj[langKey];
        var order = LANG_FALLBACK[LANG] || LANG_FALLBACK.en;
        var i;
        if (obj[base] != null) {
            if (typeof obj[base] === "object") {
                for (i = 0; i < order.length; i++) {
                    if (obj[base][order[i]]) return obj[base][order[i]];
                }
                return "";
            }
            return obj[base];
        }
        for (i = 0; i < order.length; i++) {
            if (obj[base + "_" + order[i]]) return obj[base + "_" + order[i]];
        }
        return "";
    }

    function optionLabel(option) {
        return localized(option, "label") || String(option && option.id);
    }

    function optionDesc(option) {
        return localized(option, "desc");
    }

    function groupLabel(group) {
        return localized(group, "group");
    }

    function humanizeId(value) {
        return String(value || "")
            .replace(/[_-]+/g, " ")
            .replace(/\b[a-z]/g, function (match) { return match.toUpperCase(); });
    }

    function langMappedLabel(kind, id) {
        if (!id) return "";
        if (id === "custom") return t("custom");
        var entry = IMAGE_COMPARISON_LABELS[kind] && IMAGE_COMPARISON_LABELS[kind][id];
        if (!entry) return "";
        var order = LANG_FALLBACK[LANG] || LANG_FALLBACK.en;
        for (var i = 0; i < order.length; i += 1) {
            if (entry[order[i]]) return entry[order[i]];
        }
        return entry.en || "";
    }

    function comparisonValueLabel(kind, id) {
        return langMappedLabel(kind, id) || humanizeId(id);
    }

    function applyStaticTranslations() {
        document.documentElement.setAttribute("lang", LANG === "zh" ? "zh-CN" : (LANG === "ja" ? "ja" : (LANG === "ko" ? "ko" : "en")));
        document.querySelectorAll("[data-i18n]").forEach(function (node) {
            node.textContent = t(node.getAttribute("data-i18n"));
        });
    }

    var LANG_NAMES = { zh: "中文", en: "English", ja: "日本語", ko: "한국어" };

    function refreshLangToggle(toggleBtn) {
        // Custom dropdown (OS-independent): button shows the CURRENT language.
        var cur = document.getElementById("lang-current");
        if (cur) cur.textContent = LANG_NAMES[LANG] || LANG;
        toggleBtn.title = t("lang_toggle_title");
        document.querySelectorAll("#lang-menu li").forEach(function (li) {
            var selected = li.getAttribute("data-lang") === LANG;
            li.classList.toggle("selected", selected);
            li.setAttribute("aria-selected", selected ? "true" : "false");
        });
    }

    // ---- state -----------------------------------------------------------
    var CAT = null;     // catalogs.json — finite option universe
    var REC = null;     // recommendations.json — AI picks + candidates
    var ICON_PREVIEWS = {};  // /api/icon-previews — real SVG samples from templates/icons
    var AI_IMAGE_COMPARISON = {};  // /api/ai-image-comparison — reference preview options
    var STATE = {};
    // Stage-1 recommendation overlay driven by the selected deck card: while a
    // deck is picked, `recId()` answers from here first for the fields the deck
    // declares (canvas + index `defaults`), so the ★ badge and re-seeded values
    // follow the deck. Never carries a `template` key; never mutates
    // REC.recommend — clearing the overlay restores the Strategist's originals.
    var TEMPLATE_OVERLAY = {};
    // Deck discovery (/api/template_sources): decks another branch's index lists
    // that this checkout cannot offer. Fetched after the first render so the git
    // scan never delays page load.
    var TEMPLATE_SOURCES = { other_ref: [] };
    // Last successful /api/template_probe result (a user-typed workspace path),
    // plus the message shown under the input.
    var TEMPLATE_PROBE = null;
    var TEMPLATE_PROBE_MSG = null;
    var REC_ALIASES = {
        icons: {
            line: "tabler-outline",
            filled: "tabler-filled",
            monochrome: "chunk-filled"
        },
        image_usage: {
            search: "web"
        },
        image_ai_path: {
            default: "auto",
            builtin: "auto",
            "host-native": "auto",
            manual: "auto"
        }
    };

    // ---- DOM helpers -----------------------------------------------------
    function el(tag, cls, text) {
        var node = document.createElement(tag);
        if (cls) node.className = cls;
        if (text != null) node.textContent = text;
        return node;
    }

    function previewNode(kind, id) {
        var node = el("div", "option-preview option-preview-" + kind);
        node.setAttribute("aria-hidden", "true");
        if (kind === "visual_style") {
            appendVisualStyleImage(node, id);
            return node;
        }
        var markup = kind === "icons" ? iconStylePreview(id) : "";
        if (!markup) return null;
        node.innerHTML = markup;
        return node;
    }

    function visualStylePreviewSrc(id) {
        return "/static/style_previews/" + encodeURIComponent(id || "") + ".svg";
    }

    function appendVisualStyleImage(parent, id) {
        var img = document.createElement("img");
        img.alt = "";
        img.loading = "lazy";
        img.src = visualStylePreviewSrc(id);
        img.onerror = function () {
            parent.innerHTML = visualStylePreview(id);
        };
        parent.appendChild(img);
    }

    function escapeHtml(value) {
        return String(value == null ? "" : value)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;");
    }

    function visualStylePreview(id) {
        var label = escapeHtml(humanizeId(id) || t("sub_visual"));
        var fallback = escapeHtml(t("error_retry"));
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720">' +
            '<rect width="1280" height="720" fill="#F8FAFC"/>' +
            '<path d="M0 160H1280M0 360H1280M0 560H1280M220 0V720M640 0V720M1060 0V720" stroke="#E2E8F0" stroke-width="2"/>' +
            '<rect x="116" y="96" width="1048" height="528" rx="28" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="3"/>' +
            '<rect x="164" y="148" width="360" height="34" rx="17" fill="#111827"/>' +
            '<rect x="164" y="228" width="520" height="20" rx="10" fill="#CBD5E1"/>' +
            '<rect x="164" y="274" width="440" height="20" rx="10" fill="#E2E8F0"/>' +
            '<rect x="760" y="188" width="292" height="236" rx="22" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="3"/>' +
            '<path d="M808 378L874 308L942 348L1012 258" fill="none" stroke="#2563EB" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>' +
            '<circle cx="1012" cy="258" r="22" fill="#0F172A"/>' +
            '<rect x="164" y="464" width="220" height="24" rx="12" fill="#94A3B8"/>' +
            '<text x="164" y="548" fill="#475569" font-family="Arial, sans-serif" font-size="34">' + label + '</text>' +
            '<text x="164" y="594" fill="#94A3B8" font-family="Arial, sans-serif" font-size="24">' + fallback + '</text>' +
            '</svg>';
    }

    function iconStylePreview(id) {
        var common = 'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 100"';
        var samples = ICON_PREVIEWS[id] || [];
        if (samples.length) {
            var sample = samples[0] || {};
            return '<div class="real-icon-preview real-icon-preview-' + escapeHtml(id) + '">' +
                '<div class="real-icon-sample"><div class="real-icon-mark">' +
                (sample.svg || "") +
                '</div><span class="real-icon-label">' + escapeHtml(sample.name || "") + '</span></div>' +
                '</div>';
        }
        if (id === "emoji") return '<svg ' + common + '><rect width="160" height="100" rx="10" fill="#FFF7ED"/><text x="80" y="60" text-anchor="middle" font-size="34">📊</text></svg>';
        if (id === "none") return '<svg ' + common + '><rect width="160" height="100" rx="10" fill="#FFFFFF"/><rect x="22" y="20" width="116" height="9" rx="4.5" fill="#111827"/><rect x="22" y="42" width="90" height="6" rx="3" fill="#CBD5E1"/><rect x="22" y="56" width="104" height="6" rx="3" fill="#CBD5E1"/><rect x="22" y="70" width="70" height="6" rx="3" fill="#CBD5E1"/><path d="M118 42l24 24M142 42l-24 24" stroke="#94A3B8" stroke-width="3" stroke-linecap="round"/></svg>';
        return "";
    }

    function comparisonImageUrl(kind, id) {
        var value = String(id || "").trim();
        if (!value || value === "custom") return "";
        if (!/^[A-Za-z0-9_.-]+$/.test(value)) return "";
        var item = comparisonItem(kind, value);
        var filename = (item && item.filename) || (value + ".jpg");
        return "/ai-image-comparison/" + kind + "/" + encodeURIComponent(filename);
    }

    function appendImageStrategyPreviews(card, candidate) {
        if (candidate.rendering === "custom" || candidate.palette === "custom") return;
        var previews = [
            [t("image_strategy_rendering"), comparisonImageUrl("rendering", candidate.rendering)],
            [t("image_strategy_palette"), comparisonImageUrl("palette", candidate.palette)]
        ].filter(function (item) { return item[1]; });
        if (!previews.length) return;
        var row = el("div", "image-strategy-previews");
        previews.forEach(function (item) {
            var frame = el("div", "image-strategy-preview");
            var img = document.createElement("img");
            img.alt = item[0];
            img.loading = "lazy";
            img.src = item[1];
            img.onerror = function () {
                frame.remove();
                if (!row.childElementCount) row.remove();
            };
            frame.appendChild(img);
            frame.appendChild(el("span", "image-strategy-preview-label", item[0]));
            row.appendChild(frame);
        });
        card.appendChild(row);
        return row;
    }

    function comparisonItems(kind) {
        return (AI_IMAGE_COMPARISON && AI_IMAGE_COMPARISON[kind]) || [];
    }

    function comparisonItem(kind, id) {
        var items = comparisonItems(kind);
        for (var i = 0; i < items.length; i += 1) {
            if (items[i] && items[i].id === id) return items[i];
        }
        return null;
    }

    function comparisonLabel(item, kind) {
        return item ? (comparisonValueLabel(kind, item.id) || item.label || item.id || "") : "";
    }

    function firstComparisonId(kind, fallback) {
        var items = comparisonItems(kind);
        if (fallback === "custom") return fallback;
        if (fallback && comparisonItem(kind, fallback)) return fallback;
        return items.length ? items[0].id : (fallback || "");
    }

    function comparisonSelect(kind, value) {
        var select = el("select", "text-input image-strategy-select");
        comparisonItems(kind).forEach(function (item) {
            var option = document.createElement("option");
            option.value = item.id;
            option.textContent = comparisonLabel(item, kind);
            select.appendChild(option);
        });
        var customOption = document.createElement("option");
        customOption.value = "custom";
        customOption.textContent = t("custom");
        select.appendChild(customOption);
        select.value = firstComparisonId(kind, value);
        return select;
    }

    function imageStrategyColorSummary(candidate) {
        var behavior = localized(candidate || {}, "color");
        return t("image_strategy_color_follow") + (behavior ? " " + behavior : "");
    }

    // Section numbers run 1..N within the stage currently rendered; the counter is
    // reset at the top of renderForStage. The legacy `num` arg is ignored so each
    // stage numbers its own sections cleanly (stage 2 is not a continuation of 1).
    var _secCounter = 0;
    // Sections nested inside the scheme "adjust each part" drawer are not steps
    // of their own, so they render without consuming a step number.
    var _secNumbering = true;
    function section(num, titleKey, noteText) {
        var sec = el("div", "section");
        var head = el("div", "section-head");
        if (_secNumbering) {
            _secCounter += 1;
            head.appendChild(el("span", "section-num", String(_secCounter)));
        }
        head.appendChild(el("span", "section-title", t(titleKey)));
        if (noteText) head.appendChild(el("span", "section-note", noteText));
        sec.appendChild(head);
        return sec;
    }

    function setSectionNote(sec, text) {
        var head = sec.querySelector(".section-head");
        var note = head.querySelector(".section-note");
        if (!note) {
            note = el("span", "section-note");
            head.appendChild(note);
        }
        note.textContent = text;
    }

    function normalizeRecId(field, value) {
        if (Array.isArray(value)) return normalizeRecId(field, value[0]);
        if (value == null || value === "") return value;
        var aliases = REC_ALIASES[field] || {};
        return aliases[value] || value;
    }

    function normalizeRecIds(field, value) {
        if (Array.isArray(value)) {
            return value.map(function (item) { return normalizeRecId(field, item); })
                .filter(function (item, idx, arr) { return item && arr.indexOf(item) === idx; });
        }
        var normalized = normalizeRecId(field, value);
        return normalized ? [normalized] : [];
    }

    function legacyRecId(field) {
        if (!REC) return null;
        if (field === "canvas") return REC.canvas && REC.canvas.value;
        if (field === "visual_style") return REC.visual_style || (REC.style && REC.style.value);
        if (field === "icons") return REC.icons && REC.icons.value;
        if (field === "image_usage") return REC.images && REC.images.value;
        if (field === "image_ai_path") return REC.image_ai_path || (REC.images && REC.images.ai_path);
        if (field === "formula_policy") return REC.typography && REC.typography.formula_policy && REC.typography.formula_policy.value;
        if (field === "generation_mode") return REC.generation_mode && REC.generation_mode.value;
        return REC[field] && REC[field].value;
    }

    function recId(field) {
        if (Object.prototype.hasOwnProperty.call(TEMPLATE_OVERLAY, field)) {
            return normalizeRecId(field, TEMPLATE_OVERLAY[field]);
        }
        var value = (REC && REC.recommend && REC.recommend[field]) || legacyRecId(field);
        return normalizeRecId(field, value || null);
    }

    function recValue(field) {
        return (REC && REC.recommend && REC.recommend[field]) || legacyRecId(field);
    }

    function hasTemplateAdherence() {
        if (!REC) return false;
        if (typeof REC._template_adherence_enabled === "boolean") {
            return REC._template_adherence_enabled;
        }
        if (REC.recommend && REC.recommend.template_adherence != null) return true;
        return REC.template_adherence != null;
    }
    // Guaranteed recommendation: the AI's pick, or the first catalog option as a
    // fallback so an enumerable field ALWAYS shows a badged recommendation.
    function recOrFirst(field, list) {
        var r = recId(field);
        if (r != null && r !== "") return r;
        return firstId(list);
    }
    // Render an enumerable field: ALL options from the catalog, recommended one
    // badged, current selection from STATE, plus a trailing Custom box.
    // `list` is either a flat array of {id,label,desc,dim,viewbox} or a grouped array
    // of {group, items:[...]}.
    function enumField(parent, list, recommendedId, getVal, setVal, opts2) {
        list = list || [];
        opts2 = opts2 || {};
        var grouped = list.length && list[0] && list[0].items;
        var flat = grouped ? list.reduce(function (a, g) { return a.concat(g.items || []); }, []) : list;
        var ids = flat.map(function (o) { return o.id; });
        // Optional personality spectrum: instead of a single ★ recommendation,
        // the AI marks a few catalog ids (safe / shifted / bold) each with a
        // temperament tag + a real-world analogy note. Replaces the single badge.
        var spectrum = (opts2.spectrum && opts2.spectrum.length) ? opts2.spectrum : null;
        var specById = {};
        if (spectrum) spectrum.forEach(function (s) {
            if (s && s.id) specById[s.id] = { tag: localized(s, "tag"), note: localized(s, "note") };
        });
        var allowCustom = opts2.allowCustom === true;  // only for fields not fully enumerable
        var customSentinel = opts2.customSentinel || "";
        var customInvalidValues = opts2.customInvalidValues || [];
        var cur = getVal();
        var isCustom = cur != null && cur !== "" && ids.indexOf(cur) === -1;
        if (!allowCustom && isCustom) {
            // closed field with an out-of-catalog value → snap to recommended/first
            cur = ids.indexOf(recommendedId) >= 0 ? recommendedId : ids[0];
            setVal(cur);
            isCustom = false;
        }

        var allChips = [];
        var customInput = el("input", "text-input custom-input");
        if (opts2.inputClass) customInput.classList.add(opts2.inputClass);
        customInput.type = "text";
        customInput.placeholder = opts2.placeholder || t("custom_placeholder");
        customInput.style.display = "none";

        function deselect() { allChips.forEach(function (c) { c.classList.remove("selected"); }); }
        function makeChip(o) {
            var label = optionLabel(o);
            var desc = optionDesc(o);
            var spec = specById[o.id];
            var chip = el("div", "chip");
            var preview = previewNode(opts2.preview, o.id);
            if (preview) {
                chip.classList.add("chip-with-preview");
                chip.classList.add("chip-preview-" + opts2.preview);
                chip.appendChild(preview);
            }
            var copy = el("div", "chip-copy");
            if (o.viewbox) {
                label = label + (o.dim ? " · " + o.dim : "");
            } else {
                if (o.dim) label += " · " + o.dim;
                if (desc) label += (LANG === "zh" || LANG === "ja" ? "：" : " — ") + desc;
                if (spec && spec.note) label += " · " + spec.note;
            }
            copy.appendChild(el("span", "chip-text", label));
            if (spec) {
                // spectrum pick: badge shows its temperament tag, not the generic ★
                chip.classList.add("recommended");
                copy.appendChild(el("span", "rec-badge", "★ " + (spec.tag || t("recommended"))));
            } else if (!spectrum && o.id === recommendedId) {
                chip.classList.add("recommended");
                copy.appendChild(el("span", "rec-badge", "★ " + t("recommended")));
            }
            chip.appendChild(copy);
            if (!isCustom && o.id === cur) chip.classList.add("selected");
            chip.addEventListener("click", function () {
                deselect();
                chip.classList.add("selected");
                customInput.style.display = "none";
                setVal(o.id);
            });
            allChips.push(chip);
            return chip;
        }

        if (grouped) {
            list.forEach(function (g) {
                if (groupLabel(g)) parent.appendChild(el("div", "group-label", groupLabel(g)));
                var row = el("div", "chips");
                (g.items || []).forEach(function (o) { row.appendChild(makeChip(o)); });
                parent.appendChild(row);
            });
            if (allowCustom) {
                var lastRow = el("div", "chips");
                lastRow.appendChild(buildCustomChip());
                parent.appendChild(lastRow);
            }
        } else {
            var wrap = el("div", "chips");
            flat.forEach(function (o) { wrap.appendChild(makeChip(o)); });
            if (allowCustom) wrap.appendChild(buildCustomChip());
            parent.appendChild(wrap);
        }
        if (allowCustom) parent.appendChild(customInput);

        function buildCustomChip() {
            var customChip = el("div", "chip", t("custom"));
            if (recommendedId && ids.indexOf(recommendedId) === -1) {
                customChip.classList.add("recommended");
                customChip.appendChild(el("span", "rec-badge", "★ " + t("recommended")));
            }
            if (isCustom) {
                customChip.classList.add("selected");
                customInput.style.display = "block";
                customInput.value = customInvalidValues.indexOf(cur) >= 0 ? "" : cur;
            }
            customChip.addEventListener("click", function () {
                deselect();
                customChip.classList.add("selected");
                customInput.style.display = "block";
                customInput.focus();
                setVal(customInput.value || customSentinel);
            });
            allChips.push(customChip);
            return customChip;
        }
        customInput.addEventListener("input", function () { setVal(customInput.value || customSentinel); });
    }

    function textField(parent, getVal, setVal, placeholderKey, numeric) {
        var input = el("input", numeric ? "num-input" : "text-input");
        input.type = "text";
        input.value = getVal() || "";
        input.placeholder = t(placeholderKey);
        input.addEventListener("input", function () { setVal(input.value); });
        parent.appendChild(input);
    }

    function normPalette(c) {
        function read(src, keys) {
            if (!src) return undefined;
            for (var i = 0; i < keys.length; i += 1) {
                if (src[keys[i]] != null) return src[keys[i]];
            }
            return undefined;
        }
        function collect(src) {
            return {
                background: read(src, ["background", "bg"]),
                secondary_bg: read(src, ["secondary_bg", "secondary_background", "card_bg", "card_background"]),
                primary: read(src, ["primary"]),
                accent: read(src, ["accent"]),
                secondary_accent: read(src, ["secondary_accent", "secondary"]),
                body_text: read(src, ["body_text", "text"])
            };
        }
        if (c && c.palette) {
            return collect(c.palette);
        }
        if (!c) return {};
        return collect(c);
    }

    function normTypography(c) {
        c = c || {};
        if (c.heading && typeof c.heading === "object" && c.body && typeof c.body === "object") {
            return Object.assign({}, c, {
                body_size: typographyBodySize(c),
                heading: Object.assign({}, c.heading, {
                    sample_cjk: c.heading.sample_cjk || c.sample_heading || "",
                    sample_latin: c.heading.sample_latin || c.sample_heading_latin || ""
                }),
                body: Object.assign({}, c.body, {
                    sample_cjk: c.body.sample_cjk || c.sample_body || "",
                    sample_latin: c.body.sample_latin || c.sample_body_latin || ""
                })
            });
        }
        return {
            name: c.name || "",
            note: c.note || "",
            custom: c.custom || "",
            body_size: typographyBodySize(c),
            heading: {
                cjk: c.heading || "",
                latin: c.heading_latin || "",
                css: c.heading_css || "",
                sample_cjk: c.sample_heading || "",
                sample_latin: c.sample_heading_latin || ""
            },
            body: {
                cjk: c.body || "",
                latin: c.body_latin || "",
                css: c.body_css || "",
                sample_cjk: c.sample_body || "",
                sample_latin: c.sample_body_latin || ""
            }
        };
    }

    function typographyBodySize(c) {
        c = c || {};
        var value = c.body_size || c.body_baseline || c.body_px ||
            (c.sizes && c.sizes.body) ||
            (c.size && c.size.body) ||
            (c.body && typeof c.body === "object" && (c.body.size || c.body.font_size));
        return value == null ? "" : String(value).replace(/px$/i, "");
    }

    function imageStrategySpec() {
        return (REC && REC.image_strategy) ||
            (REC && REC.images && REC.images.strategy) ||
            (REC && REC.images && REC.images.ai_strategy) ||
            {};
    }

    function imageStrategyCandidates() {
        var spec = imageStrategySpec();
        return spec.candidates || spec.options || [];
    }

    function imageStrategyRecommendationCandidates() {
        return imageStrategyCandidates().filter(function (candidate) {
            return candidate && candidate.rendering !== "custom" && candidate.palette !== "custom";
        }).slice(0, 3);
    }

    function usesCustomImagePlanValue(value) {
        var ids = (CAT.image_usage || []).map(function (item) { return item.id; });
        if (Array.isArray(value)) return false;
        return value && ids.indexOf(value) === -1;
    }

    function customImagePlanHasAiSignal() {
        return imageStrategyRecommendationCandidates().length > 0 || !!recId("image_ai_path");
    }

    function needsGeneratedImagesForUsage(value) {
        if (Array.isArray(value)) return value.indexOf("ai") >= 0;
        return value === "ai" || (usesCustomImagePlanValue(value) && customImagePlanHasAiSignal());
    }

    function selectedImageUsageIds(value) {
        var validIds = (CAT.image_usage || []).map(function (item) { return item.id; });
        return normalizeRecIds("image_usage", value).filter(function (id) {
            return validIds.indexOf(id) >= 0;
        });
    }

    function imageUsageNotesRecommendation(rawUsage) {
        var notes = (REC && REC.image_notes && REC.image_notes.value) ||
            (REC && REC.image_notes) ||
            (REC && REC.images && REC.images.notes) ||
            "";
        if (!notes && usesCustomImagePlanValue(rawUsage)) notes = rawUsage;
        return typeof notes === "string" ? notes : "";
    }

    function defaultImageUsageId() {
        return firstId(CAT.image_usage);
    }

    function imageStrategySelectedIndex() {
        var spec = imageStrategySpec();
        var idx = spec.selected || 0;
        return Math.min(idx, Math.max(imageStrategyRecommendationCandidates().length - 1, 0));
    }

    // ---- section renderers ----------------------------------------------
    function renderCanvas(host) {
        var sec = section(1, "sec_canvas");
        enumField(sec, CAT.canvas, recOrFirst("canvas", CAT.canvas),
            function () { return STATE.canvas; },
            function (v) {
                STATE.canvas = v;
                if (!STATE.typography) STATE.typography = { name: "", heading: {}, body: {} };
                // Canvas changes dimensions only — never silently rewrite font sizes
                // the user can see / edit. The size hint re-renders with the new
                // canvas; a default body is filled only when none is set yet.
                if (!STATE.typography.body_size) {
                    STATE.typography.body_size = defaultBodySizeForCanvas(v, STATE.delivery_purpose);
                }
                renderAll();
            }, { allowCustom: true });
        host.appendChild(sec);
    }

    function renderPages(host) {
        var sec = section(2, "sec_pages");
        textField(sec, function () { return STATE.page_count; },
            function (v) { STATE.page_count = v; }, "placeholder_pages", true);
        host.appendChild(sec);
    }

    function renderAudience(host) {
        var sec = section(3, "sec_audience");
        textField(sec, function () { return STATE.audience; },
            function (v) { STATE.audience = v; }, "placeholder_audience", false);
        // Material divergence — a distinct, free-text sub-question inside §c, shown
        // right under the audience box: the user states in their own words how
        // closely to follow the source vs. how freely to reshape it. Free prose, not
        // fixed options; no page-count coupling, no source-signal recommendation.
        var subDiv = el("div", "subfield");
        subDiv.appendChild(el("div", "subfield-label", t("sub_divergence")));
        textField(subDiv, function () { return STATE.content_divergence; },
            function (v) { STATE.content_divergence = v; }, "placeholder_divergence", false);
        sec.appendChild(subDiv);
        // Delivery purpose (PPT only) lives in the §c key-information confirmation,
        // beside audience — it is part of "who / how this deck is consumed". It is a
        // Stage-1 anchor: its value sets the body size (one fixed value per purpose), page
        // density, and the re-derived Stage-2 page-count recommendation. Non-PPT
        // canvases scale the body by canvas height instead, so the axis does not apply.
        if (isPptCanvas(STATE.canvas)) {
            var purposeField = el("div", "subfield");
            purposeField.appendChild(el("div", "subfield-label", t("delivery_purpose")));
            enumField(purposeField, CAT.delivery_purpose,
                recOrFirst("delivery_purpose", CAT.delivery_purpose),
                function () { return STATE.delivery_purpose; },
                function (v) { STATE.delivery_purpose = v; });
            sec.appendChild(purposeField);
        }
        host.appendChild(sec);
    }

    // ---- Stage-1 template card (decks-only selector / locked info) --------
    function templateFieldState() {
        return (REC && REC._template_field) || { mode: "selector" };
    }

    function templateCatalog() {
        return (CAT && CAT.templates) || [];
    }

    function freeDesignPreview() {
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720">' +
            '<rect width="1280" height="720" fill="#FFFFFF"/>' +
            '<rect x="96" y="96" width="1088" height="528" rx="24" fill="none" stroke="#CBD5E1" stroke-width="4" stroke-dasharray="18 14"/>' +
            '<rect x="180" y="200" width="420" height="40" rx="20" fill="#E2E8F0"/>' +
            '<rect x="180" y="290" width="620" height="22" rx="11" fill="#EEF2F7"/>' +
            '<rect x="180" y="336" width="540" height="22" rx="11" fill="#EEF2F7"/>' +
            '<circle cx="1000" cy="420" r="90" fill="#F1F5F9"/>' +
            '</svg>';
    }

    function templatePreviewNode(entry) {
        var node = el("div", "option-preview option-preview-template");
        node.setAttribute("aria-hidden", "true");
        if (!entry || entry.id === "free") {
            node.innerHTML = freeDesignPreview();
            return node;
        }
        // A deck whose shells are not in this checkout (or a workspace outside
        // the deck library) has nothing to render: show a neutral placeholder
        // rather than a free-design preview that would misrepresent it.
        if (entry.available === false || entry.status === "path") {
            node.className = "template-placeholder-preview";
            node.textContent = entry.status === "path" ? "🗂" : "⌧";
            return node;
        }
        var img = document.createElement("img");
        img.alt = "";
        img.loading = "lazy";
        img.src = "/api/template_preview/" + encodeURIComponent(entry.id) +
            "?lang=" + encodeURIComponent(LANG);
        img.onerror = function () { node.innerHTML = freeDesignPreview(); };
        node.appendChild(img);
        return node;
    }

    // ---- deck discovery (why a saved deck is not in the list) -------------
    function otherRefRecords() {
        return (TEMPLATE_SOURCES && TEMPLATE_SOURCES.other_ref) || [];
    }

    function otherRefRecord(id) {
        var list = otherRefRecords();
        for (var i = 0; i < list.length; i += 1) {
            if (list[i] && list[i].id === id) return list[i];
        }
        return null;
    }

    // Cards the catalog itself cannot carry: decks only another branch's index
    // knows about, plus the workspace the user validated by path.
    function templateDiscoveryEntries() {
        var out = otherRefRecords().filter(function (rec) { return !rec.in_checkout; });
        if (TEMPLATE_PROBE && TEMPLATE_PROBE.ok) {
            out = out.concat([{
                id: TEMPLATE_PROBE.template_value,
                label: TEMPLATE_PROBE.name || TEMPLATE_PROBE.template_value,
                desc: TEMPLATE_PROBE.display_path || TEMPLATE_PROBE.path,
                page_count: TEMPLATE_PROBE.roster_count,
                status: "path",
                available: true,
                roster_count: TEMPLATE_PROBE.roster_count,
                source_path: TEMPLATE_PROBE.display_path || TEMPLATE_PROBE.path,
                probe: TEMPLATE_PROBE
            }]);
        }
        return out;
    }

    function templateStatusText(entry) {
        var status = entry && entry.status;
        if (!status || status === "indexed") return "";
        if (status === "other-ref") {
            return t("template_status_other_ref").replace("{ref}", entry.source_ref || "?");
        }
        if (status === "unindexed") return t("template_status_unindexed");
        if (status === "index-only") return t("template_status_index_only");
        if (status === "empty") return t("template_status_empty");
        if (status === "path") return t("template_path_card");
        return String(status);
    }

    // What the picked template records beyond its id, so the AI knows where the
    // workspace actually lives (result.json.template_source).
    function templateSourceFor(entry) {
        if (!entry || entry.id === "free") return null;
        if (entry.status === "path" && entry.probe) {
            return {
                kind: "path",
                path: entry.probe.path,
                name: entry.probe.name || "",
                roster_count: entry.probe.roster_count || 0
            };
        }
        if (entry.status === "unindexed") {
            return {
                kind: "unindexed",
                path: entry.source_path || "",
                note: t("template_status_unindexed"),
                roster_count: entry.roster_count || 0
            };
        }
        return null;
    }

    function adherenceVisible() {
        if (templateFieldState().mode === "locked") return hasTemplateAdherence();
        return !!(STATE.template && STATE.template !== "free");
    }

    function templateEntry(id) {
        var found = null;
        templateCatalog().forEach(function (entry) { if (entry.id === id) found = entry; });
        if (!found) {
            templateDiscoveryEntries().forEach(function (entry) {
                if (entry.id === id) found = entry;
            });
        }
        return found;
    }

    // The Stage-1 defaults a deck card carries: canvas from `canvas_format`
    // plus the index `defaults` block (mode / visual_style / delivery_purpose /
    // template_adherence — whitelisted server-side). null for free / unknown.
    function templateDefaults(id) {
        if (!id || id === "free") return null;
        var entry = templateEntry(id);
        if (!entry) return null;
        var out = {};
        if (entry.canvas_format) out.canvas = entry.canvas_format;
        var d = entry.defaults || {};
        Object.keys(d).forEach(function (k) { if (d[k]) out[k] = d[k]; });
        return out;
    }

    // Picking a deck re-defaults the Stage-1 anchors it declares: STATE is
    // overwritten and the ★ badge follows via the recId overlay. Fields the
    // deck does not declare stay untouched; switching back to "free" re-seeds
    // every previously overlaid field from the Strategist's original
    // recommendation. The user can still edit any field afterwards — the
    // cascade only fires on a template change.
    function applyTemplateDefaults(id) {
        var prev = Object.keys(TEMPLATE_OVERLAY);
        var next = templateDefaults(id) || {};
        TEMPLATE_OVERLAY = next;  // replaced before restore so recId() answers fresh
        prev.forEach(function (field) {
            if (Object.prototype.hasOwnProperty.call(next, field)) return;
            if (field === "canvas") STATE.canvas = pick("canvas", CAT.canvas);
            else if (field === "mode") STATE.mode = pick("mode", CAT.modes);
            else if (field === "visual_style") STATE.visual_style = pick("visual_style", CAT.visual_styles);
            else if (field === "delivery_purpose") STATE.delivery_purpose = recId("delivery_purpose") || "balanced";
            else if (field === "template_adherence" && adherenceVisible()) {
                STATE.template_adherence = pick("template_adherence", CAT.template_adherence);
            }
        });
        Object.keys(next).forEach(function (field) {
            STATE[field] = normalizeRecId(field, next[field]);
        });
        if (next.canvas) {
            if (!STATE.typography) STATE.typography = { name: "", heading: {}, body: {} };
            // Same guard as the canvas setter: fill a default body only when
            // none is set yet — never silently rewrite a visible font size.
            if (!STATE.typography.body_size) {
                STATE.typography.body_size = defaultBodySizeForCanvas(STATE.canvas, STATE.delivery_purpose);
            }
        }
    }

    function setTemplateSelection(id, entry) {
        STATE.template = id;
        var source = templateSourceFor(entry);
        if (source) STATE.template_source = source;
        else delete STATE.template_source;
        applyTemplateDefaults(id);
        if (id && id !== "free") {
            if (!STATE.template_adherence) {
                STATE.template_adherence = recOrFirst("template_adherence", CAT.template_adherence);
            }
        } else {
            delete STATE.template_adherence;
        }
        renderAll();
    }

    // One template card. `entry.available === false` means the page found the
    // deck but cannot hand it to the pipeline: the card stays, carrying the
    // reason and (when known) the branch holding its files — the old behavior
    // was to drop it from the list without a word.
    function templateCardNode(entry, recommended) {
        var usable = entry.available !== false;
        var flagged = entry.status && entry.status !== "indexed" && entry.id !== "free";
        var card = el("div", "template-card");
        if (flagged) card.classList.add("template-card-flagged");
        if (!usable) card.classList.add("template-card-unavailable");
        card.appendChild(templatePreviewNode(entry));
        var copy = el("div", "template-card-copy");
        var nameRow = el("div", "template-card-name", optionLabel(entry));
        if (entry.primary_color) {
            var dot = el("span", "template-color-dot");
            dot.style.background = entry.primary_color;
            nameRow.appendChild(dot);
        }
        copy.appendChild(nameRow);
        var meta = [];
        if (entry.canvas_format) meta.push(entry.canvas_format);
        if (entry.page_count) meta.push(entry.page_count + "p");
        if (entry.status === "path" && entry.roster_count) {
            meta = [t("template_roster").replace("{count}", entry.roster_count)];
        }
        if (meta.length) copy.appendChild(el("div", "template-card-meta", meta.join(" · ")));
        var desc = optionDesc(entry) || entry.desc || "";
        if (desc) copy.appendChild(el("div", "template-card-desc", desc));
        var statusText = templateStatusText(entry);
        if (statusText) copy.appendChild(el("span", "template-status", statusText));
        // A local deck the index knows but whose shells are missing here: name
        // the branch that still has them.
        var record = usable ? null : otherRefRecord(entry.id);
        if (record && entry.status !== "other-ref") {
            copy.appendChild(el("span", "template-status",
                t("template_status_other_ref").replace("{ref}", record.source_ref || "?")));
        }
        if (flagged && entry.status !== "path") {
            copy.appendChild(el("div", "template-status-note",
                usable ? t("template_note_unindexed") : t("template_note_unusable")));
        }
        var hint = (record && record.restore_hint) || entry.restore_hint;
        if (!usable && hint) {
            copy.appendChild(el("div", "template-status-note", t("template_restore_label")));
            copy.appendChild(el("div", "template-restore", hint));
        }
        // The badge rides even on an unusable card: when the AI recommended a
        // deck this checkout cannot offer, saying so is the point.
        if (entry.id === recommended) {
            card.classList.add("recommended");
            copy.appendChild(el("span", "rec-badge", "★ " + t("recommended")));
        }
        card.appendChild(copy);
        if (usable) {
            if ((STATE.template || "free") === entry.id) card.classList.add("selected");
            card.addEventListener("click", function () { setTemplateSelection(entry.id, entry); });
        } else {
            card.setAttribute("aria-disabled", "true");
        }
        return card;
    }

    // Type / paste a workspace path when the library list cannot reach it
    // (another machine, an export folder, a deck not restored yet).
    function templatePathEntryNode() {
        var wrap = el("div", "template-path-entry");
        wrap.appendChild(el("div", "subfield-label", t("template_path_title")));
        wrap.appendChild(el("div", "toggle-desc", t("template_path_hint")));
        var row = el("div", "template-path-row");
        var input = el("input", "text-input");
        input.type = "text";
        input.placeholder = t("template_path_placeholder");
        input.value = (TEMPLATE_PROBE && (TEMPLATE_PROBE.display_path || TEMPLATE_PROBE.path)) || "";
        var btn = el("button", "btn-secondary", t("template_path_check"));
        btn.type = "button";
        var status = el("div", "template-path-status");
        function paintStatus() {
            status.className = "template-path-status";
            if (!TEMPLATE_PROBE_MSG) { status.textContent = ""; return; }
            status.classList.add(TEMPLATE_PROBE_MSG.ok ? "ok" : "bad");
            status.textContent = TEMPLATE_PROBE_MSG.text;
        }
        function probe() {
            var value = input.value || "";
            btn.disabled = true;
            btn.textContent = t("template_path_checking");
            fetch("/api/template_probe", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ path: value })
            }).then(function (r) { return r.json(); }).then(function (data) {
                if (data && data.ok) {
                    TEMPLATE_PROBE = data;
                    TEMPLATE_PROBE_MSG = {
                        ok: true,
                        text: t("template_path_ok")
                            .replace("{name}", data.name || data.template_value)
                            .replace("{count}", data.roster_count || 0)
                    };
                    setTemplateSelection(data.template_value, {
                        id: data.template_value, status: "path", available: true, probe: data
                    });
                    return;
                }
                TEMPLATE_PROBE = null;
                var reason = (data && data.reason) || "unknown";
                TEMPLATE_PROBE_MSG = { ok: false, text: t("probe_err_" + reason.replace(/-/g, "_")) };
                btn.disabled = false;
                btn.textContent = t("template_path_check");
                paintStatus();
            }).catch(function () {
                TEMPLATE_PROBE = null;
                TEMPLATE_PROBE_MSG = { ok: false, text: t("probe_err_unknown") };
                btn.disabled = false;
                btn.textContent = t("template_path_check");
                paintStatus();
            });
        }
        btn.addEventListener("click", probe);
        input.addEventListener("keydown", function (e) {
            if (e.key === "Enter") { e.preventDefault(); probe(); }
        });
        row.appendChild(input);
        row.appendChild(btn);
        wrap.appendChild(row);
        wrap.appendChild(status);
        paintStatus();
        return wrap;
    }

    function renderTemplate(host) {
        var field = templateFieldState();
        var sec = section(0, "sec_template");
        if (field.mode === "locked") {
            var lockedCard = el("div", "template-card template-card-locked selected");
            var lockedCopy = el("div", "template-card-copy");
            lockedCopy.appendChild(el("div", "template-card-name", field.name || field.kind || ""));
            lockedCopy.appendChild(el("div", "template-card-desc", t("template_locked_note")));
            lockedCard.appendChild(lockedCopy);
            sec.appendChild(lockedCard);
        } else {
            var rescan = el("button", "btn-secondary", t("template_rescan"));
            rescan.type = "button";
            rescan.addEventListener("click", function () {
                rescan.disabled = true;
                rescan.textContent = t("template_rescanning");
                reloadTemplateSources().then(function () { renderAll(); });
            });
            var actions = el("div", "section-actions");
            actions.appendChild(rescan);
            sec.querySelector(".section-head").appendChild(actions);

            var entries = templateCatalog().concat(templateDiscoveryEntries());
            var blocked = entries.filter(function (e) { return e.available === false; });
            if (blocked.length) {
                var notice = el("div", "template-notice");
                notice.appendChild(el("span", "template-notice-icon", "!"));
                notice.appendChild(el("span", null,
                    t("template_notice").replace("{n}", blocked.length)));
                sec.appendChild(notice);
            }
            var row = el("div", "template-cards");
            var recommended = recOrFirst("template", templateCatalog());
            entries.forEach(function (entry) {
                row.appendChild(templateCardNode(entry, recommended));
            });
            sec.appendChild(row);
            sec.appendChild(templatePathEntryNode());
        }
        if (adherenceVisible()) {
            var adherenceField = el("div", "subfield");
            adherenceField.appendChild(el("div", "subfield-label", t("sub_template_adherence")));
            enumField(adherenceField, CAT.template_adherence,
                recOrFirst("template_adherence", CAT.template_adherence),
                function () { return STATE.template_adherence; },
                function (v) { STATE.template_adherence = v; });
            sec.appendChild(adherenceField);
        }
        host.appendChild(sec);
    }

    // Staged flow, Stage 1: mode + visual style are both direction anchors and
    // are confirmed together, before any design-system candidate exists.
    function renderStyle(host) {
        var sec = section(4, "sec_style");
        sec.appendChild(el("div", "subfield-label", t("sub_mode")));
        enumField(sec, CAT.modes, recOrFirst("mode", CAT.modes),
            function () { return STATE.mode; }, function (v) { STATE.mode = v; }, { allowCustom: true });
        var sub2 = el("div", "subfield");
        sub2.appendChild(el("div", "subfield-label", t("sub_visual")));
        enumField(sub2, CAT.visual_styles, recOrFirst("visual_style", CAT.visual_styles),
            function () { return STATE.visual_style; }, function (v) { STATE.visual_style = v; refreshDirectionPreview(); },
            { allowCustom: true, spectrum: REC && REC.visual_style_spectrum });
        sec.appendChild(sub2);
        host.appendChild(sec);
    }

    // Single-pass: the narrative mode is structure, not style, so it keeps its
    // own section while visual style joins the scheme comparison below.
    // Rendering policy for formulas. It used to ride as a subfield of the
    // typography section; that section now lives inside the scheme drawer, so
    // the policy gets its own visible section instead of being buried.
    function renderFormulaPolicy(host) {
        var sec = section(0, "formula_policy");
        enumField(sec, CAT.formula_policy, recOrFirst("formula_policy", CAT.formula_policy),
            function () { return STATE.formula_policy; }, function (v) { STATE.formula_policy = v; });
        host.appendChild(sec);
    }

    function renderNarrativeMode(host) {
        var sec = section(0, "sub_mode");
        enumField(sec, CAT.modes, recOrFirst("mode", CAT.modes),
            function () { return STATE.mode; }, function (v) { STATE.mode = v; }, { allowCustom: true });
        host.appendChild(sec);
    }

    function renderVisualStyle(host) {
        var sec = section(0, "sub_visual");
        enumField(sec, CAT.visual_styles, recOrFirst("visual_style", CAT.visual_styles),
            function () { return STATE.visual_style; },
            function (v) {
                STATE.visual_style = v;
                refreshDirectionPreview();
                refreshSchemeSelection();
            },
            { allowCustom: true, spectrum: REC && REC.visual_style_spectrum });
        host.appendChild(sec);
    }

    // ---- design scheme cards --------------------------------------------
    // The Strategist authors >=3 color candidates, >=3 typography candidates and
    // a >=3-entry `visual_style_spectrum`. Index i of each is one coherent
    // proposal, so scheme i zips them and a single click sets all three axes.
    // The scheme view owns no schema field: everything it writes is the same
    // `visual_style` / `color` / `typography` the per-field controls write, and
    // those controls stay available in the drawer under the cards.
    function visualStyleSpectrum() {
        var list = (REC && REC.visual_style_spectrum) || [];
        return list.filter(function (s) { return s && s.id; });
    }

    function schemeStyleAxisActive() {
        // Staged flow: visual_style is confirmed in Stage 1, before the design
        // system is derived — there it is context, not an axis of the scheme.
        return STAGE === "all" && visualStyleSpectrum().length > 0;
    }

    function colorCandidates() { return (REC && REC.color && REC.color.candidates) || []; }
    function typographyCandidates() { return (REC && REC.typography && REC.typography.candidates) || []; }

    // arr[i], or arr[0] marked `shared` when a field carries a single
    // hard-locked candidate (install-local font lock, template skin) that every
    // scheme reuses — an honest shortfall, not a silent pairing.
    function candidateAt(arr, i) {
        if (arr[i]) return { value: arr[i], shared: false };
        if (arr.length === 1) return { value: arr[0], shared: true };
        return null;
    }

    function schemeList() {
        var cc = colorCandidates();
        var tc = typographyCandidates();
        var sp = schemeStyleAxisActive() ? visualStyleSpectrum() : [];
        var count = Math.max(cc.length, tc.length, sp.length);
        var out = [];
        for (var i = 0; i < count; i += 1) {
            var typo = candidateAt(tc, i);
            out.push({
                index: i,
                color: candidateAt(cc, i),
                typography: typo && { value: normTypography(typo.value), shared: typo.shared },
                style: candidateAt(sp, i)
            });
        }
        return out;
    }

    function recommendedSchemeIndex() {
        var idx = (REC && REC.color && REC.color.selected) ||
            (REC && REC.typography && REC.typography.selected) || 0;
        return Number(idx) || 0;
    }

    function schemeName(scheme) {
        var name = scheme.color ? localized(scheme.color.value, "name") : "";
        if (!name && scheme.typography) name = localized(scheme.typography.value, "name");
        return name || (t("option_prefix") + " " + (scheme.index + 1));
    }

    function applyScheme(scheme) {
        if (scheme.style) {
            STATE.visual_style = normalizeRecId("visual_style", scheme.style.value.id);
        }
        if (scheme.color) {
            var c = scheme.color.value || {};
            STATE.color = { name: c.name || "", palette: Object.assign({}, normPalette(c)) };
        }
        if (scheme.typography) {
            var typ = scheme.typography.value || {};
            var prev = STATE.typography || {};
            STATE.typography = {
                name: typ.name || "",
                heading: typ.heading || {},
                body: typ.body || {},
                body_size: typ.body_size || prev.body_size || "",
                sizes: Object.assign({}, typ.sizes || {})
            };
            SIZE_RATIO_MEM = {};   // re-anchor role ratios to this scheme's sizes
            if (!STATE.typography.body_size) {
                STATE.typography.body_size =
                    defaultBodySizeForCanvas(STATE.canvas, STATE.delivery_purpose);
            }
        }
        renderAll();
    }

    // A scheme is "selected" only while every axis it carries still holds that
    // proposal's value — a per-role HEX edit or a different font drops back to
    // the Custom-mix card, so the page never claims a scheme the user has left.
    function schemeMatches(scheme) {
        if (scheme.style && STATE.visual_style !== scheme.style.value.id) return false;
        if (scheme.color) {
            var c = scheme.color.value || {};
            if (!STATE.color || (STATE.color.name || "") !== (c.name || "")) return false;
            var pal = normPalette(c);
            var cur = STATE.color.palette || {};
            for (var i = 0; i < PALETTE_ROLES.length; i += 1) {
                var role = PALETTE_ROLES[i];
                if ((normHex(cur[role]) || "") !== (normHex(pal[role]) || "")) return false;
            }
        }
        if (scheme.typography) {
            var typ = scheme.typography.value || {};
            if (!STATE.typography || (STATE.typography.name || "") !== (typ.name || "")) return false;
        }
        return true;
    }

    // Mini slide impression: real sample copy in this scheme's own fonts and
    // colors, so the three axes are judged together rather than as swatch rows.
    function schemePreviewNode(pal, typ) {
        var head = (typ && typ.heading) || {};
        var body = (typ && typ.body) || {};
        var bg = hexOr(pal.background, "#ffffff");
        var pri = hexOr(pal.primary, "#1a3a6b");
        var acc = hexOr(pal.accent, pri);
        var sacc = hexOr(pal.secondary_accent, acc);
        var sbg = hexOr(pal.secondary_bg, bg);
        var txt = hexOr(pal.body_text, "#1d2430");
        var box = el("div", "scheme-preview");
        box.style.background = bg;
        var title = el("div", "scheme-preview-title", t("preview_big_title"));
        title.style.color = pri;
        var headStack = previewFontStack(head.cjk, head.css);
        if (headStack) title.style.fontFamily = headStack;
        box.appendChild(title);
        var rule = el("div", "scheme-preview-rule");
        rule.style.background = acc;
        box.appendChild(rule);
        var copy = el("div", "scheme-preview-body", t("preview_point_1_text"));
        copy.style.color = txt;
        var bodyStack = previewFontStack(body.cjk, body.css);
        if (bodyStack) copy.style.fontFamily = bodyStack;
        box.appendChild(copy);
        var row = el("div", "scheme-preview-row");
        var icon = el("div", "scheme-preview-icon");
        icon.style.color = pri;
        icon.innerHTML = stylePreviewIconSamples(STATE.icons, 1)[0] || "";
        row.appendChild(icon);
        var chip = el("div", "scheme-preview-chip");
        chip.style.background = sbg;
        chip.style.color = txt;
        var dot = el("span", "scheme-preview-dot");
        dot.style.background = sacc;
        chip.appendChild(dot);
        chip.appendChild(el("span", null, t("role_secondary_bg")));
        row.appendChild(chip);
        box.appendChild(row);
        return box;
    }

    function schemeSwatchesNode(pal) {
        var strip = el("div", "scheme-swatches");
        PALETTE_ROLES.forEach(function (role) {
            if (!pal[role]) return;
            var sw = el("div", "scheme-swatch");
            sw.style.background = pal[role];
            sw.title = t("role_" + role) + " " + pal[role];
            strip.appendChild(sw);
        });
        return strip;
    }

    // Joins the descriptive fragments of one axis, dropping blanks and any
    // fragment that merely repeats an earlier one (a spectrum tag is often the
    // same words as the catalog label).
    function dedupeParts(parts) {
        var seen = {};
        var kept = [];
        parts.forEach(function (part) {
            var text = (part || "").toString().trim();
            if (!text) return;
            var key = text.toLowerCase();
            if (seen[key]) return;
            seen[key] = true;
            kept.push(text);
        });
        return kept.join(" · ");
    }

    function schemeAxisRow(parent, labelKey, text, shared) {
        if (!text) return;
        var row = el("div", "scheme-axis");
        row.appendChild(el("span", "scheme-axis-key", t(labelKey)));
        row.appendChild(el("span", "scheme-axis-val",
            text + (shared ? " · " + t("scheme_shared") : "")));
        parent.appendChild(row);
    }

    function schemeCardNode(scheme) {
        var card = el("div", "scheme-card");
        var pal = scheme.color
            ? normPalette(scheme.color.value)
            : ((STATE.color && STATE.color.palette) || {});
        var typ = scheme.typography ? scheme.typography.value : (STATE.typography || {});
        var head = el("div", "scheme-card-head");
        head.appendChild(el("span", "scheme-kicker", t("scheme_kicker")));
        head.appendChild(el("span", "scheme-name", schemeName(scheme)));
        if (scheme.index === recommendedSchemeIndex()) {
            head.appendChild(el("span", "rec-badge", "★ " + t("recommended")));
        }
        card.appendChild(head);
        card.appendChild(schemePreviewNode(pal, typ));
        if (scheme.style) {
            var thumb = el("div", "scheme-style-thumb");
            appendVisualStyleImage(thumb, scheme.style.value.id);
            card.appendChild(thumb);
        }
        card.appendChild(schemeSwatchesNode(pal));
        var axes = el("div", "scheme-axes");
        if (scheme.style) {
            var styleOpt = findCatalogOption(CAT.visual_styles, scheme.style.value.id);
            schemeAxisRow(axes, "scheme_axis_style", dedupeParts([
                styleOpt ? optionLabel(styleOpt) : scheme.style.value.id,
                localized(scheme.style.value, "tag"),
                localized(scheme.style.value, "note")
            ]), scheme.style.shared);
        }
        if (scheme.color) {
            schemeAxisRow(axes, "scheme_axis_color",
                localized(scheme.color.value, "name") || scheme.color.value.name || "",
                scheme.color.shared);
        }
        if (scheme.typography) {
            var tv = scheme.typography.value;
            schemeAxisRow(axes, "scheme_axis_type", dedupeParts([
                localized(tv, "name") || tv.name,
                (tv.heading || {}).cjk,
                (tv.body || {}).cjk
            ]), scheme.typography.shared);
        }
        card.appendChild(axes);
        card.addEventListener("click", function () { applyScheme(scheme); });
        return card;
    }

    function schemeMixedCardNode(drawer) {
        var card = el("div", "scheme-card scheme-card-mixed");
        var head = el("div", "scheme-card-head");
        head.appendChild(el("span", "scheme-kicker", t("scheme_kicker")));
        head.appendChild(el("span", "scheme-name", t("scheme_mixed")));
        card.appendChild(head);
        var box = el("div", "scheme-preview");
        box.appendChild(el("div", "scheme-mixed-desc", t("scheme_mixed_desc")));
        card.appendChild(box);
        card.appendChild(schemeSwatchesNode((STATE.color && STATE.color.palette) || {}));
        card.addEventListener("click", function () {
            drawer.open = true;
            drawer.scrollIntoView({ block: "nearest" });
        });
        return card;
    }

    function renderSchemes(host) {
        var sec = section(0, "sec_scheme", t("scheme_hint"));
        var schemes = schemeList();
        var grid = el("div", "scheme-grid");
        var cards = [];
        var drawer = el("details", "fine-tune");
        schemes.forEach(function (scheme) {
            var card = schemeCardNode(scheme);
            cards.push({ card: card, scheme: scheme });
            grid.appendChild(card);
        });
        var mixedCard = schemeMixedCardNode(drawer);
        grid.appendChild(mixedCard);
        sec.appendChild(grid);
        if (STAGE !== "all") {
            sec.appendChild(el("div", "toggle-desc", t("scheme_style_locked")));
        }
        var summary = el("summary");
        summary.appendChild(el("span", null, t("scheme_fine_tune")));
        summary.appendChild(el("span", "fine-tune-note", t("scheme_fine_tune_note")));
        drawer.appendChild(summary);
        var body = el("div", "fine-tune-body");
        drawer.appendChild(body);
        var prevNumbering = _secNumbering;
        _secNumbering = false;
        if (STAGE === "all") renderVisualStyle(body);
        renderColor(body);
        renderIcons(body);
        renderTypography(body);
        _secNumbering = prevNumbering;
        sec.appendChild(drawer);
        host.appendChild(sec);

        refreshSchemeSelection = function () {
            var matched = false;
            cards.forEach(function (item) {
                var on = schemeMatches(item.scheme);
                if (on) matched = true;
                item.card.classList.toggle("selected", on);
            });
            mixedCard.classList.toggle("selected", !matched);
        };
        refreshSchemeSelection();
        // Already off every proposal (reopen, edited palette): put the controls
        // that produced the current combination in reach straight away.
        if (mixedCard.classList.contains("selected")) drawer.open = true;
    }

    var PALETTE_ROLES = [
        "background",
        "secondary_bg",
        "primary",
        "accent",
        "secondary_accent",
        "body_text"
    ];

    function normHex(val) {
        var v = (val || "").trim();
        if (!/^#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$/.test(v)) return null;
        return v.charAt(0) === "#" ? v : "#" + v;
    }
    function hexOr(val, fallback) {
        return normHex(val) || fallback;
    }
    // Replaced when the combined color+typography preview mounts; the color and
    // typography sections call it after every change so the preview stays live.
    var refreshStylePreview = function () {};
    // Replaced when the Stage-1 visual-style preview mounts.
    var refreshDirectionPreview = function () {};
    // Replaced when the scheme cards mount; the per-field controls call it so a
    // manual edit drops the highlight to the Custom-mix card without a re-render.
    var refreshSchemeSelection = function () {};
    // Replaced when the Stage-3 generated-image preview mounts.
    var refreshImageStrategyPreview = function () {};
    // Replaced when the typography section mounts; the canvas section calls it so
    // the body-size hint tracks the chosen canvas height.
    var refreshBodySizeHint = function () {};
    // Replaced when the typography section mounts; body-size / delivery changes
    // call it so the per-role size overrides the user hasn't pinned re-derive.
    var refreshSizeInputs = function () {};

    // Per-role size slots the user can edit directly (parallel to color roles).
    // Defaults derive from `body` via mid-band ramp ratios (strategist.md §g);
    // values are px (the system's only unit).
    var SIZE_ROLES = ["title", "subtitle", "annotation"];
    var SIZE_RATIO = { title: 1.75, subtitle: 1.35, annotation: 0.78 };
    // Each role's exact ratio-to-body, seeded from the ramp or the user's own
    // edit (recorded before snapping). Editing body_size recomputes every role
    // from these invariants — drift-free, unlike chaining new/old multipliers
    // across keystrokes. Module-level so re-renders preserve edited ratios.
    var SIZE_RATIO_MEM = {};
    function deriveSize(role, bodyVal, ratio) {
        if (ratio == null) ratio = SIZE_RATIO[role] || 1;
        var raw = (bodyVal || 0) * ratio;
        // All px. On PPT, snap the recommended role size to a clean even number so
        // the user sees conventional sizes (body 24 → title 42, subtitle 32), not
        // ratio leftovers. Non-PPT keeps a plain integer — large px, snapping moot.
        var snapped = isPptCanvas(STATE.canvas) ? Math.round(raw / 2) * 2 : Math.round(raw);
        return Math.min(200, Math.max(6, snapped));   // role inputs' own min/max
    }
    // Body value the ratio memory anchors to: the current body_size when valid,
    // else the same canvas/purpose default refreshSizeInputs falls back to.
    function bodyAnchor() {
        var v = parseFloat(STATE.typography && STATE.typography.body_size);
        if (isFinite(v) && v > 0) return v;
        return defaultBodySizeForCanvas(STATE.canvas, STATE.delivery_purpose);
    }

    // Canvas height (viewBox user units) parsed from a catalog `dim` like
    // "1242×1660" or from a custom canvas string containing WxH; null if unknown.
    function canvasHeight(canvasVal) {
        var dim = null;
        (CAT.canvas || []).forEach(function (o) { if (o.id === canvasVal) dim = o.dim; });
        var m = String(dim || canvasVal || "").match(/(\d{2,5})\s*[×xX*]\s*(\d{2,5})/);
        return m ? parseInt(m[2], 10) : null;
    }

    function bodySizeRatioBand(canvasVal) {
        var dim = null;
        (CAT.canvas || []).forEach(function (o) { if (o.id === canvasVal) dim = o.dim; });
        var raw = String(dim || canvasVal || "");
        var id = String(canvasVal || "").toLowerCase();
        var isPpt = id === "ppt169" || id === "ppt43" ||
            /1280\s*[×xX*]\s*720/.test(raw) ||
            /1024\s*[×xX*]\s*768/.test(raw);
        return isPpt ? { lo: 0.031, hi: 0.047 } : { lo: 0.025, hi: 0.033 };
    }

    // PPT canvases (16:9 / 4:3) take the fixed per-delivery-purpose body px;
    // social / print canvases scale the body px by canvas height instead.
    function isPptCanvas(canvasVal) {
        var dim = null;
        (CAT.canvas || []).forEach(function (o) { if (o.id === canvasVal) dim = o.dim; });
        var raw = String(dim || canvasVal || "");
        var id = String(canvasVal || "").toLowerCase();
        return id === "ppt169" || id === "ppt43" ||
            /1280\s*[×xX*]\s*720/.test(raw) ||
            /1024\s*[×xX*]\s*768/.test(raw);
    }

    // Body baseline in **px** per delivery purpose (see strategist.md §g). The
    // system is px-only — these are the SVG/execution px values, recalibrated for
    // the 1280×720 PPT canvas. No pt layer, no conversion. `def` is the fixed
    // recommendation; lo/hi are a sanity envelope for the out-of-range flag only.
    function deliveryBodyPx(purposeId) {
        if (purposeId === "text") return { lo: 18, hi: 21, def: 20 };
        if (purposeId === "presentation") return { lo: 28, hi: 32, def: 32 };
        return { lo: 22, hi: 25, def: 24 }; // balanced — the default
    }

    function defaultBodySizeForCanvas(canvasVal, purposeId) {
        if (isPptCanvas(canvasVal)) return deliveryBodyPx(purposeId).def;
        var h = canvasHeight(canvasVal);
        if (!h) return 40;
        var band = bodySizeRatioBand(canvasVal);
        return Math.round(h * (band.lo + band.hi) / 2);
    }

    function roundSize(value) {
        return Math.round(value * 100) / 100;
    }

    function formatPtFromPx(value) {
        var px = parseFloat(value);
        if (!isFinite(px)) return "";
        var pt = Math.round(px * 0.75 * 10) / 10;
        return pt % 1 === 0 ? String(Math.round(pt)) : String(pt);
    }

    function normalizeTypographyForSubmit(payload) {
        if (!payload.typography || typeof payload.typography !== "object") return;
        var typ = payload.typography;
        var body = parseFloat(typ.body_size);
        if (!isFinite(body)) {
            // Cleared / invalid body field — fall back so role sizes never submit
            // against an empty anchor.
            body = defaultBodySizeForCanvas(payload.canvas, payload.delivery_purpose);
        }
        // px is the only unit — round and submit as-is. No pt conversion, no
        // body_size_pt / sizes_pt provenance (the system never carries pt).
        typ.body_size = roundSize(body);
        typ.body_size_unit = "px";
        if (typ.sizes && typeof typ.sizes === "object") {
            Object.keys(typ.sizes).forEach(function (role) {
                var raw = parseFloat(typ.sizes[role]);
                if (isFinite(raw)) typ.sizes[role] = roundSize(raw);
            });
        }
        // delivery_purpose is PPT-only; drop it on non-PPT canvases where it has
        // no meaning and was never shown.
        if (!isPptCanvas(payload.canvas)) delete payload.delivery_purpose;
    }

    function renderColor(host) {
        var cands = (REC.color && REC.color.candidates) || [];
        var sec = section(5, "sec_color");
        var grid = el("div", "color-grid");
        var hexInputs = {};
        var hexSwatches = {};
        var cardSwatchRefs = [];   // idx -> {role: swatchEl}, for live override feedback
        var selectedIdx = -1;

        function paintSwatch(elem, val) {
            var n = normHex(val);
            elem.style.background = n || "transparent";
            elem.classList.toggle("hex-swatch-empty", !n);
        }
        function applyHexInputs(pal) {
            PALETTE_ROLES.forEach(function (role) {
                if (hexInputs[role]) hexInputs[role].value = pal[role] || "";
                if (hexSwatches[role]) paintSwatch(hexSwatches[role], pal[role]);
            });
        }
        var customInput = el("textarea", "text-input custom-color-input");
        customInput.rows = 2;
        customInput.placeholder = t("custom_color_placeholder");
        customInput.style.display = "none";

        function selectCard(idx) {
            var c = cands[idx] || {};
            selectedIdx = idx;
            STATE.color = { name: c.name || "", palette: Object.assign({}, normPalette(c)) };
            grid.querySelectorAll(".color-card").forEach(function (card, i) { card.classList.toggle("selected", i === idx); });
            customInput.style.display = "none";
            applyHexInputs(STATE.color.palette);
            refreshStylePreview();
        }

        function selectCustomColor() {
            selectedIdx = -1;
            STATE.color = { name: "custom", custom: customInput.value || "", palette: {} };
            grid.querySelectorAll(".color-card").forEach(function (card) { card.classList.remove("selected"); });
            customCard.classList.add("selected");
            customInput.style.display = "block";
            customInput.focus();
            refreshStylePreview();
        }

        cands.forEach(function (c, idx) {
            var pal = normPalette(c);
            var refs = {};
            var card = el("div", "color-card");
            var sw = el("div", "swatches");
            PALETTE_ROLES.forEach(function (role) {
                if (!pal[role]) return;
                var col = el("div", "swatch-col");
                var s = el("div", "swatch"); s.style.background = pal[role];
                refs[role] = s;
                col.appendChild(s); col.appendChild(el("div", "swatch-role", t("role_" + role)));
                sw.appendChild(col);
            });
            cardSwatchRefs[idx] = refs;
            card.appendChild(sw);
            card.appendChild(el("div", "color-name", localized(c, "name") || (t("option_prefix") + " " + (idx + 1))));
            if (localized(c, "note")) card.appendChild(el("div", "color-note", localized(c, "note")));
            card.addEventListener("click", function () { selectCard(idx); });
            grid.appendChild(card);
        });
        var customCard = el("div", "color-card color-card-custom");
        customCard.appendChild(el("div", "color-name", t("custom_color")));
        customCard.addEventListener("click", selectCustomColor);
        grid.appendChild(customCard);
        sec.appendChild(grid);
        customInput.addEventListener("input", function () {
            if (!STATE.color || STATE.color.name !== "custom") selectCustomColor();
            STATE.color.custom = customInput.value;
            refreshStylePreview();
        });
        sec.appendChild(customInput);

        var override = el("div", "hex-override");
        override.appendChild(el("div", "subfield-label", t("hex_override")));
        var row = el("div", "hex-row");
        PALETTE_ROLES.forEach(function (role) {
            var wrap = el("div", "hex-cell");
            wrap.appendChild(el("div", "hex-cell-label", t("role_" + role)));
            var line = el("div", "hex-input-line");
            var sw = el("div", "hex-swatch hex-swatch-empty");
            var inp = document.createElement("input");
            inp.type = "text"; inp.placeholder = "#";
            inp.addEventListener("input", function () {
                if (!STATE.color) STATE.color = { name: "custom", palette: {} };
                if (!STATE.color.palette) STATE.color.palette = {};
                STATE.color.palette[role] = inp.value;
                paintSwatch(sw, inp.value);
                // Reflect a valid override straight onto the selected card so the
                // user sees the change in context, not just in the input row.
                var n = normHex(inp.value);
                if (n && selectedIdx >= 0 && cardSwatchRefs[selectedIdx] && cardSwatchRefs[selectedIdx][role]) {
                    cardSwatchRefs[selectedIdx][role].style.background = n;
                }
                refreshStylePreview();
            });
            hexInputs[role] = inp; hexSwatches[role] = sw;
            line.appendChild(sw); line.appendChild(inp);
            wrap.appendChild(line); row.appendChild(wrap);
        });
        override.appendChild(row);
        sec.appendChild(override);
        host.appendChild(sec);

        var selIdx = -1;
        if (STATE.color && STATE.color.name && STATE.color.name !== "custom") {
            cands.forEach(function (c, i) { if (c.name === STATE.color.name) selIdx = i; });
        }
        if (STATE.color && STATE.color.name === "custom") {
            customInput.value = STATE.color.custom || "";
            selectCustomColor();
        } else if (selIdx >= 0) {
            selectCard(selIdx);
        } else {
            applyHexInputs((STATE.color && STATE.color.palette) || {});
        }
    }

    function renderIcons(host) {
        var sec = section(6, "sec_icons");
        enumField(sec, CAT.icons, recOrFirst("icons", CAT.icons),
            function () { return STATE.icons; }, function (v) { STATE.icons = v; refreshStylePreview(); },
            { allowCustom: true });
        host.appendChild(sec);
    }

    function previewFontStack(primary, fallback) {
        if (!primary) return fallback || "";
        if (!fallback) return primary;
        return primary + ", " + fallback;
    }

    function sampleText(role, script) {
        if (role === "heading") return t(script === "latin" ? "preview_latin_title" : "preview_big_title");
        return t(script === "latin" ? "preview_latin_body" : "preview_body_intro");
    }

    function fontSample(box, slot, css, role) {
        var line = el("div", "font-sample-line");
        var cjk = el("span", "fs-cjk", sampleText(role, "cjk"));
        var lat = el("span", "fs-latin", sampleText(role, "latin"));
        var cjkStack = previewFontStack(slot.cjk, css);
        var latinStack = previewFontStack(slot.latin, css);
        if (cjkStack) cjk.style.fontFamily = cjkStack;
        if (latinStack) lat.style.fontFamily = latinStack;
        if (cjkStack) cjk.title = cjkStack;
        if (latinStack) lat.title = latinStack;
        line.appendChild(cjk); line.appendChild(lat); box.appendChild(line);
    }

    function renderTypography(host) {
        var f = REC.typography || {};
        var cands = f.candidates || [];
        var sec = section(7, "sec_type");
        var grid = el("div", "font-grid");
        var customInput = el("textarea", "text-input custom-typography-input");
        customInput.rows = 2;
        customInput.placeholder = t("custom_typography_placeholder");
        customInput.style.display = "none";

        function selectFont(idx, preserveSizing) {
            var c = normTypography(cands[idx] || {});
            var prev = STATE.typography || {};
            STATE.typography = {
                name: c.name || "",
                heading: c.heading || {},
                body: c.body || {},
                body_size: (preserveSizing && prev.body_size) ? prev.body_size : (c.body_size || prev.body_size || ""),
                sizes: (preserveSizing && prev.sizes) ? Object.assign({}, prev.sizes) : Object.assign({}, c.sizes || {})
            };
            if (!preserveSizing) SIZE_RATIO_MEM = {};   // re-anchor ratios to the new candidate's sizes
            if (sizeInput) sizeInput.value = STATE.typography.body_size || "";
            customInput.style.display = "none";
            grid.querySelectorAll(".font-card").forEach(function (card, i) { card.classList.toggle("selected", i === idx); });
            refreshSizeInputs();   // fill/anchor roles with no value yet and reflect current values
            refreshStylePreview();
        }

        function selectCustomTypography() {
            var prev = STATE.typography || {};
            STATE.typography = {
                name: "custom",
                custom: customInput.value || "",
                heading: {},
                body: {},
                body_size: prev.body_size || "",
                sizes: Object.assign({}, prev.sizes || {})   // switching font family must not drop sizes
            };
            grid.querySelectorAll(".font-card").forEach(function (card) { card.classList.remove("selected"); });
            customCard.classList.add("selected");
            customInput.style.display = "block";
            customInput.focus();
            refreshSizeInputs();
            refreshStylePreview();
        }

        cands.forEach(function (c, idx) {
            c = normTypography(c);
            var head = c.heading || {}, body = c.body || {};
            var card = el("div", "font-card");
            var top = el("div", "font-card-head");
            top.appendChild(el("span", "font-card-name", localized(c, "name") || (t("option_prefix") + " " + (idx + 1))));
            var meta = t("font_heading") + " " + t("cjk") + ":" + (head.cjk || "—") + " / " + t("latin") + ":" + (head.latin || "—")
                + "  ·  " + t("font_body") + " " + t("cjk") + ":" + (body.cjk || "—") + " / " + t("latin") + ":" + (body.latin || "—");
            if (c.body_size) meta += "  ·  " + t("font_body_size") + ":" + c.body_size + "px";
            top.appendChild(el("span", "font-card-meta", meta));
            card.appendChild(top);
            var hbox = el("div", "font-sample-heading-box"); fontSample(hbox, head, head.css, "heading"); card.appendChild(hbox);
            var bbox = el("div", "font-sample-body-box"); fontSample(bbox, body, body.css, "body"); card.appendChild(bbox);
            if (localized(c, "note")) card.appendChild(el("div", "color-note", localized(c, "note")));
            card.addEventListener("click", function () { selectFont(idx); });
            grid.appendChild(card);
        });
        var customCard = el("div", "font-card font-card-custom");
        customCard.appendChild(el("div", "font-card-name", t("custom_typography")));
        customCard.addEventListener("click", selectCustomTypography);
        grid.appendChild(customCard);
        sec.appendChild(grid);
        customInput.addEventListener("input", function () {
            if (!STATE.typography || STATE.typography.name !== "custom") selectCustomTypography();
            STATE.typography.custom = customInput.value;
            refreshStylePreview();
        });
        sec.appendChild(customInput);

        var sizeField = el("div", "subfield");
        sizeField.appendChild(el("div", "subfield-label", t("font_body_size")));
        sizeField.appendChild(el("div", "toggle-desc body-size-relation", t("body_size_unit_relation")));
        var sizeRow = el("div", "font-size-row");
        var sizeInput = el("input", "num-input font-size-input");
        sizeInput.type = "number";
        sizeInput.min = "8";
        sizeInput.max = "96";
        sizeInput.step = "1";
        sizeInput.value = (STATE.typography && STATE.typography.body_size) || "";
        sizeInput.placeholder = isPptCanvas(STATE.canvas) ? "16 / 20 / 24" : "40 / 48";
        sizeInput.addEventListener("input", function () {
            if (!STATE.typography) STATE.typography = { name: "", heading: {}, body: {} };
            STATE.typography.body_size = sizeInput.value;
            // Cascade: a valid body edit rescales every role from its remembered
            // ratio-to-body (SIZE_RATIO_MEM) — user-edited roles keep their own
            // proportion. Gated to >= the input's min so mid-typing intermediates
            // ("2" on the way to "24") and cleared values never rescale anything.
            var body = parseFloat(sizeInput.value);
            if (isFinite(body) && body >= 8) {
                if (!STATE.typography.sizes) STATE.typography.sizes = {};
                SIZE_ROLES.forEach(function (role) {
                    var ratio = SIZE_RATIO_MEM[role] || SIZE_RATIO[role];
                    STATE.typography.sizes[role] = deriveSize(role, body, ratio);
                });
                refreshSizeInputs();   // reflect the rescaled values + pt hints
            }
            refreshBodySizeHint();
            refreshStylePreview();
        });
        sizeRow.appendChild(sizeInput);
        sizeRow.appendChild(el("span", "font-size-unit", "px"));
        var sizePtHint = el("div", "toggle-desc body-size-pt");
        var sizeHint = el("div", "toggle-desc body-size-hint");
        // Hint only — canvas / delivery-purpose changes never rewrite the body
        // value (a body EDIT cascades the role sizes; see the input handler).
        // Downstream §g re-derives if ignored. PPT body is one fixed px value per
        // delivery purpose (not a range); non-PPT canvases scale px to canvas height.
        // Everything is px — lo/hi are only a sanity envelope for the OOR flag.
        refreshBodySizeHint = function () {
            var txt = t("font_body_size_hint");
            var lo, hi;
            if (isPptCanvas(STATE.canvas)) {
                var pb = deliveryBodyPx(STATE.delivery_purpose);
                lo = pb.lo; hi = pb.hi;
                txt += " " + t("body_size_hint_purpose").replace("{def}", pb.def);
            } else {
                var h = canvasHeight(STATE.canvas);
                var band = bodySizeRatioBand(STATE.canvas);
                if (h) {
                    lo = Math.round(h * band.lo); hi = Math.round(h * band.hi);
                    txt += " " + t("body_size_hint_canvas")
                        .replace("{lo}", lo).replace("{hi}", hi);
                }
            }
            // Flag (hint only — never auto-corrected) a value far outside the
            // canvas's usual px range, so an accidental extreme value is visible
            // instead of silently submitting it.
            var cur = parseFloat(STATE.typography && STATE.typography.body_size);
            sizePtHint.textContent = isFinite(cur)
                ? t("body_size_pt_hint").replace("{pt}", formatPtFromPx(cur))
                : "";
            if (isFinite(cur) && isFinite(lo) && isFinite(hi) && (cur < lo || cur > hi)) {
                txt += " " + t("body_size_hint_oor");
            }
            sizeHint.textContent = txt;
        };
        refreshBodySizeHint();
        sizeField.appendChild(sizeRow);
        sizeField.appendChild(sizePtHint);
        sizeField.appendChild(sizeHint);

        // Delivery purpose is a Stage-1 anchor confirmed inside renderAudience (§c) —
        // it is set before this Stage-2 section exists, so its value drives the
        // body-size hint here via STATE.delivery_purpose (preserved across the
        // single-session transition). The control itself no longer lives here.
        sec.appendChild(sizeField);

        // Per-role size override (parallel to color's per-role HEX override): the
        // ramp derives title / subtitle / annotation from body, but the user may
        // set each explicitly. Values are px (the system's only unit).
        var sizeOverride = el("div", "hex-override");
        sizeOverride.appendChild(el("div", "subfield-label", t("size_override")));
        sizeOverride.appendChild(el("div", "toggle-desc", t("size_override_hint")));
        var srow = el("div", "hex-row");
        var sizeInputs = {};
        var sizePtHints = {};
        function refreshRolePtHint(role) {
            var input = sizeInputs[role];
            var hint = sizePtHints[role];
            if (!input || !hint) return;
            var pt = formatPtFromPx(input.value);
            hint.textContent = pt ? t("role_size_pt_hint").replace("{pt}", pt) : "";
        }
        SIZE_ROLES.forEach(function (role) {
            var wrap = el("div", "hex-cell");
            wrap.appendChild(el("div", "hex-cell-label", t("size_role_" + role)));
            var inputLine = el("div", "role-size-line");
            var inp = document.createElement("input");
            inp.type = "number"; inp.min = "6"; inp.max = "200"; inp.step = "1";
            inp.addEventListener("input", function () {
                if (!STATE.typography) STATE.typography = { name: "", heading: {}, body: {} };
                if (!STATE.typography.sizes) STATE.typography.sizes = {};
                // A role edit sets its own value only — but records its exact
                // ratio-to-body, so later body edits rescale it proportionally
                // from the user's own value, not the default ramp.
                STATE.typography.sizes[role] = inp.value;
                var v = parseFloat(inp.value);
                if (isFinite(v) && v > 0) SIZE_RATIO_MEM[role] = v / bodyAnchor();
                refreshRolePtHint(role);
                refreshStylePreview();
            });
            sizeInputs[role] = inp;
            inputLine.appendChild(inp);
            inputLine.appendChild(el("span", "font-size-unit", "px"));
            wrap.appendChild(inputLine);
            sizePtHints[role] = el("div", "role-size-pt");
            wrap.appendChild(sizePtHints[role]);
            srow.appendChild(wrap);
        });
        sizeOverride.appendChild(srow);
        sec.appendChild(sizeOverride);

        // Fills a role that has no value yet (a starting suggestion from the
        // ramp), reflects the current value into the input, and serves as the
        // write-back step after a body-size cascade. Filling also seeds the
        // role's ratio memory (exact value, before snapping) so later body edits
        // rescale from the right proportion. Canvas / delivery-purpose changes
        // still update hints only, and a re-render (language switch) preserves
        // exactly what the user sees.
        refreshSizeInputs = function () {
            if (!STATE.typography) STATE.typography = { name: "", heading: {}, body: {} };
            if (!STATE.typography.sizes) STATE.typography.sizes = {};
            var bodyVal = parseFloat(STATE.typography.body_size) ||
                (isPptCanvas(STATE.canvas) ? deliveryBodyPx(STATE.delivery_purpose).def : 40);
            SIZE_ROLES.forEach(function (role) {
                var cur = STATE.typography.sizes[role];
                var hasVal = cur !== undefined && cur !== null && cur !== "";
                if (!hasVal) {
                    STATE.typography.sizes[role] = deriveSize(role, bodyVal);
                    SIZE_RATIO_MEM[role] = SIZE_RATIO[role];
                } else if (SIZE_RATIO_MEM[role] == null) {
                    // Existing value with no memory yet (candidate-provided sizes,
                    // reopen): anchor its exact ratio before any cascade runs.
                    var curNum = parseFloat(cur);
                    if (isFinite(curNum) && curNum > 0) SIZE_RATIO_MEM[role] = curNum / bodyVal;
                }
                if (sizeInputs[role]) sizeInputs[role].value = STATE.typography.sizes[role];
                refreshRolePtHint(role);
            });
        };
        refreshSizeInputs();

        host.appendChild(sec);

        var selIdx = -1;
        if (STATE.typography && STATE.typography.name) cands.forEach(function (c, i) { if (c.name === STATE.typography.name) selIdx = i; });
        if (selIdx >= 0) selectFont(selIdx, true);
        else if (STATE.typography && STATE.typography.name === "custom") {
            customInput.value = STATE.typography.custom || "";
            customCard.classList.add("selected");
            customInput.style.display = "block";
        }
    }

    // Combined color + typography + icon preview — not a separate confirmation, just a
    // live "overall impression" of the style choices made above. Kept
    // deliberately abstract (a style chip, not a slide layout); page layout
    // preview is the live-preview server's job (Step 6).
    function renderStylePreview(host) {
        var wrap = el("div", "style-preview");
        var label = el("div", "style-preview-label");
        label.appendChild(el("span", "spl-title", t("style_preview_label")));
        // The "rough feel, not a slide layout" caveat sits in the label in the
        // UI font — never rendered in the candidate's body font, so it cannot
        // pose as sample content.
        label.appendChild(el("span", "spl-note", t("style_preview_body")));
        wrap.appendChild(label);
        var card = el("div", "style-preview-card");
        var textcol = el("div", "sp-textcol");
        var title = el("div", "sp-title");
        var titleCjk = el("span", "sp-title-cjk");
        var titleLat = el("span", "sp-title-lat");
        title.appendChild(titleCjk); title.appendChild(titleLat);
        var bodyRow = el("div", "sp-body");
        var accentBar = el("span", "sp-accent-bar");
        var bodyWrap = el("div", "sp-body-wrap");
        var bodyCjk = el("span", "sp-body-cjk");
        var bodyLat = el("span", "sp-body-lat");
        bodyWrap.appendChild(bodyCjk); bodyWrap.appendChild(bodyLat);
        bodyRow.appendChild(accentBar); bodyRow.appendChild(bodyWrap);
        textcol.appendChild(title); textcol.appendChild(bodyRow);
        var content = el("div", "sp-content");
        var chip = el("div", "sp-chip");
        var chipDot = el("span", "sp-chip-dot");
        var chipLabel = el("span", "sp-chip-label");
        chip.appendChild(chipDot); chip.appendChild(chipLabel);
        card.appendChild(textcol); card.appendChild(content); card.appendChild(chip);
        wrap.appendChild(card);
        host.appendChild(wrap);
        // The strip is mounted inside the top bar on Stage 2, so it stays visible
        // while the center form scrolls.
        wrap.style.top = "0px";

        function paint() {
            var pal = (STATE.color && STATE.color.palette) || {};
            var typ = STATE.typography || {};
            var head = typ.heading || {}, body = typ.body || {};
            var bg = hexOr(pal.background, "#ffffff");
            var sbg = hexOr(pal.secondary_bg, bg);
            var pri = hexOr(pal.primary, "#1a3a6b");
            var acc = hexOr(pal.accent, pri);
            var sacc = hexOr(pal.secondary_accent, acc);
            var txt = hexOr(pal.body_text, "#1d2430");
            // body_size is px everywhere — preview it directly, no conversion.
            var rawSize = parseFloat(typ.body_size) || (isPptCanvas(STATE.canvas) ? 24 : 18);
            var bodyPx = Math.max(12, Math.min(34, rawSize));
            var headStack = previewFontStack(head.cjk, head.css);
            var headLatStack = previewFontStack(head.latin, head.css);
            var bodyStack = previewFontStack(body.cjk, body.css);
            var bodyLatStack = previewFontStack(body.latin, body.css);

            card.style.background = bg;
            titleCjk.textContent = t("preview_big_title");
            titleLat.textContent = t("preview_section_title");
            title.style.color = pri;
            title.style.fontSize = Math.round(bodyPx * 1.7) + "px";
            titleCjk.style.fontFamily = headStack || "";
            titleLat.style.fontFamily = headLatStack || "";
            // CJK and Latin previewed with their own stacks (mirrors the title
            // and the per-card font samples) so each script's font is visible.
            bodyCjk.textContent = t("preview_body_intro");
            bodyLat.textContent = "";
            bodyWrap.style.color = txt;
            bodyWrap.style.fontSize = bodyPx + "px";
            bodyCjk.style.fontFamily = bodyStack || "";
            bodyLat.style.fontFamily = bodyLatStack || "";
            accentBar.style.background = acc;
            content.style.color = txt;
            content.innerHTML = stylePreviewContentMarkup(STATE.icons);
            chip.style.background = sbg;
            chipDot.style.background = sacc;
            chipLabel.textContent = t("role_secondary_bg");
            chipLabel.style.color = txt;
            // Every color / typography / size control already repaints this
            // strip, so the scheme highlight is refreshed from here instead of
            // from each setter: one hook, no missed call site.
            refreshSchemeSelection();
        }
        refreshStylePreview = paint;
        paint();
    }

    function renderDirectionPreview(host) {
        var wrap = el("div", "style-preview direction-preview");
        var label = el("div", "style-preview-label");
        label.appendChild(el("span", "spl-title", t("sub_visual")));
        label.appendChild(el("span", "spl-note", t("style_preview_body")));
        wrap.appendChild(label);
        var card = el("div", "style-preview-card direction-preview-card");
        var visual = el("div", "direction-preview-visual");
        var copy = el("div", "direction-preview-copy");
        var title = el("div", "direction-preview-title");
        var desc = el("div", "direction-preview-desc");
        copy.appendChild(title);
        copy.appendChild(desc);
        card.appendChild(visual);
        card.appendChild(copy);
        wrap.appendChild(card);
        host.appendChild(wrap);
        function paint() {
            var option = findCatalogOption(CAT.visual_styles, STATE.visual_style);
            visual.innerHTML = "";
            appendVisualStyleImage(visual, STATE.visual_style);
            title.textContent = option ? optionLabel(option) : (STATE.visual_style || "");
            desc.textContent = option ? optionDesc(option) : "";
        }
        refreshDirectionPreview = paint;
        paint();
    }

    function renderImageStrategyPreview(host) {
        var wrap = el("div", "style-preview image-strategy-left-preview");
        var label = el("div", "style-preview-label");
        label.appendChild(el("span", "spl-title", t("image_strategy")));
        label.appendChild(el("span", "spl-note", t("image_strategy_reference_hint")));
        wrap.appendChild(label);
        var card = el("div", "style-preview-card image-strategy-preview-card");
        var visual = el("div", "image-strategy-preview-visual");
        var copy = el("div", "direction-preview-copy");
        var title = el("div", "direction-preview-title");
        var desc = el("div", "direction-preview-desc");
        copy.appendChild(title);
        copy.appendChild(desc);
        card.appendChild(visual);
        card.appendChild(copy);
        wrap.appendChild(card);
        host.appendChild(wrap);
        function paint() {
            var show = needsGeneratedImagesForUsage(STATE.image_usage);
            wrap.hidden = !show;
            if (!show) return;
            var strategy = STATE.image_strategy || {};
            visual.innerHTML = "";
            var row = appendImageStrategyPreviews(visual, strategy);
            visual.classList.toggle("image-strategy-preview-empty", !row);
            if (!row) visual.appendChild(el("div", "toggle-desc", t("image_strategy_no_reference")));
            title.textContent = strategy.name || t("image_strategy_manual");
            var parts = [];
            if (strategy.rendering) parts.push(t("image_strategy_rendering") + ": " + comparisonValueLabel("rendering", strategy.rendering));
            if (strategy.palette) parts.push(t("image_strategy_palette") + ": " + comparisonValueLabel("palette", strategy.palette));
            if (strategy.custom) parts.push(strategy.custom);
            desc.textContent = parts.join(" · ") || t("image_strategy_reference_hint");
        }
        refreshImageStrategyPreview = paint;
        paint();
    }

    function findCatalogOption(list, id) {
        var flat = [];
        (list || []).forEach(function (item) {
            if (item && item.items) flat = flat.concat(item.items);
            else flat.push(item);
        });
        for (var i = 0; i < flat.length; i += 1) {
            if (flat[i] && flat[i].id === id) return flat[i];
        }
        return null;
    }

    function stylePreviewRows() {
        return [
            [t("preview_point_1_title"), t("preview_point_1_text")],
            [t("preview_point_2_title"), t("preview_point_2_text")],
            [t("preview_point_3_title"), t("preview_point_3_text")]
        ];
    }

    function stylePreviewContentMarkup(iconId) {
        var rows = stylePreviewRows();
        var icons = stylePreviewIconSamples(iconId, rows.length);
        return rows.map(function (row, idx) {
            return '<div class="sp-content-row">' +
                '<span class="sp-content-icon">' + icons[idx] + '</span>' +
                '<span class="sp-content-copy"><b>' + escapeHtml(row[0]) + '</b><small>' + escapeHtml(row[1]) + '</small></span>' +
                '</div>';
        }).join("");
    }

    function stylePreviewIconSamples(iconId, count) {
        if (iconId === "emoji") return ["📊", "💡", "✅"].slice(0, count).map(function (x) {
            return '<span class="sp-icon-emoji">' + x + '</span>';
        });
        if (iconId === "none") return new Array(count).fill('<span class="sp-icon-none-dot"></span>');
        var samples = ICON_PREVIEWS[iconId] || [];
        var out = [];
        for (var i = 0; i < count; i += 1) {
            var sample = samples[i % Math.max(samples.length, 1)];
            out.push(sample ? '<span class="sp-icon-mark" title="' + escapeHtml(sample.name || "") + '">' + (sample.svg || "") + '</span>' : '<span class="sp-icon-none-dot"></span>');
        }
        return out;
    }

    function renderImages(host) {
        var sec = section(8, "sec_images");
        var usageChips = el("div", "chips");
        var usageNote = el("div", "subfield");
        usageNote.appendChild(el("div", "subfield-label", t("image_usage_notes")));
        var usageNoteInput = el("textarea", "text-input image-usage-notes-input");
        usageNoteInput.placeholder = t("image_usage_notes_placeholder");
        usageNoteInput.value = STATE.image_notes || "";
        usageNoteInput.addEventListener("input", function () { STATE.image_notes = usageNoteInput.value; });
        usageNote.appendChild(usageNoteInput);
        var sub = el("div", "subfield");
        sub.appendChild(el("div", "subfield-label", t("image_ai_path")));
        var strategySub = el("div", "subfield image-strategy-subfield");
        strategySub.appendChild(el("div", "subfield-label", t("image_strategy")));
        strategySub.appendChild(el("div", "toggle-desc", t("image_strategy_reference_hint")));
        var strategyGrid = el("div", "font-grid");
        var strategyCands = imageStrategyRecommendationCandidates();
        function needsGeneratedImages() {
            return needsGeneratedImagesForUsage(STATE.image_usage);
        }
        function refreshAiControls() {
            var needsAiPath = needsGeneratedImages();
            sub.style.display = needsAiPath ? "block" : "none";
            strategySub.style.display = needsAiPath ? "block" : "none";
            refreshImageStrategyPreview();
        }
        function markStrategyCard(selectedCard) {
            strategyGrid.querySelectorAll(".font-card").forEach(function (card) {
                card.classList.toggle("selected", card === selectedCard);
            });
        }
        function selectImageStrategy(idx, selectedCard) {
            var c = strategyCands[idx] || {};
            STATE.image_strategy = {
                name: localized(c, "name") || c.name || "",
                rendering: c.rendering || "",
                palette: c.palette || "",
                visual: localized(c, "visual") || "",
                color: imageStrategyColorSummary(c),
                mood: localized(c, "mood") || ""
            };
            markStrategyCard(selectedCard || strategyGrid.querySelector('[data-strategy-index="' + idx + '"]'));
            refreshImageStrategyPreview();
        }
        function imageStrategyCandidateIndex(strategy) {
            if (!strategy) return -1;
            for (var i = 0; i < strategyCands.length; i += 1) {
                if (strategyCands[i] &&
                        strategyCands[i].rendering === strategy.rendering &&
                        strategyCands[i].palette === strategy.palette) {
                    return i;
                }
            }
            return -1;
        }
        function isManualImageStrategy(strategy) {
            if (!strategy) return false;
            return Object.prototype.hasOwnProperty.call(strategy, "custom") ||
                strategy.rendering === "custom" ||
                strategy.palette === "custom" ||
                imageStrategyCandidateIndex(strategy) < 0;
        }
        strategyCands.forEach(function (c, idx) {
            var card = el("div", "font-card");
            card.setAttribute("data-strategy-index", String(idx));
            var top = el("div", "font-card-head");
            top.appendChild(el("span", "font-card-name", localized(c, "name") || (t("option_prefix") + " " + (idx + 1))));
            var meta = [];
            if (c.rendering) meta.push(t("image_strategy_rendering") + ":" + comparisonValueLabel("rendering", c.rendering));
            if (c.palette) meta.push(t("image_strategy_palette") + ":" + comparisonValueLabel("palette", c.palette));
            if (meta.length) top.appendChild(el("span", "font-card-meta", meta.join("  ·  ")));
            card.appendChild(top);
            [
                ["image_strategy_visual", localized(c, "visual")],
                ["image_strategy_color", imageStrategyColorSummary(c)],
                ["image_strategy_mood", localized(c, "mood")]
            ].forEach(function (row) {
                if (row[1]) card.appendChild(el("div", "color-note", t(row[0]) + "：" + row[1]));
            });
            card.addEventListener("click", function () { selectImageStrategy(idx, card); });
            strategyGrid.appendChild(card);
        });
        if (!strategyCands.length) strategyGrid.appendChild(el("div", "toggle-desc", t("image_strategy_empty")));
        var manualCard = el("div", "font-card image-strategy-manual-card");
        var manualTop = el("div", "font-card-head");
        manualTop.appendChild(el("span", "font-card-name", t("image_strategy_manual")));
        manualTop.appendChild(el("span", "font-card-meta", t("image_strategy_manual_desc")));
        manualCard.appendChild(manualTop);
        var manualControls = el("div", "image-strategy-manual-controls");
        var manualRendering = firstComparisonId("rendering", (STATE.image_strategy && STATE.image_strategy.rendering) || (strategyCands[0] && strategyCands[0].rendering));
        var manualPalette = firstComparisonId("palette", (STATE.image_strategy && STATE.image_strategy.palette) || (strategyCands[0] && strategyCands[0].palette));
        var renderingWrap = el("label", "image-strategy-select-wrap");
        renderingWrap.appendChild(el("span", "image-strategy-select-label", t("image_strategy_rendering")));
        var renderingSelect = comparisonSelect("rendering", manualRendering);
        renderingWrap.appendChild(renderingSelect);
        var paletteWrap = el("label", "image-strategy-select-wrap");
        paletteWrap.appendChild(el("span", "image-strategy-select-label", t("image_strategy_palette")));
        var paletteSelect = comparisonSelect("palette", manualPalette);
        paletteWrap.appendChild(paletteSelect);
        manualControls.appendChild(renderingWrap);
        manualControls.appendChild(paletteWrap);
        manualCard.appendChild(manualControls);
        var customWrap = el("label", "image-strategy-custom-wrap");
        customWrap.appendChild(el("span", "image-strategy-select-label", t("image_strategy_custom_prompt")));
        var customInput = el("textarea", "text-input image-strategy-custom-input");
        customInput.rows = 3;
        customInput.placeholder = t("image_strategy_custom_placeholder");
        customInput.value = (STATE.image_strategy && STATE.image_strategy.custom) || "";
        customWrap.appendChild(customInput);
        manualCard.appendChild(customWrap);
        function selectManualImageStrategy() {
            var rendering = renderingSelect.value;
            var palette = paletteSelect.value;
            var custom = customInput.value || "";
            STATE.image_strategy = {
                name: t("image_strategy_manual"),
                rendering: rendering,
                palette: palette,
                visual: comparisonLabel(comparisonItem("rendering", rendering), "rendering") || comparisonValueLabel("rendering", rendering),
                color: t("image_strategy_color_follow"),
                mood: t("image_strategy_manual_desc"),
                custom: custom
            };
            markStrategyCard(manualCard);
            refreshImageStrategyPreview();
        }
        [renderingSelect, paletteSelect].forEach(function (select) {
            select.addEventListener("click", function (e) { e.stopPropagation(); });
            select.addEventListener("change", function () {
                selectManualImageStrategy();
            });
        });
        customInput.addEventListener("click", function (e) { e.stopPropagation(); });
        customInput.addEventListener("input", selectManualImageStrategy);
        manualCard.addEventListener("click", selectManualImageStrategy);
        strategyGrid.appendChild(manualCard);
        strategySub.appendChild(strategyGrid);
        var recommendedIds = selectedImageUsageIds(recValue("image_usage"));
        if (!recommendedIds.length) recommendedIds = [defaultImageUsageId()];
        var usageChipById = {};
        function refreshUsageChips() {
            Object.keys(usageChipById).forEach(function (id) {
                usageChipById[id].classList.toggle("selected", STATE.image_usage.indexOf(id) >= 0);
            });
            var noImages = STATE.image_usage.indexOf("none") >= 0;
            usageNote.style.display = noImages ? "none" : "block";
            refreshAiControls();
        }
        function toggleImageUsage(id) {
            var cur = STATE.image_usage.slice();
            if (id === "none") {
                cur = cur.indexOf("none") >= 0 ? [] : ["none"];
            } else {
                cur = cur.filter(function (item) { return item !== "none"; });
                if (cur.indexOf(id) >= 0) cur = cur.filter(function (item) { return item !== id; });
                else cur.push(id);
            }
            STATE.image_usage = cur;
            refreshUsageChips();
        }
        (CAT.image_usage || []).forEach(function (o) {
            var label = optionLabel(o);
            var desc = optionDesc(o);
            if (desc) label += (LANG === "zh" || LANG === "ja" ? "：" : " — ") + desc;
            var chip = el("div", "chip");
            chip.appendChild(el("span", "chip-text", label));
            if (recommendedIds.indexOf(o.id) >= 0) {
                chip.classList.add("recommended");
                chip.appendChild(el("span", "rec-badge", "★ " + t("recommended")));
            }
            chip.addEventListener("click", function () { toggleImageUsage(o.id); });
            usageChipById[o.id] = chip;
            usageChips.appendChild(chip);
        });
        sec.appendChild(usageChips);
        sec.appendChild(usageNote);
        enumField(sub, CAT.image_ai_path, recOrFirst("image_ai_path", CAT.image_ai_path),
            function () { return STATE.image_ai_path; }, function (v) { STATE.image_ai_path = v; });
        sec.appendChild(sub);
        sec.appendChild(strategySub);
        if (isManualImageStrategy(STATE.image_strategy)) {
            renderingSelect.value = firstComparisonId("rendering", STATE.image_strategy.rendering || renderingSelect.value);
            paletteSelect.value = firstComparisonId("palette", STATE.image_strategy.palette || paletteSelect.value);
            customInput.value = STATE.image_strategy.custom || "";
            selectManualImageStrategy();
        } else if (STATE.image_strategy && imageStrategyCandidateIndex(STATE.image_strategy) >= 0) {
            selectImageStrategy(imageStrategyCandidateIndex(STATE.image_strategy));
        } else if (strategyCands.length) {
            selectImageStrategy(imageStrategySelectedIndex());
        } else {
            selectManualImageStrategy();
        }
        refreshUsageChips();
        host.appendChild(sec);
    }

    function renderMode(host) {
        var sec = section("M", "sec_mode");
        function refresh() {
            setSectionNote(sec, STATE.generation_mode === "split" ? t("mode_split_desc") : t("mode_continuous_desc"));
        }
        enumField(sec, CAT.generation_mode, recOrFirst("generation_mode", CAT.generation_mode),
            function () { return STATE.generation_mode; }, function (v) { STATE.generation_mode = v; refresh(); });
        refresh();
        host.appendChild(sec);
    }

    function renderRefine(host) {
        var sec = section("R", "sec_refine");
        var opts = [{ id: "off", label: t("off_default") }, { id: "on", label: t("on") }];
        function refresh() {
            setSectionNote(sec, STATE.refine_spec ? t("refine_on_desc") : t("refine_off_desc"));
        }
        enumField(sec, opts, STATE.refine_spec ? "on" : "off",
            function () { return STATE.refine_spec ? "on" : "off"; },
            function (v) { STATE.refine_spec = (v === "on"); refresh(); });
        refresh();
        host.appendChild(sec);
    }

    // Stage of the staged confirm flow:
    // 1 = direction anchors, 2 = design system, 3 = images/execution,
    // "all" = legacy single-pass (recommendations.json carried no stage).
    var STAGE = 1;

    function stageNumber(data) {
        var raw = data && data.stage != null ? data.stage : (data && data.tier);
        raw = String(raw == null ? "" : raw).toLowerCase();
        if (raw === "1" || raw === "stage1" || raw === "tier1") return 1;
        if (raw === "2" || raw === "stage2" || raw === "tier2") return 2;
        if (raw === "3" || raw === "stage3" || raw === "tier3") return 3;
        return "all";
    }

    function stageTitle(stage) {
        if (stage === 1) return t("stage_anchors");
        if (stage === 2) return t("stage_design");
        if (stage === 3) return t("stage_images");
        return t("page_title");
    }

    // Staged flow only: a three-step strip so the user can see where the
    // wizard is. Single-pass has one page and shows nothing.
    function renderStageStrip(stage) {
        var strip = document.getElementById("stage-strip");
        if (!strip) return;
        strip.innerHTML = "";
        if (typeof stage !== "number") {
            strip.hidden = true;
            return;
        }
        strip.hidden = false;
        [1, 2, 3].forEach(function (n) {
            var li = el("li", "stage-step" +
                (n < stage ? " done" : (n === stage ? " current" : "")));
            li.appendChild(el("span", "stage-step-num", n < stage ? "✓" : String(n)));
            li.appendChild(el("span", "stage-step-label", t("stage_short_" + n)));
            strip.appendChild(li);
        });
    }

    function renderForStage(stage) {
        var host = document.getElementById("sections");
        host.innerHTML = "";
        _secCounter = 0;
        _secNumbering = true;
        var heading = document.querySelector("#topbar .topbar-titles h1");
        if (heading) heading.textContent = stageTitle(stage);
        renderStageStrip(stage);
        // Detach the previous preview's repaint closures before the sections
        // re-render: color/typography auto-select would otherwise call them and
        // write to now-detached nodes until renderStylePreview remounts them.
        refreshStylePreview = function () {};
        refreshDirectionPreview = function () {};
        refreshSchemeSelection = function () {};
        refreshImageStrategyPreview = function () {};
        refreshBodySizeHint = function () {};
        refreshSizeInputs = function () {};
        var previewHost = document.getElementById("topbar-preview");
        if (previewHost) previewHost.innerHTML = "";
        if (stage === 1) {
            if (previewHost) renderDirectionPreview(previewHost);
            // Direction anchors — Stage 2 is re-derived from these.
            // Template leads: picking a deck re-defaults the questions below it.
            // Delivery purpose rides inside renderAudience (§c key info).
            renderTemplate(host);
            renderCanvas(host);
            renderAudience(host);
            renderStyle(host);
        } else if (stage === 2) {
            if (previewHost) renderStylePreview(previewHost);
            renderPages(host);
            // Color + typography compared as whole schemes; the per-field
            // controls live in the drawer the scheme section owns.
            renderSchemes(host);
            renderFormulaPolicy(host);
        } else if (stage === 3) {
            if (previewHost) renderImageStrategyPreview(previewHost);
            renderImages(host);
            renderMode(host);
            renderRefine(host);
        } else {
            // Single-pass (the pipeline default): every section on one page,
            // with visual style folded into the scheme comparison.
            if (previewHost) renderStylePreview(previewHost);
            renderTemplate(host);
            renderCanvas(host);
            renderAudience(host);
            renderNarrativeMode(host);
            renderPages(host);
            renderSchemes(host);
            renderFormulaPolicy(host);
            renderImages(host);
            renderMode(host);
            renderRefine(host);
        }
        updateActionBar(stage);
    }

    function renderAll() { renderForStage(STAGE); }

    function updateActionBar(stage) {
        var btn = document.getElementById("btn-confirm");
        btn.disabled = false;
        // Stage 1/2 advance; Stage 3 / single-pass confirm.
        btn.textContent = (stage === 1 || stage === 2) ? t("btn_next") : t("btn_confirm");
        var handoff = document.getElementById("btn-chat-handoff");
        if (handoff) {
            handoff.disabled = false;
            handoff.textContent = t("btn_chat_handoff");
        }
        // The page and the chat are both valid ways out of the gate; say so
        // where the buttons are instead of only in the skill's own docs.
        document.getElementById("confirm-status").textContent = t("handoff_note");
    }

    // ---- state init (once) ----------------------------------------------
    function firstId(list) {
        if (!list || !list.length) return undefined;
        if (list[0].items) return (list[0].items[0] || {}).id;
        return list[0].id;
    }
    function pick(field, catList) {
        return recOrFirst(field, catList);
    }

    function initStage1State() {
        STATE.canvas = pick("canvas", CAT.canvas);
        STATE.audience = (REC.audience && REC.audience.value) || "";
        STATE.content_divergence = (REC.content_divergence && REC.content_divergence.value) || "";  // free text; blank = balanced default
        STATE.mode = pick("mode", CAT.modes);
        STATE.visual_style = pick("visual_style", CAT.visual_styles);
        var templateField = templateFieldState();
        if (templateField.mode === "locked") {
            STATE.template = templateField.name || templateField.kind || "installed";
        } else {
            STATE.template = recOrFirst("template", templateCatalog()) || "free";
            // A recommended deck whose roster shells are not in this checkout
            // must never become the initial selection — the card still shows the
            // ★ plus the reason, but the page starts on free design.
            var recommendedEntry = templateEntry(STATE.template);
            if (recommendedEntry && recommendedEntry.available === false) {
                STATE.template = "free";
            }
        }
        // A workspace picked by path (or an unindexed deck) is not a catalog id,
        // so the server folds its provenance back in on a later-stage reopen.
        if (REC && REC._template_source) STATE.template_source = REC._template_source;
        else delete STATE.template_source;
        if (adherenceVisible()) {
            STATE.template_adherence = pick("template_adherence", CAT.template_adherence);
        } else {
            delete STATE.template_adherence;
        }
        // Delivery purpose drives the PPT body px baseline; default balanced
        // (not the catalog-first id) when the Strategist did not recommend one.
        STATE.delivery_purpose = recId("delivery_purpose") || "balanced";
        // A deck pre-selected via recommend.template re-defaults its declared
        // anchors at boot too — same cascade as a manual card pick. Gated to a
        // stage-1 payload in selector mode: on stage-2/3 reopens the server has
        // folded the user's confirmed anchors into `recommend`, and those must
        // win over the deck overlay.
        if (templateField.mode !== "locked" && STATE.template && STATE.template !== "free"
                && stageNumber(REC) === 1) {
            applyTemplateDefaults(STATE.template);
        } else {
            TEMPLATE_OVERLAY = {};
        }
    }

    // Stage-2 fields are (re-)read from the recommendations. At boot they come from
    // whatever recommendations.json carried; after a stage-1 confirm enterStage()
    // calls this again with the re-derived candidates. Stage-1 STATE is preserved
    // across the single-session transition — this never resets the anchors.
    function initStage2State() {
        STATE.page_count = (REC.page_count && REC.page_count.value != null) ? String(REC.page_count.value) : (STATE.page_count || "");

        var cc = (REC.color && REC.color.candidates) || [];
        var csel = (REC.color && REC.color.selected) || 0;
        var c0 = cc[Math.min(csel, Math.max(cc.length - 1, 0))] || {};
        STATE.color = { name: c0.name || "", palette: Object.assign({}, normPalette(c0)) };

        STATE.icons = pick("icons", CAT.icons);

        var tc = (REC.typography && REC.typography.candidates) || [];
        var tsel = (REC.typography && REC.typography.selected) || 0;
        var t0 = normTypography(tc[Math.min(tsel, Math.max(tc.length - 1, 0))] || {});
        STATE.typography = {
            name: t0.name || "",
            heading: t0.heading || {},
            body: t0.body || {},
            body_size: t0.body_size || typographyBodySize(REC.typography),
            sizes: Object.assign({}, t0.sizes || {})
        };
        STATE.formula_policy = pick("formula_policy", CAT.formula_policy);

        // Guarantee a body baseline even when a candidate omitted body_size, on
        // any canvas (PPT → px default by purpose, non-PPT → px from canvas height),
        // so role sizes never derive from an empty anchor.
        if (STATE.typography && !STATE.typography.body_size) {
            STATE.typography.body_size = defaultBodySizeForCanvas(STATE.canvas, STATE.delivery_purpose);
        }
    }

    function initStage3State() {
        var rawImageUsage = recValue("image_usage");
        STATE.image_usage = selectedImageUsageIds(rawImageUsage);
        if (!STATE.image_usage.length) {
            STATE.image_usage = [defaultImageUsageId()];
        }
        STATE.image_notes = imageUsageNotesRecommendation(rawImageUsage);
        STATE.image_ai_path = pick("image_ai_path", CAT.image_ai_path);

        STATE.generation_mode = pick("generation_mode", CAT.generation_mode);
        STATE.refine_spec = !!((REC.refine_spec && REC.refine_spec.value) || (REC.recommend && REC.recommend.refine_spec));
    }

    function initState() {
        initStage1State();
        initStage2State();
        initStage3State();
    }

    // ---- confirm + close -------------------------------------------------
    function showConfirmedOverlay() {
        var ov = document.getElementById("confirmed-overlay");
        ov.querySelector(".cf-title").textContent = t("confirmed_title");
        ov.querySelector(".cf-hint").textContent = t("confirmed_hint");
        ov.style.display = "flex";
    }

    // ---- chat handoff ----------------------------------------------------
    // The page is a convenience surface over the canonical chat channel, so it
    // offers a way back: the current draft is written to result.json with
    // `status: "chat-handoff"` (never `confirmed`), the server shuts down so the
    // AI's wait returns, and the same bundle is shown as text to paste into the
    // chat. See scripts/docs/confirm_ui.md for the contract.
    function handoffFromStage() {
        if (STAGE === 1) return "stage1";
        if (STAGE === 2) return "stage2";
        if (STAGE === 3) return "stage3";
        return "single_pass";
    }

    function isEmptyValue(value) {
        if (value == null || value === "") return true;
        if (Array.isArray(value)) return value.length === 0;
        if (typeof value === "object") {
            return !Object.keys(value).some(function (key) {
                return !isEmptyValue(value[key]);
            });
        }
        return false;
    }

    function handoffPayload() {
        var payload = JSON.parse(JSON.stringify(STATE));
        normalizeTypographyForSubmit(payload);
        payload.image_usage = selectedImageUsageIds(payload.image_usage);
        if (!needsGeneratedImagesForUsage(payload.image_usage)) {
            delete payload.image_ai_path;
            delete payload.image_strategy;
        }
        // A handoff from an early stage carries only what the user actually saw;
        // an untouched downstream field would otherwise read as a real choice.
        Object.keys(payload).forEach(function (key) {
            if (isEmptyValue(payload[key])) delete payload[key];
        });
        payload.handoff = { mode: "chat", from_stage: handoffFromStage() };
        return payload;
    }

    function bundleLine(label, value) {
        return (value == null || value === "") ? null : label + ": " + value;
    }

    // Human-readable mirror of the draft, for the user to paste into the chat.
    function handoffBundleText(payload) {
        var lines = ["[PPT Master] " + t("handoff_bundle_label"),
            "stage: " + payload.handoff.from_stage, ""];
        var canvasOpt = findCatalogOption(CAT.canvas, payload.canvas);
        var modeOpt = findCatalogOption(CAT.modes, payload.mode);
        var styleOpt = findCatalogOption(CAT.visual_styles, payload.visual_style);
        var iconOpt = findCatalogOption(CAT.icons, payload.icons);
        function label(opt, raw) { return opt ? optionLabel(opt) + " (" + raw + ")" : raw; }
        [
            bundleLine(t("sec_template"), payload.template),
            bundleLine(t("sub_template_adherence"), payload.template_adherence),
            bundleLine(t("template_path_card"),
                payload.template_source && payload.template_source.path),
            bundleLine(t("sec_canvas"), label(canvasOpt, payload.canvas)),
            bundleLine(t("sec_pages"), payload.page_count),
            bundleLine(t("sec_audience"), payload.audience),
            bundleLine(t("sub_divergence"), payload.content_divergence),
            bundleLine(t("delivery_purpose"), payload.delivery_purpose),
            bundleLine(t("sub_mode"), label(modeOpt, payload.mode)),
            bundleLine(t("sub_visual"), label(styleOpt, payload.visual_style)),
            bundleLine(t("sec_color"), colorBundleText(payload.color)),
            bundleLine(t("sec_icons"), label(iconOpt, payload.icons)),
            bundleLine(t("sec_type"), typographyBundleText(payload.typography)),
            bundleLine(t("formula_policy"), payload.formula_policy),
            bundleLine(t("sec_images"), (payload.image_usage || []).join(", ")),
            bundleLine(t("image_usage_notes"), payload.image_notes),
            bundleLine(t("image_ai_path"), payload.image_ai_path),
            bundleLine(t("image_strategy"),
                payload.image_strategy && [payload.image_strategy.name,
                    payload.image_strategy.rendering, payload.image_strategy.palette,
                    payload.image_strategy.custom].filter(Boolean).join(" · ")),
            bundleLine(t("sec_mode"), payload.generation_mode),
            bundleLine(t("sec_refine"), payload.refine_spec ? t("on") : t("off_default"))
        ].forEach(function (line) { if (line) lines.push(line); });
        return lines.join("\n");
    }

    function colorBundleText(color) {
        if (!color) return "";
        if (color.name === "custom") return "custom — " + (color.custom || "");
        var pal = color.palette || {};
        var parts = PALETTE_ROLES.filter(function (role) { return pal[role]; })
            .map(function (role) { return t("role_" + role) + " " + pal[role]; });
        return [color.name].concat(parts).filter(Boolean).join(" · ");
    }

    function typographyBundleText(typ) {
        if (!typ) return "";
        if (typ.name === "custom") return "custom — " + (typ.custom || "");
        var sizes = typ.sizes || {};
        var sizeText = SIZE_ROLES.filter(function (role) { return sizes[role]; })
            .map(function (role) { return t("size_role_" + role) + " " + sizes[role] + "px"; });
        return [typ.name,
            (typ.heading || {}).cjk, (typ.heading || {}).latin,
            (typ.body || {}).cjk, (typ.body || {}).latin,
            typ.body_size ? t("font_body_size") + " " + typ.body_size + "px" : ""
        ].concat(sizeText).filter(Boolean).join(" · ");
    }

    function showHandoffOverlay(text) {
        document.getElementById("handoff-title").textContent = t("handoff_title");
        document.getElementById("handoff-hint").textContent = t("handoff_hint");
        document.getElementById("handoff-bundle-label").textContent = t("handoff_bundle_label");
        var copyBtn = document.getElementById("btn-handoff-copy");
        copyBtn.textContent = t("handoff_copy");
        var area = document.getElementById("handoff-bundle");
        area.value = text;
        copyBtn.addEventListener("click", function () {
            area.focus();
            area.select();
            var done = false;
            try { done = document.execCommand("copy"); } catch (e) { done = false; }
            if (!done && navigator.clipboard) navigator.clipboard.writeText(text);
            copyBtn.textContent = t("handoff_copied");
        });
        document.getElementById("handoff-overlay").style.display = "flex";
    }

    function handoffToChat() {
        var btn = document.getElementById("btn-chat-handoff");
        var confirmBtn = document.getElementById("btn-confirm");
        var payload = handoffPayload();
        btn.disabled = true;
        confirmBtn.disabled = true;
        fetch("/api/confirm", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        }).then(function (r) {
            if (!r.ok) throw new Error("handoff failed");
            // Render the bundle BEFORE the shutdown — once the server is gone
            // the page can no longer fetch anything.
            showHandoffOverlay(handoffBundleText(payload));
            fetch("/api/shutdown", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ reason: "chat-handoff" })
            }).catch(function () { /* server already gone — fine */ });
        }).catch(function () {
            btn.disabled = false;
            confirmBtn.disabled = false;
            document.getElementById("confirm-status").textContent = t("error_retry");
        });
    }

    // ---- staged submit + re-derive transitions --------------------------
    function stage1Payload() {
        var payload = {
            stage: "stage1",
            canvas: STATE.canvas,
            audience: STATE.audience,
            content_divergence: STATE.content_divergence,
            mode: STATE.mode,
            visual_style: STATE.visual_style
        };
        if (STATE.template) payload.template = STATE.template;
        if (STATE.template_source) payload.template_source = STATE.template_source;
        if (STATE.template_adherence) payload.template_adherence = STATE.template_adherence;
        // Delivery purpose is PPT-only and rendered only on PPT canvases (§c).
        if (isPptCanvas(STATE.canvas)) payload.delivery_purpose = STATE.delivery_purpose;
        return payload;
    }

    function stage2Payload() {
        var payload = {
            stage: "stage2",
            canvas: STATE.canvas,
            audience: STATE.audience,
            content_divergence: STATE.content_divergence,
            mode: STATE.mode,
            visual_style: STATE.visual_style,
            page_count: STATE.page_count,
            color: STATE.color,
            icons: STATE.icons,
            typography: STATE.typography,
            formula_policy: STATE.formula_policy
        };
        if (STATE.template) payload.template = STATE.template;
        if (STATE.template_source) payload.template_source = STATE.template_source;
        if (STATE.template_adherence) payload.template_adherence = STATE.template_adherence;
        if (isPptCanvas(STATE.canvas)) payload.delivery_purpose = STATE.delivery_purpose;
        normalizeTypographyForSubmit(payload);
        return payload;
    }

    function submitStage(payload, nextStage) {
        var btn = document.getElementById("btn-confirm");
        btn.disabled = true;
        fetch("/api/confirm", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        }).then(function (r) {
            if (!r.ok) throw new Error("stage submit failed");
            showDeriving();
            pollForStage(nextStage);
        }).catch(function () {
            btn.disabled = false;
            document.getElementById("confirm-status").textContent = t("error_retry");
        });
    }

    function submitStage1() { submitStage(stage1Payload(), 2); }

    function submitStage2() { submitStage(stage2Payload(), 3); }

    function showDeriving() {
        document.getElementById("sections").style.display = "none";
        document.getElementById("actionbar").style.display = "none";
        var l = document.getElementById("loading");
        l.textContent = t("deriving");
        l.style.display = "block";
    }

    // Poll session state first. It is derived from recommendations.json and
    // result.json, so a recovered server can tell the existing page exactly when
    // the next re-derived stage is ready.
    function pollForStage(nextStage) {
        fetchJson("/api/session", "session")
            .then(function (session) {
                var readyStage = Number(session && session.recommendation_stage_number || 0);
                if (readyStage < nextStage) {
                    setTimeout(function () { pollForStage(nextStage); }, 1200);
                    return null;
                }
                return fetchJson("/api/recommendations", "recommendations").then(function (data) {
                    var serverStage = stageNumber(data);
                    if (data && typeof serverStage === "number" && serverStage >= nextStage) {
                        enterStage(data, serverStage);
                    }
                    else { setTimeout(function () { pollForStage(nextStage); }, 1200); }
                    return null;
                });
            }).catch(function (err) {
                var l = document.getElementById("loading");
                if (l) l.textContent = t("connection_lost") + " " + (err && err.message ? err.message : "");
                setTimeout(function () { pollForStage(nextStage); }, 1500);
            });
    }

    function enterStage(data, stage) {
        REC = data;
        if (stage >= 2) initStage2State();
        if (stage >= 3) initStage3State();
        STAGE = stage;
        document.getElementById("loading").style.display = "none";
        document.getElementById("sections").style.display = "block";
        document.getElementById("actionbar").style.display = "flex";
        document.getElementById("confirm-status").textContent = "";
        renderForStage(stage);
    }

    function confirm() {
        var btn = document.getElementById("btn-confirm");
        var payload = JSON.parse(JSON.stringify(STATE));
        normalizeTypographyForSubmit(payload);
        payload.stage = "final";
        payload.image_usage = selectedImageUsageIds(payload.image_usage);
        if (!payload.image_usage.length) {
            document.getElementById("confirm-status").textContent = t("image_usage_required");
            return;
        }
        if (payload.image_usage.indexOf("none") >= 0 && payload.image_usage.length > 1) {
            document.getElementById("confirm-status").textContent = t("image_usage_none_exclusive");
            return;
        }
        if (!String(payload.image_notes || "").trim()) delete payload.image_notes;
        if (!needsGeneratedImagesForUsage(payload.image_usage)) {
            delete payload.image_ai_path;
            delete payload.image_strategy;
        }
        btn.disabled = true;
        fetch("/api/confirm", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        }).then(function (r) {
            if (!r.ok) throw new Error("confirm failed");
            showConfirmedOverlay();
            fetch("/api/shutdown", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ reason: "confirmed" })
            }).catch(function () { /* server already gone — fine */ });
            setTimeout(function () { try { window.close(); } catch (e) { /* ignore */ } }, 400);
        }).catch(function () {
            btn.disabled = false;
            document.getElementById("confirm-status").textContent = t("error_retry");
        });
    }

    // ---- boot ------------------------------------------------------------
    function showError(msg) {
        document.getElementById("loading").style.display = "none";
        var e = document.getElementById("error");
        e.style.display = "block";
        e.textContent = msg;
    }

    function fetchJson(url, label) {
        return fetch(url, { cache: "no-store" }).then(function (r) {
            return r.text().then(function (text) {
                var data = null;
                if (text) {
                    try { data = JSON.parse(text); }
                    catch (e) {
                        if (r.ok) throw new Error((label || url) + ": invalid JSON");
                    }
                }
                if (!r.ok) {
                    var serverMsg = data && data.error ? data.error : (text || r.statusText || r.status);
                    throw new Error((label || url) + ": " + serverMsg);
                }
                return data || {};
            });
        });
    }

    function loadCatalogs() {
        return fetchJson("/api/catalogs", "catalogs")
            .catch(function () { return fetchJson("/static/catalogs.json", "static catalogs"); });
    }

    function loadIconPreviews() {
        return fetchJson("/api/icon-previews", "icon previews")
            .catch(function () { return {}; });
    }

    function loadAiImageComparison() {
        return fetchJson("/api/ai-image-comparison", "ai image comparison")
            .catch(function () { return {}; });
    }

    function loadTemplateSources() {
        return fetchJson("/api/template_sources", "template sources")
            .catch(function () { return { other_ref: [] }; });
    }

    // Re-read the deck library and the other-branch scan — the recovery loop for
    // a deck the user restores while the page is open ("Rescan").
    function reloadTemplateSources() {
        return Promise.all([loadCatalogs(), loadTemplateSources()])
            .then(function (res) {
                if (res[0]) CAT = res[0];
                TEMPLATE_SOURCES = res[1] || { other_ref: [] };
                return null;
            }).catch(function () { return null; });
    }

    function boot() {
        applyStaticTranslations();
        var toggleBtn = document.getElementById("btn-lang-toggle");
        var langMenu = document.getElementById("lang-menu");
        refreshLangToggle(toggleBtn);
        var setMenuOpen = function (open) {
            langMenu.hidden = !open;
            toggleBtn.setAttribute("aria-expanded", open ? "true" : "false");
            if (open) {
                var sel = langMenu.querySelector("li.selected") || langMenu.querySelector("li[data-lang]");
                if (sel) sel.focus();
            }
        };
        var chooseLang = function (v) {
            setMenuOpen(false);
            toggleBtn.focus();
            if (v !== "ja" && v !== "en" && v !== "zh" && v !== "ko") return;
            if (v === LANG) return;
            LANG = v;
            try { window.localStorage.setItem("ppt_lang", LANG); } catch (e2) { /* ignore */ }
            applyStaticTranslations();
            refreshLangToggle(toggleBtn);
            if (REC && CAT) renderAll();   // STATE persists → selections preserved
        };
        toggleBtn.addEventListener("click", function (e) {
            e.stopPropagation();
            setMenuOpen(langMenu.hidden);
        });
        toggleBtn.addEventListener("keydown", function (e) {
            if (e.key === "Escape" && !langMenu.hidden) {
                e.stopPropagation();
                setMenuOpen(false);
            } else if ((e.key === "ArrowDown" || e.key === "ArrowUp") && langMenu.hidden) {
                e.preventDefault();
                e.stopPropagation();
                setMenuOpen(true);
            }
        });
        langMenu.addEventListener("click", function (e) {
            e.stopPropagation();
            var li = e.target && e.target.closest ? e.target.closest("li[data-lang]") : null;
            if (li) chooseLang(li.getAttribute("data-lang"));
            else setMenuOpen(false);
        });
        langMenu.addEventListener("keydown", function (e) {
            e.stopPropagation();   // page-level shortcuts must not fire while the menu is open
            var items = Array.prototype.slice.call(langMenu.querySelectorAll("li[data-lang]"));
            var idx = items.indexOf(document.activeElement);
            if (e.key === "Escape") {
                setMenuOpen(false);
                toggleBtn.focus();
            } else if (e.key === "ArrowDown") {
                e.preventDefault();
                (items[idx + 1] || items[0]).focus();
            } else if (e.key === "ArrowUp") {
                e.preventDefault();
                (items[idx - 1] || items[items.length - 1]).focus();
            } else if (e.key === "Home") {
                e.preventDefault();
                items[0].focus();
            } else if (e.key === "End") {
                e.preventDefault();
                items[items.length - 1].focus();
            } else if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
                e.preventDefault();
            } else if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                if (idx >= 0) chooseLang(items[idx].getAttribute("data-lang"));
            }
        });
        toggleBtn.parentElement.addEventListener("focusout", function (e) {
            if (!langMenu.hidden && !toggleBtn.parentElement.contains(e.relatedTarget)) setMenuOpen(false);
        });
        document.addEventListener("click", function () {
            if (!langMenu.hidden) setMenuOpen(false);
        });
        document.getElementById("btn-confirm").addEventListener("click", function () {
            if (STAGE === 1) submitStage1();
            else if (STAGE === 2) submitStage2();
            else confirm();
        });
        document.getElementById("btn-chat-handoff").addEventListener("click", handoffToChat);

        Promise.all([
            loadCatalogs(),
            fetchJson("/api/recommendations", "recommendations"),
            loadIconPreviews(),
            loadAiImageComparison()
        ]).then(function (res) {
            CAT = res[0];
            REC = res[1];
            ICON_PREVIEWS = res[2] || {};
            AI_IMAGE_COMPARISON = res[3] || {};
            if (REC.lang === "zh" || REC.lang === "en" || REC.lang === "ja" || REC.lang === "ko") {
                var hasStored = false;
                try { hasStored = !!window.localStorage.getItem("ppt_lang"); } catch (e) { /* ignore */ }
                if (!hasStored) { LANG = REC.lang; applyStaticTranslations(); refreshLangToggle(toggleBtn); }
            }
            initState();
            // stage 1 / 2 / 3 from the recommendations; absent → legacy single-pass.
            STAGE = stageNumber(REC);
            document.getElementById("loading").style.display = "none";
            document.getElementById("sections").style.display = "block";
            document.getElementById("actionbar").style.display = "flex";
            var markAlreadyConfirmed = function () {
                if (REC._already_confirmed) {
                    document.getElementById("confirm-status").textContent = t("already_confirmed");
                }
            };
            renderAll();
            markAlreadyConfirmed();
            // Deferred: the other-branch deck scan shells out to git, so it runs
            // after the first paint and re-renders only if it found something.
            loadTemplateSources().then(function (sources) {
                TEMPLATE_SOURCES = sources || { other_ref: [] };
                if (!(TEMPLATE_SOURCES.other_ref || []).length) return;
                renderAll();
                markAlreadyConfirmed();
            });
        }).catch(function (err) {
            showError(t("load_error") + " " + (err && err.message ? err.message : ""));
        });
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", boot);
    } else {
        boot();
    }
})();
