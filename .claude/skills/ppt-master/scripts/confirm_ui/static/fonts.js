/* Gallery and full confirmation share the same local-only font choices. */
const fontPicker = (() => {
    const catalog = fetch("/api/fonts").then(r => r.json()).catch(() => ({names: [], aliases: {}}));
    let ready = () => true;

    function mount(host, state, lang) {
        const ko = lang === "ko";
        const presets = [
            [ko ? "PE 재무" : "PE finance", "Pretendard", "Pretendard"],
            [ko ? "이사회" : "Board", "Noto Serif KR", "Noto Sans KR"],
            [ko ? "경영진 발표" : "Executive", "G마켓 산스", "Pretendard"],
            [ko ? "공식 보고" : "Formal report", "본명조", "본고딕"]
        ];
        const panel = document.createElement("section");
        panel.className = "section font-picker";
        panel.innerHTML = `
            <header><strong>${ko ? "글꼴 조합" : "Font pairing"}</strong>
            <button type="button" class="restore">${ko ? "원본 글꼴 유지" : "Use original fonts"}</button></header>
            <div class="pair-options"></div>
            <div class="pair-custom"><b>${ko ? "직접 조합" : "Custom"}</b>
            <label>${ko ? "제목" : "Title"} <select></select></label>
            <label>${ko ? "본문 · 표" : "Body · table"} <select></select></label></div>
            <div class="pair-status" role="status"></div>
            <article lang="ko" hidden>
                <strong>분기 실적 요약  /  Q3 Highlights</strong>
                <p>신규 거래처가 늘면서 매출이 전년 동기보다 12.5% 증가했습니다.</p>
                <table><thead><tr><th>구분 (억원)</th><th>전년 3분기</th><th>올해 3분기</th><th>증감률</th></tr></thead>
                <tbody><tr><td>매출 Revenue</td><td>1,200</td><td>1,350</td><td>+12.5%</td></tr>
                <tr><td>영업이익 EBIT</td><td>120</td><td>144</td><td>+20.0%</td></tr></tbody></table>
            </article>
            <small>${ko ? "배포·임베딩 전 라이선스와 수신자 PC의 설치 여부를 확인하세요." : "Check licenses and recipient fonts before distribution or embedding."}
            <a href="https://designnews.kr/fonts" target="_blank" rel="noreferrer">Designnews</a> ·
            <a href="https://designnews.kr/collections/resume-report-fonts" target="_blank" rel="noreferrer">${ko ? "보고서 글꼴" : "Report fonts"}</a></small>`;
        host.append(panel);
        ready = () => !state.font_pair;
        catalog.then(({names, aliases}) => {
            if (!panel.isConnected) return;
            const [title, body] = panel.querySelectorAll("select");
            const restore = panel.querySelector(".restore");
            const status = panel.querySelector(".pair-status");
            const preview = panel.querySelector("article");
            const options = panel.querySelector(".pair-options");
            const resolve = name => aliases[name] || (names.includes(name) && name);
            const buttons = presets.map(([label, t, b]) => {
                const button = document.createElement("button");
                button.type = "button";
                const heading = document.createElement("b");
                heading.textContent = label;
                button.append(heading, t + " Bold", document.createElement("br"), b);
                button.onclick = () => choose(resolve(t) || t, resolve(b) || b, button);
                options.append(button);
                return button;
            });
            for (const select of [title, body]) {
                select.add(new Option(ko ? "설치 글꼴 선택" : "Select installed font", ""));
                names.forEach(name => select.add(new Option(name, name)));
                select.onchange = () => choose(title.value, body.value);
            }
            function choose(t, b, active) {
                const original = active === restore;
                const missing = [...new Set([t, b].filter(n => n && !names.includes(n)))];
                const valid = original || (!!t && !!b && !missing.length);
                title.value = names.includes(t) ? t : "";
                body.value = names.includes(b) ? b : "";
                state.font_pair = original ? null : {title: t, body: b};
                [restore, ...buttons].forEach(btn => btn.setAttribute("aria-pressed", btn === active));
                preview.hidden = original || !valid;
                preview.style.fontFamily = JSON.stringify(b);
                preview.querySelector("strong").style.fontFamily = JSON.stringify(t);
                status.classList.toggle("warning", !valid);
                if (original) {
                    status.textContent = ko ? "원본 유지 · 선택한 양식의 글꼴을 그대로 사용합니다." : "Keeping original fonts.";
                    if (!names.length) status.textContent += ko ? " 설치 글꼴을 찾지 못했습니다." : " No local fonts detected.";
                } else if (!valid) {
                    status.textContent = (missing.length ? (ko ? "미설치 · " : "Unavailable · ") + missing.join(", ") : "") +
                        (ko ? "  직접 조합에서 두 글꼴을 선택하거나 원본으로 복귀하세요." : " Select both installed fonts or restore originals.");
                } else {
                    status.textContent = (ko ? "미리보기  ·  " : "Preview  ·  ") + t + " Bold  /  " + b;
                }
                ready = () => {
                    if (!valid) panel.scrollIntoView({block: "center"});
                    return valid;
                };
            }
            restore.onclick = () => choose("", "", restore);
            if (state.font_pair) {
                const {title, body} = state.font_pair;
                choose(resolve(title) || title, resolve(body) || body);
            }
            else restore.onclick();
        });
    }
    return {mount, ready: () => ready()};
})();
