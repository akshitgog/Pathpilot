import type { ReactNode } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { Compass, Loader2 } from 'lucide-react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { AdminPage } from './pages/AdminPage';
import { AuthPage } from './pages/AuthPage';
import { DashboardPage } from './pages/DashboardPage';
import { DsaTrackerPage } from './pages/DsaTrackerPage';
import { LandingPage } from './pages/LandingPage';
import { MentorChatPage } from './pages/MentorChatPage';
import { OnboardingPage } from './pages/OnboardingPage';
import { OpportunitiesPage } from './pages/OpportunitiesPage';
import { PlacementPrepPage } from './pages/PlacementPrepPage';
import { ProfileSettingsPage } from './pages/ProfileSettingsPage';
import { ProgressPage } from './pages/ProgressPage';
import { ProjectsResourcesPage } from './pages/ProjectsResourcesPage';
import { RoadmapPage } from './pages/RoadmapPage';
import { SkillAnalysisPage } from './pages/SkillAnalysisPage';
import { WeeklyPlannerPage } from './pages/WeeklyPlannerPage';

function FullScreenLoader() {
  return (
    <div className="min-h-screen bg-slate-50 flex flex-col items-center justify-center gap-3 text-slate-600">
      <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-600 text-white shadow-xs">
        <Compass className="h-6 w-6" />
      </div>
      <div className="flex items-center gap-2 text-sm font-medium">
        <Loader2 className="h-4 w-4 animate-spin text-indigo-600" />
        <span>Loading PathPilot...</span>
      </div>
    </div>
  );
}

function RequireAuth({
  children,
  requireOnboarding = true,
  requireAdmin = false,
}: {
  children: ReactNode;
  requireOnboarding?: boolean;
  requireAdmin?: boolean;
}) {
  const { isLoading, isAuthenticated, user, profile } = useAuth();

  if (isLoading) {
    return <FullScreenLoader />;
  }

  if (!isAuthenticated || !user) {
    return <Navigate to="/auth" replace />;
  }

  if (requireAdmin && user.role !== 'admin') {
    return <Navigate to="/dashboard" replace />;
  }

  if (requireOnboarding && user.role !== 'admin' && !profile?.onboarding_completed) {
    return <Navigate to="/onboarding" replace />;
  }

  return <>{children}</>;
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/auth" element={<AuthPage />} />

      <Route
        path="/onboarding"
        element={
          <RequireAuth requireOnboarding={false}>
            <OnboardingPage />
          </RequireAuth>
        }
      />

      <Route
        path="/profile"
        element={
          <RequireAuth requireOnboarding={false}>
            <ProfileSettingsPage />
          </RequireAuth>
        }
      />

      <Route
        path="/dashboard"
        element={
          <RequireAuth>
            <DashboardPage />
          </RequireAuth>
        }
      />

      <Route
        path="/roadmap"
        element={
          <RequireAuth>
            <RoadmapPage />
          </RequireAuth>
        }
      />

      <Route
        path="/planner"
        element={
          <RequireAuth>
            <WeeklyPlannerPage />
          </RequireAuth>
        }
      />

      <Route
        path="/skills"
        element={
          <RequireAuth>
            <SkillAnalysisPage />
          </RequireAuth>
        }
      />

      <Route
        path="/progress"
        element={
          <RequireAuth>
            <ProgressPage />
          </RequireAuth>
        }
      />

      <Route
        path="/projects-resources"
        element={
          <RequireAuth>
            <ProjectsResourcesPage />
          </RequireAuth>
        }
      />
      <Route path="/resources" element={<Navigate to="/projects-resources" replace />} />
      <Route path="/projects" element={<Navigate to="/projects-resources" replace />} />

      <Route
        path="/dsa"
        element={
          <RequireAuth>
            <DsaTrackerPage />
          </RequireAuth>
        }
      />

      <Route
        path="/opportunities"
        element={
          <RequireAuth>
            <OpportunitiesPage />
          </RequireAuth>
        }
      />

      <Route
        path="/placements"
        element={
          <RequireAuth>
            <PlacementPrepPage />
          </RequireAuth>
        }
      />
      <Route path="/placement" element={<Navigate to="/placements" replace />} />

      <Route
        path="/mentor"
        element={
          <RequireAuth>
            <MentorChatPage />
          </RequireAuth>
        }
      />

      <Route
        path="/admin"
        element={
          <RequireAuth requireOnboarding={false} requireAdmin>
            <AdminPage />
          </RequireAuth>
        }
      />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
