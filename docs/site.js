/* Knilist website interactions and live GitHub releases loader. */
(function () {
  "use strict";

  const REPO = "abdul-rafay-mirza/Knilist";
  const RELEASES_API = "https://api.github.com/repos/" + REPO + "/releases?per_page=20";
  const RELEASES_PAGE = "https://github.com/" + REPO + "/releases";

  /* ── Mobile navigation ──────────────────────────────────────────────── */

  const navToggle = document.querySelector(".nav-toggle");
  const mobileMenu = document.getElementById("mobile-menu");

  if (navToggle && mobileMenu) {
    navToggle.addEventListener("click", () => {
      const open = mobileMenu.classList.toggle("is-open");
      navToggle.setAttribute("aria-expanded", String(open));
    });

    mobileMenu.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        mobileMenu.classList.remove("is-open");
        navToggle.setAttribute("aria-expanded", "false");
      });
    });

    window.addEventListener("resize", () => {
      if (window.innerWidth > 820) {
        mobileMenu.classList.remove("is-open");
        navToggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* ── Reveal-on-scroll ───────────────────────────────────────────────── */

  const revealEls = document.querySelectorAll(".reveal");
  if (revealEls.length) {
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add("is-visible");
              io.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.08, rootMargin: "0px 0px -30px 0px" }
      );
      revealEls.forEach((el) => io.observe(el));
    } else {
      revealEls.forEach((el) => el.classList.add("is-visible"));
    }
  }

  /* ── Copy buttons ───────────────────────────────────────────────────── */

  document.querySelectorAll("[data-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const text = btn.getAttribute("data-copy") || "";
      try {
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(text);
        } else {
          const area = document.createElement("textarea");
          area.value = text;
          area.style.position = "fixed";
          area.style.opacity = "0";
          document.body.appendChild(area);
          area.select();
          document.execCommand("copy");
          document.body.removeChild(area);
        }
        const original = btn.textContent;
        btn.textContent = "Copied";
        setTimeout(() => {
          btn.textContent = original;
        }, 1500);
      } catch (_err) {
        btn.textContent = "Copy failed";
        setTimeout(() => {
          btn.textContent = "Copy";
        }, 1500);
      }
    });
  });

  /* ── Screenshot lightbox ────────────────────────────────────────────── */

  const lightbox = document.getElementById("lightbox");
  const shots = Array.from(document.querySelectorAll("[data-lightbox]"));

  if (lightbox && shots.length) {
    const lbImg = document.getElementById("lightbox-img");
    const lbCaption = document.getElementById("lightbox-caption");
    const closeBtn = lightbox.querySelector(".lightbox-close");
    const prevBtn = lightbox.querySelector(".lightbox-prev");
    const nextBtn = lightbox.querySelector(".lightbox-next");
    let current = 0;

    const show = (index) => {
      current = (index + shots.length) % shots.length;
      const trigger = shots[current];
      const img = trigger.querySelector("img");
      lbImg.src = img.currentSrc || img.src;
      lbImg.alt = img.alt || "";
      lbCaption.textContent = trigger.getAttribute("data-caption") || "";
    };

    const open = (index) => {
      show(index);
      lightbox.classList.add("is-open");
      lightbox.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      if (closeBtn) closeBtn.focus();
    };

    const close = () => {
      lightbox.classList.remove("is-open");
      lightbox.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
    };

    shots.forEach((shot, index) => {
      shot.addEventListener("click", () => open(index));
    });

    if (closeBtn) closeBtn.addEventListener("click", close);
    if (prevBtn) prevBtn.addEventListener("click", () => show(current - 1));
    if (nextBtn) nextBtn.addEventListener("click", () => show(current + 1));

    lightbox.addEventListener("click", (event) => {
      if (event.target === lightbox) close();
    });

    document.addEventListener("keydown", (event) => {
      if (!lightbox.classList.contains("is-open")) return;
      if (event.key === "Escape") close();
      if (event.key === "ArrowLeft") show(current - 1);
      if (event.key === "ArrowRight") show(current + 1);
    });
  }

  /* ── GitHub releases helpers ────────────────────────────────────────── */

  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatBytes(bytes) {
    const n = Number(bytes) || 0;
    if (n <= 0) return "";
    const units = ["B", "KB", "MB", "GB"];
    const i = Math.min(Math.floor(Math.log(n) / Math.log(1024)), units.length - 1);
    const value = n / Math.pow(1024, i);
    return value.toFixed(value >= 100 || i === 0 ? 0 : 1) + " " + units[i];
  }

  function formatDate(iso) {
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return "";
    return new Intl.DateTimeFormat("en", {
      year: "numeric",
      month: "short",
      day: "numeric",
    }).format(date);
  }

  function classifyAsset(name) {
    const n = String(name || "").toLowerCase();
    if (n.indexOf("source code") !== -1) return "source";
    if (n.endsWith(".exe") || n.indexOf("windows") !== -1) return "windows";
    if (n.endsWith(".dmg") || n.indexOf("macos") !== -1 || n.indexOf("osx") !== -1) return "macos";
    if (n.endsWith(".flatpak") || n.endsWith(".appimage") || n.endsWith(".deb") || n.endsWith(".rpm") || n.indexOf("linux") !== -1) return "linux";
    return "other";
  }

  function kindLabel(kind) {
    switch (kind) {
      case "windows": return "Windows build";
      case "macos": return "macOS build";
      case "linux": return "Linux build";
      case "source": return "Source archive";
      default: return "Download";
    }
  }

  function assetIcon(kind) {
    switch (kind) {
      case "windows":
        return '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 5.5 10.5 4.4v7.1H3V5.5Zm8.4-1.3L21 2.7v8.8h-9.6V4.2ZM3 12.6h7.5v7.1L3 18.6v-6Zm8.4 0H21v8.7l-9.6-1.3v-7.4Z"/></svg>';
      case "macos":
        return '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.7 12.6c0-2.1 1.7-3.1 1.8-3.2-1-1.5-2.6-1.7-3.1-1.7-1.3-.1-2.6.8-3.3.8-.7 0-1.7-.8-2.8-.8-1.4 0-2.8.9-3.5 2.2-1.5 2.6-.4 6.5 1.1 8.6.7 1 1.6 2.2 2.7 2.1 1.1 0 1.5-.7 2.9-.7s1.7.7 2.9.7c1.2 0 2-1.1 2.7-2.2.9-1.3 1.2-2.5 1.2-2.6 0-.1-2.5-1-2.6-3.2ZM14.5 5.9c.6-.7 1-1.8.9-2.8-.9 0-2 .6-2.6 1.3-.6.6-1.1 1.7-.9 2.8 1 .1 2-.6 2.6-1.3Z"/></svg>';
      case "linux":
        return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg>';
      case "source":
        return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m8 7-5 5 5 5M16 7l5 5-5 5M13.5 4l-3 16"/></svg>';
      default:
        return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8Z"/><path d="M14 3v5h5"/></svg>';
    }
  }

  function renderInline(text) {
    return text
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  }

  function renderMarkdown(markdown) {
    if (!markdown) return "";
    const lines = escapeHtml(markdown).replace(/\r\n?/g, "\n").split("\n");
    let html = "";
    let inList = false;
    const closeList = () => {
      if (inList) {
        html += "</ul>";
        inList = false;
      }
    };
    lines.forEach((raw) => {
      const line = raw.trimEnd();
      if (!line.trim()) {
        closeList();
        return;
      }
      const heading = line.match(/^\s*#{1,6}\s+(.*)$/);
      if (heading) {
        closeList();
        html += "<h3>" + renderInline(heading[1]) + "</h3>";
        return;
      }
      const bullet = line.match(/^\s*[-*]\s+(.*)$/);
      if (bullet) {
        if (!inList) {
          html += "<ul>";
          inList = true;
        }
        html += "<li>" + renderInline(bullet[1]) + "</li>";
        return;
      }
      closeList();
      html += "<p>" + renderInline(line) + "</p>";
    });
    closeList();
    return html;
  }

  function pickAssets(release) {
    const assets = Array.isArray(release.assets) ? release.assets.slice() : [];
    const order = { windows: 0, macos: 1, linux: 2, other: 3, source: 4 };
    assets.sort((a, b) => {
      const ka = order[classifyAsset(a.name)] ?? 9;
      const kb = order[classifyAsset(b.name)] ?? 9;
      if (ka !== kb) return ka - kb;
      return String(a.name).localeCompare(String(b.name));
    });
    return assets;
  }

  function renderRelease(release, isLatest) {
    const assets = pickAssets(release);
    const tag = release.tag_name || release.name || "release";
    const title = release.name && release.name !== tag ? release.name : "Knilist " + tag;
    const published = formatDate(release.published_at || release.created_at);
    const prerelease = release.prerelease ? '<span class="latest-badge" style="border-color:rgba(245,197,66,.35);background:rgba(84,64,10,.4);color:#f5d77c">Pre-release</span>' : "";
    const latest = isLatest ? '<span class="latest-badge">Latest</span>' : "";

    const assetHtml = assets
      .map((asset) => {
        const kind = classifyAsset(asset.name);
        const metaBits = [kindLabel(kind), formatBytes(asset.size)].filter(Boolean).join(" · ");
        return (
          '<a class="asset" data-kind="' + kind + '" href="' + escapeHtml(asset.browser_download_url) + '">' +
            '<span class="asset-icon">' + assetIcon(kind) + "</span>" +
            '<span class="asset-info">' +
              '<span class="asset-name">' + escapeHtml(asset.name) + "</span>" +
              '<span class="asset-meta">' + escapeHtml(metaBits) + "</span>" +
            "</span>" +
            '<span class="asset-download" aria-hidden="true">' +
              '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/></svg>' +
            "</span>" +
          "</a>"
        );
      })
      .join("");

    return (
      '<article class="release-card' + (isLatest ? " latest" : "") + '" data-release="' + escapeHtml(tag) + '">' +
        '<div class="release-head">' +
          "<div>" +
            '<div class="release-title-row">' +
              '<h2 class="release-title">' + escapeHtml(title) + "</h2>" +
              '<span class="release-tag">' + escapeHtml(tag) + "</span>" +
              latest + prerelease +
            "</div>" +
          "</div>" +
          '<span class="release-meta">' + (published ? "Published " + escapeHtml(published) : "") + "</span>" +
        "</div>" +
        '<div class="release-body">' + renderMarkdown(release.body || "") + "</div>" +
        (assetHtml ? '<div class="asset-grid">' + assetHtml + "</div>" : "") +
        '<div class="release-foot">' +
          "<span>" + assets.length + " downloadable asset" + (assets.length === 1 ? "" : "s") + "</span>" +
          '<a href="' + escapeHtml(release.html_url) + '" target="_blank" rel="noopener">View on GitHub →</a>' +
        "</div>" +
      "</article>"
    );
  }

  function applyFilter(filter) {
    const list = document.getElementById("releases-list");
    const status = document.getElementById("releases-status");
    if (!list) return;
    const cards = Array.from(list.querySelectorAll(".release-card"));
    let visibleReleases = 0;

    cards.forEach((card) => {
      const assets = Array.from(card.querySelectorAll(".asset"));
      let visibleAssets = 0;
      assets.forEach((asset) => {
        const kind = asset.getAttribute("data-kind");
        const show = filter === "all" || kind === filter;
        asset.style.display = show ? "" : "none";
        if (show) visibleAssets += 1;
      });
      const visible = visibleAssets > 0;
      card.style.display = visible ? "" : "none";
      if (visible) visibleReleases += 1;
    });

    if (status) {
      const labels = {
        all: "all assets",
        windows: "Windows builds",
        macos: "macOS builds",
        linux: "Linux builds",
        source: "source archives",
      };
      status.textContent = visibleReleases
        ? "Showing " + visibleReleases + " release" + (visibleReleases === 1 ? "" : "s") + " · " + labels[filter]
        : "No releases match this filter.";
    }
  }

  function setupFilters() {
    const buttons = Array.from(document.querySelectorAll(".filter-btn"));
    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        buttons.forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");
        applyFilter(btn.getAttribute("data-filter") || "all");
      });
    });
  }

  function updateDownloadLinks(releases) {
    const published = (releases || []).filter((r) => !r.draft && !r.prerelease);
    const latest = published[0] || (releases || []).find((r) => !r.draft);
    if (!latest) return;

    document.querySelectorAll("[data-latest-version]").forEach((el) => {
      el.textContent = latest.tag_name || latest.name || el.textContent;
    });

    const assets = Array.isArray(latest.assets) ? latest.assets : [];
    const links = {
      windows: assets.find((a) => classifyAsset(a.name) === "windows"),
      macos: assets.find((a) => /\.dmg$/i.test(a.name) && /arm64|macos/i.test(a.name)) ||
             assets.find((a) => classifyAsset(a.name) === "macos" && /\.dmg$/i.test(a.name)) ||
             assets.find((a) => /macos/i.test(a.name) && /\.zip$/i.test(a.name)),
      linux: assets.find((a) => classifyAsset(a.name) === "linux"),
    };

    Object.keys(links).forEach((key) => {
      const asset = links[key];
      if (!asset) return;
      document.querySelectorAll('[data-download="' + key + '"]').forEach((el) => {
        el.setAttribute("href", asset.browser_download_url);
      });
    });
  }

  async function fetchReleases() {
    const response = await fetch(RELEASES_API, {
      headers: { Accept: "application/vnd.github+json" },
    });
    if (!response.ok) {
      throw new Error("GitHub releases request failed (" + response.status + ")");
    }
    const data = await response.json();
    if (!Array.isArray(data)) {
      throw new Error("Unexpected releases response");
    }
    return data;
  }

  function showReleasesError(list, status, err) {
    console.error("Knilist releases:", err);
    if (status) status.textContent = "Could not load releases";
    if (!list) return;
    list.innerHTML =
      '<div class="release-empty">' +
        "<h2>Releases are taking a short break</h2>" +
        "<p>We couldn't load the release list from GitHub right now. You can still view every release and download every asset directly on GitHub.</p>" +
        '<a class="btn btn-primary" href="' + RELEASES_PAGE + '" target="_blank" rel="noopener">View releases on GitHub</a>' +
      "</div>";
  }

  const releasesList = document.getElementById("releases-list");
  const releasesStatus = document.getElementById("releases-status");

  if (releasesList) {
    setupFilters();
    fetchReleases()
      .then((allReleases) => {
        const visible = allReleases.filter((r) => !r.draft);
        updateDownloadLinks(visible);
        if (!visible.length) {
          if (releasesStatus) releasesStatus.textContent = "No releases yet";
          releasesList.innerHTML =
            '<div class="release-empty">' +
              "<h2>No releases yet</h2>" +
              "<p>There are no published releases to show right now. Check back soon!</p>" +
              '<a class="btn btn-primary" href="' + RELEASES_PAGE + '" target="_blank" rel="noopener">Open GitHub releases</a>' +
            "</div>";
          return;
        }
        releasesList.innerHTML = visible
          .map((release, index) => renderRelease(release, index === 0))
          .join("");
        applyFilter(document.querySelector(".filter-btn.is-active")?.getAttribute("data-filter") || "all");
      })
      .catch((err) => showReleasesError(releasesList, releasesStatus, err));
  } else if (document.querySelector("[data-download]") || document.querySelector("[data-latest-version]")) {
    // Home page: enhance download buttons with direct links, but never block the page.
    fetchReleases()
      .then((allReleases) => updateDownloadLinks(allReleases.filter((r) => !r.draft)))
      .catch((err) => console.warn("Knilist: keeping fallback download links:", err));
  }
})();
