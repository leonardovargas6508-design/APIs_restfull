document.addEventListener('DOMContentLoaded', function () {
  // toggle password visibility
  const toggleBtn = document.querySelector('.btn-toggle-pass');
  const passwordInput = document.querySelector('#password');
  if (toggleBtn && passwordInput) {
    toggleBtn.addEventListener('click', function () {
      if (passwordInput.type === 'password') {
        passwordInput.type = 'text';
        toggleBtn.textContent = 'Ocultar';
      } else {
        passwordInput.type = 'password';
        toggleBtn.textContent = 'Mostrar';
      }
      passwordInput.focus();
    });
  }

  // autofocus username in modal when opened
  const registerModal = document.getElementById('registerModal');
  if (registerModal) {
    registerModal.addEventListener('shown.bs.modal', function () {
      const ruser = document.getElementById('reg_username');
      if (ruser) ruser.focus();
    });
  }

  // simple client-side register validation (optional)
  const regForm = document.getElementById('registerForm');
  if (regForm) {
    regForm.addEventListener('submit', function (e) {
      const p = document.getElementById('reg_password').value || '';
      const c = document.getElementById('reg_confirm').value || '';
      if (p !== c) {
        e.preventDefault();
        alert('Las contraseñas no coinciden.');
      }
    });
  }
});