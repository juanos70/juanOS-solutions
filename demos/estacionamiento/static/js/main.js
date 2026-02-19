// Helper to call Python Native API
async function callApi(method, ...args) {
    if (!window.pywebview || !window.pywebview.api) {
        // Modo demo/navegador - retornar datos de ejemplo
        console.warn(`[Demo] Calling ${method} with`, args);
        
        // Datos de ejemplo según el método
        if (method === 'get_settings') {
            return { success: true, data: { 
                business_name: currentSettings.business_name || "Estacionamiento Demo", 
                address: currentSettings.address || "Calle Falsa 123", 
                phone: currentSettings.phone || "11 1234 5678", 
                capacity: currentSettings.capacity || 30,
                admin_password: "admin"
            }};
        }
        if (method === 'get_rates') {
            return { success: true, data: {
                auto: { first_hour: 500, additional: 100, day: 2000 },
                camioneta: { first_hour: 700, additional: 150, day: 2500 },
                moto: { first_hour: 300, additional: 50, day: 1000 }
            }};
        }
        if (method === 'get_parked_vehicles') {
            return { success: true, data: []};
        }
        if (method === 'get_subscribers') {
            return { success: true, data: []};
        }
        if (method === 'get_today_movements') {
            return { success: true, data: []};
        }
        if (method === 'get_status') {
            return { success: true, data: { 
                vehicles: [],
                capacity: currentSettings.capacity || 30,
                occupied: 0
            }};
        }
        if (method === 'update_settings') {
            currentSettings = args[0] || currentSettings;
            return { success: true };
        }
        if (method === 'update_rates') {
            currentRates = args[0] || {};
            return { success: true };
        }
        if (method === 'verify_admin_password') {
            return { success: true };
        }
        
        return { success: true, data: null };
    }
    try {
        // pywebview proxies Python methods here
        // Note: Python logic returns {success: bool, data: any, error: str}
        return await window.pywebview.api[method](...args);
    } catch (e) {
        console.error("API Call Error:", e);
        return { success: false, error: e.toString() };
    }
}

// Custom Dialogs logic
async function showMessage(msg, title = "Aviso", icon = "ℹ️") {
    return new Promise((resolve) => {
        const modal = document.getElementById('alert-modal');
        document.getElementById('alert-msg').innerText = msg;
        document.getElementById('alert-title').innerText = title;
        document.getElementById('alert-icon').innerText = icon;
        const okBtn = document.getElementById('alert-ok');

        modal.style.display = 'flex';

        const close = () => {
            modal.style.display = 'none';
            okBtn.removeEventListener('click', close);
            resolve();
        };
        okBtn.addEventListener('click', close);
    });
}

async function showConfirm(msg, title = "¿Está seguro?") {
    return new Promise((resolve) => {
        const modal = document.getElementById('confirm-modal');
        document.getElementById('confirm-msg').innerText = msg;
        document.getElementById('confirm-title').innerText = title;
        const yesBtn = document.getElementById('confirm-yes');
        const noBtn = document.getElementById('confirm-no');

        modal.style.display = 'flex';

        const handleYes = () => { cleanup(); resolve(true); };
        const handleNo = () => { cleanup(); resolve(false); };

        const cleanup = () => {
            modal.style.display = 'none';
            yesBtn.removeEventListener('click', handleYes);
            noBtn.removeEventListener('click', handleNo);
        };

        yesBtn.addEventListener('click', handleYes);
        noBtn.addEventListener('click', handleNo);
    });
}

// Admin Password Logic
async function promptAdminPassword() {
    // Si no hay API (modo navegador/demo), permitir acceso sin contraseña
    if (!window.pywebview || !window.pywebview.api) {
        console.warn("[Demo Mode] Acceso a config permitido sin contraseña");
        return true;
    }

    return new Promise((resolve) => {
        const modal = document.getElementById('admin-password-modal');
        const input = document.getElementById('admin-password-input');
        const confirmBtn = document.getElementById('admin-password-confirm');
        const cancelBtn = document.getElementById('admin-password-cancel');

        input.value = '';
        modal.style.display = 'flex';
        input.focus();

        const handleConfirm = async () => {
            const password = input.value;
            const res = await callApi('verify_admin_password', password);
            if (res.success) {
                cleanup();
                resolve(true);
            } else {
                showMessage("Contraseña Incorrecta", "Error", "❌");
                input.value = '';
                input.focus();
            }
        };

        const handleCancel = () => {
            cleanup();
            resolve(false);
        };

        const handleKey = (e) => {
            if (e.key === 'Enter') handleConfirm();
            if (e.key === 'Escape') handleCancel();
        };

        const cleanup = () => {
            modal.style.display = 'none';
            confirmBtn.removeEventListener('click', handleConfirm);
            cancelBtn.removeEventListener('click', handleCancel);
            input.removeEventListener('keypress', handleKey);
        };

        confirmBtn.addEventListener('click', handleConfirm);
        cancelBtn.addEventListener('click', handleCancel);
        input.addEventListener('keypress', handleKey);
    });
}

