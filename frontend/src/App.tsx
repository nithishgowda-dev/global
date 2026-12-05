import { Suspense, lazy } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import { AuthProvider, useAuth } from './context/AuthContext';
import { AppShell } from './components/layout/AppShell';
import type { UserRole } from './data/mockData';

const LandingPage = lazy(() => import('./pages/LandingPage'));
const RegisterPage = lazy(() => import('./pages/RegisterPage'));
const LoginPage = lazy(() => import('./pages/LoginPage'));
const PatientDashboard = lazy(() => import('./pages/PatientDashboard'));
const DoctorDashboard = lazy(() => import('./pages/DoctorDashboard'));
const AdminDashboard = lazy(() => import('./pages/AdminDashboard'));
const HealthWorkerDashboard = lazy(() => import('./pages/HealthWorkerDashboard'));
const ChatbotPage = lazy(() => import('./pages/ChatbotPage'));
const VoiceAssistantPage = lazy(() => import('./pages/VoiceAssistantPage'));
const ReportExplainerPage = lazy(() => import('./pages/ReportExplainerPage'));
const HealthRecordsPage = lazy(() => import('./pages/HealthRecordsPage'));
const HealthTrackingPage = lazy(() => import('./pages/HealthTrackingPage'));
const AnalyticsPage = lazy(() => import('./pages/AnalyticsPage'));
const FacilityFinderPage = lazy(() => import('./pages/FacilityFinderPage'));
const EmergencyPage = lazy(() => import('./pages/EmergencyPage'));
const ProfileSettingsPage = lazy(() => import('./pages/ProfileSettingsPage'));
const HealthLibraryPage = lazy(() => import('./pages/HealthLibraryPage'));
const SchemesPage = lazy(() => import('./pages/SchemesPage'));
const HealthCampsPage = lazy(() => import('./pages/HealthCampsPage'));
const AppointmentsPage = lazy(() => import('./pages/AppointmentsPage'));
const PrivacyGrievancePage = lazy(() => import('./pages/PrivacyGrievancePage'));

function RoleRoute({ allowedRoles, children }: { allowedRoles: UserRole[]; children: JSX.Element }) {
  const { user } = useAuth();
  if (user && !allowedRoles.includes(user.role)) {
    return (
      <div role="alert" className="rounded-2xl border-2 border-red-700 bg-red-50 p-6 font-bold text-red-900">
        Access Denied (403): Your account role ({user.role}) is not authorized for this workspace.
      </div>
    );
  }
  return children;
}

export function AppRoutes() {
  return (
    <Suspense fallback={<div className="p-6 text-center font-bold text-primary">Loading...</div>}>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/dashboard/patient" element={<RoleRoute allowedRoles={['patient', 'caregiver']}><PatientDashboard /></RoleRoute>} />
        <Route path="/dashboard/doctor" element={<RoleRoute allowedRoles={['doctor']}><DoctorDashboard /></RoleRoute>} />
        <Route path="/dashboard/admin" element={<RoleRoute allowedRoles={['admin']}><AdminDashboard /></RoleRoute>} />
        <Route path="/dashboard/worker" element={<RoleRoute allowedRoles={['health_worker']}><HealthWorkerDashboard /></RoleRoute>} />
        <Route path="/chat" element={<ChatbotPage />} />
        <Route path="/voice" element={<VoiceAssistantPage />} />
        <Route path="/reports" element={<ReportExplainerPage />} />
        <Route path="/records" element={<RoleRoute allowedRoles={['patient', 'caregiver', 'health_worker', 'doctor']}><HealthRecordsPage /></RoleRoute>} />
        <Route path="/tracking" element={<HealthTrackingPage />} />
        <Route path="/analytics" element={<RoleRoute allowedRoles={['admin', 'doctor']}><AnalyticsPage /></RoleRoute>} />
        <Route path="/facilities" element={<FacilityFinderPage />} />
        <Route path="/emergency" element={<EmergencyPage />} />
        <Route path="/settings" element={<ProfileSettingsPage />} />
        <Route path="/library" element={<HealthLibraryPage />} />
        <Route path="/schemes" element={<SchemesPage />} />
        <Route path="/camps" element={<HealthCampsPage />} />
        <Route path="/appointments" element={<AppointmentsPage />} />
        <Route path="/privacy" element={<PrivacyGrievancePage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppProvider>
          <AppShell>
            <AppRoutes />
          </AppShell>
        </AppProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}
