import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import type { Anomaly, Country, DashboardResponse, Run, Scenario } from '../types';

export const useDashboard = (year = 2025) =>
  useQuery({
    queryKey: ['dashboard', year],
    queryFn: () => api<DashboardResponse>(`/dashboard?year=${year}`),
  });

export const useAnomalies = () =>
  useQuery({
    queryKey: ['anomalies'],
    queryFn: () => api<{ items: Anomaly[] }>('/anomalies'),
  });

export const useCountries = () =>
  useQuery({
    queryKey: ['countries'],
    queryFn: () => api<{ items: Country[] }>('/countries'),
  });

export const useScenarios = () =>
  useQuery({
    queryKey: ['demo-scenarios'],
    queryFn: () => api<{ items: Scenario[] }>('/demo/scenarios'),
  });

export const useRuns = () =>
  useQuery({
    queryKey: ['runs'],
    queryFn: () => api<{ items: Run[] }>('/runs'),
  });
