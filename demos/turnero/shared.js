// Shared Logic for Turnero SGA (Medical Edition - V48)

function isAndroid() {
    return /Android/i.test(navigator.userAgent);
}

// Sincronización Maestra de IP (V50 - Client Read-Only)
async function syncServerIp() {
    let savedIp = localStorage.getItem('sga_server_ip');

    // Intentar sincronizar con el backend de Python (Windows EXE)
    if (window.pywebview && window.pywebview.api) {
        try {
            const pythonIp = await window.pywebview.api.get_ip();
            console.log("IP desde Python backend:", pythonIp);

            // Si Python tiene una IP válida, SIEMPRE usarla (es la fuente de verdad)
            // Los CLIENTES solo LEEN, nunca escriben (solo el servidor escribe su IP)
            if (pythonIp && pythonIp.trim() !== "" && pythonIp !== "undefined" && pythonIp !== "null") {
                console.log("✓ Usando IP desde archivo Python (servidor):", pythonIp);
                savedIp = pythonIp;
                localStorage.setItem('sga_server_ip', savedIp);
            }
            // Si Python NO tiene IP, usar la de localStorage pero NO guardarla en Python
            // (para evitar sobrescribir la IP del servidor)
        } catch (e) {
            console.error("Error sincronizando IP con Python:", e);
        }
    }

    return savedIp || "";
}

function getBaseUrl() {
    let savedIp = localStorage.getItem('sga_server_ip');
    console.log(`[getBaseUrl] IP guardada en localStorage: "${savedIp}"`);

    if (!savedIp || savedIp === "undefined" || savedIp === "null") savedIp = "";

    // Lógica Inteligente: Seleccionar Servidor según el entorno
    if (savedIp.trim() === "") {
        const currentHost = window.location.hostname;

        // Si el usuario entró por el túnel de JuanchOS
        if (currentHost.includes("serveo.net") || currentHost.includes("ngrok")) {
            console.log(`[getBaseUrl] Detectado entorno Producción/Túnel. Conectando a API Pública.`);
            return 'https://juanchos-api-v1.serveo.net';
        }

        // Si el usuario está abriendo el archivo localmente en tu PC
        console.log(`[getBaseUrl] Detectado entorno Local. Usando localhost.`);
        return 'http://127.0.0.1:5001';
    }

    savedIp = savedIp.trim().replace(/\/$/, "");

    let finalUrl;
    if (savedIp.startsWith('http')) {
        finalUrl = savedIp;
    } else if (savedIp.includes(':')) {
        finalUrl = `http://${savedIp}`;
    } else {
        // Si es solo una IP/Host, usamos el puerto 5001 por defecto
        finalUrl = `http://${savedIp}:5001`;
    }

    console.log(`[getBaseUrl] URL final construida: ${finalUrl}`);
    return finalUrl;
}

// Global Secret Click Controller
let globalSecretClicks = 0;
let globalLastClick = 0;
window.addEventListener('click', (e) => {
    const now = Date.now();
    if (now - globalLastClick > 2000) globalSecretClicks = 0;
    globalLastClick = now;
    globalSecretClicks++;
    if (globalSecretClicks >= 12) {
        const overlay = document.getElementById('configOverlay');
        if (overlay) overlay.style.display = 'flex';
        globalSecretClicks = 0;
    }
});

