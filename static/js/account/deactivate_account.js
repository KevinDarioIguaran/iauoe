function submitDeactivateForm(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    fetch('/perfil/desactivar/', {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': getCSRFToken()
        }
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('confirmDeactivateError').textContent = data.details.confirm_text || data.error;
            } else {
                window.location.reload();
            }
        });
}
