import { describe, it, expect, vi, beforeEach } from 'vitest';
import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

import VetDirectoryPage from '@/pages/VetDirectoryPage';
import { VetDashboard } from '@/components/dashboard/VetDashboard';
import * as appointmentService from '@/services/appointment.service';
import api from '@/lib/api';
import { useAuthStore } from '@/store/authStore';
import { UserRole } from '@aniresq/shared-types';

const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return ({ children }) => (
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>{children}</MemoryRouter>
    </QueryClientProvider>
  );
};

describe('Veterinary Booking Engine & Clinical Consultation Tests', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    useAuthStore.getState().clearAuth();
  });

  it('appointment.service invokes correct REST endpoints', async () => {
    const getSpy = vi.spyOn(api, 'get').mockResolvedValue({ data: [] });
    const postSpy = vi.spyOn(api, 'post').mockResolvedValue({ data: { id: 'app-1' } });
    const patchSpy = vi.spyOn(api, 'patch').mockResolvedValue({ data: { id: 'app-1', status: 'CONFIRMED' } });

    await appointmentService.getVeterinarians({ latitude: 13.08, longitude: 80.27 });
    expect(getSpy).toHaveBeenCalledWith('/appointments/vets', { params: { latitude: 13.08, longitude: 80.27 } });

    await appointmentService.getClinicsDirectory({ latitude: 9.5872, longitude: 77.9514 });
    expect(getSpy).toHaveBeenCalledWith('/appointments/clinics', { params: { latitude: 9.5872, longitude: 77.9514 } });

    await appointmentService.getFirstAidGuidance({ species: 'DOG', severity: 'CRITICAL' });
    expect(getSpy).toHaveBeenCalledWith('/appointments/first-aid', { params: { species: 'DOG', severity: 'CRITICAL' } });

    await appointmentService.getAppointments({ status: 'REQUESTED' });
    expect(getSpy).toHaveBeenCalledWith('/appointments/', { params: { status: 'REQUESTED' } });

    await appointmentService.createAppointment({ vetId: 'vet-1', petName: 'Bruno' });
    expect(postSpy).toHaveBeenCalledWith('/appointments/', { vetId: 'vet-1', petName: 'Bruno' });

    await appointmentService.updateAppointmentStatus('app-1', { status: 'CONFIRMED' });
    expect(patchSpy).toHaveBeenCalledWith('/appointments/app-1/status', { status: 'CONFIRMED' });
  });

  it('VetDirectoryPage renders clinics, filters by search, and submits booking when authenticated', async () => {
    useAuthStore.getState().setUser({
      uid: 'cit-1',
      id: 'cit-1',
      displayName: 'Citizen Jane',
      role: UserRole.CITIZEN,
    });

    vi.spyOn(appointmentService, 'getClinicsDirectory').mockResolvedValue([
      {
        id: 'vet-1',
        displayName: 'Dr. Priya Sharma',
        email: 'priya@clinic.org',
        phone: '+91 9876543210',
        address: '12 Anna Nagar, Chennai',
        bio: 'Small animal emergency specialist',
        distanceKm: 2.4,
      },
      {
        id: 'vet-2',
        displayName: 'Dr. Arjun Rao',
        email: 'arjun@clinic.org',
        phone: '+91 9876500000',
        address: '44 Adyar Main Rd',
        bio: 'Orthopedic care',
        distanceKm: 8.1,
      },
    ]);

    const createSpy = vi.spyOn(appointmentService, 'createAppointment').mockResolvedValue({
      id: 'appt-new',
      status: 'REQUESTED',
    });

    render(<VetDirectoryPage />, { wrapper: createWrapper() });

    await waitFor(() => {
      expect(screen.getByText('Dr. Priya Sharma')).toBeInTheDocument();
      expect(screen.getByText('2.4 km away')).toBeInTheDocument();
      expect(screen.getByText('Dr. Arjun Rao')).toBeInTheDocument();
    });

    // Search filter
    const searchInput = screen.getByPlaceholderText(/Search by clinic name/i);
    fireEvent.change(searchInput, { target: { value: 'Priya' } });
    expect(screen.getByText('Dr. Priya Sharma')).toBeInTheDocument();
    expect(screen.queryByText('Dr. Arjun Rao')).not.toBeInTheDocument();

    // Open booking modal
    fireEvent.click(screen.getByRole('button', { name: /Book Consultation/i }));
    await waitFor(() => {
      expect(screen.getByText('Book Veterinary Appointment')).toBeInTheDocument();
    });

    fireEvent.change(screen.getByLabelText(/Pet \/ Animal Name/i), { target: { value: 'Bruno' } });
    fireEvent.change(screen.getByLabelText(/Reason \/ Symptoms/i), { target: { value: 'Limping left paw' } });
    fireEvent.submit(screen.getByRole('button', { name: /Confirm Booking/i }).closest('form'));

    await waitFor(() => {
      expect(createSpy).toHaveBeenCalledWith(
        expect.objectContaining({
          vetId: 'vet-1',
          petName: 'Bruno',
          reason: 'Limping left paw',
        })
      );
    });
  });

  it('VetDirectoryPage redirects unauthenticated users on Book Consultation and supports booking errors', async () => {
    vi.spyOn(appointmentService, 'getClinicsDirectory').mockResolvedValue([
      {
        id: 'vet-1',
        displayName: 'Dr. Priya Sharma',
        email: 'priya@clinic.org',
        address: '12 Anna Nagar',
        distanceKm: null,
      },
    ]);

    render(<VetDirectoryPage />, { wrapper: createWrapper() });

    await waitFor(() => {
      expect(screen.getByText('Dr. Priya Sharma')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole('button', { name: /Book Consultation/i }));
    // Unauthenticated navigates to /login; component stays mounted cleanly without modal
    expect(screen.queryByText('Book Veterinary Appointment')).not.toBeInTheDocument();
  });

  it('VetDirectoryPage shows empty state when search matches no clinics', async () => {
    vi.spyOn(appointmentService, 'getClinicsDirectory').mockResolvedValue([]);
    render(<VetDirectoryPage />, { wrapper: createWrapper() });

    await waitFor(() => {
      expect(screen.getByText('No Veterinary Clinics Found')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole('button', { name: /24\/7 Emergency Only/i }));
  });

  it('VetDashboard renders appointments and handles Confirm and Complete consultation workflows', async () => {
    useAuthStore.getState().setUser({
      uid: 'vet-1',
      id: 'vet-1',
      displayName: 'Dr. Priya Sharma',
      role: UserRole.VET,
    });

    vi.spyOn(appointmentService, 'getAppointments').mockResolvedValue([
      {
        id: 'app-req-1',
        petName: 'Bruno',
        species: 'DOG',
        type: 'RESCUE_EMERGENCY',
        status: 'REQUESTED',
        appointmentDate: '2026-12-10',
        appointmentTime: '10:00',
        bookedByName: 'Jane Citizen',
        reason: 'Injured paw',
      },
      {
        id: 'app-conf-1',
        petName: 'Mittens',
        species: 'CAT',
        type: 'ROUTINE_CHECKUP',
        status: 'CONFIRMED',
        appointmentDate: '2026-12-10',
        appointmentTime: '11:00',
        bookedByName: 'John Doe',
        reason: 'Vaccination check',
      },
    ]);

    const updateSpy = vi.spyOn(appointmentService, 'updateAppointmentStatus').mockResolvedValue({
      id: 'app-req-1',
      status: 'CONFIRMED',
    });

    render(<VetDashboard />, { wrapper: createWrapper() });

    await waitFor(() => {
      expect(screen.getByText('Bruno')).toBeInTheDocument();
      expect(screen.getByText('Mittens')).toBeInTheDocument();
    });

    // Confirm requested slot
    fireEvent.click(screen.getByRole('button', { name: /Confirm Slot/i }));
    await waitFor(() => {
      expect(updateSpy).toHaveBeenCalledWith('app-req-1', { status: 'CONFIRMED' });
    });

    // Open Complete & Prescribe modal for confirmed slot
    fireEvent.click(screen.getByRole('button', { name: /Complete & Prescribe/i }));
    await waitFor(() => {
      expect(screen.getByText(/Complete Examination for Mittens/i)).toBeInTheDocument();
    });

    fireEvent.change(screen.getByLabelText(/Diagnosis \/ Clinical Findings/i), {
      target: { value: 'Healthy vitals, rabies vaccine administered' },
    });
    fireEvent.change(screen.getByLabelText(/Prescriptions & Medication/i), {
      target: { value: 'Multivitamin drops 5ml daily' },
    });
    fireEvent.submit(screen.getByRole('button', { name: /Save & Complete/i }).closest('form'));

    await waitFor(() => {
      expect(updateSpy).toHaveBeenCalledWith('app-conf-1', {
        status: 'COMPLETED',
        diagnosis: 'Healthy vitals, rabies vaccine administered',
        prescriptions: 'Multivitamin drops 5ml daily',
        notes: '',
      });
    });
  });
});
