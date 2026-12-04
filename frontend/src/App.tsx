
import {
  Activity,
  AlertCircle,
  BarChart3,
  Bell,
  CheckCircle2,
  ChevronDown,
  Clock3,
  Command,
  GitBranch,
  LayoutDashboard,
  ListTodo,
  Menu,
  RefreshCw,
  Search,
  Server,
  Settings,
  ShieldCheck,
  Terminal,
  X,
  Zap,
} from "lucide-react";
import type { ReactNode } from "react";
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { getJobs, getSummary } from "./lib/api";

type Job = {
  id?: number;
  job_name?: string;
  platform?: string;
  status?: string;
  runner?: string;
  start_time?: string;
  end_time?: string;
  duration?: number;
  queue_time?: number;
  cpu_usage?: number;
  memory_usage?: number;
  cache_hit?: boolean;
};

type Summary = {
  total_jobs?: number;
  successful_jobs?: number;
  failed_jobs?: number;
  avg_duration?: number;
  avg_queue_time?: number;
  success_rate?: number;
};

const navigation = [
  { name: "Overview", icon: LayoutDashboard },
  { name: "Pipelines", icon: GitBranch },
  { name: "Jobs", icon: ListTodo },
  { name: "Analytics", icon: BarChart3 },
  { name: "DAG Explorer", icon: Activity },
  { name: "Optimizer", icon: Zap },
];

function formatDuration(value?: number) {
  if (value === undefined || value === null) return "—";
  if (value < 60) return `${value.toFixed(1)}s`;
  return `${Math.floor(value / 60)}m ${Math.round(value % 60)}s`;
}

