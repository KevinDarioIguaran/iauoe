(function () {
    const toggleBtn = document.getElementById('sidebar-toggle');
    const appContainer = document.getElementById('app-container');
    const icon = toggleBtn.querySelector('i');
    let isOpen = true;

    const savedState = localStorage.getItem('sidebarOpen');
    if (savedState !== null) {
        isOpen = savedState === 'true';
        if (!isOpen) {
            appContainer.classList.add('sidebar-collapsed');
            icon.classList.remove('fa-bars');
            icon.classList.add('fa-chevron-right');
        }
    }

    toggleBtn.addEventListener('click', function () {
        isOpen = !isOpen;

        if (isOpen) {
            appContainer.classList.remove('sidebar-collapsed');
            icon.classList.remove('fa-chevron-right');
            icon.classList.add('fa-bars');
        } else {
            appContainer.classList.add('sidebar-collapsed');
            icon.classList.remove('fa-bars');
            icon.classList.add('fa-chevron-right');
        }

        localStorage.setItem('sidebarOpen', isOpen);
    });
})();

function getCSRFToken() {
    let cookies = document.cookie.split(';');

    for (let cookie of cookies) {
        let [name, value] = cookie.trim().split('=');

        if (name === 'csrftoken') {
            return value;
        }
    }
}

function showNetworkError(targetShowId) {
    const errorTemplate = document.getElementById('network_error');
    const showTarget = document.getElementById(targetShowId);

    if (!errorTemplate || !showTarget) {
        return;
    }

    const clone = errorTemplate.content.cloneNode(true);
    showTarget.replaceChildren(clone);
    showTarget.classList.remove('hidden');
}


class MessageRenderer {
    static TYPES = ['error', 'success', 'warning', 'info'];

    constructor(messageType, content) {
        if (!MessageRenderer.TYPES.includes(messageType)) {
            throw new Error(`Tipo inválido: '${messageType}'. Opciones: ${MessageRenderer.TYPES}`);
        }
        this.messageType = messageType;
        this.content = this._parse(content);
    }

    _parse(content) {
        if (typeof content === 'string') return content;

        if (content && typeof content === 'object' && !Array.isArray(content)) {
            return Object.values(content)
                .flatMap(v => Array.isArray(v) ? v : [v])
                .join(' ');
        }

        if (Array.isArray(content)) {
            return content.map(String).join(' ');
        }

        return String(content);
    }

    render(targetId) {
        const template = document.getElementById(`${this.messageType}_message`);
        if (!template) throw new Error(`Template '${this.messageType}_message' no encontrado.`);

        const clone = template.content.cloneNode(true);
        const textEl = clone.querySelector(`[id$="_message_text"]`);
        if (textEl) textEl.textContent = this.content;

        const target = document.getElementById(targetId);
        if (!target) throw new Error(`Elemento '${targetId}' no encontrado.`);

        target.innerHTML = '';
        target.appendChild(clone);
    }
}

async function requestCameraPermission(videoId, errorId) {
    const overlay = document.getElementById('modalOverlay');
    const videoElement = overlay?.querySelector(`#${videoId}`) || document.getElementById(videoId);
    const errorElement = overlay?.querySelector(`#${errorId}`) || document.getElementById(errorId);

    if (!videoElement || !errorElement) {
        console.warn('Elemento no encontrado');
        return;
    }

    if (videoElement.srcObject) {
        stopCamera(videoId);
    }

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        new MessageRenderer('error', 'Tu navegador no soporta acceso a la cámara.')
            .render(errorElement.id);
        return;
    }

    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: {
                facingMode: "user"
            }
        });

        videoElement.srcObject = stream;
        videoElement.autoplay = true;
        videoElement.playsInline = true;
        videoElement.muted = true;

        videoElement.dataset.streamActive = "true";

    } catch (err) {
        console.error(err);

        let message = 'Error desconocido al acceder a la cámara.';

        switch (err.name) {
            case 'NotAllowedError':
                message = 'Permiso de cámara denegado o bloqueado.';
                break;
            case 'NotFoundError':
                message = 'No se encontró ninguna cámara.';
                break;
            case 'NotReadableError':
                message = 'La cámara está siendo usada por otra aplicación.';
                break;
            case 'OverconstrainedError':
                message = 'La cámara no cumple los requisitos solicitados.';
                break;
        }

        new MessageRenderer('warning', message)
            .render(errorElement.id);
    }
}

function stopCamera(videoId = 'cameraVideo') {
    const overlay = document.getElementById('modalOverlay');
    const videoElement = overlay?.querySelector(`#${videoId}`) || document.getElementById(videoId);

    if (!videoElement) return;

    const stream = videoElement.srcObject;

    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        videoElement.srcObject = null;
        videoElement.dataset.streamActive = "false";
    }
}

function isPhotoSizeValid(file) {
    return file.size <= 5 * 1024 * 1024;
}