let profileImage;
let previewImage;
let currentProfileImageData;
let defaultProfileImageUrl;
let privacyProfileImageData;
let privacyProfileImageUrl;

document.addEventListener("DOMContentLoaded", () => {
    profileImage = document.getElementById("profileImage");
    previewImage = document.getElementById("previewImage");

    currentProfileImageData = document.getElementById('currentProfileImageData');
    privacyProfileImageData = document.getElementById('privacyProfileImageData');
    privacyProfileImageUrl = document.getElementById('privacyProfileImageUrl');
    const defaultProfileImageData = document.getElementById('defaultProfileImageData');

    const currentUrl = currentProfileImageData?.dataset?.currentProfileImage || "";
    defaultProfileImageUrl = defaultProfileImageData?.dataset?.defaultProfilePhoto || "";

    profileImage.src = currentUrl || defaultProfileImageUrl;
    previewImage.src = currentUrl || defaultProfileImageUrl;
});

function loadPrivacyFormData() {
    requestAnimationFrame(() => {
        const privacy = privacyProfileImageData?.dataset?.privacy || 'public';

        document.querySelectorAll('#privacyForm input[name="privacy"]').forEach(radio => {
            radio.checked = radio.value === privacy;
        });

        const privacyIcon = document.getElementById('privacyIcon');
        if (privacyIcon) {
            privacyIcon.className = privacy === 'public'
                ? 'fa-solid fa-earth-americas text-[#C65D3B]'
                : 'fa-solid fa-lock text-[#C65D3B]';
        }
    });
}

function updateProfileImage(newPath, errorContainerId) {
    if (!newPath) {
        new MessageRenderer('error', 'No se pudo actualizar la foto de perfil.')
            .render(errorContainerId);
        return;
    }

    try {
        currentProfileImageData.dataset.currentProfileImage = newPath;

        const currentUrl = newPath;

        profileImage.onerror = null;

        profileImage.src = currentUrl || defaultProfileImageUrl;
        previewImage.src = currentUrl || defaultProfileImageUrl;

        profileImage.onerror = () => {
            profileImage.src = defaultProfileImageUrl;
            currentProfileImageData.dataset.currentProfileImage = '';

            new MessageRenderer('error', 'No se pudo cargar la nueva imagen.')
                .render(errorContainerId);
        };

    } catch {
        new MessageRenderer('error', 'Ocurrió un error al actualizar la foto de perfil.')
            .render(errorContainerId);
    }
}

function deleteProfileImage() {
    const url = document.getElementById('changeProfilePhotoTemplate').dataset.profile_image_delete_url;
    const submitBtn = document.getElementById('deleteBtn');

    if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i><span>Eliminando…</span>';
    }

    fetch(url, {
        method: 'DELETE',
        headers: {
            'X-CSRFToken': getCSRFToken(),
            'Content-Type': 'application/json'
        }
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('profileImageMessageContainer').innerHTML = data.error;
                return;
            }

            currentProfileImageData.dataset.currentProfileImage = '';

            profileImage.src = defaultProfileImageUrl;
            previewImage.src = defaultProfileImageUrl;

            closeModal();
        })
        .catch(() => {
            showNetworkError('profileImageMessageContainer');
        })
        .finally(() => {
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="fa-solid fa-trash"></i><span>Eliminar</span>';
            }
        });
}

function capturePhoto() {
    const overlay = document.getElementById('modalOverlay');
    const video = overlay?.querySelector('#cameraVideo') || document.getElementById('cameraVideo');

    if (!video || video.videoWidth === 0) {
        console.error("Video no listo");
        return;
    }

    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0);

    canvas.toBlob((blob) => {
        if (!blob) return;

        const file = new File([blob], 'camara.jpg', { type: 'image/jpeg' });

        window._capturedCameraFile = file;
        openModal('Cambiar foto de perfil', 'changeProfilePhotoTemplate', 400);

        requestAnimationFrame(() => {
            const fileInput = document.getElementById('profile_image');
            const submitBtn = document.getElementById('submitBtn');
            const previewImg = document.getElementById('previewImage');
            const previewIcon = document.getElementById('previewIcon');

            if (fileInput && window._capturedCameraFile) {
                const dataTransfer = new DataTransfer();
                dataTransfer.items.add(window._capturedCameraFile);
                fileInput.files = dataTransfer.files;
            }

            if (previewImg) {
                previewImg.src = URL.createObjectURL(file);
                previewImg.classList.remove('hidden');
            }

            if (previewIcon) previewIcon.classList.add('hidden');

            if (submitBtn) submitBtn.disabled = false;
        });

    }, 'image/jpeg');
}

