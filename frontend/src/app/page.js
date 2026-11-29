
"use client";

import { useCallback, useEffect, useState } from "react";

const API = "http://localhost:8000";

const sections = {
  dashboard: {
    title: "Top 5 Intelligence",
    endpoint: `${API}/articles/top`,
  },
  news: {
    title: "Technology News",
    endpoint: `${API}/articles/tech-news`,
  },
  ai: {
    title: "AI Updates",
    endpoint: `${API}/articles/ai-updates`,
  },
  vulnerabilities: {
    title: "Vulnerabilities",
    endpoint: `${API}/articles/vulnerabilities`,
  },
};

const navigationItems = [
  { id: "dashboard", label: "Dashboard" },
  { id: "news", label: "Technology News" },
  { id: "ai", label: "AI Updates" },
  { id: "vulnerabilities", label: "Vulnerabilities" },
  { id: "watchlist", label: "Watchlist" },
  { id: "alerts", label: "Alerts" },
];

export default function Home() {
  const [activeSection, setActiveSection] = useState("dashboard");

  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [watchlist, setWatchlist] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [technology, setTechnology] = useState("");
  const [watchlistMessage, setWatchlistMessage] = useState("");
  const [watchlistLoading, setWatchlistLoading] = useState(false);

  // Fetch articles for the selected article section
  useEffect(() => {
    async function fetchArticles() {
      if (!sections[activeSection]) {
        setArticles([]);
        setLoading(false);
        setError("");
        return;
      }

      setLoading(true);
      setError("");

      try {
        const response = await fetch(sections[activeSection].endpoint);

        if (!response.ok) {
          throw new Error("Failed to fetch articles");
        }

        const data = await response.json();
        setArticles(data);
      } catch (err) {
        setError(err.message);
        setArticles([]);
      } finally {
        setLoading(false);
      }
    }

    fetchArticles();
  }, [activeSection]);

  // Fetch watchlist and alerts
  const fetchWatchlistAndAlerts = useCallback(async () => {
    try {
      const [watchlistResponse, alertsResponse] = await Promise.all([
        fetch(`${API}/watchlist/`),
        fetch(`${API}/alerts/`),
      ]);

      if (!watchlistResponse.ok || !alertsResponse.ok) {
        throw new Error("Failed to fetch watchlist or alerts");
      }

      const watchlistData = await watchlistResponse.json();
      const alertsData = await alertsResponse.json();

      setWatchlist(watchlistData);
      setAlerts(alertsData);
      setWatchlistMessage("");
    } catch (err) {
      setWatchlistMessage(err.message);
    }
  }, []);

  // Add a technology to the watchlist
  async function handleAddTechnology(event) {
    event.preventDefault();

    const cleanedTechnology = technology.trim();

    if (!cleanedTechnology) {
      setWatchlistMessage("Please enter a technology name.");
      return;
    }

    setWatchlistLoading(true);
    setWatchlistMessage("");

    try {
      const response = await fetch(`${API}/watchlist/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          technology: cleanedTechnology,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to add technology.");
      }

      setTechnology("");
      setWatchlistMessage("Technology added successfully.");
      await fetchWatchlistAndAlerts();
    } catch (err) {
      setWatchlistMessage(err.message);
    } finally {
      setWatchlistLoading(false);
    }
  }

  // Remove a technology from the watchlist
  async function handleDeleteTechnology(id) {
    setWatchlistLoading(true);
    setWatchlistMessage("");

    try {
      const response = await fetch(`${API}/watchlist/${id}`, {
        method: "DELETE",
      });

      if (!response.ok) {
        throw new Error("Failed to remove technology.");
      }

      setWatchlistMessage("Technology removed successfully.");
      await fetchWatchlistAndAlerts();
    } catch (err) {
      setWatchlistMessage(err.message);
    } finally {
      setWatchlistLoading(false);
    }
  }

  // Mark an alert as read
  async function handleMarkAlertRead(id) {
    try {
      const response = await fetch(`${API}/alerts/${id}/read`, {
        method: "PATCH",
      });

      if (!response.ok) {
        throw new Error("Failed to update alert.");
      }

      await fetchWatchlistAndAlerts();
    } catch (err) {
      setWatchlistMessage(err.message);
    }
  }

  return (
    <div className="min-h-screen bg-[#0b1120] text-slate-100 md:flex">

      {/* SIDEBAR */}
      <aside className="w-full border-b border-slate-800 bg-[#0f172a] p-5 md:min-h-screen md:w-64 md:border-b-0 md:border-r">
        <h1 className="text-lg font-bold">
          <span className="text-cyan-400">◈</span>{" "}
          Tech Intelligence
        </h1>

        <nav className="mt-8 space-y-2 text-sm">
          {navigationItems.map((item) => (
            <button
              key={item.id}
              onClick={() => {
                setActiveSection(item.id);

                if (item.id === "watchlist" || item.id === "alerts") {
                  fetchWatchlistAndAlerts();
                }
              }}
              className={`w-full rounded-lg px-4 py-3 text-left transition ${
                activeSection === item.id
                  ? "bg-cyan-400/10 text-cyan-300"
                  : "text-slate-400 hover:bg-slate-800 hover:text-white"
              }`}
            >
              {item.label}
            </button>
          ))}
        </nav>
      </aside>

      {/* MAIN CONTENT */}
      <main className="min-w-0 flex-1 p-6 md:p-8">

        <header className="flex flex-col gap-4 border-b border-slate-800 pb-6 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm text-slate-400">Daily overview</p>
            <h2 className="mt-1 text-2xl font-semibold">
              Intelligence Dashboard
            </h2>
          </div>

          <div className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300">
            Daily Tech Digest
          </div>
        </header>

        {/* WATCHLIST SECTION */}
        {activeSection === "watchlist" && (
          <section className="mt-8">
            <h3 className="text-lg font-semibold">Technology Watchlist</h3>

            <p className="mt-2 text-sm text-slate-400">
              Add technologies you want to monitor for relevant updates.
            </p>

            <form
              onSubmit={handleAddTechnology}
              className="mt-5 flex flex-col gap-3 sm:flex-row"
            >
              <input
                type="text"
                value={technology}
                onChange={(event) => setTechnology(event.target.value)}
                placeholder="Enter technology (e.g. Django)"
                className="min-w-0 flex-1 rounded-lg border border-slate-700 bg-[#0f172a] px-4 py-3 text-sm outline-none focus:border-cyan-400"
              />

              <button
                type="submit"
                disabled={watchlistLoading}
                className="rounded-lg bg-cyan-500 px-5 py-3 text-sm font-semibold text-slate-950 hover:bg-cyan-400 disabled:opacity-50"
              >
                {watchlistLoading ? "Please wait..." : "Add Technology"}
              </button>
            </form>

            {watchlistMessage && (
              <p className="mt-4 text-sm text-cyan-300">
                {watchlistMessage}
              </p>
            )}

            <div className="mt-6 space-y-3">
              <h4 className="font-medium text-slate-300">
                Monitored Technologies ({watchlist.length})
              </h4>

              {watchlist.length === 0 && (
                <p className="text-sm text-slate-400">
                  No technologies added yet.
                </p>
              )}

              {watchlist.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center justify-between gap-4 rounded-xl border border-slate-800 bg-[#0f172a] p-4"
                >
                  <span className="font-medium">{item.technology}</span>

                  <button
                    type="button"
                    disabled={watchlistLoading}
                    onClick={() => handleDeleteTechnology(item.id)}
                    className="text-sm text-red-400 hover:text-red-300 disabled:opacity-50"
                  >
                    Remove
                  </button>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* ALERTS SECTION */}
        {activeSection === "alerts" && (
          <section className="mt-8">
            <h3 className="text-lg font-semibold">Technology Alerts</h3>

            <p className="mt-2 text-sm text-slate-400">
              Recent articles matching your monitored technologies.
            </p>

            {watchlistMessage && (
              <p className="mt-4 text-sm text-red-400">
                {watchlistMessage}
              </p>
            )}

            <div className="mt-6 space-y-4">
              {alerts.length === 0 && (
                <p className="text-sm text-slate-400">
                  No alerts available yet. Add technologies to your watchlist
                  and check again after alert generation.
                </p>
              )}

              {alerts.map((alert) => (
                <article
                  key={alert.id}
                  className={`rounded-xl border bg-[#0f172a] p-5 ${
                    alert.is_read
                      ? "border-slate-800"
                      : "border-cyan-500/40"
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <span className="rounded-md bg-cyan-400/10 px-3 py-1 text-xs font-semibold text-cyan-300">
                      {alert.technology}
                    </span>

                    <span
                      className={`text-xs ${
                        alert.is_read ? "text-slate-500" : "text-cyan-300"
                      }`}
                    >
                      {alert.is_read ? "Read" : "Unread"}
                    </span>
                  </div>

                  <h4 className="mt-4 font-semibold leading-relaxed">
                    {alert.article_title}
                  </h4>

                  <p className="mt-3 text-sm leading-6 text-slate-400">
                    {alert.article_summary || "No AI summary available yet."}
                  </p>

                  <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
                    <span className="text-xs text-slate-500">
                      Category: {alert.category}
                    </span>

                    <div className="flex flex-wrap gap-4">
                      {alert.article_url && (
                        <a
                          href={alert.article_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-xs font-medium text-cyan-400 hover:text-cyan-300"
                        >
                          View article →
                        </a>
                      )}

                      {!alert.is_read && (
                        <button
                          type="button"
                          onClick={() => handleMarkAlertRead(alert.id)}
                          className="text-xs font-medium text-slate-300 hover:text-white"
                        >
                          Mark as read
                        </button>
                      )}
                    </div>
                  </div>
                </article>
              ))}
            </div>
          </section>
        )}

        {/* ARTICLE SECTIONS */}
        {sections[activeSection] && (
          <section className="mt-8">
            <h3 className="text-lg font-semibold">
              {sections[activeSection].title}
            </h3>

            {loading && (
              <p className="mt-5 text-slate-400">Loading articles...</p>
            )}

            {error && (
              <p className="mt-5 text-red-400">Error: {error}</p>
            )}

            {!loading && !error && articles.length === 0 && (
              <p className="mt-5 text-slate-400">
                No articles available in this section.
              </p>
            )}

            <div className="mt-5 space-y-4">
              {!loading && !error && articles.map((article) => (
                <article
                  key={article.id}
                  className="rounded-xl border border-slate-800 bg-[#0f172a] p-5 transition hover:border-cyan-500/40"
                >
                  {article.category === "vulnerability" && (
                    <div className="mb-4 flex flex-wrap items-center gap-3">
                      {article.cve_id && (
                        <span className="rounded-md bg-slate-800 px-3 py-1 text-xs font-semibold text-cyan-300">
                          {article.cve_id}
                        </span>
                      )}

                      {article.severity && (
                        <span className={`rounded-md px-3 py-1 text-xs font-bold ${
                          article.severity === "CRITICAL"
                            ? "bg-red-500/20 text-red-400"
                            : article.severity === "HIGH"
                            ? "bg-orange-500/20 text-orange-400"
                            : article.severity === "MEDIUM"
                            ? "bg-yellow-500/20 text-yellow-400"
                            : "bg-green-500/20 text-green-400"
                        }`}>
                          {article.severity}
                        </span>
                      )}

                      {article.cvss !== null && article.cvss !== undefined && (
                        <span className="text-xs text-slate-400">
                          CVSS: <strong className="text-slate-200">{article.cvss}</strong>
                        </span>
                      )}
                    </div>
                  )}

                  <h4 className="text-base font-semibold leading-relaxed text-slate-100">
                    {article.title}
                  </h4>

                  <p className="mt-3 text-sm leading-6 text-slate-400">
                    {article.summary || (
                      article.category === "vulnerability"
                        ? "AI analysis pending. Showing the original vulnerability description."
                        : "No summary available."
                    )}
                  </p>

                  {article.category === "vulnerability" && (
                    <div className="mt-4 flex flex-wrap gap-4 text-xs text-slate-400">
                      {article.affected_product && (
                        <span>
                          Affected product:{" "}
                          <strong className="text-slate-300">
                            {article.affected_product}
                          </strong>
                        </span>
                      )}

                      <span>
                        Exploited in wild:{" "}
                        <strong className={article.exploited_in_wild ? "text-red-400" : "text-slate-300"}>
                          {article.exploited_in_wild ? "Yes" : "Not confirmed"}
                        </strong>
                      </span>
                    </div>
                  )}

                  <div className="mt-4 flex flex-wrap gap-4 text-xs text-slate-500">
                    <span>Category: {article.category}</span>
                    <span>
                      Importance: {article.importance ?? "N/A"}/5
                    </span>
                    <span>Source: {article.source}</span>
                  </div>

                  {article.url && (
                    <a
                      href={article.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="mt-4 inline-block text-xs font-medium text-cyan-400 hover:text-cyan-300"
                    >
                      View original source →
                    </a>
                  )}
                </article>
              ))}
            </div>
          </section>
        )}

      </main>
    </div>
  );
}
