{
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const root = document.documentElement;
  const nav = $("#site-nav");
  const navOpen = $("#nav-open");
  const navClose = $(".nav-close", nav);
  const navFilter = $("#nav-filter");
  const mobile = matchMedia("(max-width: 67.99rem)");

  function syncNavMode() {
    if (mobile.matches) {
      if (nav.open && !nav.matches(":modal")) nav.close();
    } else {
      if (nav.matches(":modal")) nav.close();
      nav.setAttribute("open", "");
      navOpen.setAttribute("aria-expanded", "false");
    }
  }

  function closeNav() {
    if (nav.matches(":modal")) nav.close();
    navOpen.setAttribute("aria-expanded", "false");
  }

  navOpen?.addEventListener("click", () => {
    if (!mobile.matches) return;
    nav.showModal();
    navOpen.setAttribute("aria-expanded", "true");
    navFilter.focus();
  });
  navClose?.addEventListener("click", closeNav);
  nav?.addEventListener("close", () => {
    navOpen.setAttribute("aria-expanded", "false");
    if (mobile.matches) navOpen.focus();
  });
  mobile.addEventListener("change", syncNavMode);
  syncNavMode();

  const navEntries = $$(".nav-entry", nav);
  const navGroups = $$(".nav-section", nav);
  const noNavMatches = $(".nav-empty", nav);
  navFilter?.addEventListener("input", () => {
    const terms = navFilter.value.toLocaleLowerCase().trim().split(/\s+/).filter(Boolean);
    for (const entry of navEntries) {
      const text = `${entry.textContent} ${entry.dataset.filter}`.toLocaleLowerCase();
      entry.hidden = !terms.every((term) => text.includes(term));
    }
    for (const group of navGroups) {
      group.hidden = !group.querySelector(".nav-entry:not([hidden])");
    }
    noNavMatches.hidden = navEntries.some((entry) => !entry.hidden);
  });

  const schemeButton = $("#scheme-toggle");
  const prefersDark = matchMedia("(prefers-color-scheme: dark)");
  function isDark() {
    return root.dataset.theme === "dark"
      || (root.dataset.theme === "system" && prefersDark.matches);
  }
  function updateSchemeButton() {
    const target = isDark() ? "light" : "dark";
    schemeButton.textContent = `${target[0].toUpperCase()}${target.slice(1)} mode`;
    schemeButton.setAttribute("aria-label", `Switch to ${target} mode`);
  }
  schemeButton?.addEventListener("click", () => {
    const next = isDark() ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("paperterminal-scheme", next); } catch {}
    updateSchemeButton();
  });
  prefersDark.addEventListener("change", updateSchemeButton);
  updateSchemeButton();

  const searchDialog = $("#search-dialog");
  const searchOpen = $("#search-open");
  const searchInput = $("#site-search");
  const searchResults = $("#search-results");
  const searchStatus = $("#search-status");
  let searchDocs;
  let previousFocus;
  let loadError = false;

  async function getSearchDocs() {
    if (searchDocs) return searchDocs;
    if (loadError) return [];
    try {
      const indexUrl = new URL(searchDialog.dataset.index, location.href);
      const response = await fetch(indexUrl);
      if (!response.ok) throw new Error("Search index request failed.");
      const index = await response.json();
      searchDocs = Array.isArray(index.docs) ? index.docs : [];
      searchDialog.dataset.root = new URL("../", indexUrl).href;
      return searchDocs;
    } catch {
      loadError = true;
      searchStatus.textContent = "The search index could not be loaded.";
      return [];
    }
  }

  function addResult(doc, siteRoot) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    const title = document.createElement("strong");
    const snippet = document.createElement("small");
    title.textContent = doc.title || "Untitled page";
    snippet.textContent = (doc.text || "").replace(/\s+/g, " ").trim().slice(0, 190);
    link.href = new URL(doc.location || "", siteRoot).href;
    link.append(title, snippet);
    item.append(link);
    searchResults.append(item);
  }

  async function runSearch() {
    const query = searchInput.value.toLocaleLowerCase().trim();
    searchResults.replaceChildren();
    if (!query) {
      searchStatus.textContent = "Type to search all pages.";
      return;
    }
    const docs = await getSearchDocs();
    if (!docs.length) {
      if (!loadError) searchStatus.textContent = "No pages are in the search index.";
      return;
    }
    const terms = query.split(/\s+/).filter(Boolean);
    const matches = docs
      .filter((doc) => !doc.location?.includes("#"))
      .map((doc) => ({ doc, text: `${doc.title} ${doc.text}`.toLocaleLowerCase() }))
      .filter(({ text }) => terms.every((term) => text.includes(term)))
      .slice(0, 12);
    if (!matches.length) {
      searchStatus.textContent = "No matching pages.";
      return;
    }
    searchStatus.textContent = `${matches.length} matching ${matches.length === 1 ? "page" : "pages"}.`;
    for (const { doc } of matches) addResult(doc, searchDialog.dataset.root);
  }

  searchOpen?.addEventListener("click", async () => {
    previousFocus = document.activeElement;
    searchDialog.showModal();
    searchInput.focus();
    await getSearchDocs();
    if (searchInput.value) runSearch();
  });
  searchInput?.addEventListener("input", runSearch);
  searchDialog?.addEventListener("close", () => previousFocus?.focus());
  searchDialog?.addEventListener("click", (event) => {
    if (event.target === searchDialog) searchDialog.close();
  });
  document.addEventListener("keydown", (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      if (!searchDialog.open) searchOpen.click();
    }
    if (event.key === "/" && !searchDialog.open
      && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) {
      event.preventDefault();
      searchDialog.showModal();
      searchInput.focus();
    }
  });
}
