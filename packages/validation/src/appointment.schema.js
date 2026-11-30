import { z } from "zod";
import { AppointmentType, AppointmentStatus } from "@aniresq/shared-types";

const appointmentCreateSchema = z.object({
  vetId: z.string().uuid("Invalid veterinarian ID"),
  petName: z.string().min(1, "Pet name is required").max(100),
  species: z.string().min(1, "Species is required"),
  animalId: z.string().uuid().optional().nullable(),
  rescueId: z.string().uuid().optional().nullable(),
  appointmentDate: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, "Appointment date must be in YYYY-MM-DD format"),
  appointmentTime: z.string().regex(/^\d{2}:\d{2}$/, "Appointment time must be in HH:MM format"),
  type: z.nativeEnum(AppointmentType).default("ROUTINE_CHECKUP"),
  reason: z.string().min(5, "Please provide a reason with at least 5 characters").max(1000),
  notes: z.string().max(1000).optional().nullable(),
});

const appointmentStatusUpdateSchema = z.object({
  status: z.nativeEnum(AppointmentStatus),
  diagnosis: z.string().max(2000).optional().nullable(),
  prescriptions: z.string().max(2000).optional().nullable(),
  notes: z.string().max(1000).optional().nullable(),
});

export {
  appointmentCreateSchema,
  appointmentStatusUpdateSchema,
};
