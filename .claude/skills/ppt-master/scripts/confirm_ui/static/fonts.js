/* Gallery and full confirmation share the same local-only font choices. */
const fontPicker = (() => {
    const load = () => fetch("/api/fonts").then(r => r.json()).catch(() => ({names: [], aliases: {}, presets: {}}));
    let catalog = load();
    let chosenPreset, faceId = 0;
    let ready = () => true;
    const localFaces = new Map();
    async function previewFamily(name, weight, faces) {
        if (!Object.hasOwn(faces, name)) return name;
        const [, postscript] = faces[name];
        const id = postscript + "-" + weight;
        if (!localFaces.has(id)) {
            const alias = "SlideFace" + faceId++;
            const face = new FontFace(alias, "local(" + JSON.stringify(postscript) + ")", {weight: String(weight)});
            localFaces.set(id, face.load().then(loaded => {
                document.fonts.add(loaded);
                return alias;
            }));
        }
        return localFaces.get(id);
    }

    function mount(host, state, lang) {
        const ko = lang === "ko";
        const panel = document.createElement("section");
        panel.className = "section font-picker";
        panel.innerHTML = `
            <header><strong>${ko ? "글꼴 조합" : "Font pairing"}</strong>
            <button type="button" class="restore">${ko ? "원본 글꼴 유지" : "Use original fonts"}</button></header>
            <nav class="pair-groups" aria-label="${ko ? "추천 모음" : "Collections"}"></nav>
            <div class="pair-options"></div>
            <div class="pair-custom"><b>${ko ? "직접 조합" : "Custom"}</b>
            <label>${ko ? "제목" : "Title"} <select></select></label>
            <label>${ko ? "본문 · 표" : "Body · table"} <select></select></label></div>
            <div class="pair-status" role="status"></div>
            <article lang="ko" hidden>
                <strong>분기 실적 요약  /  Q3 Highlights</strong>
                <p>매출(Revenue)은 전년 동기보다 12.5% 증가했습니다.</p>
                <table><thead><tr><th>구분 (억원)</th><th>전년 3분기</th><th>올해 3분기</th><th>증감률</th></tr></thead>
                <tbody><tr><td>매출 Revenue</td><td>1,200</td><td>1,350</td><td>+12.5%</td></tr>
                <tr><td>영업이익 EBIT</td><td>120</td><td>144</td><td>+20.0%</td></tr></tbody></table>
            </article>
            <small>${ko ? "배포·임베딩 전 라이선스와 수신자 PC의 설치 여부를 확인하세요." : "Check licenses and recipient fonts before distribution or embedding."}
            <br><a href="https://designnews.kr/collections/ppt-presentation-pairings" target="_blank" rel="noreferrer">Designnews PPT</a> ·
            <a href="https://designnews.kr/collections/resume-report-pairings" target="_blank" rel="noreferrer">${ko ? "디자인뉴스 보고서" : "Designnews reports"}</a> ·
            <a href="https://designnews.kr/fonts" target="_blank" rel="noreferrer">Designnews</a> ·
            <a href="https://designnews.kr/collections/resume-report-fonts" target="_blank" rel="noreferrer">${ko ? "보고서 글꼴" : "Report fonts"}</a></small>`;
        host.append(panel);
        ready = () => !state.font_pair;
        catalog.then(({names, aliases, presets, faces = {}, weights: available = {}}) => {
            if (!panel.isConnected) return;
            const [title, body] = panel.querySelectorAll("select");
            const restore = panel.querySelector(".restore");
            const status = panel.querySelector(".pair-status");
            const preview = panel.querySelector("article");
            const options = panel.querySelector(".pair-options");
            const groups = panel.querySelector(".pair-groups");
            let selection = 0;
            const buttons = [];
            const tabs = [];
            const labels = ko ? ["기본 추천", "디자인뉴스 PPT", "디자인뉴스 보고서"] :
                ["Recommended", "Designnews PPT", "Designnews reports"];
            const defaults = ko ? ["PE 재무", "이사회", "경영진 발표", "공식 보고"] :
                ["PE finance", "Board", "Executive", "Formal report"];
            const resolve = name => names.includes(name) ? name : aliases[name] || name;
            const rows = Object.entries(presets);
            function show(group) {
                options.dataset.group = group;
                tabs.forEach(tab => tab.setAttribute("aria-pressed", tab.dataset.group === group));
                buttons.forEach(button => { button.hidden = button.dataset.group !== group; });
            }
            rows.forEach(([group, list], i) => {
                const tab = document.createElement("button");
                tab.type = "button";
                tab.dataset.group = group;
                tab.textContent = labels[i] + "  " + list.length;
                tab.onclick = () => show(group);
                tabs.push(tab);
                groups.append(tab);
                list.forEach((item, j) => {
                    const button = document.createElement("button");
                    button.type = "button";
                    button.dataset.group = group;
                    const heading = document.createElement("b");
                    const titleLine = item.title + " " + item.title_weight;
                    heading.textContent = i ? String(j + 1).padStart(2, "0") + "  " + titleLine : defaults[j];
                    button.append(heading);
                    if (!i) button.append(titleLine, document.createElement("br"));
                    button.append(item.body + " " + item.body_weight);
                    const t = item.installed_title || item.title;
                    const b = item.installed_body || item.body;
                    button.title = t + " / " + b;
                    if (!item.installed_title || !item.installed_body) {
                        button.title += ko ? " · 미설치 글꼴 포함" : " · Missing font";
                    }
                    button.dataset.pair = group + "-" + (j + 1);
                    button.onclick = () => choose(t, b, button, item);
                    buttons.push(button);
                    options.append(button);
                });
            });
            show("default");
            for (const select of [title, body]) {
                select.add(new Option(ko ? "설치 글꼴 선택" : "Select installed font", ""));
                names.forEach(name => select.add(new Option(name, name)));
                select.onchange = () => choose(title.value, body.value, null, state.font_pair || {});
            }
            async function choose(t, b, active, weights = {}) {
                const ticket = ++selection;
                const tw = weights.title_weight || 700;
                const bw = weights.body_weight || 400;
                const original = active === restore;
                chosenPreset = active?.dataset.pair;
                if (chosenPreset) fontSetup.select(chosenPreset);
                const missing = [...new Set([t, b].filter(n => n && !names.includes(n)))];
                if (weights.title_weight) {
                    for (const [name, weight] of [[t, tw], [b, bw]]) {
                        if (Object.hasOwn(available, name) && !available[name].includes(weight)) {
                            missing.push(name + " " + weight);
                        }
                    }
                }
                if (active && !original) {
                    if (!weights.installed_title && !missing.includes(t)) missing.push(t);
                    if (!weights.installed_body && !missing.includes(b)) missing.push(b);
                }
                let valid = original || (!!t && !!b && !missing.length);
                title.value = names.includes(t) && (!active || weights.installed_title) ? t : "";
                body.value = names.includes(b) && (!active || weights.installed_body) ? b : "";
                state.font_pair = original ? null : {title: t, body: b};
                if (!original && weights.title_weight) {
                    Object.assign(state.font_pair, {title_weight: tw, body_weight: bw});
                }
                [restore, ...buttons].forEach(btn => btn.setAttribute("aria-pressed", btn === active));
                preview.hidden = true;
                ready = () => false;
                let rendered;
                if (!original && valid) {
                    try {
                        rendered = await Promise.all([previewFamily(t, tw, faces), previewFamily(b, bw, faces)]);
                    } catch {
                        valid = false;
                        missing.push(ko ? "브라우저에서 글꼴을 불러오지 못했습니다." : "Local face unavailable.");
                    }
                    if (ticket !== selection || !panel.isConnected) return;
                    if (valid) {
                        preview.style.fontFamily = JSON.stringify(rendered[1]);
                        preview.querySelector("strong").style.fontFamily = JSON.stringify(rendered[0]);
                        preview.hidden = false;
                    }
                }
                preview.style.fontWeight = bw;
                preview.querySelector("strong").style.fontWeight = tw;
                status.classList.toggle("warning", !valid);
                if (original) {
                    status.textContent = ko ? "원본 유지 · 선택한 양식의 글꼴을 그대로 사용합니다." : "Keeping original fonts.";
                    if (!names.length) status.textContent += ko ? " 설치 글꼴을 찾지 못했습니다." : " No local fonts detected.";
                } else if (!valid) {
                    status.textContent = (missing.length ? (ko ? "글꼴 또는 굵기 미설치 · " : "Unavailable · ") + missing.join(", ") : "") +
                        (ko ? "  직접 조합에서 두 글꼴을 선택하거나 원본으로 복귀하세요." : " Select both installed fonts or restore originals.");
                } else {
                    status.textContent = (ko ? "미리보기  ·  " : "Preview  ·  ") + t + " " + tw + "  /  " + b + " " + bw;
                }
                ready = () => {
                    if (!valid) panel.scrollIntoView({block: "center"});
                    return valid;
                };
            }
            restore.onclick = () => choose("", "", restore);
            const previous = buttons.find(btn => btn.dataset.pair === chosenPreset);
            if (previous && state.font_pair) {
                show(previous.dataset.group);
                previous.onclick();
            } else if (state.font_pair) {
                const {title, body} = state.font_pair;
                choose(resolve(title), resolve(body), null, state.font_pair);
            }
            else restore.onclick();
        });
    }
    function reload() {
        catalog = load();
        localFaces.clear();
    }
    return {mount, reload, ready: () => ready()};
})();