async function apiFetch(endpoint, options = {}) {
    const baseUrl = getBaseUrl();
    const url = `${baseUrl}${endpoint}`;

    console.log(`[apiFetch] Llamando a: ${url}`);

    // Timeout de 10 segundos para redes ocupadas
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000);

    try {
        const response = await fetch(url, {
            ...options,
            signal: controller.signal,
            mode: 'cors',
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        clearTimeout(timeoutId);

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.error || `HTTP Error: ${response.status}`);
        }
        return response;
    } catch (e) {
        clearTimeout(timeoutId);
        let errorMsg = e.message;
        if (e.name === 'AbortError') errorMsg = "Timeout (Servidor no responde)";
        else if (e.message.includes('Failed to fetch')) errorMsg = "Error de Red (IP/Port incorrectos)";

        console.error(`❌ Fallo al conectar con: ${url} ->`, errorMsg, e);

        // Actualizar el estado visual si existe el elemento
        const statusEl = document.getElementById('connectionStatus');
        if (statusEl) {
            statusEl.innerText = `● ERROR: ${errorMsg.toUpperCase()}`;
            statusEl.style.color = "#ef4444";
        }

        // Si hay error de red persistente y estamos en Android o local, mostramos el panel
        if (isAndroid() && (errorMsg.includes("network") || errorMsg.includes("fetch") || errorMsg.includes("responde") || errorMsg.includes("Timeout"))) {
            const overlay = document.getElementById('configOverlay');
            if (overlay) overlay.style.display = 'flex';
        }

        throw new Error(errorMsg);
    }
}

async function getState() {
    try {
        const resp = await apiFetch('/api/state');
        return await resp.json();
    } catch (e) {
        return { queue: [], active: [], history: [] };
    }
}

async function applyBranding() {
    try {
        const res = await apiFetch('/api/config/full');
        const config = await res.json();

        // Colores base
        if (config.primary_color) {
            document.documentElement.style.setProperty('--accent-primary', config.primary_color);
        }

        // Logo
        const logo = document.getElementById('systemLogo');
        if (logo) {
            logo.src = config.logo_url || 'logo_spina.png';
            logo.style.display = 'block';
        }

        // Licencia y Banner Demo (V47)
        try {
            const licRes = await apiFetch('/api/license/status');
            const lic = await licRes.json();

            if (lic.message && lic.message.includes("Modo Prueba")) {
                let banner = document.getElementById('demoBanner');
                if (!banner) {
                    banner = document.createElement('div');
                    banner.id = 'demoBanner';
                    Object.assign(banner.style, {
                        position: 'fixed', top: '0', left: '0', width: '100%',
                        background: '#fbbf24', color: '#000', textAlign: 'center',
                        fontSize: '12px', fontWeight: '900', padding: '4px 0',
                        zIndex: '10000', boxShadow: '0 2px 10px rgba(0,0,0,0.3)',
                        pointerEvents: 'none', textTransform: 'uppercase'
                    });
                    document.body.appendChild(banner);
                    document.body.style.paddingTop = '24px';
                }
                banner.innerText = `⚠️ ${lic.message} - SOFTWARE NO ACTIVADO`;
            }
        } catch (e) {
            console.warn("Check license banner error", e);
        }

        return config;
    } catch (e) {
        console.warn("Branding failed to load");
        return {};
    }
}

async function notify(ticket) {
    const audioMode = localStorage.getItem('sga_audio_mode') || 'speech';
    try {
        const code = ticket.code;
        const counterText = ticket.counter || '';
        const patientName = (ticket.meta && ticket.meta.full_name) ? ticket.meta.full_name : '';

        // 1. Reproducir sonido "Ding Dong"
        const audioEl = document.getElementById('notificationSound');
        if (audioEl) {
            audioEl.currentTime = 0;
            try { await audioEl.play(); } catch (e) { }
        }

        // 2. Si el audio está desactivado, terminamos
        if (audioMode === 'none' || audioMode === 'silent') return;

        // 3. Voz (TTS)
        setTimeout(() => {
            if ('speechSynthesis' in window) {
                window.speechSynthesis.cancel();

                let textToSay = "";
                const serviceName = (ticket.service || '').toLowerCase();

                // Lógica personalizada: 
                // RECEPCIÓN -> "Turno A 0 0 1..."
                // CONSULTORIO/DERIVADO -> "Juan Pérez..."
                if (serviceName.includes('recep') || serviceName.includes('admisi')) {
                    const spacedCode = code.split('').join(' ');
                    textToSay = `Turno. ${spacedCode}. ${counterText}`;
                } else if (patientName) {
                    textToSay = `${patientName}. ${counterText}`;
                } else {
                    const spacedCode = code.split('').join(' ');
                    textToSay = `Turno. ${spacedCode}. ${counterText}`;
                }

                const utterance = new SpeechSynthesisUtterance(textToSay);
                utterance.lang = 'es-ES';
                utterance.rate = 0.9;
                window.speechSynthesis.speak(utterance);
            }
        }, 800);
    } catch (e) { }
}

