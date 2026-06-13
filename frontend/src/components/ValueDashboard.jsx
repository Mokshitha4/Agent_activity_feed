import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getMetrics } from "../api";
import { formatCurrency } from "./badges";

export default function ValueDashboard() {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getMetrics().then(setMetrics).finally(() => setLoading(false));
  }, []);

  if (loading || !metrics) {
    return (
      <div className="rounded-xl border border-gray-200 bg-white p-8 text-center text-sm text-gray-400">
        Loading metrics...
      </div>
    );
  }

  const cards = [
    { label: "Hours saved", value: metrics.hours_saved.toLocaleString(), suffix: "hrs", accent: "text-indigo-600" },
    { label: "Money protected", value: formatCurrency(metrics.money_protected), accent: "text-emerald-600" },
    { label: "Tasks completed autonomously", value: metrics.tasks_completed, accent: "text-indigo-600" },
    { label: "High-risk situations handled", value: metrics.high_risk_handled, accent: "text-rose-600" },
    { label: "Government portals never logged into", value: metrics.portals_avoided, accent: "text-emerald-600", isAntiMetric: true },
    { label: "Human actions required", value: metrics.human_actions_required, accent: "text-amber-600", isAntiMetric: true },
  ];

  return (
    <div className="flex flex-col gap-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {cards.map((card) => (
          <MetricCard key={card.label} {...card} />
        ))}
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <ChartCard title="Actions by domain">
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={metrics.actions_by_domain}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
              <XAxis dataKey="domain" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="count" fill="#6366f1" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Autonomous resolution rate over time">
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={metrics.resolution_trend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} tickFormatter={(d) => d.slice(5)} />
              <YAxis tick={{ fontSize: 12 }} domain={[0, 100]} unit="%" />
              <Tooltip />
              <Line type="monotone" dataKey="resolution_rate" stroke="#10b981" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
    </div>
  );
}

function MetricCard({ label, value, suffix, accent, isAntiMetric }) {
  return (
    <div className={`rounded-xl border bg-white p-5 ${isAntiMetric ? "border-emerald-200 bg-emerald-50/40" : "border-gray-200"}`}>
      <p className="text-xs font-medium uppercase tracking-wide text-gray-500">{label}</p>
      <p className={`mt-2 text-3xl font-semibold ${accent}`}>
        {value}{suffix ? <span className="ml-1 text-base font-medium text-gray-400">{suffix}</span> : null}
      </p>
    </div>
  );
}

function ChartCard({ title, children }) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-4">
      <p className="mb-2 text-sm font-semibold text-gray-700">{title}</p>
      {children}
    </div>
  );
}
