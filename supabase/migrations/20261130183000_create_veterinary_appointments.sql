-- Migration: 20261130183000_create_veterinary_appointments.sql
-- Description: Creates veterinary appointments table, enums, triggers, indexes, and RLS policies.

-- 1. Create Enums for Veterinary Appointments
DO $$ BEGIN
  CREATE TYPE appointment_type AS ENUM ('RESCUE_EMERGENCY', 'ROUTINE_CHECKUP', 'VACCINATION', 'SURGERY', 'FOLLOW_UP');
EXCEPTION
  WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
  CREATE TYPE appointment_status AS ENUM ('REQUESTED', 'CONFIRMED', 'COMPLETED', 'CANCELLED');
EXCEPTION
  WHEN duplicate_object THEN null;
END $$;

-- 2. Create Veterinary Appointments Table
CREATE TABLE IF NOT EXISTS public.vet_appointments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  vet_id UUID REFERENCES public.users(id) ON DELETE CASCADE NOT NULL,
  booked_by UUID REFERENCES public.users(id) ON DELETE SET NULL,
  pet_name TEXT NOT NULL,
  species TEXT NOT NULL DEFAULT 'DOG',
  animal_id UUID REFERENCES public.animals(id) ON DELETE SET NULL,
  rescue_id UUID REFERENCES public.rescues(id) ON DELETE SET NULL,
  appointment_date DATE NOT NULL,
  appointment_time TEXT NOT NULL,
  type appointment_type NOT NULL DEFAULT 'ROUTINE_CHECKUP'::appointment_type,
  status appointment_status NOT NULL DEFAULT 'REQUESTED'::appointment_status,
  reason TEXT NOT NULL,
  diagnosis TEXT,
  prescriptions TEXT,
  notes TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
  updated_at TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

-- 3. Prevent Double-Booking on Active Slots for the Same Veterinarian
CREATE UNIQUE INDEX IF NOT EXISTS uq_vet_active_slot
  ON public.vet_appointments (vet_id, appointment_date, appointment_time)
  WHERE status IN ('REQUESTED', 'CONFIRMED');

-- 4. Fast Query Indexes
CREATE INDEX IF NOT EXISTS idx_vet_appointments_vet_id
  ON public.vet_appointments (vet_id);

CREATE INDEX IF NOT EXISTS idx_vet_appointments_booked_by
  ON public.vet_appointments (booked_by);

CREATE INDEX IF NOT EXISTS idx_vet_appointments_status
  ON public.vet_appointments (status);

-- 5. Automatic updated_at Trigger
DROP TRIGGER IF EXISTS update_vet_appointments_modtime ON public.vet_appointments;
CREATE TRIGGER update_vet_appointments_modtime
  BEFORE UPDATE ON public.vet_appointments
  FOR EACH ROW EXECUTE PROCEDURE update_updated_at_column();

-- 6. Row Level Security (RLS)
ALTER TABLE public.vet_appointments ENABLE ROW LEVEL SECURITY;

-- 6a. Select Policy: Citizens view own bookings, Vets view assigned appointments, Staff/Admins view all
CREATE POLICY "Users and vets can view relevant appointments"
  ON public.vet_appointments FOR SELECT
  USING (
    auth.uid() = booked_by
    OR auth.uid() = vet_id
    OR public.is_admin()
    OR auth.role() = 'service_role'
  );

-- 6b. Insert Policy: Authenticated users can book appointments
CREATE POLICY "Authenticated users can book appointments"
  ON public.vet_appointments FOR INSERT
  WITH CHECK (
    (auth.role() = 'authenticated' AND auth.uid() = booked_by)
    OR auth.role() = 'service_role'
  );

-- 6c. Update Policy: Vets can update assigned appointments, citizens can cancel own, admins can update any
CREATE POLICY "Vets and creators can update appointments"
  ON public.vet_appointments FOR UPDATE
  USING (
    auth.uid() = vet_id
    OR (auth.uid() = booked_by AND status = 'REQUESTED'::appointment_status)
    OR public.is_admin()
    OR auth.role() = 'service_role'
  );

-- 6d. Delete Policy: Admins or service_role only
CREATE POLICY "Admins can delete appointments"
  ON public.vet_appointments FOR DELETE
  USING (
    public.is_admin()
    OR auth.role() = 'service_role'
  );

-- 7. Enforce API-only access: revoke direct table privileges from untrusted client roles
REVOKE ALL ON TABLE public.vet_appointments FROM anon, authenticated, public;
GRANT ALL ON TABLE public.vet_appointments TO service_role;
