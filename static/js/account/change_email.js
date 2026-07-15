const changeEmailUrl = document.getElementById('changeEmailUrl').dataset.changeEmailUrl;
const checkEmailStatusUrl = document.getElementById('checkEmailStatusUrl').dataset.url;
const cancelEmailChangeUrl = document.getElementById('cancelEmailChangeUrl').dataset.url;


function checkEmailResendTime(remainingTime) {
}


function cancelEmailChange() {
}

function checkPendingEmailChange() {
    fetch(checkEmailStatusUrl, {
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
    .then(response => response.json())
    .then(data => {
        if (data.pending) {
            openModal('Confirma tu email', 'gmailCodeVerificationFormTemplate', 400);
            checkEmailResendTime(data.seconds_until_resend);
        }
    })
    .catch(() => {});
}

function submitEmailForm(e) {
    e.preventDefault();
    const formData = new FormData(e.target);

    fetch(changeEmailUrl, {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': getCSRFToken()
        }
    })
    .then(response => {
        if (response.status === 202) {
            openModal('Confirma tu email', 'gmailCodeVerificationFormTemplate', 400);
            document.getElementById('gmailCodeVerificationMessage').innerHTML = response.message;
        }
        return; 
    })
    .then(data => {
        if (data.error) {
            document.getElementById('emailMessage').innerHTML = data.error;
        }
        return;
    })
    .catch( () => {
        showNetworkError('emailMessage');
    });
}