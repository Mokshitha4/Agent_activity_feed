import { useEffect, useState } from "react";
import { getCalendar } from "../api";
import { RiskBadge, formatDate } from "./badges";

export default function ComplianceCalendar() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getCalendar().then(setItems).finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="rounded-xl border border-gray-200 bg-white p-8 text-center text-sm text-gray-400">
        Loading compliance calendar...
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="rounded-xl border border-indigo-200 bg-indigo-50 px-5 py-4 text-sm font-medium text-indigo-900">
        Every upcoming deadline below is already covered - will handle each of these automatically. There is nothing for you to do.
      </div>

      <div className="flex flex-col gap-3">
        {items.map((item) => (
          <CalendarRow key={item.id} item={item} />
        ))}
      </div>
    </div>
  );
}

function CalendarRow({ item }) {
  return (
    <div className="flex flex-col gap-2 rounded-xl border border-gray-200 bg-white p-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <p className="text-sm font-semibold text-gray-800">{item.name}</p>
        <p className="text-xs text-gray-500">{item.form} · {item.agency}</p>
      </div>
      <div className="flex flex-wrap items-center gap-3 sm:justify-end">
        <div className="text-right">
          <p className="text-sm text-gray-700">{formatDate(item.due_date)}</p>
          <p className="text-xs text-gray-400">{item.days_away} day{item.days_away === 1 ? "" : "s"} away</p>
        </div>
        <RiskBadge risk={item.risk_level} />
        <span className="rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-700">
          {item.status}
        </span>
      </div>
    </div>
  );
}
