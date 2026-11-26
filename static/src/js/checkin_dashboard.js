/** @odoo-module **/

import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";

const CHECK_INTERVAL = 1200;

function formatCurrency(amount) {
    const value = parseFloat(amount || 0);
    return value.toFixed(2);
}

function todayString() {
    return new Date().toLocaleDateString([], {
        year: "numeric",
        month: "short",
        day: "numeric",
    });
}

function setLedgerDate() {
    const el = document.getElementById("ledger_today_date");
    if (el) {
        el.textContent = todayString();
    }
}

function updateTokenPreview() {
    const tokenField = document.querySelector(
        'input[name="token_number"], div[name="token_number"]'
    );

    const badge = document.getElementById("fci_token_display");

    if (!badge) return;

    let token = "Auto on Save";

    if (tokenField) {
        token =
            tokenField.value ||
            tokenField.textContent ||
            "Auto on Save";
    }

    badge.textContent = token.trim();
}

// Cache of today's records — shared between loadTodayLedger and renderLedger
let _ledgerRecords = [];

// Current active filter: 'all' | 'draft' | 'done'
let _ledgerFilter = "all";

// Render the ledger table from the cached _ledgerRecords,
// applying the current search text and status filter.
function renderLedger() {
    const tbody = document.getElementById("checkin_ledger_body");
    if (!tbody) return;

    const searchInput = document.getElementById("checkin_search_input");
    const query = (searchInput ? searchInput.value : "").trim().toLowerCase();

    const visible = _ledgerRecords.filter((rec) => {
        // Status filter
        if (_ledgerFilter !== "all" && rec.state !== _ledgerFilter) return false;
        // Text search: match patient name or token number
        if (query) {
            const name = (rec.name || "").toLowerCase();
            const token = (rec.token_number || "").toLowerCase();
            if (!name.includes(query) && !token.includes(query)) return false;
        }
        return true;
    });

    tbody.innerHTML = "";
    let totalFees = 0;

    if (!visible.length) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="o_checkin_ledger_empty">
                    No matching patients found.
                </td>
            </tr>
        `;
    } else {
        visible.forEach((rec) => {
            totalFees += parseFloat(rec.amount || 0);

            const doctorName = Array.isArray(rec.doctor_id)
                ? rec.doctor_id[1]
                : "-";

            const row = document.createElement("tr");

            row.innerHTML = `
                <td class="o_checkin_token_cell">${rec.token_number || "-"}</td>
                <td>${rec.name || "-"}</td>
                <td>${doctorName}</td>
                <td>${formatCurrency(rec.amount)}</td>
                <td>
                    <span class="${
                        rec.state === "done"
                            ? "o_checkin_status_badge o_checkin_status_visited"
                            : "o_checkin_status_badge o_checkin_status_waiting"
                    }">
                        ${rec.state === "done" ? "Visited" : "Waiting"}
                    </span>
                </td>
            `;

            tbody.appendChild(row);
        });
    }

    const totalCount = document.getElementById("ledger_total_count");
    const totalFeesEl = document.getElementById("ledger_total_fees");

    if (totalCount) {
        totalCount.textContent = `${_ledgerRecords.length} patients today`;
    }
    if (totalFeesEl) {
        totalFeesEl.textContent = `Total: ${formatCurrency(
            _ledgerRecords.reduce((s, r) => s + parseFloat(r.amount || 0), 0)
        )}`;
    }
}

async function loadTodayLedger() {
    const tbody = document.getElementById("checkin_ledger_body");

    if (!tbody) return;

    try {
        const today = new Date().toISOString().slice(0, 10);

        const records = await rpc("/web/dataset/call_kw", {
            model: "patient.checkin",
            method: "search_read",
            args: [
                [["booking_date", "=", today]],
            ],
            kwargs: {
                fields: [
                    "token_number",
                    "name",
                    "amount",
                    "state",
                    "doctor_id",
                ],
                order: "id desc",
                limit: 50,
            },
        });

        _ledgerRecords = records;
        renderLedger();

    } catch (error) {
        console.error("Clinic Fast Check-In Ledger Error:", error);

        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="o_checkin_ledger_empty">
                    Unable to load today's records.
                </td>
            </tr>
        `;
    }
}

function drawBarcode(text) {
    const svg = document.getElementById("tr_barcode_svg");

    if (!svg) return;

    svg.innerHTML = "";

    const safeText = String(text || "").trim();

    if (!safeText) return;

    let x = 10;

    for (let i = 0; i < safeText.length; i++) {
        const code = safeText.charCodeAt(i);

        for (let b = 0; b < 7; b++) {
            const active = (code >> b) & 1;

            if (active) {
                const rect = document.createElementNS(
                    "http://www.w3.org/2000/svg",
                    "rect"
                );

                rect.setAttribute("x", x);
                rect.setAttribute("y", 4);
                rect.setAttribute("width", 2);
                rect.setAttribute("height", 40);
                rect.setAttribute("fill", "#000");

                svg.appendChild(rect);
            }

            x += 3;
        }

        x += 3;
    }

    const txt = document.getElementById("tr_barcode_text");

    if (txt) {
        txt.textContent = safeText;
    }
}

