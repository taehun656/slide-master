/* The browser sends only an action and a catalog ID, never files or URLs. */
const fontSetup = (() => {
    const box = document.createElement("details");
    box.className = "font-setup";
    let timer, loaded = false, selected = "", refresh, ko, last, busy = false;
    const tr = (kr, en) => ko ? kr : en;
    const mb = rows => (Array.from(new Map(rows.map(r => [r.source, r.size])).values())
        .reduce((a, b) => a + b, 0) / 1048576).toFixed(1) + " MiB";
    function add(parent, tag, text) {
        const node = document.createElement(tag);
        node.textContent = text;
        parent.append(node);
        return node;
    }
    function draw(data) {
        box.replaceChildren();
        const summary = add(box, "summary", tr("추천 글꼴 관리", "Recommended fonts"));
        if (!data.windows) {
            summary.textContent += tr(" · Windows에서만 설치 가능", " · Windows setup only");
            add(box, "p", tr("공식 배포처에서 직접 설치한 뒤 갤러리를 다시 시작하세요.", "Install manually and restart the gallery."));
            return;
        }
        const {job, auto} = data;
        const listed = data.rows;
        // Only fonts the current pairs use count as missing recommendations.
        const rows = listed.filter(r => !r.pairs.includes("extra"));
        summary.textContent += rows.length ? tr("  ·  누락 ", "  ·  Missing ") + rows.length + "  /  " + mb(rows)
            : tr("  ·  22개 조합 모두 준비됨", "  ·  All 22 pairs ready");
        if (auto) summary.textContent += tr("  ·  자동 설치 켜짐", "  ·  Auto on");
        add(box, "p", tr("공식 배포처에서 현재 Windows 사용자에게만 설치합니다. 기존 파일은 유지하며 문서는 전송하지 않습니다.",
            "Download from publishers for this Windows user only. Existing files are preserved. No documents are sent."));
        const bar = add(box, "div", "");
        function button(text, fn) {
            const btn = add(bar, "button", text);
            btn.type = "button";
            btn.onclick = fn;
            btn.disabled = !!job.running;
            return btn;
        }
        if (rows.length) button(tr("누락 전체 설치", "Install missing") + " · " + mb(rows), () => call("install", null)).className = "primary";
        if (listed.length) {
            const select = add(bar, "select", "");
            select.setAttribute("aria-label", tr("설치할 조합", "Pair to install"));
            const ids = [...new Set(listed.flatMap(r => r.pairs))].sort((a, b) => (a === "extra") - (b === "extra"));
            for (const id of ids) {
                const title = id === "extra" ? tr("목록 밖 글꼴 · 직접 선택과 옛 프로젝트용", "Other fonts for direct choice and older projects")
                    : data.names[id][ko ? 0 : 1];
                const cuts = listed.filter(r => r.pairs.includes(id));
                select.add(new Option(title + " · " + cuts.map(r => r.label).join(" + ") + " (" + mb(cuts) + ")", id));
            }
            if (ids.includes(selected)) select.value = selected;
            select.onchange = () => { selected = select.value; };
            button(tr("선택 항목만 설치", "Install selected"), () => call("install", select.value));
            button(tr("건너뛰기", "Skip"), () => { box.open = false; });
        }
        button(tr("다시 검사", "Rescan"), () => call("scan"));
        const label = add(box, "label", "");
        const check = add(label, "input", "");
        check.type = "checkbox";
        check.checked = auto;
        check.disabled = !!job.running;
        check.onchange = () => call(check.checked ? "enable" : "disable");
        label.append(tr(" 다음 실행부터 누락된 추천 글꼴만 자동 설치하는 데 동의합니다. 설치가 끝나면 여기서 해제할 수 있습니다.",
            " I agree to install only missing recommended fonts on future launches. Uncheck to revoke."));
        if (job.total) {
            const msg = add(box, "p", (job.running ? tr("설치 중 ", "Installing ") : tr("처리 완료 ", "Processed ")) +
                job.done + " / " + job.total + "  " + (job.current || ""));
            if (!job.running) msg.textContent += tr(" · 성공 ", " · Succeeded ") + (job.done - job.errors.length) +
                tr(" · 실패 ", " · Failed ") + job.errors.length;
            msg.setAttribute("role", "status");
            if (job.running) {
                const prog = add(box, "progress", "");
                prog.max = job.total; prog.value = job.done;
            }
            for (const text of job.errors) add(box, "p", text).className = "setup-error";
            if (!job.running && job.errors.length) button(tr("실패 항목 재시도", "Retry failed"), () => call("install", job.pair));
        }
        if (!listed.length) return;
        const list = add(box, "section", "");
        for (const r of listed) {
            const row = add(list, "div", "");
            add(row, "strong", r.label);
            add(row, "span", mb([r]));
            const a = add(row, "a", new URL(r.source).hostname);
            a.href = r.source; a.target = "_blank"; a.rel = "noreferrer";
            const terms = add(row, "span", r.terms + " ");
            const link = add(terms, "a", tr("조건", "Terms"));
            link.href = r.license; link.target = "_blank"; link.rel = "noreferrer";
        }
        add(box, "small", tr("같은 배포 파일은 용량 합계에 한 번만 포함합니다. 출처 링크에서 조건과 수동 설치 방법을 확인하세요.",
            "Packages count once. Check publisher links for terms and manual setup."));
    }
    async function call(action, pair) {
        if (busy) return;
        busy = true;
        clearTimeout(timer);
        box.querySelectorAll("button, input").forEach(e => { e.disabled = true; });
        try {
            const response = await fetch("/api/font-setup", {method:"POST",
                headers:{"Content-Type":"application/json", "X-Slide-Setup":"1"}, body:JSON.stringify({action, pair})});
            if (!response.ok) throw Error((await response.json().catch(() => ({}))).error || "");
            const data = await response.json();
            if (!last && (data.rows?.some(r => !r.pairs.includes("extra")) || data.job?.total)) box.open = true;
            last = data;
            draw(data);
            if (data.job?.running) timer = setTimeout(() => call("status"), 750);
            else if (["status","install","scan"].includes(action) || (action === "open" && data.job?.total)) {
                fontPicker.reload();
                refresh();
            }
        } catch (error) {
            if (last) draw(last);
            else add(box, "summary", tr("추천 글꼴 관리", "Recommended fonts"));
            box.open = true;
            add(box, "p", (error instanceof TypeError ? "" : error.message) ||
                tr("설치 상태를 확인할 수 없습니다. 갤러리를 다시 열어 주세요.", "Setup unavailable. Reopen gallery.")).className = "setup-error";
        } finally { busy = false; }
    }
    function mount(host, lang, redraw) {
        refresh = redraw;
        ko = lang === "ko";
        host.append(box);
        if (!loaded) { loaded = true; call("open"); }
        else if (last) draw(last);
    }
    function select(id) {
        const menu = box.querySelector("select");
        if (menu && Array.from(menu.options).some(o => o.value === id)) {
            selected = menu.value = id;
        }
    }
    function ready() {
        if (!box.isConnected || (!busy && !last?.job?.running)) return true;
        box.open = true;
        box.scrollIntoView({block:"center"});
        return false;
    }
    return {mount, select, ready};
})();
