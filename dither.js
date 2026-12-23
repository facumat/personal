// Dithered previews: the page loads a tiny dithered copy of each image,
// and the first click swaps in the original.
//   <a class="dither" href="original">      second click opens the file
//   <span class="dither" data-full="original">   for images inside another link:
//                                            second click follows that link
// Previews are generated with tools/dither.py.
document.querySelectorAll(".dither").forEach(el => {
  const img = el.querySelector("img");
  const url = el.dataset.full || el.href;
  if (!img || !url) return;
  el.addEventListener("click", async e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    if (el.classList.contains("full")) return;
    e.preventDefault();
    if (el.classList.contains("loading")) return;
    el.classList.add("loading");
    const full = new Image();
    full.src = url;
    try {
      await full.decode();
      img.src = full.src;
      el.classList.add("full");
    } catch {
      if (el.href) location.href = el.href;
    }
    el.classList.remove("loading");
  });
});
