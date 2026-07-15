function LoadBioFormData() {
    const template = document.getElementById('bioFormTemplate');
    const bio = template.getAttribute('data-bio') || '';
    document.getElementById('bio').value = bio;
}

function submitBioForm(e) {
    e.preventDefault();
    const url = e.target.getAttribute('data-url');
    document.getElementById('MessageBioContainer').innerHTML = '';

    fetch(url, {
        method: 'POST',
        body: new FormData(e.target),
        headers: { 'X-CSRFToken': getCSRFToken() }
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('MessageBioContainer').innerHTML = data.error;
                return;
            }
            const template = document.getElementById('bioFormTemplate');
            template.setAttribute('data-bio', data.bio);
            document.getElementById('bio-display').textContent = data.bio || '';
            closeModal();

        })
        .catch(() => {
            showNetworkError('MessageBioContainer');
        });

}

function deleteBio() {
    const url = document.getElementById('bioFormTemplate').getAttribute('data-delete-url');
    document.getElementById('MessageBioContainer').innerHTML = '';

    fetch(url, {
        method: 'POST',
        headers: { 'X-CSRFToken': getCSRFToken() }
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('MessageBioContainer').innerHTML = data.error;
                return;
            }
            const template = document.getElementById('bioFormTemplate');
            template.setAttribute('data-bio', '');
            document.getElementById('bio-display').textContent = '';
            closeModal();

        })
        .catch(() => {
            showNetworkError('MessageBioContainer');
        });
}