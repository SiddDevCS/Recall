import { RecallLogo } from "@/components/brand/logo";

export default function DashboardLoading() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4 bg-recall-bg">
      <RecallLogo href={false} size="md" />
      <p className="text-sm text-recall-text-muted-dark">Loading your dashboard…</p>
    </div>
  );
}
