import { useEffect, useState } from "react";
import { getActions } from "../api";
import { DomainBadge, RiskBadge, StatusIcon, formatCurrency, formatDate } from "./badges";

const DOMAINS = ["Compliance", "Payroll", "IT Fabric"];
const STATUSES = ["Completed", "Blocked", "Pending", "Escalated"];
const RISK_LEVELS = ["Low", "Medium", "High"];
const PAGE_SIZE = 10;

const EMPTY_FILTERS = {
  domain: "",
  status: "",
  risk_level: "",
  state: "",
  start_date: "",
  end_date: "",
};

export default function ActivityFeed() {
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [page, setPage] = useState(1);
  const [data, setData] = useState({ items: [], total: 0 });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    getActions({ ...filters, page, page_size: PAGE_SIZE })
      .then(setData)
      .finally(() => setLoading(false));
  }, [filters, page]);

  const updateFilter = (key, value) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
    setPage(1);
  };

  const totalPages = Math.max(1, Math.ceil(data.total / PAGE_SIZE));

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-end gap-3 rounded-xl border border-gray-200 bg-white p-4">
        <FilterSelect label="Domain" value={filters.domain} options={DOMAINS} onChange={(v) => updateFilter("domain", v)} />
        <FilterSelect label="Status" value={filters.status} options={STATUSES} onChange={(v) => updateFilter("status", v)} />
        <FilterSelect label="Risk level" value={filters.risk_level} options={RISK_LEVELS} onChange={(v) => updateFilter("risk_level", v)} />
        <FilterInput label="State" value={filters.state} placeholder="e.g. CA" onChange={(v) => updateFilter("state", v)} />
        <FilterInput label="From" type="date" value={filters.start_date} onChange={(v) => updateFilter("start_date", v)} />
        <FilterInput label="To" type="date" value={filters.end_date} onChange={(v) => updateFilter("end_date", v)} />
        <button
          onClick={() => { setFilters(EMPTY_FILTERS); setPage(1); }}
          className="ml-auto rounded-lg border border-gray-200 px-3 py-2 text-sm text-gray-600 hover:bg-gray-50"
        >
          Clear filters
        </button>
      </div>

      <div className="flex flex-col gap-3">
        {loading && (
          <div className="rounded-xl border border-gray-200 bg-white p-8 text-center text-sm text-gray-400">
            Loading actions...
          </div>
        )}
        {!loading && data.items.length === 0 && (
          <div className="rounded-xl border border-gray-200 bg-white p-8 text-center text-sm text-gray-400">
            No actions match these filters.
          </div>
        )}
        {!loading && data.items.map((action) => (
          <ActionCard key={action.id} action={action} />
        ))}
      </div>

      {!loading && data.total > 0 && (
        <div className="flex items-center justify-between rounded-xl border border-gray-200 bg-white px-4 py-3">
          <span className="text-sm text-gray-500">
            Showing {(page - 1) * PAGE_SIZE + 1}-{Math.min(page * PAGE_SIZE, data.total)} of {data.total}
          </span>
          <div className="flex gap-2">
            <button
              disabled={page <= 1}
              onClick={() => setPage((p) => p - 1)}
              className="rounded-lg border border-gray-200 px-3 py-1.5 text-sm text-gray-600 disabled:opacity-40 hover:bg-gray-50"
            >
              Previous
            </button>
            <span className="px-2 py-1.5 text-sm text-gray-500">
              Page {page} of {totalPages}
            </span>
            <button
              disabled={page >= totalPages}
              onClick={() => setPage((p) => p + 1)}
              className="rounded-lg border border-gray-200 px-3 py-1.5 text-sm text-gray-600 disabled:opacity-40 hover:bg-gray-50"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function ActionCard({ action }) {
  return (
    <div className="flex flex-col gap-2 rounded-xl border border-gray-200 bg-white p-4 sm:flex-row sm:items-start sm:gap-4">
      <div className="flex items-center gap-2 sm:mt-0.5">
        <StatusIcon status={action.status} />
      </div>
      <div className="flex-1">
        <div className="flex flex-wrap items-center gap-2 text-xs text-gray-500">
          <DomainBadge domain={action.domain} />
          <span>{formatDate(action.timestamp)}</span>
          {action.state && <span>· {action.state}</span>}
          <RiskBadge risk={action.risk_level} />
          {action.status === "Escalated" && (
            <span className="rounded-full border border-orange-200 bg-orange-50 px-2.5 py-0.5 text-xs font-semibold text-orange-700">
              ESCALATED
            </span>
          )}
        </div>
        <p className="mt-1.5 text-sm text-gray-800">{action.narrative}</p>
      </div>
      <div className="flex flex-row gap-2 sm:flex-col sm:items-end sm:text-right">
        {action.time_saved_minutes > 0 && (
          <span className="whitespace-nowrap text-xs font-medium text-indigo-600">
            ⏱ {(action.time_saved_minutes / 60).toFixed(1)} hrs saved
          </span>
        )}
        {action.money_protected > 0 && (
          <span className="whitespace-nowrap text-xs font-medium text-emerald-600">
            💰 {formatCurrency(action.money_protected)} protected
          </span>
        )}
      </div>
    </div>
  );
}

function FilterSelect({ label, value, options, onChange }) {
  return (
    <label className="flex flex-col gap-1 text-xs font-medium text-gray-500">
      {label}
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="rounded-lg border border-gray-200 px-2 py-1.5 text-sm text-gray-700 focus:outline-indigo-300"
      >
        <option value="">All</option>
        {options.map((opt) => (
          <option key={opt} value={opt}>{opt}</option>
        ))}
      </select>
    </label>
  );
}

function FilterInput({ label, value, onChange, type = "text", placeholder }) {
  return (
    <label className="flex flex-col gap-1 text-xs font-medium text-gray-500">
      {label}
      <input
        type={type}
        value={value}
        placeholder={placeholder}
        onChange={(e) => onChange(e.target.value)}
        className="rounded-lg border border-gray-200 px-2 py-1.5 text-sm text-gray-700 focus:outline-indigo-300"
      />
    </label>
  );
}
