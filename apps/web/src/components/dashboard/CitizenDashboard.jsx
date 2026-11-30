import { Card, CardContent } from "@/components/ui/card";
import { HeartHandshake, Megaphone, ArrowRight, Clock, Loader2, Trophy, Star, Stethoscope, Calendar, CheckCircle2 } from "lucide-react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/hooks/useAuth";
import { useQuery } from "@tanstack/react-query";
import { getRescueRequests } from "@/services/rescue.service";
import { getPosts } from "@/services/lostfound.service";
import { getAppointments } from "@/services/appointment.service";
import { RescueCard } from "@/components/rescue/RescueCard";
import { LostFoundStatus, LostFoundType } from "@aniresq/shared-types";

const CitizenDashboard = () => {
  const { user } = useAuth();

  const { data: myRescues, isLoading: loadingRescues } = useQuery({
    queryKey: ["my-rescues", user?.uid],
    queryFn: () => getRescueRequests({ reporterId: user?.uid }),
    enabled: !!user?.uid,
  });

  const { data: achievements, isLoading: loadingAchievements } = useQuery({
    queryKey: ["my-achievements", user?.uid],
    queryFn: () => getPosts({ reporterId: user?.uid, status: LostFoundStatus.RESOLVED }),
    enabled: !!user?.uid,
  });

  const { data: myAppointments = [], isLoading: loadingAppointments } = useQuery({
    queryKey: ["my-appointments", user?.uid],
    queryFn: () => getAppointments(),
    enabled: !!user?.uid,
  });

  const resolvedRescues = (myRescues || []).filter((r) => r.status === "RESOLVED");

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-5xl mx-auto py-4">
      
      <div>
        <h1 className="text-3xl font-black text-white tracking-tight">Citizen Dashboard</h1>
        <p className="text-sm text-slate-400 mt-1">Welcome! How would you like to help animals today?</p>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
        {/* SOS Card */}
        <Link to="/report-rescue" className="block group">
          <Card className="border-rose-500/20 bg-rose-500/5 shadow-xl shadow-black/20 rounded-3xl hover:bg-rose-500/10 transition-colors h-full">
            <CardContent className="p-8 flex flex-col items-center text-center space-y-4">
              <div className="w-16 h-16 rounded-full bg-rose-500/20 flex items-center justify-center text-rose-500 group-hover:scale-110 transition-transform">
                <Megaphone size={32} />
              </div>
              <div>
                <h3 className="text-xl font-bold text-white mb-2">Emergency SOS</h3>
                <p className="text-sm text-slate-400">Report an injured or stray animal immediately for rescue operations.</p>
              </div>
              <div className="pt-4 text-rose-400 font-bold flex items-center gap-2 group-hover:gap-3 transition-all">
                Report Now <ArrowRight size={16} />
              </div>
            </CardContent>
          </Card>
        </Link>

        {/* Adoption Card */}
        <Link to="/animals" className="block group">
          <Card className="border-blue-500/20 bg-blue-500/5 shadow-xl shadow-black/20 rounded-3xl hover:bg-blue-500/10 transition-colors h-full">
            <CardContent className="p-8 flex flex-col items-center text-center space-y-4">
              <div className="w-16 h-16 rounded-full bg-blue-500/20 flex items-center justify-center text-blue-500 group-hover:scale-110 transition-transform">
                <HeartHandshake size={32} />
              </div>
              <div>
                <h3 className="text-xl font-bold text-white mb-2">Adopt a Pet</h3>
                <p className="text-sm text-slate-400">Find your new best friend from our network of verified local shelters.</p>
              </div>
              <div className="pt-4 text-blue-400 font-bold flex items-center gap-2 group-hover:gap-3 transition-all">
                View Animals <ArrowRight size={16} />
              </div>
            </CardContent>
          </Card>
        </Link>

        {/* Donation Card */}
        <Link to="/donate" className="block group">
          <Card className="border-emerald-500/20 bg-emerald-500/5 shadow-xl shadow-black/20 rounded-3xl hover:bg-emerald-500/10 transition-colors h-full">
            <CardContent className="p-8 flex flex-col items-center text-center space-y-4">
              <div className="w-16 h-16 rounded-full bg-emerald-500/20 flex items-center justify-center text-emerald-500 group-hover:scale-110 transition-transform">
                <div className="font-serif text-3xl font-bold">$</div>
              </div>
              <div>
                <h3 className="text-xl font-bold text-white mb-2">Make a Donation</h3>
                <p className="text-sm text-slate-400">Support our partner NGOs and shelters to fund medical care and food.</p>
              </div>
              <div className="pt-4 text-emerald-400 font-bold flex items-center gap-2 group-hover:gap-3 transition-all">
                Donate <ArrowRight size={16} />
              </div>
            </CardContent>
          </Card>
        </Link>

        {/* Surrender Card */}
        <Link to="/surrender" className="block group">
          <Card className="border-purple-500/20 bg-purple-500/5 shadow-xl shadow-black/20 rounded-3xl hover:bg-purple-500/10 transition-colors h-full">
            <CardContent className="p-8 flex flex-col items-center text-center space-y-4">
              <div className="w-16 h-16 rounded-full bg-purple-500/20 flex items-center justify-center text-purple-500 group-hover:scale-110 transition-transform">
                <HeartHandshake size={32} />
              </div>
              <div>
                <h3 className="text-xl font-bold text-white mb-2">Donate an Animal</h3>
                <p className="text-sm text-slate-400">List an animal for adoption or surrender them to our trusted network.</p>
              </div>
              <div className="pt-4 text-purple-400 font-bold flex items-center gap-2 group-hover:gap-3 transition-all">
                Donate Animal <ArrowRight size={16} />
              </div>
            </CardContent>
          </Card>
        </Link>
      </div>

      {/* Lost & Found Banner */}
      <Link to="/lost-found" className="block group mt-8">
        <div className="bg-gradient-to-r from-blue-600/20 to-cyan-600/20 border border-blue-500/30 rounded-3xl p-8 flex flex-col md:flex-row items-center justify-between gap-6 hover:border-blue-500/50 transition-colors">
          <div>
            <h2 className="text-2xl font-bold text-white mb-2">Lost & Found Pets</h2>
            <p className="text-slate-400">Help reunite missing pets with their families, or report a found animal.</p>
          </div>
          <Button className="bg-blue-600 hover:bg-blue-500 text-white rounded-xl px-8 h-12 shadow-lg shadow-blue-500/20 shrink-0">
            View Reports
          </Button>
        </div>
      </Link>

      {/* Veterinary Clinic & Appointments Banner */}
      <Link to="/vets" className="block group mt-6">
        <div className="bg-gradient-to-r from-emerald-600/20 to-teal-600/20 border border-emerald-500/30 rounded-3xl p-8 flex flex-col md:flex-row items-center justify-between gap-6 hover:border-emerald-500/50 transition-colors">
          <div>
            <div className="flex items-center gap-2 text-emerald-400 font-bold text-xs uppercase tracking-wider mb-1">
              <Stethoscope size={16} /> Clinical Healthcare Network
            </div>
            <h2 className="text-2xl font-bold text-white mb-2">Book Veterinary Care & Checkups</h2>
            <p className="text-slate-400">Schedule appointments with accredited local animal doctors for routine checkups, vaccinations, or emergency rescue treatments.</p>
          </div>
          <Button className="bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl px-8 h-12 shadow-lg shadow-emerald-500/20 shrink-0">
            Find Veterinarians
          </Button>
        </div>
      </Link>

      {/* My Veterinary Appointments Section */}
      <div className="mt-12">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-white flex items-center gap-2">
            <Stethoscope className="text-emerald-400" /> My Veterinary Appointments
          </h2>
          <Button asChild size="sm" variant="outline" className="border-slate-700 text-slate-300 hover:text-white">
            <Link to="/vets">Book New Appointment</Link>
          </Button>
        </div>

        {loadingAppointments ? (
          <div className="flex justify-center p-12">
            <Loader2 className="w-8 h-8 animate-spin text-emerald-500" />
          </div>
        ) : myAppointments && myAppointments.length > 0 ? (
          <div className="grid gap-4 md:grid-cols-2">
            {myAppointments.map((app) => (
              <Card key={app.id} className="bg-slate-900/60 border-slate-800 rounded-2xl p-5 space-y-3">
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="text-lg font-bold text-white">{app.petName}</h3>
                    <p className="text-xs text-slate-400">Dr. {app.vetName || "Veterinary Clinic"}</p>
                  </div>
                  <Badge
                    className={
                      app.status === "CONFIRMED"
                        ? "bg-blue-500/10 text-blue-400 border-blue-500/20 text-xs"
                        : app.status === "COMPLETED"
                        ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20 text-xs"
                        : app.status === "CANCELLED"
                        ? "bg-rose-500/10 text-rose-400 border-rose-500/20 text-xs"
                        : "bg-amber-500/10 text-amber-400 border-amber-500/20 text-xs"
                    }
                  >
                    {app.status}
                  </Badge>
                </div>
                <div className="flex items-center gap-4 text-xs text-slate-300">
                  <span className="flex items-center gap-1">
                    <Calendar size={13} className="text-emerald-400" /> {app.appointmentDate}
                  </span>
                  <span className="flex items-center gap-1">
                    <Clock size={13} className="text-emerald-400" /> {app.appointmentTime}
                  </span>
                </div>
                <p className="text-xs text-slate-400 bg-slate-950/60 p-2.5 rounded-lg border border-slate-800">
                  <strong>Reason:</strong> {app.reason}
                </p>
                {app.diagnosis && (
                  <div className="text-xs text-emerald-300 bg-emerald-950/20 p-2.5 rounded-lg border border-emerald-900/40">
                    <strong>Diagnosis:</strong> {app.diagnosis}
                    {app.prescriptions && <p className="mt-1"><strong>Rx:</strong> {app.prescriptions}</p>}
                  </div>
                )}
              </Card>
            ))}
          </div>
        ) : (
          <div className="bg-[#131B2C] border border-slate-800 rounded-3xl p-8 text-center text-slate-400">
            <Stethoscope className="w-10 h-10 mx-auto text-slate-600 mb-3" />
            <h3 className="text-base font-bold text-slate-300">No Veterinary Appointments Booked</h3>
            <p className="mt-1 text-xs">Need medical attention for a pet or rescued animal? Schedule an appointment with accredited veterinarians.</p>
          </div>
        )}
      </div>

      {/* My Reported Rescues Section */}
      <div className="mt-12">
        <h2 className="text-2xl font-bold text-white mb-6">My Reported SOS Dispatches</h2>
        
        {loadingRescues ? (
          <div className="flex justify-center p-12">
            <Loader2 className="w-8 h-8 animate-spin text-emerald-500" />
          </div>
        ) : myRescues && myRescues.length > 0 ? (
          <div className="grid gap-6 md:grid-cols-2">
            {myRescues.map((rescue) => (
              <RescueCard key={rescue.id} rescue={rescue} />
            ))}
          </div>
        ) : (
          <div className="bg-[#131B2C] border border-slate-800 rounded-3xl p-12 text-center text-slate-400">
            <Clock className="w-12 h-12 mx-auto text-slate-600 mb-4" />
            <h3 className="text-lg font-bold text-slate-300">No SOS Alerts Reported</h3>
            <p className="mt-2 text-sm">You haven't reported any animal emergencies yet. If you see an animal in need, use the Emergency SOS button above.</p>
          </div>
        )}
      </div>

      {/* Achievements Section */}
      <div className="mt-12 mb-8">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-white flex items-center gap-2">
            <Trophy className="text-yellow-500" /> My Achievements & Saved Lives
          </h2>
          {(resolvedRescues.length > 0 || (achievements && achievements.length > 0)) && (
            <span className="text-xs font-bold px-3 py-1 rounded-full bg-yellow-500/10 text-yellow-400 border border-yellow-500/20">
              {resolvedRescues.length + (achievements?.length || 0)} Accomplished
            </span>
          )}
        </div>
        
        {loadingAchievements || loadingRescues ? (
          <div className="flex justify-center p-12">
            <Loader2 className="w-8 h-8 animate-spin text-yellow-500" />
          </div>
        ) : (resolvedRescues.length > 0 || (achievements && achievements.length > 0)) ? (
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {/* Resolved Rescue Achievements */}
            {resolvedRescues.map((rescue) => (
              <Card key={`rescue-${rescue.id}`} className="border-emerald-500/30 bg-emerald-500/10 shadow-lg rounded-2xl overflow-hidden relative group">
                <div className="absolute top-0 left-0 w-full h-1.5 bg-gradient-to-r from-emerald-400 via-teal-500 to-cyan-500"></div>
                <CardContent className="p-6">
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="flex items-center gap-2 mb-2">
                        <Star className="w-5 h-5 text-emerald-400 fill-emerald-400" />
                        <span className="font-bold text-emerald-400 text-xs tracking-wider uppercase">
                          Lifesaver Citizen Hero
                        </span>
                      </div>
                      <h3 className="text-lg font-bold text-white mb-1 line-clamp-1">{rescue.title}</h3>
                      <p className="text-xs text-slate-300">
                        You reported this emergency for an injured or stray {rescue.species}. Responders successfully rescued the animal!
                      </p>
                    </div>
                  </div>
                  {rescue.photoUrls?.[0] && (
                    <div className="mt-4 h-32 rounded-xl overflow-hidden opacity-90 group-hover:opacity-100 transition-opacity bg-black">
                      <img src={rescue.photoUrls[0]} alt={rescue.title} className="w-full h-full object-cover" />
                    </div>
                  )}
                  <div className="mt-4 pt-3 border-t border-emerald-500/20 flex items-center justify-between">
                    <span className="text-[11px] text-emerald-400/80 font-mono">
                      Verified Case
                    </span>
                    <Link
                      to={`/rescue/${rescue.id}`}
                      className="text-xs text-emerald-400 hover:text-emerald-300 font-bold flex items-center gap-1 group-hover:gap-1.5 transition-all"
                    >
                      View Incident Report <ArrowRight size={14} />
                    </Link>
                  </div>
                </CardContent>
              </Card>
            ))}

            {/* Resolved Lost & Found Achievements */}
            {achievements && achievements.map((post) => (
              <Card key={`post-${post.id}`} className="border-yellow-500/30 bg-yellow-500/10 shadow-lg rounded-2xl overflow-hidden relative group">
                <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-yellow-400 to-amber-600"></div>
                <CardContent className="p-6">
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="flex items-center gap-2 mb-2">
                        <Star className="w-5 h-5 text-yellow-400 fill-yellow-400" />
                        <span className="font-bold text-yellow-400 text-xs tracking-wider uppercase">
                          {post.type === LostFoundType.LOST ? "Pet Reunited" : "Hero Finder"}
                        </span>
                      </div>
                      <h3 className="text-lg font-bold text-white mb-1 line-clamp-1">{post.title}</h3>
                      <p className="text-xs text-slate-300">
                        {post.type === LostFoundType.LOST 
                          ? "You successfully found and reunited this pet!" 
                          : "You successfully helped return this pet to its owner!"}
                      </p>
                    </div>
                  </div>
                  {post.photoUrls?.[0] && (
                    <div className="mt-4 h-32 rounded-xl overflow-hidden opacity-90 group-hover:opacity-100 transition-opacity">
                      <img src={post.photoUrls[0]} alt={post.title} className="w-full h-full object-cover" />
                    </div>
                  )}
                  <div className="mt-4 pt-3 border-t border-yellow-500/20 flex items-center justify-between">
                    <span className="text-[11px] text-yellow-400/80 font-mono">
                      Reunited
                    </span>
                    <Link
                      to={`/lost-found/${post.id}`}
                      className="text-xs text-yellow-400 hover:text-yellow-300 font-bold flex items-center gap-1"
                    >
                      View Details <ArrowRight size={14} />
                    </Link>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        ) : (
          <div className="bg-[#131B2C] border border-slate-800 rounded-3xl p-8 text-center text-slate-400">
            <div className="w-16 h-16 rounded-full bg-slate-800/50 flex items-center justify-center mx-auto mb-4 border border-slate-700">
              <Trophy className="w-8 h-8 text-slate-500" />
            </div>
            <h3 className="text-lg font-bold text-slate-300">No Achievements Yet</h3>
            <p className="mt-2 text-sm max-w-md mx-auto">
              When you report an emergency SOS and it gets resolved by responders, or when you reunite a lost pet, your achievements will be recorded here!
            </p>
          </div>
        )}
      </div>

    </div>
  );
};

export { CitizenDashboard };
