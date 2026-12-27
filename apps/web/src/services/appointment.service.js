import api from "@/lib/api";

export const getVeterinarians = async (params = {}) => {
  const response = await api.get("/appointments/vets", { params });
  return response.data;
};

export const getClinicsDirectory = async (params = {}) => {
  const response = await api.get("/appointments/clinics", { params });
  return response.data;
};

export const getFirstAidGuidance = async (params = {}) => {
  const response = await api.get("/appointments/first-aid", { params });
  return response.data;
};

export const getAppointments = async (params = {}) => {
  const response = await api.get("/appointments/", { params });
  return response.data;
};

export const createAppointment = async (data) => {
  const response = await api.post("/appointments/", data);
  return response.data;
};

export const updateAppointmentStatus = async (id, payload) => {
  const response = await api.patch(`/appointments/${id}/status`, payload);
  return response.data;
};
