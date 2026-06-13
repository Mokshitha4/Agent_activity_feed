export default function SummaryBanner({ summary, loading }) {
  return (
    <div className="rounded-xl border border-indigo-200 bg-indigo-50 px-5 py-4 text-indigo-900">
      <p className="text-sm font-medium leading-relaxed">
        {loading ? "Generating this month's summary..." : summary}
      </p>
    </div>
  );
}
