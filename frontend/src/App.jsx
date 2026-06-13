import { useEffect, useState } from "react";
import { getSummary } from "./api";
import SummaryBanner from "./components/SummaryBanner";
import ActivityFeed from "./components/ActivityFeed";
import ValueDashboard from "./components/ValueDashboard";
import ComplianceCalendar from "./components/ComplianceCalendar";

const TABS = [
  { id: "feed", label: "Agent Activity Feed", component: ActivityFeed },
  { id: "dashboard", label: "Value Dashboard", component: ValueDashboard },
  { id: "calendar", label: "Compliance Calendar", component: ComplianceCalendar },
];

function App() {
  const [activeTab, setActiveTab] = useState(TABS[0].id);
  const [summary, setSummary] = useState("");
  const [summaryLoading, setSummaryLoading] = useState(true);

  useEffect(() => {
    getSummary()
      .then((res) => setSummary(res.summary))
      .finally(() => setSummaryLoading(false));
  }, []);

  const ActiveComponent = TABS.find((t) => t.id === activeTab)?.component ?? ActivityFeed;

  return (
    <div className="min-h-screen bg-[#f7f7fb]">
      <header className="border-b border-gray-200 bg-white">
        <div className="mx-auto max-w-5xl px-4 py-5">
          <h1 className="text-xl font-semibold text-gray-900">Agent Activity Feed</h1>
          <p className="mt-1 text-sm text-gray-500">
            What agents did for you — across tax compliance, payroll, and IT, in plain English.
          </p>
        </div>
      </header>

      <nav className="border-b border-gray-200 bg-white">
        <div className="mx-auto flex max-w-5xl gap-1 px-4">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`border-b-2 px-4 py-3 text-sm font-medium transition-colors ${
                activeTab === tab.id
                  ? "border-indigo-600 text-indigo-700"
                  : "border-transparent text-gray-500 hover:text-gray-700"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </nav>

      <main className="mx-auto flex max-w-5xl flex-col gap-4 px-4 py-6">
        <SummaryBanner summary={summary} loading={summaryLoading} />
        <ActiveComponent />
      </main>
    </div>
  );
}

export default App;