function previewFile(inputOrFile) {
    let file;

    if (inputOrFile instanceof File) {
        file = inputOrFile;
    } else if (inputOrFile.files && inputOrFile.files[0]) {
        file = inputOrFile.files[0];
    } else {
        return false;
    }

    if (!isPhotoSizeValid(file)) {
        let errorMsg = new MessageRenderer('warning', 'El archivo es demasiado grande. El tamaño máximo permitido es de 5 MB.');
        errorMsg.render('profileImageMessageContainer');
        return false;
    }

    const url = URL.createObjectURL(file);
    document.getElementById('previewImage').src = url;
    document.getElementById('previewImage').classList.remove('hidden');
    document.getElementById('previewIcon').classList.add('hidden');

    enableSubmitButton();

    return true;
}

function enableSubmitButton() {
    const fileInput = document.getElementById('profile_image');
    const submitBtn = document.getElementById('submitBtn');
    submitBtn.disabled = !(fileInput.files && fileInput.files.length > 0);
}

function submitProfileImage() {
    const fileInput = document.getElementById('profile_image');
    if (!fileInput.files || !fileInput.files[0]) return;

    const url = document.getElementById('changeProfilePhotoTemplate').dataset.profile_image_change_url;
    const formData = new FormData();
    formData.append('profile_image', fileInput.files[0]);

    const submitBtn = document.getElementById('submitBtn');
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i><span>Guardando…</span>';

    fetch(url, {
        method: 'POST',
        headers: { 'X-CSRFToken': getCSRFToken() },
        body: formData,
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('profileImageMessageContainer').innerHTML = data.error;
                return;
            }
            if (data.profile_image_url) {
                updateProfileImage(data.profile_image_url, 'profileImageMessageContainer');
                closeModal();
            }
        })
        .catch(() => {
            showNetworkError('profileImageMessageContainer');
        });
}

function handleDrop(event) {
    event.preventDefault();

    const label = document.getElementById('dropZone');
    label.classList.remove('border-[#C65D3B]', 'bg-orange-50');

    const file = event.dataTransfer.files[0];
    if (!file) return;

    if (!file.type.startsWith('image/')) {
        new MessageRenderer('warning', 'Solo se permiten archivos de imagen.')
            .render('profileImageMessageContainer');
        return;
    }

    const valid = previewFile(file);
    if (!valid) return;

    const fileInput = document.getElementById('profile_image');
    const dataTransfer = new DataTransfer();
    dataTransfer.items.add(file);
    fileInput.files = dataTransfer.files;

    enableSubmitButton();
}

function updatePrivacyIcon(privacy) {
    const privacyIcon = document.getElementById('privacyIcon');
    if (!privacyIcon) return;
    privacyIcon.className = privacy === 'public'
        ? 'fa-solid fa-earth-americas text-[#C65D3B]'
        : 'fa-solid fa-lock text-[#C65D3B]';
}

function submitPrivacyForm(e) {
    e.preventDefault();
    const url = privacyProfileImageUrl.dataset.url;
    const formData = new FormData(e.target);

    const submitBtn = document.getElementById('privacyForm').querySelector('[type="submit"]');
    if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i><span>Guardando…</span>';
    }

    fetch(url, {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': getCSRFToken()
        }
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('privacyError').innerHTML = data.error;
                return;
            }
            const newPrivacy = formData.get('privacy');
            privacyProfileImageData.dataset.privacy = newPrivacy;
            updatePrivacyIcon(newPrivacy);
            openModal('Cambiar foto de perfil', 'changeProfilePhotoTemplate', 400);
        })
        .catch(() => {
            showNetworkError('privacyError');
        })
        .finally(() => {
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="fa-solid fa-check"></i><span>Guardar</span>';
            }
        });
}