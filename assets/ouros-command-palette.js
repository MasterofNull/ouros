(() => {
  const dialog = document.createElement("dialog");
  dialog.className = "ouros-cmd-palette";
  dialog.setAttribute("aria-label", "Command palette");
  dialog.innerHTML = '<input type="search" aria-label="Filter commands" placeholder="Search commands" autofocus>';
  const input = dialog.querySelector("input");
  input.oninput = () => {
    for (const button of dialog.querySelectorAll("button")) {
      button.hidden = !button.textContent.toLowerCase().includes(input.value.trim().toLowerCase());
    }
  };
  dialog.onkeydown = event => {
    event.stopPropagation();
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      if (!event.repeat) dialog.close();
      return;
    }
    const items = [input, ...dialog.querySelectorAll("button:not([hidden])")];
    const index = items.indexOf(document.activeElement);
    if (event.key === "Enter" && index === 0) items[1]?.click();
    if (!["ArrowDown", "ArrowUp"].includes(event.key)) return;
    event.preventDefault();
    const step = event.key === "ArrowDown" ? 1 : -1;
    items[(index + step + items.length) % items.length].focus();
  };

  document.addEventListener("keydown", event => {
    if (!(event.ctrlKey || event.metaKey) || event.key.toLowerCase() !== "k") return;
    event.preventDefault();
    if (event.repeat) return;
    const help = document.getElementById("openSearch");
    if (help) {
      if (!document.querySelector("dialog[open]")) help.click();
      document.querySelector("dialog[open] input")?.focus();
      return;
    }
    if (dialog.open) return dialog.close();
    dialog.replaceChildren(input);
    for (const target of document.querySelectorAll("a[href], button:not(:disabled)")) {
      if (!target.getClientRects().length || dialog.contains(target)) continue;
      const label = target.getAttribute("aria-label") || target.innerText.trim() || target.title;
      if (!label) continue;
      const button = document.createElement("button");
      button.textContent = label;
      button.onclick = () => {
        dialog.close();
        target.click();
      };
      dialog.append(button);
    }
    input.value = "";
    document.body.append(dialog);
    dialog.showModal();
  });
})();