// Clock
function updateClock() {
    const now = new Date();
    document.getElementById('clock').innerText = now.toLocaleTimeString();
    document.getElementById('date').innerText = now.toLocaleDateString('es-AR', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' });
}
setInterval(updateClock, 1000);
updateClock();

// State
let currentCapacity = 30;

// API Calls
async function fetchStatus() {
    const res = await callApi('get_status');
    if (res.success) {
        const data = res.data;
        renderMap(data.vehicles, data.capacity);
        document.getElementById('occupancy-val').innerText = `${data.occupied}/${data.capacity}`;
        currentCapacity = data.capacity;
    } else {
        console.error("Error fetching status", res.error);
    }
}

async function fetchRevenue() {
    const res = await callApi('report_daily');
    if (res.success) {
        const data = res.data;
        const fmt = new Intl.NumberFormat('es-AR', { style: 'currency', currency: 'ARS' }).format(data.total);
        document.getElementById('revenue-val').innerText = fmt;
    } else {
        console.error("Error fetching revenue", res.error);
    }
}

function renderMap(vehicles, capacity) {
    const grid = document.getElementById('slots-grid');
    grid.innerHTML = '';

    for (let i = 0; i < capacity; i++) {
        const slotDiv = document.createElement('div');

        if (i < vehicles.length) {
            // Occupied
            const v = vehicles[i];

            // Calculate elapsed time
            const now = new Date();
            const entry = new Date(v.entry_time);
            const diffMs = now - entry;
            const diffMins = Math.floor(diffMs / 60000);

            let timeStr = "";
            if (diffMins < 60) {
                timeStr = `${diffMins} min`;
            } else {
                const h = Math.floor(diffMins / 60);
                const m = diffMins % 60;
                timeStr = `${h}h ${m}m`;
            }

            slotDiv.className = 'slot occupied';
            slotDiv.style.position = 'relative'; // For absolute positioning of X

            slotDiv.innerHTML = `<div style="text-align:center; width:100%">
                                    <div style='font-weight:900; font-size: 1.1em; margin-bottom: 2px;'>${v.plate}</div>
                                    <div style='font-size:0.75rem; opacity: 0.9'>${v.vehicle_type}</div>
                                    <div style='font-size:0.85rem; font-weight:bold; color: #fff; background: rgba(0,0,0,0.3); border-radius: 4px; padding: 2px 4px; margin-top: 4px;'>⏱ ${timeStr}</div>
                                 </div>
                                 <div class="delete-btn" title="Anular Entrada" onclick="cancelEntry(event, ${v.id}, '${v.plate}')" 
                                      style="position: absolute; top: 2px; right: 2px; width: 20px; height: 20px; 
                                             background: red; color: white; border-radius: 50%; display: flex; 
                                             align-items: center; justify-content: center; font-weight: bold; 
                                             font-size: 12px; cursor: pointer; z-index: 10;">
                                    X
                                 </div>`;
            slotDiv.title = `Ingreso: ${entry.toLocaleString()} - ID: ${v.id}`;
            slotDiv.onclick = (e) => {
                // Prevent clicking slot if X was clicked (handled by event bubbling check or stopProp, but custom logic safer)
                if (!e.target.classList.contains('delete-btn') && !e.target.parentElement.classList.contains('delete-btn')) {
                    document.getElementById('exit-identifier').value = v.plate;
                }
            };
        } else {
            // Free
            slotDiv.className = 'slot free';
            slotDiv.innerText = i + 1;
            slotDiv.title = "Disponible";
        }

        grid.appendChild(slotDiv);
    }
}

async function registerEntry() {
    const plate = document.getElementById('entry-plate').value;
    const type = document.getElementById('entry-type').value;

    if (!plate) return showMessage("Ingrese patente");

    const res = await callApi('register_entry', plate, type);

    if (res.success) {
        document.getElementById('entry-plate').value = '';
        fetchStatus();
        showTicketModal(res.data);
    } else {
        showMessage(res.error || "Error al registrar", "Error", "❌");
    }
}

async function registerExit() {
    const identifier = document.getElementById('exit-identifier').value;
    if (!identifier) return showMessage("Ingrese patente o escanee ticket");

    const res = await callApi('register_exit', identifier);

    if (res.success) {
        document.getElementById('exit-identifier').value = '';
        fetchStatus();
        fetchRevenue(); // Update dashboard
        showExitModal(res.data);
    } else {
        showMessage(res.error || "Error al registrar salida", "Error", "❌");
    }
}

async function registerSub() {
    const plate = document.getElementById('sub-plate').value;
    const months = document.getElementById('sub-months').value;
    const type = document.getElementById('sub-type').value;

    if (!plate) return;

    const res = await callApi('subscribe_monthly', plate, type, months);

    if (res.success) {
        showSubTicketModal(res.data, plate);
    } else {
        showMessage(res.error, "Error", "❌");
    }
}

// === MODAL & PRINTING LOGIC === (Same as original)

// ENTRY TICKET
function showTicketModal(data) {
    const overlay = document.getElementById('ticket-modal-overlay');
    document.getElementById('ticket-plate').innerText = data.plate;
    document.getElementById('ticket-time').innerText = new Date(data.entry_time).toLocaleString();

    // Custom Headers/Footers
    const headers = overlay.getElementsByClassName('ticket-header-name');
    if (headers.length > 0) {
        headers[0].innerHTML = `<div style="font-size:1.0rem; font-weight:800">${currentSettings.business_name || 'Estacionamiento'}</div><div style="font-size:0.7rem">TICKET ENTRADA</div>`;
    }

    const footer = overlay.querySelector('.ticket-footer-info');
    if (footer) {
        footer.innerHTML = `<div style="font-size: 0.9rem; font-weight: bold; color: #000; margin-bottom: 2px;">${currentSettings.address || ''}</div><div style="font-size: 0.8rem;">${currentSettings.phone || ''}</div>`;
    }

    // Generate Barcode
    JsBarcode("#barcode", data.id.toString(), {
        format: "CODE128",
        lineColor: "#000",
        width: 2,
        height: 30,
        displayValue: true
    });

    overlay.style.display = 'flex';
}

function closeTicketModal() {
    document.getElementById('ticket-modal-overlay').style.display = 'none';
}

function printTicket() {
    window.print();
}

// EXIT TICKET
function showExitModal(data) {
    const overlay = document.getElementById('exit-modal-overlay');

    document.getElementById('out-plate').innerText = data.plate;
    document.getElementById('out-entry').innerText = new Date(data.entry_time).toLocaleTimeString();
    document.getElementById('out-exit').innerText = new Date(data.exit_time).toLocaleTimeString();

    const fmt = new Intl.NumberFormat('es-AR', { style: 'currency', currency: 'ARS' }).format(data.fee);
    document.getElementById('out-total').innerText = fmt;

    if (data.covered_by_subscription) {
        document.getElementById('out-promo').innerText = "(Cubierto por Abono Mensual)";
    } else {
        document.getElementById('out-promo').innerText = "Gracias por su visita";
    }

    // Custom Headers/Footers
    const headers = overlay.getElementsByClassName('ticket-header-name');
    if (headers.length > 0) {
        headers[0].innerHTML = `<div style="font-size:1.0rem; font-weight:800">${currentSettings.business_name || 'Estacionamiento'}</div><div style="font-size:0.7rem">TICKET SALIDA</div>`;
    }

    const footer = overlay.querySelector('.ticket-footer-info');
    if (footer) {
        footer.innerHTML = `<div style="font-size: 0.9rem; font-weight: bold; color: #000; margin-bottom: 2px;">${currentSettings.address || ''}</div><div style="font-size: 0.8rem;">${currentSettings.phone || ''}</div>`;
    }

    overlay.style.display = 'flex';
}

function closeExitModal() {
    document.getElementById('exit-modal-overlay').style.display = 'none';
    document.getElementById('exit-result').innerText = ""; // Clear text message
}

function printExitTicket() {
    window.print();
}

// === CONFIGURATION ===
let currentRates = {};
let currentSettings = {
    business_name: "Estacionamiento TOTI",
    address: "",
    phone: "",
    capacity: 30
};

async function loadSettings() {
    const res = await callApi('get_settings');
    if (res.success) {
        currentSettings = res.data;
        applySettings();
    }
}

function applySettings() {
    // Update Main Title
    const titleEl = document.getElementById('app-title');
    if (titleEl) {
        titleEl.innerText = currentSettings.business_name || "Estacionamiento";
    }
}

async function openConfig() {
    if (!(await promptAdminPassword())) return;

    // Load both rates and settings
    const rRates = await callApi('get_rates');
    const rSettings = await callApi('get_settings');

    if (rRates.success && rSettings.success) {
        currentRates = rRates.data;
        currentSettings = rSettings.data;

        // Populate inputs
        document.getElementById('cfg-name').value = currentSettings.business_name || '';
        document.getElementById('cfg-address').value = currentSettings.address || '';
        document.getElementById('cfg-phone').value = currentSettings.phone || '';
        document.getElementById('cfg-capacity').value = currentSettings.capacity || 30;
        document.getElementById('cfg-password').value = currentSettings.admin_password || '';

        renderConfigForm();
        document.getElementById('config-modal-overlay').style.display = 'flex';
    } else {
        showMessage("Error cargando configuración", "Error", "❌");
    }
}

function closeConfig() {
    document.getElementById('config-modal-overlay').style.display = 'none';
}

function renderConfigForm() {
    const container = document.getElementById('config-form');
    container.innerHTML = '<h4>PRECIOS</h4>';

    for (const [vType, rates] of Object.entries(currentRates)) {
        const section = document.createElement('div');
        section.style.marginBottom = '15px';
        section.style.borderBottom = '1px solid #ddd';
        section.paddingBottom = '10px';

        const title = document.createElement('h5');
        title.innerText = vType.toUpperCase();
        title.style.marginBottom = '5px';
        section.appendChild(title);

        const grid = document.createElement('div');
        grid.style.display = 'grid';
        grid.style.gridTemplateColumns = '1fr 1fr';
        grid.style.gap = '5px';

        // Fields
        const map = {
            'half_hour': 'Media Hora',
            'hour': 'Hora',
            'day': 'Día',
            'month': 'Mensual'
        };

        for (const [key, label] of Object.entries(map)) {
            const wrap = document.createElement('div');
            const l = document.createElement('label');
            l.innerText = label;
            l.style.fontSize = '0.7rem';
            l.style.display = 'block';

            const inp = document.createElement('input');
            inp.type = 'number';
            inp.value = rates[key];
            inp.className = 'glass-input';
            inp.style.background = '#f0f0f0';
            inp.style.color = '#000';
            inp.style.width = '100%';
            inp.onchange = (e) => {
                currentRates[vType][key] = parseFloat(e.target.value);
            };

            wrap.appendChild(l);
            wrap.appendChild(inp);
            grid.appendChild(wrap);
        }

        section.appendChild(grid);
        container.appendChild(section);
    }
}

async function saveConfig() {
    if (!(await showConfirm("¿Desea guardar los cambios realizados en la configuración?", "Confirmar Guardado"))) return;

    // Grab settings
    const newSettings = {
        business_name: document.getElementById('cfg-name').value,
        address: document.getElementById('cfg-address').value,
        phone: document.getElementById('cfg-phone').value,
        capacity: parseInt(document.getElementById('cfg-capacity').value) || 30,
        admin_password: document.getElementById('cfg-password').value || 'admin'
    };

    const resR = await callApi('update_rates', currentRates);
    const resS = await callApi('update_settings', newSettings);

    if (resR.success && resS.success) {
        await showMessage("Configuración actualizada correctamente", "Éxito", "✅");
        currentSettings = newSettings;
        applySettings();
        fetchStatus(); // Refresh map in case capacity changed
        closeConfig();
    } else {
        showMessage("Error al guardar: " + (resR.error || resS.error), "Error", "❌");
    }
}

// === SUBSCRIPTIONS LIST ===
async function openSubsModal() {
    const res = await callApi('get_subscriptions');
    if (res.success) {
        renderSubsList(res.data);
        document.getElementById('subs-modal-overlay').style.display = 'flex';
    } else {
        showMessage("Error cargando suscripciones", "Error", "❌");
    }
}

function closeSubsModal() {
    document.getElementById('subs-modal-overlay').style.display = 'none';
}

function renderSubsList(subs) {
    const list = document.getElementById('subs-list');
    list.innerHTML = '';

    if (subs.length === 0) {
        list.innerHTML = '<p style="text-align:center; color:#666;">No hay suscripciones activas.</p>';
        return;
    }

    // Sort by expiration ascending
    subs.sort((a, b) => new Date(a.valid_until_iso) - new Date(b.valid_until_iso));

    const table = document.createElement('table');
    table.style.width = '100%';
    table.style.borderCollapse = 'collapse';
    table.style.fontSize = '0.9rem';

    table.innerHTML = `
        <thead style="border-bottom: 2px solid #000;">
            <tr>
                <th style="padding: 8px; text-align: left;">Patente</th>
                <th style="padding: 8px; text-align: left;">Vence</th>
                <th style="padding: 8px; text-align: right;">Estado</th>
                <th style="padding: 8px; text-align: center;">Acción</th>
            </tr>
        </thead>
        <tbody></tbody>
    `;

    const tbody = table.querySelector('tbody');
    const now = new Date();

    subs.forEach(s => {
        const tr = document.createElement('tr');
        tr.style.borderBottom = '1px solid #eee';

        const expiry = new Date(s.valid_until_iso);
        const daysLeft = Math.ceil((expiry - now) / (1000 * 60 * 60 * 24));

        let statusColor = 'green';
        let statusText = 'Activo';

        if (daysLeft < 0) {
            statusColor = 'red';
            statusText = 'Vencido';
        } else if (daysLeft <= 3) {
            statusColor = 'orange';
            statusText = `Vence en ${daysLeft} días`;
        }

        tr.innerHTML = `
            <td style="padding: 8px; font-weight: bold;">${s.plate}</td>
            <td style="padding: 8px;">${s.valid_until_friendly}</td>
            <td style="padding: 8px; text-align: right; color: ${statusColor}; font-weight: bold;">${statusText}</td>
            <td style="padding: 8px; text-align: center;">
                <button onclick="deleteSubscription('${s.plate}')" style="background:#ffdddd; color:red; border:1px solid red; border-radius:4px; cursor:pointer;">X</button>
            </td>
        `;
        tbody.appendChild(tr);
    });

    list.appendChild(table);
}

async function deleteSubscription(plate) {
    if (!(await showConfirm(`¿Está seguro de eliminar la suscripción para el vehículo ${plate}?`, "Confirmar Eliminación"))) return;

    if (!(await promptAdminPassword())) return;

    const res = await callApi('unsubscribe_monthly', plate);
    if (res.success) {
        openSubsModal(); // Refresh list
    } else {
        showMessage("Error: " + res.error, "Error", "❌");
    }
}

// SUB TICKET MODAL FUNCTIONS
function showSubTicketModal(data, plate) {
    const overlay = document.getElementById('sub-ticket-modal-overlay');
    document.getElementById('sub-ticket-plate').innerText = plate;
    document.getElementById('sub-ticket-expiry').innerText = data.valid_until;

    const fmt = new Intl.NumberFormat('es-AR', { style: 'currency', currency: 'ARS' }).format(data.price);
    document.getElementById('sub-ticket-price').innerText = fmt;

    // Generate Barcode for the plate
    JsBarcode("#sub-barcode", plate, {
        format: "CODE128",
        lineColor: "#000",
        width: 2,
        height: 30,
        displayValue: true
    });

    overlay.style.display = 'flex';
}

function closeSubTicketModal() {
    document.getElementById('sub-ticket-modal-overlay').style.display = 'none';
}

function printSubTicket() {
    window.print();
}

// DAILY REPORT FUNCTIONS
async function openDailyReport() {
    const res = await callApi('report_daily');
    if (res.success) {
        renderDailyReport(res.data);
        document.getElementById('daily-report-modal-overlay').style.display = 'flex';
    } else {
        showMessage("Error cargando reporte", "Error", "❌");
    }
}

function closeDailyReport() {
    document.getElementById('daily-report-modal-overlay').style.display = 'none';
}

function renderDailyReport(data) {
    // Header Stats
    const fmtTotal = new Intl.NumberFormat('es-AR', { style: 'currency', currency: 'ARS' }).format(data.total);
    document.getElementById('caja-total').innerText = fmtTotal;
    document.getElementById('caja-count').innerText = data.tickets.length;

    const list = document.getElementById('caja-list');
    list.innerHTML = '';

    if (data.tickets.length === 0) {
        list.innerHTML = '<p style="text-align:center; color:#666; margin-top:20px;">Aún no hay movimientos hoy.</p>';
        return;
    }

    // Sort descending by exit time
    data.tickets.sort((a, b) => new Date(b.exit_time) - new Date(a.exit_time));

    const table = document.createElement('table');
    table.style.width = '100%';
    table.style.borderCollapse = 'collapse';
    table.style.fontSize = '0.85rem';

    table.innerHTML = `
        <thead style="border-bottom: 2px solid #000; font-family: 'Roboto Mono', monospace;">
            <tr>
                <th style="padding: 8px; text-align: left;">Hora Salida</th>
                <th style="padding: 8px; text-align: left;">Patente</th>
                <th style="padding: 8px; text-align: left;">Tipo</th>
                <th style="padding: 8px; text-align: right;">Cobrado</th>
            </tr>
        </thead>
        <tbody style="font-family: 'Inter', sans-serif;"></tbody>
    `;

    const tbody = table.querySelector('tbody');

    data.tickets.forEach(t => {
        const tr = document.createElement('tr');
        tr.style.borderBottom = '1px solid #eee';

        const exitTime = new Date(t.exit_time).toLocaleTimeString();
        const fmtFee = new Intl.NumberFormat('es-AR', { style: 'currency', currency: 'ARS' }).format(t.fee);

        tr.innerHTML = `
            <td style="padding: 8px;">${exitTime}</td>
            <td style="padding: 8px; font-weight: bold;">${t.plate}</td>
            <td style="padding: 8px; color: #666;">${t.vehicle_type}</td>
            <td style="padding: 8px; text-align: right; font-weight: bold;">${fmtFee}</td>
        `;
        tbody.appendChild(tr);
    });

    list.appendChild(table);
}


// Initial load
// Use a gentle timeout to ensure pywebview is ready
setTimeout(() => {
    checkDemoStatus();
    loadSettings();
    fetchStatus();
    fetchRevenue();
    setInterval(fetchStatus, 5000); // Poll status every 5s
}, 1000);

async function checkDemoStatus() {
    const res = await callApi('get_demo_status');
    if (res.success && res.data.is_demo) {
        // Show badge in header
        const badge = document.getElementById('demo-badge');
        if (badge) badge.style.display = 'inline-block';

        if (res.data.expired) {
            document.getElementById('demo-expired-overlay').style.display = 'flex';
        } else {
            // Show bottom banner
            const banner = document.getElementById('demo-banner');
            if (banner) {
                banner.style.display = 'block';
                document.getElementById('demo-days').innerText = res.data.remaining_days;
            }
        }
    }
}

async function showActivation() {
    await callApi('go_to_activation');
}

// Add Enter key listeners
document.addEventListener('DOMContentLoaded', () => {
    // Ingreso
    document.getElementById('entry-plate').addEventListener('keypress', function (e) {
        if (e.key === 'Enter') {
            registerEntry();
        }
    });

    // Salida (Scanner)
    document.getElementById('exit-identifier').addEventListener('keypress', function (e) {
        if (e.key === 'Enter') {
            registerExit();
        }
    });

    // Subscription Modal
    document.getElementById('sub-months').addEventListener('keypress', function (e) {
        if (e.key === 'Enter') {
            registerSub();
        }
    });
});

async function cancelEntry(event, id, plate) {
    event.stopPropagation(); // Stop click from triggering slot selection

    if (!(await showConfirm(`¿Está seguro de ANULAR la entrada del vehículo ${plate}?\n\nEsta acción eliminará el registro sin realizar el cobro.`, "Anular Entrada"))) {
        return;
    }

    if (!(await promptAdminPassword())) return;

    const res = await callApi('cancel_entry', id);

    if (res.success) {
        // alert("Entrada anulada"); // Optional, maybe too noisy
        fetchStatus(); // Refresh map
    } else {
        showMessage("Error al anular: " + res.error, "Error", "❌");
    }
}
