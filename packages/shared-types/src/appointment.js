var AppointmentType = /* @__PURE__ */ ((AppointmentType2) => {
  AppointmentType2["RESCUE_EMERGENCY"] = "RESCUE_EMERGENCY";
  AppointmentType2["ROUTINE_CHECKUP"] = "ROUTINE_CHECKUP";
  AppointmentType2["VACCINATION"] = "VACCINATION";
  AppointmentType2["SURGERY"] = "SURGERY";
  AppointmentType2["FOLLOW_UP"] = "FOLLOW_UP";
  return AppointmentType2;
})(AppointmentType || {});

var AppointmentStatus = /* @__PURE__ */ ((AppointmentStatus2) => {
  AppointmentStatus2["REQUESTED"] = "REQUESTED";
  AppointmentStatus2["CONFIRMED"] = "CONFIRMED";
  AppointmentStatus2["COMPLETED"] = "COMPLETED";
  AppointmentStatus2["CANCELLED"] = "CANCELLED";
  return AppointmentStatus2;
})(AppointmentStatus || {});

export {
  AppointmentType,
  AppointmentStatus
};
