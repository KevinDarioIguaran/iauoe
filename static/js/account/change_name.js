function loadNameFormData() {
    const template = document.getElementById('usernameFormTemplate');
    document.getElementById('firstName').value = template.getAttribute('data-first-name');
    document.getElementById('lastName').value = template.getAttribute('data-last-name');
}

function submitNameForm(e) {
    e.preventDefault();
    const url = e.target.getAttribute('data-url');
    document.getElementById('usernameMessageContainer').innerHTML = '';

    fetch(url, {
        method: 'POST',
        body: new FormData(e.target),
        headers: { 'X-CSRFToken': getCSRFToken() }
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('usernameMessageContainer').innerHTML = data.error;
                return;
            }
            const template = document.getElementById('usernameFormTemplate');
            template.setAttribute('data-first-name', data.first_name);
            template.setAttribute('data-last-name', data.last_name);
            document.getElementById('username-display').textContent = `${data.first_name} ${data.last_name}`;
            closeModal();

        })
        .catch(() => {
            showNetworkError('usernameMessageContainer');
        });
}