function testSound() {
    const audioEl = document.getElementById('notificationSound');
    if (audioEl) {
        audioEl.currentTime = 0;
        audioEl.play().catch(e => alert("Error al reproducir: " + e));
    }
}
window.testSound = testSound;

function printTicket(ticket) {
    const htmlContent = `
        <html>
        <head>
            <style>
                @page { margin: 0; }
                body { 
                    text-align: center; 
                    padding: 10px; 
                    font-family: 'Segoe UI', Arial, sans-serif; 
                    width: 100%;
                    margin: 0;
                    -webkit-print-color-adjust: exact;
                }
                .header { 
                    font-size: 14px; 
                    margin-bottom: 5px; 
                    font-weight: bold; 
                    text-transform: uppercase;
                    color: #000;
                }
                .code { 
                    font-size: 72px; 
                    font-weight: 900; 
                    margin: 5px 0; 
                    line-height: 1;
                    color: #000;
                }
                .service { 
                    font-size: 18px; 
                    margin-bottom: 10px; 
                    font-weight: bold;
                    color: #000;
                }
                .footer { 
                    font-size: 11px; 
                    margin-top: 10px; 
                    border-top: 1px dashed #000; 
                    padding-top: 8px;
                    color: #555;
                }
            </style>
        </head>
        <body>
            <div class="header">CENTRO DE OJOS SPINA</div>
            <div class="code">${ticket.code}</div>
            <div class="service">${ticket.service || 'Consulta'}</div>
            <div class="footer">
                ${new Date().toLocaleString('es-AR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' })} hs<br>
                <strong>SGA Turnero Pro</strong>
            </div>
            <script>
                // Solo auto-imprimir si NO estamos en ambiente pywebview (EXE manejará esto)
                window.onload = function() {
                    if (!window.pywebview) {
                        setTimeout(() => {
                            window.focus();
                            window.print();
                        }, 250);
                    }
                };
            </script>
        </body>
        </html>
    `;

    try {
        // 1. INTENTAR IMPRESIÓN SILENCIOSA (EXE WINDOWS)
        if (window.pywebview && window.pywebview.api && window.pywebview.api.print_ticket) {
            console.log("Enviando a impresión silenciosa EXE...");
            window.pywebview.api.print_ticket(htmlContent);
            return;
        }

        // 2. FALLBACK A IFRAME (ANDROID / NAVEGADOR)
        let iframe = document.getElementById('print-frame');
        if (!iframe) {
            iframe = document.createElement('iframe');
            iframe.id = 'print-frame';
            iframe.style.display = 'none';
            document.body.appendChild(iframe);
        }

        const doc = iframe.contentWindow.document;
        doc.open();
        doc.write(htmlContent);
        doc.close();

    } catch (e) {
        console.error("Print Error:", e);
        alert(`Error al enviar a impresión. El ticket generado fue: ${ticket.code}`);
    }
}

// Auto-hide Title Bar on Android
document.addEventListener('DOMContentLoaded', () => {
    if (isAndroid()) {
        const titleBar = document.getElementById('custom-title-bar');
        if (titleBar) {
            titleBar.style.display = 'none';
        }
        // Algunos archivos tienen padding-top en el body style directo para dejar espacio a la barra
        document.body.style.paddingTop = '0px';
    }
});

