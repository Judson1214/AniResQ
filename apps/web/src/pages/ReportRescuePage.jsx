import { MainLayout } from "@/components/layout/MainLayout";
import { RescueReportForm } from "@/components/rescue/RescueReportForm";
import { EmergencyNoticeBanner } from "@/components/common/EmergencyNoticeBanner";

function ReportRescuePage() {
  return (
    <MainLayout>
      <div className="flex-1 bg-[#0A0F1C] text-slate-100">
        <EmergencyNoticeBanner />
        <div className="container mx-auto px-4 py-4">
          <RescueReportForm />
        </div>
      </div>
    </MainLayout>
  );
}
export {
  ReportRescuePage as default
};
