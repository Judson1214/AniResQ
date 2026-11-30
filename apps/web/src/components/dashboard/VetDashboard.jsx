import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog";
import { useToast } from "@/components/ui/use-toast";
import { getAppointments, updateAppointmentStatus } from "@/services/appointment.service";
import {
  Stethoscope,
  Calendar,
  Clock,
  User,
  CheckCircle2,
  XCircle,
  FileText,
  AlertCircle,
  Activity,
  HeartPulse,
} from "lucide-react";

export function VetDashboard() {
  const { toast } = useToast();
  const queryClient = useQueryClient();

  const [selectedAppointment, setSelectedAppointment] = useState(null);
  const [isDiagnosisModalOpen, setIsDiagnosisModalOpen] = useState(false);
  const [diagnosis, setDiagnosis] = useState("");
  const [prescriptions, setPrescriptions] = useState("");
  const [clinicalNotes, setClinicalNotes] = useState("");

  const { data: appointments = [], isLoading } = useQuery({
    queryKey: ["vet-clinic-appointments"],
    queryFn: () => getAppointments(),
  });

  const updateStatusMutation = useMutation({
    mutationFn: ({ id, payload }) => updateAppointmentStatus(id, payload),
    onSuccess: (_, vars) => {
      queryClient.invalidateQueries({ queryKey: ["vet-clinic-appointments"] });
      toast({
        title: "Appointment Updated",
        description: `Consultation status changed to ${vars.payload.status}.`,
      });
      setIsDiagnosisModalOpen(false);
      resetModal();
    },
    onError: (err) => {
      toast({
        title: "Update Failed",
        description: err.response?.data?.detail || "Failed to update appointment.",
        variant: "destructive",
      });
    },
  });

  const resetModal = () => {
    setSelectedAppointment(null);
    setDiagnosis("");
    setPrescriptions("");
    setClinicalNotes("");
  };

  const handleOpenDiagnosisModal = (app) => {
    setSelectedAppointment(app);
    setDiagnosis(app.diagnosis || "");
    setPrescriptions(app.prescriptions || "");
    setClinicalNotes(app.notes || "");
    setIsDiagnosisModalOpen(true);
  };

  const handleCompleteConsultation = (e) => {
    e.preventDefault();
    if (!diagnosis.trim()) {
      toast({
        title: "Diagnosis Required",
        description: "Please enter medical examination findings or diagnosis.",
        variant: "destructive",
      });
      return;
    }

    updateStatusMutation.mutate({
      id: selectedAppointment.id,
      payload: {
        status: "COMPLETED",
        diagnosis,
        prescriptions,
        notes: clinicalNotes,
      },
    });
  };

  const requestedCount = appointments.filter((a) => a.status === "REQUESTED").length;
  const confirmedCount = appointments.filter((a) => a.status === "CONFIRMED").length;
  const completedCount = appointments.filter((a) => a.status === "COMPLETED").length;

  const getStatusBadge = (status) => {
    switch (status) {
      case "REQUESTED":
        return <Badge className="bg-amber-500/10 text-amber-400 border-amber-500/20 text-xs">Pending Review</Badge>;
      case "CONFIRMED":
        return <Badge className="bg-blue-500/10 text-blue-400 border-blue-500/20 text-xs">Confirmed</Badge>;
      case "COMPLETED":
        return <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/20 text-xs">Completed</Badge>;
      case "CANCELLED":
        return <Badge className="bg-rose-500/10 text-rose-400 border-rose-500/20 text-xs">Cancelled</Badge>;
      default:
        return <Badge variant="outline">{status}</Badge>;
    }
  };

  return (
    <div className="space-y-8 max-w-6xl mx-auto py-4 animate-in fade-in">
      {/* Title */}
      <div>
        <h1 className="text-3xl font-black text-white tracking-tight flex items-center gap-2">
          <Stethoscope className="text-emerald-400" /> Veterinarian Clinical Center
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Review patient appointments, conduct medical consultations, and record official diagnoses.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card className="bg-slate-900/60 border-slate-800">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Total Patients</CardTitle>
            <Activity className="h-4 w-4 text-slate-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-white">{appointments.length}</div>
          </CardContent>
        </Card>

        <Card className="bg-slate-900/60 border-slate-800">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs font-semibold text-amber-400 uppercase tracking-wider">Pending Review</CardTitle>
            <Clock className="h-4 w-4 text-amber-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-amber-300">{requestedCount}</div>
          </CardContent>
        </Card>

        <Card className="bg-slate-900/60 border-slate-800">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs font-semibold text-blue-400 uppercase tracking-wider">Confirmed Slots</CardTitle>
            <Calendar className="h-4 w-4 text-blue-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-300">{confirmedCount}</div>
          </CardContent>
        </Card>

        <Card className="bg-slate-900/60 border-slate-800">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs font-semibold text-emerald-400 uppercase tracking-wider">Treatments Cleared</CardTitle>
            <HeartPulse className="h-4 w-4 text-emerald-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-emerald-300">{completedCount}</div>
          </CardContent>
        </Card>
      </div>

      {/* Patient Appointments Schedule */}
      <Card className="bg-slate-900/70 border-slate-800">
        <CardHeader>
          <CardTitle className="text-lg font-bold text-white flex items-center justify-between">
            <span>Clinic Consultation Schedule</span>
            <span className="text-xs font-normal text-slate-400">{appointments.length} Appointments Found</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="py-12 text-center text-sm text-slate-400">Loading clinic schedule...</div>
          ) : appointments.length === 0 ? (
            <div className="py-12 text-center text-slate-400 space-y-2">
              <Calendar className="w-10 h-10 text-slate-600 mx-auto" />
              <p className="text-sm font-medium">No patient appointments booked yet.</p>
              <p className="text-xs text-slate-500">Citizen and rescue bookings will appear here in real-time.</p>
            </div>
          ) : (
            <div className="divide-y divide-slate-800/80">
              {appointments.map((app) => (
                <div key={app.id} className="py-4 flex flex-col md:flex-row md:items-center justify-between gap-4">
                  <div className="space-y-1.5 flex-1">
                    <div className="flex items-center gap-2.5">
                      <h4 className="font-bold text-white text-base">{app.petName}</h4>
                      <Badge variant="outline" className="text-xs text-slate-300 border-slate-700">
                        {app.species}
                      </Badge>
                      {getStatusBadge(app.status)}
                      <Badge className="bg-slate-800 text-slate-300 text-xs">
                        {app.type.replace(/_/g, " ").toLowerCase()}
                      </Badge>
                    </div>

                    <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400">
                      <span className="flex items-center gap-1 text-slate-300">
                        <Calendar size={13} className="text-emerald-400" /> {app.appointmentDate}
                      </span>
                      <span className="flex items-center gap-1 text-slate-300">
                        <Clock size={13} className="text-emerald-400" /> {app.appointmentTime}
                      </span>
                      {app.bookedByName && (
                        <span className="flex items-center gap-1 text-slate-400">
                          <User size={13} /> {app.bookedByName}
                        </span>
                      )}
                    </div>

                    <p className="text-xs text-slate-300 mt-1 bg-slate-950/60 p-2.5 rounded-lg border border-slate-800">
                      <strong>Reason:</strong> {app.reason}
                    </p>

                    {app.diagnosis && (
                      <div className="text-xs text-emerald-300 bg-emerald-950/20 p-2 rounded-lg border border-emerald-900/40">
                        <strong>Clinical Assessment:</strong> {app.diagnosis}
                        {app.prescriptions && <p className="mt-1 text-emerald-200"><strong>Prescriptions:</strong> {app.prescriptions}</p>}
                      </div>
                    )}
                  </div>

                  {/* Actions */}
                  <div className="flex items-center gap-2 shrink-0">
                    {app.status === "REQUESTED" && (
                      <Button
                        size="sm"
                        onClick={() =>
                          updateStatusMutation.mutate({
                            id: app.id,
                            payload: { status: "CONFIRMED" },
                          })
                        }
                        className="bg-blue-600 hover:bg-blue-700 text-white text-xs h-8"
                      >
                        <CheckCircle2 size={13} className="mr-1.5" /> Confirm Slot
                      </Button>
                    )}

                    {app.status === "CONFIRMED" && (
                      <Button
                        size="sm"
                        onClick={() => handleOpenDiagnosisModal(app)}
                        className="bg-emerald-600 hover:bg-emerald-700 text-white text-xs h-8"
                      >
                        <FileText size={13} className="mr-1.5" /> Complete & Prescribe
                      </Button>
                    )}

                    {app.status !== "CANCELLED" && app.status !== "COMPLETED" && (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() =>
                          updateStatusMutation.mutate({
                            id: app.id,
                            payload: { status: "CANCELLED" },
                          })
                        }
                        className="border-rose-900/50 text-rose-400 hover:bg-rose-950/30 text-xs h-8"
                      >
                        <XCircle size={13} className="mr-1.5" /> Decline
                      </Button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Complete & Diagnosis Modal */}
      <Dialog open={isDiagnosisModalOpen} onOpenChange={setIsDiagnosisModalOpen}>
        <DialogContent className="sm:max-w-md bg-slate-900 border-slate-800 text-white">
          <DialogHeader>
            <DialogTitle className="text-xl font-bold flex items-center gap-2">
              <Stethoscope className="text-emerald-400" size={20} />
              Complete Examination for {selectedAppointment?.petName}
            </DialogTitle>
            <DialogDescription className="text-slate-400 text-xs">
              Record clinical assessment, prescriptions, and follow-up directives.
            </DialogDescription>
          </DialogHeader>

          <form onSubmit={handleCompleteConsultation} className="space-y-4 py-2">
            <div className="space-y-1.5">
              <Label htmlFor="diag" className="text-xs text-slate-300">Diagnosis / Clinical Findings *</Label>
              <textarea
                id="diag"
                required
                rows={3}
                placeholder="Observed vitals, wound cleaning, injury assessment, or health state..."
                value={diagnosis}
                onChange={(e) => setDiagnosis(e.target.value)}
                className="w-full rounded-md border border-slate-700 bg-slate-950 p-2 text-xs text-white focus:outline-none focus:ring-1 focus:ring-emerald-500"
              />
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="rx" className="text-xs text-slate-300">Prescriptions & Medication</Label>
              <textarea
                id="rx"
                rows={2}
                placeholder="Antibiotics, painkillers, wound ointment, dosage instructions..."
                value={prescriptions}
                onChange={(e) => setPrescriptions(e.target.value)}
                className="w-full rounded-md border border-slate-700 bg-slate-950 p-2 text-xs text-white focus:outline-none focus:ring-1 focus:ring-emerald-500"
              />
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="cnotes" className="text-xs text-slate-300">Internal Clinic Notes</Label>
              <Input
                id="cnotes"
                placeholder="Follow-up required in 7 days, suture removal, etc."
                value={clinicalNotes}
                onChange={(e) => setClinicalNotes(e.target.value)}
                className="bg-slate-950 border-slate-700 text-xs text-white"
              />
            </div>

            <DialogFooter className="pt-2">
              <Button
                type="button"
                variant="ghost"
                onClick={() => setIsDiagnosisModalOpen(false)}
                className="text-slate-400 hover:text-white text-xs"
              >
                Cancel
              </Button>
              <Button
                type="submit"
                disabled={updateStatusMutation.isPending}
                className="bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs"
              >
                {updateStatusMutation.isPending ? "Submitting..." : "Save & Complete"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}

export default VetDashboard;
