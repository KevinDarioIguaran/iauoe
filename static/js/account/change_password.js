function submitPasswordForm(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    fetch('/password/cambiar/', {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': getCSRFToken()
        }
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('oldPasswordError').textContent = data.details.old_password || '';
                document.getElementById('newPasswordError').textContent = data.details.new_password || '';
                document.getElementById('confirmPasswordError').textContent = data.details.new_password_confirm || '';
            } else {
                closeModal();
            }
        });
}
