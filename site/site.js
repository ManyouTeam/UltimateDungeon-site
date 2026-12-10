const english = document.documentElement.lang === 'en';
const copyLabels = english
  ? {done: 'Copied', success: 'Command copied', manual: 'Copy manually', selected: 'Command selected. Copy it manually.'}
  : {done: '已复制', success: '命令已复制', manual: '手动复制', selected: '已选中命令，请手动复制'};

const languageSwitch = document.querySelector('[data-language-switch]');
languageSwitch.addEventListener('click', () => {
  languageSwitch.hash = location.hash;
});

document.querySelectorAll('[data-copy]').forEach((button) => {
  const command = button.previousElementSibling;
  const status = button.nextElementSibling;
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(command.textContent);
      button.textContent = copyLabels.done;
      status.textContent = copyLabels.success;
    } catch {
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(command);
      selection.removeAllRanges();
      selection.addRange(range);
      button.textContent = copyLabels.manual;
      status.textContent = copyLabels.selected;
    }
  });
});