function formatDate(value?: string) {
  if (!value) return "—";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return value;

  return date.toLocaleString([], {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function normalizeStatus(status?: string) {
  const value = (status || "").toLowerCase();

  if (["success", "passed", "completed"].includes(value)) {
    return "success";
  }

  if (["failed", "failure", "error"].includes(value)) {
    return "failed";
  }

  if (["running", "in_progress"].includes(value)) {
    return "running";
  }

  return "pending";
}

function App() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [summary, setSummary] = useState<Summary>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [connected, setConnected] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);
  const [activePage, setActivePage] = useState("Overview");
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("all");
  const [mobileMenu, setMobileMenu] = useState(false);

  const refresh = useCallback(async () => {
    try {
      setError("");

      const [jobsResult, summaryResult] = await Promise.all([
        getJobs(),
        getSummary(),
      ]);

      const receivedJobs = Array.isArray(jobsResult)
        ? jobsResult
        : jobsResult.jobs || [];

      setJobs(receivedJobs);
      setSummary(summaryResult.summary || summaryResult);
      setConnected(true);
      setLastUpdated(new Date());
    } catch (err) {
      console.error("PipelineIQ API error:", err);
      setConnected(false);
      setError(
        "Could not retrieve telemetry. Check that the FastAPI backend is running on port 8000."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();

    const interval = window.setInterval(refresh, 15000);

    return () => window.clearInterval(interval);
  }, [refresh]);

  const totalJobs = Number(summary.total_jobs ?? jobs.length);

  const successfulJobs = Number(
    summary.successful_jobs ??
      jobs.filter((job) => normalizeStatus(job.status) === "success").length
  );

  const failedJobs = Number(
    summary.failed_jobs ??
      jobs.filter((job) => normalizeStatus(job.status) === "failed").length
  );

  const averageDuration = Number(summary.avg_duration ?? 0);
  const averageQueue = Number(summary.avg_queue_time ?? 0);

  const successRate = Number(
    summary.success_rate ??
      (totalJobs > 0 ? (successfulJobs / totalJobs) * 100 : 0)
  );

  const filteredJobs = useMemo(() => {
    return jobs.filter((job) => {
      const name = (job.job_name || "").toLowerCase();
      const matchesSearch = name.includes(search.toLowerCase());
      const matchesFilter =
        filter === "all" || normalizeStatus(job.status) === filter;

      return matchesSearch && matchesFilter;
    });
  }, [jobs, search, filter]);

  const chartData = useMemo(() => {
    return [...jobs]
      .reverse()
      .slice(-10)
      .map((job, index) => ({
        name: job.job_name || `Job ${index + 1}`,
        duration: Number(job.duration || 0),
        queue: Number(job.queue_time || 0),
      }));
  }, [jobs]);

  const otherJobs = Math.max(
    0,
    totalJobs - successfulJobs - failedJobs
  );

  const isOverview = activePage === "Overview";

  return (
    <div className="app-shell">
      {mobileMenu && (
        <button
          className="mobile-overlay"
          aria-label="Close menu"
          onClick={() => setMobileMenu(false)}
        />
      )}

      <aside className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-logo">
            <Command size={23} />
          </div>

          <div className="brand-copy">
            <h2>PipelineIQ</h2>
            <span>INTELLIGENT DEVOPS</span>
          </div>

          <button
            className="mobile-close"
            onClick={() => setMobileMenu(false)}
            aria-label="Close menu"
          >
            <X size={19} />
          </button>
        </div>

        <button className="workspace-selector">
          <span className="workspace-avatar">P</span>
          <span className="workspace-copy">
            <strong>Personal Workspace</strong>
            <small>Free Plan</small>
          </span>
          <ChevronDown size={16} />
        </button>

        <div className="sidebar-section-label">WORKSPACE</div>

        <nav className="sidebar-nav">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-link ${
                  activePage === item.name ? "nav-active" : ""
                }`}
                onClick={() => {
                  setActivePage(item.name);
                  setMobileMenu(false);
                }}
              >
                <Icon size={18} />
                <span>{item.name}</span>

                {item.name === "Optimizer" && (
                  <span className="soon-label">SOON</span>
                )}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-section-label">CONFIGURATION</div>

        <button
          className={`nav-link ${
            activePage === "Settings" ? "nav-active" : ""
          }`}
          onClick={() => {
            setActivePage("Settings");
            setMobileMenu(false);
          }}
        >
          <Settings size={18} />
          <span>Settings</span>
        </button>

        <div className="sidebar-bottom">
          <div className="backend-card">
            <div className="backend-card-heading">
              <span className={`status-dot ${connected ? "" : "offline"}`} />
              <strong>Backend Connection</strong>
            </div>

            <p>{connected ? "FastAPI server online" : "Backend unavailable"}</p>
            <code>127.0.0.1:8000</code>
          </div>

          <div className="sidebar-profile">
            <div className="profile-avatar">TC</div>
            <div className="profile-copy">
              <strong>Pipeline Admin</strong>
              <small>Administrator</small>
            </div>
            <Settings size={17} />
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu-button"
              onClick={() => setMobileMenu(true)}
              aria-label="Open menu"
            >
              <Menu size={21} />
            </button>

            <div className="breadcrumb">
              <span>Workspace</span>
              <span className="breadcrumb-separator">/</span>
              <strong>{activePage}</strong>
            </div>
          </div>

          <div className="topbar-right">
            <div className="environment-label">
              <span className={`status-dot ${connected ? "" : "offline"}`} />
              {connected ? "CONNECTED" : "DISCONNECTED"}
            </div>

            <button
              className="top-icon-button"
              onClick={refresh}
              title="Refresh data"
            >
              <RefreshCw size={17} />
            </button>

            <button className="top-icon-button" title="Notifications">
              <Bell size={17} />
            </button>

            <div className="top-profile">TC</div>
          </div>
        </header>

        <div className="page-content">
          <section className="page-heading">
            <div>
              <div className="page-eyebrow">
                <span className="status-dot" />
                PIPELINE INTELLIGENCE PLATFORM
              </div>

              <h1>{activePage}</h1>

              <p>
                Monitor, analyze and optimize your CI/CD pipeline performance.
              </p>
            </div>

            <div className="heading-controls">
              {lastUpdated && (
                <span className="last-updated">
                  Updated {lastUpdated.toLocaleTimeString()}
                </span>
              )}

              <button
                className="refresh-button"
                onClick={refresh}
                disabled={loading}
              >
                <RefreshCw size={16} />
                Refresh
              </button>
            </div>
          </section>

          {error && (
            <div className="error-banner">
              <AlertCircle size={18} />
              <span>{error}</span>
              <button onClick={refresh}>Retry</button>
            </div>
          )}

          {isOverview ? (
            <>
              <section className="metrics-grid">
                <MetricCard
                  label="Total Jobs"
                  value={totalJobs.toString()}
                  detail="Recorded executions"
                  icon={<Activity size={19} />}
                  color="blue"
                />

                <MetricCard
                  label="Successful Jobs"
                  value={successfulJobs.toString()}
                  detail={`${successRate.toFixed(1)}% success rate`}
                  icon={<CheckCircle2 size={19} />}
                  color="green"
                />

                <MetricCard
                  label="Average Duration"
                  value={formatDuration(averageDuration)}
                  detail="Across recorded jobs"
                  icon={<Clock3 size={19} />}
                  color="purple"
                />

                <MetricCard
                  label="Average Queue Time"
                  value={formatDuration(averageQueue)}
                  detail="Runner waiting time"
                  icon={<Server size={19} />}
                  color="orange"
                />
              </section>

              <section className="analytics-grid">
                <div className="panel execution-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Execution Performance</h3>
                      <p>Duration and queue time across recent jobs</p>
                    </div>
                    <span className="panel-chip">RECENT JOBS</span>
                  </div>

                  <div className="chart-legend">
                    <span>
                      <i className="legend-blue" /> Duration
                    </span>
                    <span>
                      <i className="legend-purple" /> Queue time
                    </span>
                  </div>

                  <div className="chart-area">
                    {chartData.length > 0 ? (
                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart
                          data={chartData}
                          margin={{
                            top: 10,
                            right: 12,
                            left: -18,
                            bottom: 0,
                          }}
                        >
                          <defs>
                            <linearGradient
                              id="durationFill"
                              x1="0"
                              y1="0"
                              x2="0"
                              y2="1"
                            >
                              <stop
                                offset="0%"
                                stopColor="#628cff"
                                stopOpacity={0.35}
                              />
                              <stop
                                offset="100%"
                                stopColor="#628cff"
                                stopOpacity={0}
                              />
                            </linearGradient>
                          </defs>

                          <CartesianGrid
                            stroke="#263247"
                            strokeDasharray="4 4"
                            vertical={false}
                          />

                          <XAxis
                            dataKey="name"
                            tick={{ fill: "#8996ab", fontSize: 10 }}
                            axisLine={false}
                            tickLine={false}
                            tickFormatter={(value: string) =>
                              value.length > 12
                                ? `${value.slice(0, 10)}…`
                                : value
                            }
                          />

                          <YAxis
                            tick={{ fill: "#8996ab", fontSize: 10 }}
                            axisLine={false}
                            tickLine={false}
                          />

                          <Tooltip
                            contentStyle={{
                              background: "#111c2d",
                              border: "1px solid #34435d",
                              borderRadius: 9,
                              color: "#fff",
                              fontSize: 11,
                            }}
                          />

                          <Area
                            type="monotone"
                            dataKey="duration"
                            name="Duration (seconds)"
                            stroke="#638cff"
                            strokeWidth={2.5}
                            fill="url(#durationFill)"
                          />

                          <Area
                            type="monotone"
                            dataKey="queue"
                            name="Queue (seconds)"
                            stroke="#a78bfa"
                            strokeWidth={2}
                            fill="transparent"
                          />
                        </AreaChart>
                      </ResponsiveContainer>
                    ) : (
                      <EmptyState
                        loading={loading}
                        message="No execution data available yet"
                      />
                    )}
                  </div>
                </div>

                <div className="panel health-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Pipeline Health</h3>
                      <p>Job execution status overview</p>
                    </div>
                    <ShieldCheck size={19} className="subtle-icon" />
                  </div>

                  <div className="health-visual">
                    <div
                      className="health-ring"
                      style={
                        {
                          "--progress": `${Math.min(
                            100,
                            Math.max(0, successRate)
                          )}%`,
                        } as React.CSSProperties
                      }
                    >
                      <div className="health-ring-inner">
                        <strong>{successRate.toFixed(0)}%</strong>
                        <span>SUCCESS</span>
                      </div>
                    </div>
                  </div>

                  <HealthRow
                    label="Successful"
                    value={successfulJobs}
                    color="green"
                  />
                  <HealthRow
                    label="Failed"
                    value={failedJobs}
                    color="red"
                  />
                  <HealthRow
                    label="Other"
                    value={otherJobs}
                    color="grey"
                  />

                  <div className="health-note">
                    <ShieldCheck size={15} />
                    Calculated from recorded job statuses
                  </div>
                </div>
              </section>

              <section className="panel jobs-panel">
                <div className="jobs-panel-heading">
                  <div>
                    <h3>Recent Job Executions</h3>
                    <p>Telemetry received from your CI/CD environment</p>
                  </div>

                  <div className="table-controls">
                    <div className="search-control">
                      <Search size={15} />
                      <input
                        placeholder="Search jobs..."
                        value={search}
                        onChange={(event) => setSearch(event.target.value)}
                      />
                    </div>

                    <select
                      value={filter}
                      onChange={(event) => setFilter(event.target.value)}
                    >
                      <option value="all">All statuses</option>
                      <option value="success">Success</option>
                      <option value="failed">Failed</option>
                      <option value="running">Running</option>
                      <option value="pending">Pending</option>
                    </select>
                  </div>
                </div>

                <div className="table-scroll">
                  <table className="jobs-table">
                    <thead>
                      <tr>
                        <th>JOB NAME</th>
                        <th>PLATFORM</th>
                        <th>STATUS</th>
                        <th>RUNNER</th>
                        <th>DURATION</th>
                        <th>QUEUE TIME</th>
                        <th>STARTED</th>
                      </tr>
                    </thead>

                    <tbody>
                      {filteredJobs.length > 0 ? (
                        filteredJobs.map((job, index) => {
                          const status = normalizeStatus(job.status);

                          return (
                            <tr key={job.id ?? index}>
                              <td>
                                <div className="job-name-cell">
                                  <span className="job-terminal-icon">
                                    <Terminal size={15} />
                                  </span>
                                  <strong>
                                    {job.job_name || "Unnamed job"}
                                  </strong>
                                </div>
                              </td>

                              <td>
                                <span className="platform-pill">
                                  {job.platform || "Local"}
                                </span>
                              </td>

                              <td>
                                <span className={`status-pill ${status}`}>
                                  <i />
                                  {status}
                                </span>
                              </td>

                              <td>{job.runner || "—"}</td>
                              <td>{formatDuration(job.duration)}</td>
                              <td>{formatDuration(job.queue_time)}</td>
                              <td>{formatDate(job.start_time)}</td>
                            </tr>
                          );
                        })
                      ) : (
                        <tr>
                          <td colSpan={7}>
                            <EmptyState
                              loading={loading}
                              message="No matching jobs found"
                            />
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>

                <div className="table-footer">
                  <span>
                    Showing {filteredJobs.length} of {jobs.length} jobs
                  </span>
                  <span>Refresh interval: 15 seconds</span>
                </div>
              </section>
            </>
          ) : (
            <section className="panel coming-panel">
              <div className="coming-icon">
                {activePage === "Pipelines" && <GitBranch size={28} />}
                {activePage === "Jobs" && <ListTodo size={28} />}
                {activePage === "Analytics" && <BarChart3 size={28} />}
                {activePage === "DAG Explorer" && <Activity size={28} />}
                {activePage === "Optimizer" && <Zap size={28} />}
                {activePage === "Settings" && <Settings size={28} />}
              </div>
              <h2>{activePage}</h2>
              <p>
                This workspace is ready for the next PipelineIQ development
                milestone.
              </p>
              <span className="coming-label">UNDER DEVELOPMENT</span>
            </section>
          )}

          <footer className="page-footer">
            <span>PipelineIQ © 2026</span>
            <span>
              <i className={`status-dot ${connected ? "" : "offline"}`} />
              {connected ? "API connection active" : "API disconnected"}
            </span>
          </footer>
        </div>
      </main>
    </div>
  );
}

function MetricCard({
  label,
  value,
  detail,
  icon,
  color,
}: {
  label: string;
  value: string;
  detail: string;
  icon: ReactNode;
  color: string;
}) {
  return (
    <article className="metric-card">
      <div className={`metric-icon ${color}`}>{icon}</div>
      <span className="metric-label">{label}</span>
      <strong className="metric-value">{value}</strong>
      <span className="metric-detail">{detail}</span>
    </article>
  );
}

function HealthRow({
  label,
  value,
  color,
}: {
  label: string;
  value: number;
  color: string;
}) {
  return (
    <div className="health-row">
      <span>
        <i className={`health-dot ${color}`} />
        {label}
      </span>
      <strong>{value}</strong>
    </div>
  );
}

function EmptyState({
  message,
  loading,
}: {
  message: string;
  loading: boolean;
}) {
  return (
    <div className="empty-state">
      {loading ? (
        <RefreshCw size={23} className="loading-icon" />
      ) : (
        <Activity size={25} />
      )}
      <span>{loading ? "Loading telemetry..." : message}</span>
    </div>
  );
}

export default App;


