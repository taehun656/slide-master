/* Gallery and full confirmation share the same local-only font choices. */
const fontPicker = (() => {
    const load = () => fetch("/api/fonts").then(r => r.json()).catch(() => ({names: [], aliases: {}, presets: {}, groups: []}));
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
            <small>${ko ? "추천 조합은 직접 골랐습니다. 배포·임베딩 전 라이선스와 수신자 PC의 설치 여부를 확인하세요." : "Our own picks. Check licenses and recipient fonts before distribution or embedding."}</small>`;
        host.append(panel);
        ready = () => !state.font_pair;
        catalog.then(({names, aliases, presets, groups: groupNames, faces = {}, weights: available = {}}) => {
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
            const resolve = name => names.includes(name) ? name : aliases[name] || name;
            // The group list keeps display order. JSON object keys arrive sorted.
            const rows = groupNames.map(([group, kr, en]) => [group, presets[group], ko ? kr : en]);
            function show(group) {
                options.dataset.group = group;
                tabs.forEach(tab => tab.setAttribute("aria-pressed", tab.dataset.group === group));
                buttons.forEach(button => { button.hidden = button.dataset.group !== group; });
            }
            rows.forEach(([group, list, label]) => {
                const tab = document.createElement("button");
                tab.type = "button";
                tab.dataset.group = group;
                tab.textContent = label + "  " + list.length;
                tab.onclick = () => show(group);
                tabs.push(tab);
                groups.append(tab);
                list.forEach(item => {
                    const button = document.createElement("button");
                    button.type = "button";
                    button.dataset.group = group;
                    const heading = document.createElement("b");
                    heading.textContent = ko ? item.name : item.name_en;
                    const hint = document.createElement("span");
                    hint.className = "pair-hint";
                    hint.textContent = ko ? item.hint : item.hint_en;
                    button.append(heading, hint, item.title + " " + item.title_weight,
                        document.createElement("br"), item.body + " " + item.body_weight);
                    const t = item.installed_title || item.title;
                    const b = item.installed_body || item.body;
                    button.title = t + " / " + b;
                    if (!item.installed_title || !item.installed_body) {
                        button.title += ko ? " · 미설치 글꼴 포함" : " · Missing font";
                    }
                    button.dataset.pair = item.id;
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
