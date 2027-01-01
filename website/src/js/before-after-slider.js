function clamp(value) {
  return Math.min(100, Math.max(0, value));
}

function setSliderValue(root, value) {
  const next = clamp(value);
  const after = root.querySelector("[data-ba-after]");
  const line = root.querySelector("[data-ba-line]");
  const handle = root.querySelector("[data-ba-handle]");
  if (after) after.style.clipPath = `inset(0 0 0 ${next}%)`;
  if (line) line.style.left = `${next}%`;
  if (handle) handle.setAttribute("aria-valuenow", String(Math.round(next)));
  root.dataset.baValue = String(next);
}

function valueFromPointer(stage, clientX) {
  const rect = stage.getBoundingClientRect();
  if (!rect.width) return 50;
  return ((clientX - rect.left) / rect.width) * 100;
}

function bindSlider(root) {
  const stage = root.querySelector("[data-ba-stage]");
  const handle = root.querySelector("[data-ba-handle]");
  if (!stage || !handle) return;

  setSliderValue(root, 50);

  const onPointer = (event) => {
    setSliderValue(root, valueFromPointer(stage, event.clientX));
  };

  stage.addEventListener("pointerdown", (event) => {
    stage.setPointerCapture(event.pointerId);
    onPointer(event);
    handle.focus();
  });
  stage.addEventListener("pointermove", (event) => {
    if (!stage.hasPointerCapture(event.pointerId)) return;
    onPointer(event);
  });
  stage.addEventListener("pointerup", (event) => {
    if (stage.hasPointerCapture(event.pointerId)) {
      stage.releasePointerCapture(event.pointerId);
    }
  });
  stage.addEventListener("pointercancel", (event) => {
    if (stage.hasPointerCapture(event.pointerId)) {
      stage.releasePointerCapture(event.pointerId);
    }
  });

  handle.addEventListener("keydown", (event) => {
    const current = Number(root.dataset.baValue || "50");
    if (event.key === "ArrowLeft") {
      event.preventDefault();
      setSliderValue(root, current - 5);
    } else if (event.key === "ArrowRight") {
      event.preventDefault();
      setSliderValue(root, current + 5);
    } else if (event.key === "Home") {
      event.preventDefault();
      setSliderValue(root, 0);
    } else if (event.key === "End") {
      event.preventDefault();
      setSliderValue(root, 100);
    }
  });
}

export function initBeforeAfterSlider() {
  document.querySelectorAll("[data-ba-slider]").forEach(bindSlider);
}
