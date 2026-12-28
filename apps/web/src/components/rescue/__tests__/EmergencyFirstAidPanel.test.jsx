import { describe, it, expect, vi, beforeEach } from 'vitest';
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { EmergencyFirstAidPanel } from '@/components/rescue/EmergencyFirstAidPanel';
import * as appointmentService from '@/services/appointment.service';

const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return ({ children }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
};

describe('EmergencyFirstAidPanel', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('renders species-aware first aid tips and nearest Virudhunagar clinics', async () => {
    vi.spyOn(appointmentService, 'getFirstAidGuidance').mockResolvedValue({
      species: 'DOG',
      severity: 'CRITICAL',
      title: 'Dog Emergency Stabilization',
      urgencyLabel: 'Life-Threatening — Act Within Minutes',
      safetyFirst: 'Ensure road/traffic safety first.',
      immediateSteps: ['Control heavy bleeding with steady cloth pressure.'],
      dos: ['Approach slowly from the side.'],
      donts: ['Never give human painkillers.'],
      disclaimer: 'For temporary stabilization only.',
    });

    vi.spyOn(appointmentService, 'getClinicsDirectory').mockResolvedValue([
      {
        id: 'sample-vnr-01',
        displayName: 'Dr. Karthikeyan S. — Virudhunagar Veterinary Polyclinic',
        doctorName: 'Dr. Karthikeyan S.',
        clinicName: 'Virudhunagar Veterinary Polyclinic',
        address: 'Madurai Road, Virudhunagar',
        phone: '+91 4562 245 108',
        latitude: 9.5872,
        longitude: 77.9514,
        distanceKm: 0.4,
        is24x7: true,
        isSample: true,
      },
    ]);

    render(
      <EmergencyFirstAidPanel
        species="DOG"
        severity="CRITICAL"
        position={{ lat: 9.5872, lng: 77.9514 }}
      />,
      { wrapper: createWrapper() }
    );

    await waitFor(() => {
      expect(screen.getByText(/Dog Emergency Stabilization/i)).toBeInTheDocument();
      expect(screen.getByText(/Life-Threatening/i)).toBeInTheDocument();
      expect(screen.getByText(/Virudhunagar Veterinary Polyclinic/i)).toBeInTheDocument();
      expect(screen.getByText('0.4 km')).toBeInTheDocument();
    });
  });
});