function getInputValue(name) {
    const field =
        document.querySelector(`input[name="${name}"]`) ||
        document.querySelector(`textarea[name="${name}"]`);

    if (!field) return "";

    return field.value || "";
}

function getMany2OneText(containerId) {
    const el = document.getElementById(containerId);

    if (!el) return "";

    const text =
        el.querySelector(".o_input")?.value ||
        el.querySelector("input")?.value ||
        el.textContent;

    return (text || "").trim();
}

function prepareReceiptData() {
    const token =
        getInputValue("token_number") ||
        document.getElementById("fci_token_display")?.textContent ||
        "-";

    const patient = getInputValue("name");
    const amount = getInputValue("amount");
    const bookingDate = getInputValue("booking_date");

    const doctor = getMany2OneText("fci_doctor");
    const department = getMany2OneText("fci_department");

    const setText = (id, value) => {
        const el = document.getElementById(id);

        if (el) {
            el.textContent = value || "-";
        }
    };

    setText("tr_token", token);
    setText("tr_patient_name", patient);
    setText("tr_doctor", doctor);
    setText("tr_department", department);
    setText("tr_fee", formatCurrency(amount));
    setText("tr_date", bookingDate);

    drawBarcode(token);
}

function triggerPrint() {
    prepareReceiptData();

    const wrapper = document.getElementById("thermal_receipt_wrapper");

    if (!wrapper) return;

    wrapper.style.display = "block";

    setTimeout(() => {
        window.print();

        setTimeout(() => {
            wrapper.style.display = "none";
        }, 500);
    }, 250);
}

function attachPrintListener() {
    const button = document.getElementById("btn_confirm_registry");

    if (!button || button.dataset.printBound === "1") return;

    button.dataset.printBound = "1";

    button.addEventListener("click", () => {
        setTimeout(() => {
            updateTokenPreview();
            triggerPrint();
            loadTodayLedger();
        }, 1800);
    });
}

function isDashboardVisible() {
    return !!document.querySelector(".clinic_fast_checkin_dashboard");
}

// Guard so listeners are only attached once per dashboard mount
let _searchListenersBound = false;

function attachSearchListeners() {
    if (_searchListenersBound) return;

    const input = document.getElementById("checkin_search_input");
    const filterBtns = document.querySelectorAll(".o_checkin_filter_btn");

    if (!input || !filterBtns.length) return;

    // Search input: re-render on every keystroke (client-side, no RPC)
    input.addEventListener("input", () => renderLedger());

    // Filter buttons: toggle active class and re-render
    filterBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
            filterBtns.forEach((b) => b.classList.remove("o_checkin_filter_active"));
            btn.classList.add("o_checkin_filter_active");
            _ledgerFilter = btn.dataset.filter || "all";
            renderLedger();
        });
    });

    _searchListenersBound = true;
}

function initializeDashboard() {
    if (!isDashboardVisible()) {
        return;
    }

    setLedgerDate();
    updateTokenPreview();
    loadTodayLedger();
    attachPrintListener();
    attachSearchListeners();
}

registry.category("services").add("clinic_fast_checkin_dashboard", {
    start() {
        // Use a short initial delay to allow Odoo's OWL renderer to
        // mount the form view DOM before we attempt to query it.
        setTimeout(() => initializeDashboard(), 400);

        // Watch for route/view changes using a throttled MutationObserver.
        // subtree:false watches only direct children of body (view container
        // mounts/unmounts) and avoids firing on every keypress or field update.
        let mutationTimer = null;
        const observer = new MutationObserver(() => {
            clearTimeout(mutationTimer);
            mutationTimer = setTimeout(() => {
                initializeDashboard();
            }, 300);
        });

        observer.observe(document.body, {
            childList: true,
            subtree: false,
        });

        // When the dashboard unmounts, reset the listener-bound guard so
        // it re-attaches cleanly when the view is re-opened.
        new MutationObserver(() => {
            if (!isDashboardVisible()) {
                _searchListenersBound = false;
            }
        }).observe(document.body, { childList: true, subtree: false });

        // Periodic refresh of the ledger while the dashboard is open
        setInterval(() => {
            if (isDashboardVisible()) {
                updateTokenPreview();
                loadTodayLedger();
            }
        }, CHECK_INTERVAL);
    },
});
