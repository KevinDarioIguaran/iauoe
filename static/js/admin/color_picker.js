const colorPickers = {};

document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.color-picker-wrapper').forEach(wrapper => {
        const fieldName = wrapper.dataset.fieldName;
        const input = wrapper.querySelector('.color-hex-input');
        const initialColor = input.value || '#000000';
        const hsl = hexToHsl(initialColor);
        
        colorPickers[fieldName] = {
            hue: hsl.h,
            saturation: hsl.s,
            lightness: hsl.l,
            currentHex: initialColor,
            isDragging: false,
            dragTarget: null
        };
        
        const preview = wrapper.querySelector('.color-preview');
        preview.style.backgroundColor = initialColor;
        
        updateUI(fieldName);
    });
    
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.color-picker-wrapper')) {
            document.querySelectorAll('.color-picker-modal').forEach(modal => {
                modal.style.opacity = '0';
                modal.style.transform = 'translate(-50%, -50%) scale(0.92)';
                setTimeout(() => modal.classList.add('hidden'), 280);
            });
        }
    });

    document.addEventListener('mousemove', onGlobalMove);
    document.addEventListener('mouseup', onGlobalUp);
    document.addEventListener('touchmove', onGlobalMove, { passive: false });
    document.addEventListener('touchend', onGlobalUp);
    document.addEventListener('touchcancel', onGlobalUp);
});

let activeDrag = null; 

function getEventCoords(e) {
    if (e.touches && e.touches.length > 0) {
        return { clientX: e.touches[0].clientX, clientY: e.touches[0].clientY };
    }
    return { clientX: e.clientX, clientY: e.clientY };
}

function onGlobalMove(e) {
    if (!activeDrag) return;
    if (e.cancelable) e.preventDefault();

    const { fieldName, type, rect } = activeDrag;
    const { clientX, clientY } = getEventCoords(e);

    if (type === 'hue') {
        const x = Math.max(0, Math.min(clientX - rect.left, rect.width));
        const percentage = (x / rect.width) * 100;
        colorPickers[fieldName].hue = (percentage / 100) * 360;

        const wrapper = document.querySelector(`[data-field-name="${fieldName}"]`);
        wrapper.querySelector('.hue-thumb').style.left = percentage + '%';
        updateSLBackground(fieldName);
        updateCurrentColor(fieldName);
    } else if (type === 'sl') {
        const x = Math.max(0, Math.min(clientX - rect.left, rect.width));
        const y = Math.max(0, Math.min(clientY - rect.top, rect.height));

        colorPickers[fieldName].saturation = (x / rect.width) * 100;
        colorPickers[fieldName].lightness = 100 - ((y / rect.height) * 100);

        const wrapper = document.querySelector(`[data-field-name="${fieldName}"]`);
        wrapper.querySelector('.sl-thumb').style.left = ((x / rect.width) * 100) + '%';
        wrapper.querySelector('.sl-thumb').style.top = ((y / rect.height) * 100) + '%';
        updateCurrentColor(fieldName);
    }
}

function onGlobalUp() {
    if (!activeDrag) return;
    colorPickers[activeDrag.fieldName].isDragging = false;
    activeDrag = null;
}


function startHueDrag(e, fieldName) {
    if (e.cancelable) e.preventDefault();
    const slider = e.currentTarget;
    const rect = slider.getBoundingClientRect();
    activeDrag = { fieldName, type: 'hue', rect };
    colorPickers[fieldName].isDragging = true;
    onGlobalMove(e); 
}


function startSLDrag(e, fieldName) {
    if (e.cancelable) e.preventDefault();
    const area = e.currentTarget;
    const rect = area.getBoundingClientRect();
    activeDrag = { fieldName, type: 'sl', rect };
    colorPickers[fieldName].isDragging = true;
    onGlobalMove(e); 
}

function toggleColorPicker(fieldName) {
    const modal = document.getElementById(`color-picker-modal-${fieldName}`);
    const isHidden = modal.classList.contains('hidden');

    document.querySelectorAll('.color-picker-modal').forEach(m => {
        if (!m.classList.contains('hidden')) {
            m.style.opacity = '0';
            m.style.transform = 'translate(-50%, -50%) scale(0.92)';
            setTimeout(() => m.classList.add('hidden'), 280);
        }
    });

    if (isHidden) {
        modal.classList.remove('hidden');
        modal.style.opacity = '0';
        modal.style.transform = 'translate(-50%, -50%) scale(0.92)';
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                modal.style.opacity = '1';
                modal.style.transform = 'translate(-50%, -50%) scale(1)';
            });
        });
    }
}

