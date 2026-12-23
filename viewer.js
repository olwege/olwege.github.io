// photo viewer: shows the photo named in the address (viewer.html#berlin-2026-1)
// with its caption. a click on the photo opens it in full size. the photos and
// their order come from photos.html.
fetch("photos.html")
  .then((response) => response.text())
  .then((html) => {
    const page = new DOMParser().parseFromString(html, "text/html");
    const photos = [...page.querySelectorAll("main figure")];
    const name = (photo) => photo.querySelector("a").getAttribute("href").split("#")[1];

    const previous = document.getElementById("previous");
    const next = document.getElementById("next");
    const link = document.getElementById("photo-link");
    const image = document.createElement("img");
    link.append(image);

    // on larger screens the photo gets the window height below its top, so it is
    // always shown whole. phones just show it at full width.
    const phone = window.matchMedia("(max-width: 40em)");
    function fit() {
      if (phone.matches) {
        image.style.maxHeight = "";
        return;
      }
      const top = link.getBoundingClientRect().top + window.scrollY;
      image.style.maxHeight = (window.innerHeight - top - 16) + "px";
    }

    function show() {
      let i = photos.findIndex((photo) => name(photo) === location.hash.slice(1));
      if (i === -1) i = 0;
      const photo = photos[i];
      const nextName = name(photos[(i + 1) % photos.length]);

      image.src = "photos/" + name(photo) + ".jpg";
      image.alt = photo.querySelector("img").alt;
      link.href = image.src;
      document.getElementById("caption").replaceChildren(
        ...photo.querySelector("figcaption").cloneNode(true).childNodes);
      document.getElementById("photo-name").textContent = name(photo);
      document.getElementById("counter").textContent = (i + 1) + " / " + photos.length;
      document.title = "oliver wege / photos / " + name(photo);
      previous.href = "#" + name(photos[(i - 1 + photos.length) % photos.length]);
      next.href = "#" + nextName;
    }

    window.addEventListener("hashchange", show);
    window.addEventListener("resize", fit);
    document.addEventListener("keydown", (event) => {
      if (event.key === "ArrowLeft") previous.click();
      if (event.key === "ArrowRight") next.click();
    });
    show();
    fit();
  });