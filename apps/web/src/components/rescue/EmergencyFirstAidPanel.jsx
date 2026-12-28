import { useQuery } from "@tanstack/react-query";
import { getClinicsDirectory, getFirstAidGuidance } from "@/services/appointment.service";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  AlertTriangle,
  CheckCircle2,
  XCircle,
  HeartPulse,
  MapPin,
  Phone,
  Navigation,
  Clock,
  ShieldAlert,
} from "lucide-react";

const VIRUDHUNAGAR_DEFAULT_COORDS = { lat: 9.5872, lng: 77.9514 };

export function EmergencyFirstAidPanel({
  species = "DOG",
  severity = "HIGH",
  position = null,
  title = "Immediate First Aid & Nearby Hospitals",
}) {
  const coords = position || VIRUDHUNAGAR_DEFAULT_COORDS;
  const hasUserPosition = Boolean(position?.lat && position?.lng);

  const { data: firstAid, isLoading: loadingFirstAid } = useQuery({
    queryKey: ["first-aid", species, severity],
    queryFn: () => getFirstAidGuidance({ species, severity }),
    staleTime: 60_000,
  });

  const { data: nearbyClinics = [], isLoading: loadingClinics } = useQuery({
    queryKey: ["nearby-clinics", coords.lat, coords.lng],
    queryFn: () =>
      getClinicsDirectory({
        latitude: coords.lat,
        longitude: coords.lng,
        limit: 3,
      }),
    staleTime: 30_000,
  });

  return (
    <div className="space-y-4">
      <Card className="bg-[#131B2C] border-amber-500/30 shadow-xl">
        <CardHeader className="pb-3 border-b border-slate-800/80">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <CardTitle className="text-lg font-bold text-white flex items-center gap-2">
              <HeartPulse className="w-5 h-5 text-rose-400" />
              {title}
            </CardTitle>
            {firstAid?.urgencyLabel && (
              <Badge className="bg-rose-500/15 text-rose-300 border-rose-500/30">
                {firstAid.urgencyLabel}
              </Badge>
            )}
          </div>
        </CardHeader>

        <CardContent className="p-5 space-y-5">
          {loadingFirstAid || !firstAid || !Array.isArray(firstAid.immediateSteps) ? (
            <div className="h-24 rounded-xl bg-slate-900/60 animate-pulse" />
          ) : (
            <>
              {/* Safety First */}
              <div className="flex items-start gap-3 p-3.5 rounded-xl bg-amber-500/10 border border-amber-500/25">
                <ShieldAlert className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
                <div>
                  <p className="text-xs font-bold uppercase tracking-wider text-amber-300">
                    Safety First
                  </p>
                  <p className="text-sm text-slate-200 mt-0.5">{firstAid.safetyFirst}</p>
                </div>
              </div>

              {/* Immediate Steps */}
              <div className="space-y-2">
                <h3 className="text-sm font-bold text-white">
                  {firstAid.title} — Immediate Steps
                </h3>
                <ul className="space-y-1.5 text-sm text-slate-300 list-disc pl-5">
                  {firstAid.immediateSteps.map((step, idx) => (
                    <li key={idx}>{step}</li>
                  ))}
                </ul>
              </div>

              {/* Do's and Don'ts */}
              <div className="grid md:grid-cols-2 gap-4">
                <div className="p-3.5 rounded-xl bg-emerald-500/5 border border-emerald-500/20 space-y-2">
                  <p className="text-xs font-bold uppercase tracking-wider text-emerald-400 flex items-center gap-1.5">
                    <CheckCircle2 className="w-4 h-4" /> Do
                  </p>
                  <ul className="space-y-1.5 text-xs text-slate-300">
                    {(firstAid.dos || []).map((item, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <span className="text-emerald-400 font-bold">•</span>
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="p-3.5 rounded-xl bg-rose-500/5 border border-rose-500/20 space-y-2">
                  <p className="text-xs font-bold uppercase tracking-wider text-rose-400 flex items-center gap-1.5">
                    <XCircle className="w-4 h-4" /> Do Not
                  </p>
                  <ul className="space-y-1.5 text-xs text-slate-300">
                    {(firstAid.donts || []).map((item, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <span className="text-rose-400 font-bold">•</span>
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              <p className="text-[11px] text-slate-400 flex items-center gap-1.5 pt-1">
                <AlertTriangle className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                {firstAid.disclaimer}
              </p>
            </>
          )}

          {/* Nearest Virudhunagar Hospitals */}
          <div className="pt-3 border-t border-slate-800 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <MapPin className="w-4 h-4 text-emerald-400" />
                Nearest Veterinary Hospitals ({hasUserPosition ? "From Pinned Location" : "Virudhunagar"})
              </h3>
              <span className="text-[11px] text-slate-400">
                Sorted in real time by distance
              </span>
            </div>

            {loadingClinics ? (
              <div className="h-24 rounded-xl bg-slate-900/60 animate-pulse" />
            ) : (
              <div className="grid md:grid-cols-3 gap-3">
                {(Array.isArray(nearbyClinics) ? nearbyClinics : []).map((clinic) => (
                  <div
                    key={clinic.id}
                    className="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800 flex flex-col justify-between gap-3"
                  >
                    <div className="space-y-1.5">
                      <div className="flex items-start justify-between gap-2">
                        <p className="text-xs font-bold text-white leading-snug">
                          {clinic.clinicName || clinic.displayName}
                        </p>
                        {clinic.distanceKm !== null && clinic.distanceKm !== undefined && (
                          <Badge className="bg-emerald-500/10 text-emerald-300 border-emerald-500/20 text-[10px] shrink-0">
                            {clinic.distanceKm} km
                          </Badge>
                        )}
                      </div>
                      {clinic.doctorName && (
                        <p className="text-[11px] text-emerald-400 font-medium">
                          {clinic.doctorName}
                        </p>
                      )}
                      <p className="text-[11px] text-slate-400 line-clamp-2">
                        {clinic.address}
                      </p>
                      <div className="flex flex-wrap gap-1 pt-0.5">
                        {clinic.is24x7 && (
                          <Badge className="bg-rose-500/15 text-rose-300 border-rose-500/30 text-[10px]">
                            <Clock className="w-2.5 h-2.5 mr-1" /> 24/7
                          </Badge>
                        )}
                        {clinic.isSample && (
                          <Badge className="bg-slate-800 text-slate-300 border-slate-700 text-[10px]">
                            Sample Directory
                          </Badge>
                        )}
                      </div>
                    </div>

                    <div className="flex gap-2">
                      {clinic.phone && (
                        <Button
                          type="button"
                          asChild
                          size="sm"
                          variant="outline"
                          className="flex-1 h-8 text-xs border-slate-700 bg-slate-800/70 text-white hover:bg-slate-700"
                        >
                          <a href={`tel:${clinic.phone.replace(/\s+/g, "")}`}>
                            <Phone className="w-3 h-3 mr-1" /> Call
                          </a>
                        </Button>
                      )}
                      {clinic.latitude && clinic.longitude && (
                        <Button
                          type="button"
                          asChild
                          size="sm"
                          variant="outline"
                          className="flex-1 h-8 text-xs border-slate-700 bg-slate-800/70 text-emerald-300 hover:bg-slate-700"
                        >
                          <a
                            href={`https://www.google.com/maps/dir/?api=1&destination=${clinic.latitude},${clinic.longitude}`}
                            target="_blank"
                            rel="noreferrer"
                          >
                            <Navigation className="w-3 h-3 mr-1" /> Map
                          </a>
                        </Button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
