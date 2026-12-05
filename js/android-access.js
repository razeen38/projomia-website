const androidAccessDialog = document.getElementById('android-access');

if (androidAccessDialog && typeof androidAccessDialog.showModal === 'function') {
  for (const trigger of document.querySelectorAll('[data-android-access]')) {
    trigger.setAttribute('aria-haspopup', 'dialog');
    trigger.setAttribute('aria-controls', androidAccessDialog.id);
    trigger.addEventListener('click', event => {
      if (event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) {
        return;
      }
      event.preventDefault();
      trigger.focus({ preventScroll: true });
      androidAccessDialog.showModal();
    });
  }
}
