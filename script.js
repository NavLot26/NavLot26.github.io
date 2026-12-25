const mediaDirectory = "contents/home/";
const collage = document.querySelector(".media-collage");
const mediaFilesElement = document.querySelector("#home-media-files");
const mediaFiles = mediaFilesElement
  ? JSON.parse(mediaFilesElement.textContent)
  : [];

if (collage) {
  const tileCount = Math.min(20, mediaFiles.length);

  function shuffle(items) {
    const shuffled = [...items];
    for (let index = shuffled.length - 1; index > 0; index -= 1) {
      const swapIndex = Math.floor(Math.random() * (index + 1));
      [shuffled[index], shuffled[swapIndex]] = [shuffled[swapIndex], shuffled[index]];
    }
    return shuffled;
  }

  function showMedia(tile, file) {
    tile.dataset.media = file;
    tile.replaceChildren();

    const source = `${mediaDirectory}${file}`;
    const media = document.createElement(
      file.toLowerCase().endsWith(".mp4") ? "video" : "img",
    );
    media.className = "collage-media";
    media.src = source;

    if (media instanceof HTMLVideoElement) {
      media.autoplay = true;
      media.muted = true;
      media.loop = true;
      media.playsInline = true;
      media.preload = "metadata";
    } else {
      media.alt = "";
      media.decoding = "async";
    }

    tile.append(media);
  }

  const shuffledFiles = shuffle(mediaFiles);
  const activeFiles = shuffledFiles.slice(0, tileCount);
  const queuedFiles = shuffledFiles.slice(tileCount);
  const tiles = [];

  for (let index = 0; index < tileCount; index += 1) {
    const tile = document.createElement("div");
    tile.className = "collage-tile";
    showMedia(tile, activeFiles[index]);
    tiles.push(tile);
    collage.append(tile);
  }

  function nextAvailableFile() {
    const visibleFiles = new Set(tiles.map((tile) => tile.dataset.media));

    for (let index = 0; index < queuedFiles.length; index += 1) {
      const candidate = queuedFiles.shift();
      if (!visibleFiles.has(candidate)) {
        return candidate;
      }
      queuedFiles.push(candidate);
    }

    console.error("The collage does not have enough unique files to fill its tiles.");
    return null;
  }

  function scheduleNextChange(tile) {
    window.setTimeout(() => {
      const nextFile = nextAvailableFile();
      if (nextFile) {
        queuedFiles.push(tile.dataset.media);
        showMedia(tile, nextFile);
      }
      scheduleNextChange(tile);
    }, 9000 + Math.random() * 2000);
  }

  if (queuedFiles.length > 0) {
    tiles.forEach((tile) => {
      window.setTimeout(
        () => scheduleNextChange(tile),
        Math.random() * 10_000,
      );
    });
  }
}