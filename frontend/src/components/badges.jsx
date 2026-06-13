import { CheckCircle2, Ban, Clock, AlertTriangle } from "lucide-react";

export const DOMAIN_STYLES = {
  Compliance: "bg-indigo-50 text-indigo-700 border-indigo-200",
  Payroll: "bg-emerald-50 text-emerald-700 border-emerald-200",
  "IT Fabric": "bg-sky-50 text-sky-700 border-sky-200",
};

export const RISK_STYLES = {
  Low: "bg-gray-100 text-gray-600 border-gray-200",
  Medium: "bg-amber-50 text-amber-700 border-amber-200",
  High: "bg-rose-50 text-rose-700 border-rose-200",
};

export const STATUS_CONFIG = {
  Completed: { icon: CheckCircle2, className: "text-emerald-600", label: "Completed" },
  Blocked: { icon: Ban, className: "text-rose-600", label: "Blocked" },
  Pending: { icon: Clock, className: "text-amber-600", label: "Pending" },
  Escalated: { icon: AlertTriangle, className: "text-orange-600", label: "Escalated" },
};

export function Badge({ children, className = "" }) {
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${className}`}>
      {children}
    </span>
  );
}

export function DomainBadge({ domain }) {
  return <Badge className={DOMAIN_STYLES[domain] || "bg-gray-100 text-gray-600 border-gray-200"}>{domain}</Badge>;
}

export function RiskBadge({ risk }) {
  return <Badge className={RISK_STYLES[risk] || "bg-gray-100 text-gray-600 border-gray-200"}>{risk} risk</Badge>;
}

export function StatusIcon({ status, size = 18 }) {
  const config = STATUS_CONFIG[status] || STATUS_CONFIG.Completed;
  const Icon = config.icon;
  return <Icon size={size} className={config.className} aria-label={config.label} />;
}

export function formatCurrency(value) {
  return `$${Number(value || 0).toLocaleString("en-US", { maximumFractionDigits: 0 })}`;
}

export function formatDate(isoString) {
  const date = new Date(isoString);
  return date.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
}
