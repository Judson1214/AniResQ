import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import { MainLayout } from "@/components/layout/MainLayout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { useToast } from "@/components/ui/use-toast";
import { useAuth } from "@/hooks/useAuth";
import { useGeolocation } from "@/hooks/useGeolocation";
import { getClinicsDirectory, createAppointment } from "@/services/appointment.service";
import {
  Stethoscope,
  MapPin,
  Phone,
  Calendar,
  Compass,
  AlertCircle,
  Search,
  ShieldCheck,
  Clock,
  Navigation,
} from "lucide-react";

export default function VetDirectoryPage() {
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const { toast } = useToast();
  const queryClient = useQueryClient();

  const [searchQuery, setSearchQuery] = useState("");
  const [emergencyOnly, setEmergencyOnly] = useState(false);
  const [selectedVet, setSelectedVet] = useState(null);
  const [isBookingOpen, setIsBookingOpen] = useState(false);

  // Form State
  const [petName, setPetName] = useState("");
  const [species, setSpecies] = useState("DOG");
  const [appointmentType, setAppointmentType] = useState("ROUTINE_CHECKUP");
  const [appointmentDate, setAppointmentDate] = useState(
    new Date(Date.now() + 86400000).toISOString().split("T")[0]
  );
  const [appointmentTime, setAppointmentTime] = useState("10:00");
  const [reason, setReason] = useState("");
  const [notes, setNotes] = useState("");

  // Geolocation
  const { position, getCurrentPosition, isLoading: geoLoading } = useGeolocation();

  const { data: vets = [], isLoading } = useQuery({
    queryKey: ["clinics-directory", position?.lat, position?.lng, emergencyOnly],
    queryFn: () =>
      getClinicsDirectory({
        latitude: position?.lat,
        longitude: position?.lng,
        emergency_only: emergencyOnly,
      }),
  });

  const bookMutation = useMutation({
    mutationFn: (data) => createAppointment(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["my-appointments"] });
      toast({
        title: "Appointment Requested!",
        description: `Your appointment request for ${petName} has been submitted to Dr. ${selectedVet?.displayName}. You will be notified once confirmed.`,
      });
      setIsBookingOpen(false);
      resetForm();
    },
    onError: (err) => {
      const msg = err.response?.data?.detail || "Failed to book appointment. Please try a different slot.";
      toast({
        title: "Booking Failed",
        description: msg,
        variant: "destructive",
      });
    },
  });

  const resetForm = () => {
    setPetName("");
    setSpecies("DOG");
    setAppointmentType("ROUTINE_CHECKUP");
    setReason("");
    setNotes("");
  };

  const handleOpenBooking = (vet) => {
    if (!isAuthenticated) {
      navigate(`/login?returnTo=${encodeURIComponent("/vets")}`);
      return;
    }
    setSelectedVet(vet);
    setIsBookingOpen(true);
  };

  const handleBookingSubmit = (e) => {
    e.preventDefault();
    if (!reason.trim()) {
      toast({
        title: "Reason Required",
        description: "Please describe the reason for your visit.",
        variant: "destructive",
      });
      return;
    }

    bookMutation.mutate({
      vetId: selectedVet.id,
      petName,
      species,
      appointmentDate,
      appointmentTime,
      type: appointmentType,
      reason,
      notes,
    });
  };

  const filteredVets = vets.filter((v) => {
    const q = searchQuery.toLowerCase();
    return (
      v.displayName?.toLowerCase().includes(q) ||
      v.clinicName?.toLowerCase().includes(q) ||
      v.specialty?.toLowerCase().includes(q) ||
      v.address?.toLowerCase().includes(q) ||
      v.bio?.toLowerCase().includes(q)
    );
  });

  return (
    <MainLayout>
      <div className="flex-1 bg-[#0A0F1C] text-slate-100">
        <div className="container mx-auto px-4 py-10 max-w-6xl space-y-8 animate-in fade-in duration-300">
        {/* Banner & Header */}
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6 pb-6 border-b border-slate-800">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-400 text-xs font-semibold mb-3">
              <Stethoscope size={14} /> Veterinary Care & Clinic Network
            </div>
            <h1 className="text-3xl md:text-4xl font-extrabold text-white tracking-tight">
              Accredited Veterinary Clinics
            </h1>
            <p className="text-slate-400 text-sm md:text-base mt-1 max-w-2xl">
              Connect with verified animal doctors, schedule medical consultations for your pets, or arrange emergency clinical care for rescued street animals.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <Button
              onClick={getCurrentPosition}
              disabled={geoLoading}
              variant="outline"
              className="border-slate-700 bg-slate-900/60 text-slate-200 hover:bg-slate-800 hover:text-white"
            >
              <Compass className={`mr-2 h-4 w-4 text-emerald-400 ${geoLoading ? "animate-spin" : ""}`} />
              {position ? "Sorted by Nearest" : "Find Vets Near Me"}
            </Button>
            {isAuthenticated && (
              <Button asChild className="bg-emerald-600 hover:bg-emerald-700 text-white font-semibold shadow-lg shadow-emerald-900/20">
                <Link to="/dashboard">My Appointments</Link>
              </Button>
            )}
          </div>
        </div>

        {/* Search & Filter Bar */}
        <div className="flex flex-col sm:flex-row sm:items-center gap-3">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
            <Input
              placeholder="Search by clinic name, address, or specialty..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 bg-slate-900/80 border-slate-700 text-white placeholder:text-slate-500 rounded-xl"
            />
          </div>
          <Button
            type="button"
            variant={emergencyOnly ? "default" : "outline"}
            onClick={() => setEmergencyOnly((prev) => !prev)}
            className={
              emergencyOnly
                ? "bg-rose-600 hover:bg-rose-500 text-white rounded-xl"
                : "border-slate-700 bg-slate-900/60 text-slate-200 hover:bg-slate-800 hover:text-white focus:text-white rounded-xl"
            }
          >
            <Clock className="mr-2 h-4 w-4" />
            24/7 Emergency Only
          </Button>
        </div>

        {/* Directory Grid */}
        {isLoading ? (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-64 rounded-2xl bg-slate-800/40 animate-pulse border border-slate-800" />
            ))}
          </div>
        ) : filteredVets.length === 0 ? (
          <div className="text-center py-16 bg-slate-900/40 rounded-3xl border border-slate-800 p-8 space-y-3">
            <AlertCircle className="w-12 h-12 text-slate-500 mx-auto" />
            <h3 className="text-lg font-bold text-white">No Veterinary Clinics Found</h3>
            <p className="text-sm text-slate-400 max-w-md mx-auto">
              No accredited clinics matched your search query. Try broadening your keywords or clearing the search.
            </p>
          </div>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredVets.map((vet) => (
              <Card
                key={vet.id}
                className="bg-slate-900/70 border-slate-800 hover:border-slate-700 transition-all rounded-2xl overflow-hidden flex flex-col justify-between shadow-lg shadow-black/20"
              >
                <CardHeader className="pb-3 space-y-3">
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-center gap-3">
                      <div className="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center font-bold text-lg">
                        {vet.displayName.charAt(0)}
                      </div>
                      <div>
                        <CardTitle className="text-base font-bold text-white leading-snug">
                          {vet.displayName}
                        </CardTitle>
                        <div className="flex flex-wrap items-center gap-1.5 text-xs font-medium mt-1">
                          {vet.isSample ? (
                            <Badge className="bg-slate-800 text-slate-300 border-slate-700 text-[10px]">
                              Virudhunagar Sample Directory
                            </Badge>
                          ) : (
                            <span className="flex items-center gap-1 text-emerald-400">
                              <ShieldCheck size={13} /> Verified Practitioner
                            </span>
                          )}
                          {vet.is24x7 && (
                            <Badge className="bg-rose-500/15 text-rose-300 border-rose-500/30 text-[10px]">
                              <Clock size={10} className="mr-1" /> 24/7 Emergency
                            </Badge>
                          )}
                        </div>
                      </div>
                    </div>

                    {vet.distanceKm !== null && vet.distanceKm !== undefined && (
                      <Badge className="bg-emerald-500/10 text-emerald-300 border-emerald-500/20 text-xs shrink-0">
                        {vet.distanceKm} km away
                      </Badge>
                    )}
                  </div>
                </CardHeader>

                <CardContent className="space-y-4 pt-1 flex-1 flex flex-col justify-between">
                  <div className="space-y-2 text-xs text-slate-300">
                    {vet.specialty && (
                      <div className="text-emerald-300/90 font-medium">
                        {vet.specialty}
                      </div>
                    )}
                    {vet.address && (
                      <div className="flex items-start gap-2 text-slate-400">
                        <MapPin size={14} className="shrink-0 text-slate-500 mt-0.5" />
                        <span className="line-clamp-2">{vet.address}</span>
                      </div>
                    )}
                    {vet.phone && (
                      <div className="flex items-center gap-2 text-slate-400">
                        <Phone size={14} className="shrink-0 text-slate-500" />
                        <span>{vet.phone}</span>
                      </div>
                    )}
                    {vet.bio && (
                      <p className="text-slate-400 text-xs italic bg-slate-950/50 p-2.5 rounded-lg border border-slate-800/80 line-clamp-3">
                        "{vet.bio}"
                      </p>
                    )}
                  </div>

                  <div className="pt-3 border-t border-slate-800/80">
                    {vet.isSample ? (
                      <div className="flex gap-2">
                        {vet.phone && (
                          <Button
                            asChild
                            variant="outline"
                            className="flex-1 border-slate-700 bg-slate-800/70 text-white hover:bg-slate-700 rounded-xl text-xs h-9"
                          >
                            <a href={`tel:${vet.phone.replace(/\s+/g, "")}`}>
                              <Phone className="mr-1.5 h-3.5 w-3.5" /> Call Clinic
                            </a>
                          </Button>
                        )}
                        {vet.latitude && vet.longitude && (
                          <Button
                            asChild
                            variant="outline"
                            className="flex-1 border-slate-700 bg-slate-800/70 text-emerald-300 hover:bg-slate-700 rounded-xl text-xs h-9"
                          >
                            <a
                              href={`https://www.google.com/maps/dir/?api=1&destination=${vet.latitude},${vet.longitude}`}
                              target="_blank"
                              rel="noreferrer"
                            >
                              <Navigation className="mr-1.5 h-3.5 w-3.5" /> Directions
                            </a>
                          </Button>
                        )}
                      </div>
                    ) : (
                      <Button
                        onClick={() => handleOpenBooking(vet)}
                        className="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-xl text-xs py-2 h-9 shadow-md shadow-emerald-950/40"
                      >
                        <Calendar className="mr-2 h-3.5 w-3.5" />
                        Book Consultation
                      </Button>
                    )}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {/* Booking Modal */}
        <Dialog open={isBookingOpen} onOpenChange={setIsBookingOpen}>
          <DialogContent className="sm:max-w-md bg-slate-900 border-slate-800 text-white">
            <DialogHeader>
              <DialogTitle className="text-xl font-bold flex items-center gap-2">
                <Stethoscope className="text-emerald-400" size={20} />
                Book Veterinary Appointment
              </DialogTitle>
              <DialogDescription className="text-slate-400 text-xs">
                Booking with <strong className="text-emerald-300">{selectedVet?.displayName}</strong>
              </DialogDescription>
            </DialogHeader>

            <form onSubmit={handleBookingSubmit} className="space-y-4 py-2">
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1.5">
                  <Label htmlFor="petName" className="text-xs text-slate-300">Pet / Animal Name *</Label>
                  <Input
                    id="petName"
                    required
                    placeholder="e.g. Bruno or Stray Puppy"
                    value={petName}
                    onChange={(e) => setPetName(e.target.value)}
                    className="bg-slate-950 border-slate-700 text-xs text-white"
                  />
                </div>

                <div className="space-y-1.5">
                  <Label htmlFor="species" className="text-xs text-slate-300">Species *</Label>
                  <select
                    id="species"
                    value={species}
                    onChange={(e) => setSpecies(e.target.value)}
                    className="w-full rounded-md border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white focus:outline-none focus:ring-1 focus:ring-emerald-500"
                  >
                    <option value="DOG">Dog</option>
                    <option value="CAT">Cat</option>
                    <option value="BIRD">Bird</option>
                    <option value="RABBIT">Rabbit</option>
                    <option value="OTHER">Other</option>
                  </select>
                </div>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="type" className="text-xs text-slate-300">Consultation Category *</Label>
                <select
                  id="type"
                  value={appointmentType}
                  onChange={(e) => setAppointmentType(e.target.value)}
                  className="w-full rounded-md border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white focus:outline-none focus:ring-1 focus:ring-emerald-500"
                >
                  <option value="ROUTINE_CHECKUP">Routine Health Checkup</option>
                  <option value="RESCUE_EMERGENCY">Emergency Rescue Examination</option>
                  <option value="VACCINATION">Vaccination / Deworming</option>
                  <option value="SURGERY">Surgery / Neutering Consultation</option>
                  <option value="FOLLOW_UP">Follow-up Review</option>
                </select>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1.5">
                  <Label htmlFor="date" className="text-xs text-slate-300">Preferred Date *</Label>
                  <Input
                    id="date"
                    type="date"
                    required
                    value={appointmentDate}
                    onChange={(e) => setAppointmentDate(e.target.value)}
                    className="bg-slate-950 border-slate-700 text-xs text-white"
                  />
                </div>

                <div className="space-y-1.5">
                  <Label htmlFor="time" className="text-xs text-slate-300">Preferred Time Slot *</Label>
                  <select
                    id="time"
                    value={appointmentTime}
                    onChange={(e) => setAppointmentTime(e.target.value)}
                    className="w-full rounded-md border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white focus:outline-none focus:ring-1 focus:ring-emerald-500"
                  >
                    <option value="09:00">09:00 AM</option>
                    <option value="10:00">10:00 AM</option>
                    <option value="11:00">11:00 AM</option>
                    <option value="12:00">12:00 PM</option>
                    <option value="14:00">02:00 PM</option>
                    <option value="15:00">03:00 PM</option>
                    <option value="16:00">04:00 PM</option>
                    <option value="17:00">05:00 PM</option>
                  </select>
                </div>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="reason" className="text-xs text-slate-300">Reason / Symptoms *</Label>
                <textarea
                  id="reason"
                  required
                  rows={2}
                  placeholder="Describe observed injuries, fever, cough, or routine requirements..."
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  className="w-full rounded-md border border-slate-700 bg-slate-950 p-2 text-xs text-white focus:outline-none focus:ring-1 focus:ring-emerald-500"
                />
              </div>

              <DialogFooter className="pt-2">
                <Button
                  type="button"
                  variant="ghost"
                  onClick={() => setIsBookingOpen(false)}
                  className="text-slate-400 hover:text-white text-xs"
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  disabled={bookMutation.isPending}
                  className="bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs"
                >
                  {bookMutation.isPending ? "Submitting..." : "Confirm Booking"}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
        </div>
      </div>
    </MainLayout>
  );
}