function closeColorPicker(fieldName) {
    const modal = document.getElementById(`color-picker-modal-${fieldName}`);
    modal.style.opacity = '0';
    modal.style.transform = 'translate(-50%, -50%) scale(0.92)';
    setTimeout(() => modal.classList.add('hidden'), 280);
}

function updateSLBackground(fieldName) {
    const state = colorPickers[fieldName];
    const wrapper = document.querySelector(`[data-field-name="${fieldName}"]`);
    wrapper.querySelector('.sl-area').style.backgroundColor = `hsl(${state.hue}, 100%, 50%)`;
}

function updateCurrentColor(fieldName) {
    const state = colorPickers[fieldName];
    const hex = hslToHex(state.hue, state.saturation, state.lightness);
    state.currentHex = hex;

    const wrapper = document.querySelector(`[data-field-name="${fieldName}"]`);
    wrapper.querySelector('.current-color-box').style.backgroundColor = hex;
    wrapper.querySelector('.color-manual-input').value = hex.replace('#', '');
}

function setColor(fieldName, hexColor) {
    const hsl = hexToHsl(hexColor);
    colorPickers[fieldName].hue = hsl.h;
    colorPickers[fieldName].saturation = hsl.s;
    colorPickers[fieldName].lightness = hsl.l;
    colorPickers[fieldName].currentHex = hexColor;
    updateUI(fieldName);
}

function manualColorChange(fieldName, value) {
    let hex = value.replace(/[^0-9A-Fa-f]/g, '');
    if (hex.length === 3) hex = hex.split('').map(c => c + c).join('');
    if (hex.length === 6) {
        hex = '#' + hex.toLowerCase();
        const hsl = hexToHsl(hex);
        colorPickers[fieldName].hue = hsl.h;
        colorPickers[fieldName].saturation = hsl.s;
        colorPickers[fieldName].lightness = hsl.l;
        colorPickers[fieldName].currentHex = hex;
        updateUI(fieldName);
    }
}

function applyColor(fieldName) {
    const state = colorPickers[fieldName];
    const wrapper = document.querySelector(`[data-field-name="${fieldName}"]`);

    const preview = wrapper.querySelector('.color-preview');
    preview.style.transform = 'scale(1.15)';
    setTimeout(() => { preview.style.transform = ''; }, 300);

    wrapper.querySelector('.color-hex-input').value = state.currentHex;
    preview.style.backgroundColor = state.currentHex;
    wrapper.querySelector('.color-hex-text').textContent = state.currentHex;
    wrapper.querySelector('.color-hex-input').dispatchEvent(new Event('change', { bubbles: true }));

    closeColorPicker(fieldName);
}

function updateUI(fieldName) {
    const state = colorPickers[fieldName];
    const wrapper = document.querySelector(`[data-field-name="${fieldName}"]`);

    const huePercentage = (state.hue / 360) * 100;
    wrapper.querySelector('.hue-thumb').style.left = huePercentage + '%';

    updateSLBackground(fieldName);

    wrapper.querySelector('.sl-thumb').style.left = state.saturation + '%';
    wrapper.querySelector('.sl-thumb').style.top = (100 - state.lightness) + '%';

    const hex = hslToHex(state.hue, state.saturation, state.lightness);
    state.currentHex = hex;

    wrapper.querySelector('.color-manual-input').value = hex.replace('#', '');
    wrapper.querySelector('.current-color-box').style.backgroundColor = hex;
}

function hexToHsl(hex) {
    let r = parseInt(hex.slice(1, 3), 16) / 255;
    let g = parseInt(hex.slice(3, 5), 16) / 255;
    let b = parseInt(hex.slice(5, 7), 16) / 255;

    const max = Math.max(r, g, b);
    const min = Math.min(r, g, b);
    let h, s, l = (max + min) / 2;

    if (max === min) {
        h = s = 0;
    } else {
        const d = max - min;
        s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
        switch (max) {
            case r: h = ((g - b) / d + (g < b ? 6 : 0)) / 6; break;
            case g: h = ((b - r) / d + 2) / 6; break;
            case b: h = ((r - g) / d + 4) / 6; break;
        }
    }

    return { h: h * 360, s: s * 100, l: l * 100 };
}

function hslToHex(h, s, l) {
    l /= 100;
    const a = s * Math.min(l, 1 - l) / 100;
    const f = n => {
        const k = (n + h / 30) % 12;
        const color = l - a * Math.max(Math.min(k - 3, 9 - k, 1), -1);
        return Math.round(255 * color).toString(16).padStart(2, '0');
    };
    return `#${f(0)}${f(8)}${f(4)}`;
}