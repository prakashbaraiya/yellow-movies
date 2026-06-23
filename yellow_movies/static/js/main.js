document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("theme-toggle");
  const body = document.body;
  const favBtn = document.getElementById("fav-btn");
  const watchBtn = document.getElementById("watchlist-btn");
  const saved = localStorage.getItem("theme") || "light";
  body.className = saved;

  if (btn) {
    btn.addEventListener("click", () => {
      body.className = body.className === "light" ? "dark" : "light";
      localStorage.setItem("theme", body.className);
    });
  }

  // Helpers for lists stored in localStorage
  const getList = (k) => {
    try {
      return JSON.parse(localStorage.getItem(k) || "[]");
    } catch (e) {
      return [];
    }
  };
  const saveList = (k, v) => localStorage.setItem(k, JSON.stringify(v));

  const container = document.querySelector(".detail");
  const movieId =
    container && container.dataset ? container.dataset.movieId : null;

  const updateButton = (btnEl, listKey, id, labels) => {
    if (!btnEl) return;
    const list = getList(listKey);
    const exists = list.includes(id);
    btnEl.textContent = exists ? labels[1] : labels[0];
  };

  if (favBtn) {
    updateButton(favBtn, "favorites", movieId, [
      "Add to Favorites",
      "Remove from Favorites",
    ]);
    favBtn.addEventListener("click", () => {
      if (!movieId) return alert("Movie id not found");
      const key = "favorites";
      const list = getList(key);
      const idx = list.indexOf(movieId);
      if (idx === -1) {
        list.push(movieId);
        saveList(key, list);
        favBtn.textContent = "Remove from Favorites";
        alert("Added to favorites");
      } else {
        list.splice(idx, 1);
        saveList(key, list);
        favBtn.textContent = "Add to Favorites";
        alert("Removed from favorites");
      }
    });
  }

  if (watchBtn) {
    updateButton(watchBtn, "watchlist", movieId, [
      "Add to Watchlist",
      "Remove from Watchlist",
    ]);
    watchBtn.addEventListener("click", () => {
      if (!movieId) return alert("Movie id not found");
      const key = "watchlist";
      const list = getList(key);
      const idx = list.indexOf(movieId);
      if (idx === -1) {
        list.push(movieId);
        saveList(key, list);
        watchBtn.textContent = "Remove from Watchlist";
        alert("Added to watchlist");
      } else {
        list.splice(idx, 1);
        saveList(key, list);
        watchBtn.textContent = "Add to Watchlist";
        alert("Removed from watchlist");
      }
    });
  }
});
