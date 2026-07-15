async function deleteAccount(event) {
    event.preventDefault();
    const form = document.getElementById('deleteAccountForm');
    const url = form.dataset.url;
    const formData = new FormData(form);

    fetch(url, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCSRFToken()
        },
        body: formData
    })
        .then(response => response.json())
        .then(data => {
            if (data.redirect_url) {
                window.location.href = data.redirect_url;
            } else {
                // manejar errores del form
                const errorDiv = document.getElementById('form-errors');
                errorDiv.innerHTML = '';
                if (data.errors) {
                    const template = document.getElementById('error-template');
                    for (let field in data.errors) {
                        for (let error of data.errors[field]) {
                            const errorElement = template.cloneNode(true);
                            errorElement.classList.remove('hidden');
                            errorElement.querySelector('#error-content').textContent = error;
                            errorDiv.appendChild(errorElement);
                        }
                    }
                }
            }
        });
}