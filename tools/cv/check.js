// Marks the pages whose text runs into the footer. build_cv.py reads the mark and warns.
window.addEventListener("load", () => {
  const overflowing = [];
  document.querySelectorAll(".page").forEach((page, index) => {
    const limit = page.querySelector("footer").getBoundingClientRect().top - 3;
    const bottom = Math.max(
      ...[...page.querySelectorAll("*")]
        .filter((el) => !el.closest("footer"))
        .map((el) => el.getBoundingClientRect().bottom)
    );
    if (bottom > limit) overflowing.push(index + 1);
  });
  document.documentElement.dataset.overflow = overflowing.join(",") || "none";
});
