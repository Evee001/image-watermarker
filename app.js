(() => {
  "use strict";

  const MAX_BYTES = 25 * 1024 * 1024;
  const TILE_GAP = 0.6; // gap between tiles, as a fraction of the mark size
  const JPEG_QUALITY = 0.92;

  const $ = (id) => document.getElementById(id);
  const canvas = $("canvas");
  const ctx = canvas.getContext("2d");
  const sliders = ["size", "opacity", "x", "y"];

  let base = null; // HTMLImageElement
  let logo = null; // HTMLImageElement
  let mode = "logo"; // "logo" | "text"

  function showError(message) {
    const el = $("error");
    el.textContent = message;
    el.hidden = !message;
  }

  /** Loads a user-chosen file into an Image without uploading it anywhere. */
  function loadImage(file) {
    return new Promise((resolve, reject) => {
      if (!file) return reject(new Error("No file chosen."));
      if (!file.type.startsWith("image/")) return reject(new Error("That file isn't an image."));
      if (file.size > MAX_BYTES) return reject(new Error("That image is over 25 MB."));
      const url = URL.createObjectURL(file);
      const img = new Image();
      img.onload = () => resolve(img);
      img.onerror = () => {
        URL.revokeObjectURL(url);
        reject(new Error("That file couldn't be read as an image."));
      };
      img.src = url;
    });
  }

  const value = (id) => Number($(id).value) / 100;

  /** Builds the watermark as its own canvas so it can be stamped once or tiled. */
  function buildMark() {
    const width = Math.max(1, Math.round(canvas.width * value("size")));
    if (mode === "logo") {
      if (!logo) return null;
      const height = Math.max(1, Math.round(width * (logo.naturalHeight / logo.naturalWidth)));
      const c = Object.assign(document.createElement("canvas"), { width, height });
      c.getContext("2d").drawImage(logo, 0, 0, width, height);
      return c;
    }
    const text = $("markText").value.trim();
    if (!text) return null;
    const probe = document.createElement("canvas").getContext("2d");
    probe.font = "600 100px Georgia, serif";
    const fontSize = Math.max(8, (100 * width) / probe.measureText(text).width);
    const c = Object.assign(document.createElement("canvas"), { width, height: Math.ceil(fontSize * 1.3) });
    const m = c.getContext("2d");
    m.font = `600 ${fontSize}px Georgia, serif`;
    m.textBaseline = "middle";
    m.shadowColor = "rgba(0,0,0,0.35)";
    m.shadowBlur = fontSize * 0.08;
    m.fillStyle = $("markColor").value;
    m.fillText(text, 0, c.height / 2);
    return c;
  }

  function render() {
    sliders.forEach((id) => ($(`${id}Out`).textContent = `${$(id).value}%`));
    if (!base) return;
    canvas.width = base.naturalWidth;
    canvas.height = base.naturalHeight;
    ctx.globalAlpha = 1;
    ctx.drawImage(base, 0, 0);

    const mark = buildMark();
    if (mark) {
      ctx.globalAlpha = value("opacity");
      if ($("tile").checked) {
        const stepX = mark.width * (1 + TILE_GAP);
        const stepY = mark.height * (1 + TILE_GAP * 2);
        for (let y = 0; y < canvas.height; y += stepY) {
          const offset = (Math.round(y / stepY) % 2) * (stepX / 2);
          for (let x = -offset; x < canvas.width; x += stepX) ctx.drawImage(mark, x, y);
        }
      } else {
        const x = (canvas.width - mark.width) * value("x");
        const y = (canvas.height - mark.height) * value("y");
        ctx.drawImage(mark, x, y);
      }
      ctx.globalAlpha = 1;
    }
    canvas.hidden = false;
    $("empty").hidden = true;
    $("save").disabled = false;
  }

  async function setBase(file) {
    try {
      base = await loadImage(file);
      showError("");
      render();
    } catch (err) {
      showError(err.message);
    }
  }

  function setMode(next) {
    mode = next;
    $("tabLogo").setAttribute("aria-selected", String(next === "logo"));
    $("tabText").setAttribute("aria-selected", String(next === "text"));
    $("logoPane").hidden = next !== "logo";
    $("textPane").hidden = next !== "text";
    render();
  }

  function save() {
    const type = $("format").value;
    canvas.toBlob(
      (blob) => {
        if (!blob) return showError("Couldn't create the file. Try PNG instead.");
        const url = URL.createObjectURL(blob);
        const ext = type === "image/png" ? "png" : "jpg";
        Object.assign(document.createElement("a"), { href: url, download: `watermarked.${ext}` }).click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      },
      type,
      JPEG_QUALITY,
    );
  }

  $("baseInput").addEventListener("change", (e) => setBase(e.target.files[0]));
  $("markInput").addEventListener("change", async (e) => {
    try {
      logo = await loadImage(e.target.files[0]);
      showError("");
      render();
    } catch (err) {
      showError(err.message);
    }
  });
  [...sliders, "markText", "markColor", "tile"].forEach((id) => $(id).addEventListener("input", render));
  $("tabLogo").addEventListener("click", () => setMode("logo"));
  $("tabText").addEventListener("click", () => setMode("text"));
  $("save").addEventListener("click", save);

  const stage = $("stage");
  stage.addEventListener("dragover", (e) => {
    e.preventDefault();
    stage.classList.add("drag");
  });
  stage.addEventListener("dragleave", () => stage.classList.remove("drag"));
  stage.addEventListener("drop", (e) => {
    e.preventDefault();
    stage.classList.remove("drag");
    setBase(e.dataTransfer.files[0]);
  });

  render();
})();
