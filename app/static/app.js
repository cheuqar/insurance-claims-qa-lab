const lineList = document.querySelector("[data-expense-lines]");
if (lineList) {
  const template = document.querySelector("[data-expense-template]");
  let nextIndex = lineList.children.length;

  function updatePositions() {
    const positions = lineList.querySelectorAll("[data-position]");
    positions.forEach((node, index) => { node.textContent = index + 1; });
  }

  document.querySelector("[data-add-line]").addEventListener("click", () => {
    const nextPosition = lineList.children.length + 1;
    const fragment = document.createElement("template");
    fragment.innerHTML = template.innerHTML
      .replaceAll("__INDEX__", String(nextIndex++))
      .replaceAll("__POSITION__", String(nextPosition));
    lineList.append(fragment.content);
    lineList.lastElementChild.querySelector("select").focus();
  });

  lineList.addEventListener("click", (event) => {
    const remove = event.target.closest("[data-remove-line]");
    if (!remove) return;
    const line = remove.closest("[data-line]");
    const destination = line.nextElementSibling ?? line.previousElementSibling;
    line.remove();
    updatePositions();
    (destination?.querySelector("select") ?? document.querySelector("[data-add-line]")).focus();
  });
}

for (const button of document.querySelectorAll("[data-print]")) {
  button.addEventListener("click", () => window.print());
}
