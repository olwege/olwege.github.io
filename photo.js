// shows a random photo from photos.html in the top right corner of the home
// page, with its full caption. the photo opens in the viewer, "see more" the gallery.
fetch("photos.html")
  .then((response) => response.text())
  .then((html) => {
    const page = new DOMParser().parseFromString(html, "text/html");
    const photos = page.querySelectorAll("main figure");
    if (photos.length === 0) return;
    const photo = photos[Math.floor(Math.random() * photos.length)];

    const link = document.createElement("a");
    link.href = photo.querySelector("a").getAttribute("href");
    link.append(photo.querySelector("img").cloneNode());

    const more = document.createElement("a");
    more.href = "photos.html";
    more.textContent = "see more";

    const caption = photo.querySelector("figcaption").cloneNode(true);
    caption.append(document.createElement("br"), more);

    const figure = document.createElement("figure");
    figure.id = "random-photo";
    figure.append(link, caption);
    document.querySelector("header").prepend(figure);
  });
