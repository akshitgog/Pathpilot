import { useState, type ReactNode } from 'react';
import { NavLink, useLocation, useNavigate } from 'react-router-dom';
import {
  BarChart3,
  Bot,
  Briefcase,
  CalendarDays,
  Code2,
  Compass,
  FolderGit2,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  Map,
  Menu,
  Rocket,
  Settings,
  ShieldCheck,
  TrendingUp,
  UserCheck,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

interface NavItem {
  to: string;
  label: string;
  icon: typeof LayoutDashboard;
  phaseBadge?: string;
  adminOnly?: boolean;
}

const NAV_ITEMS: NavItem[] = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/roadmap', label: '4-Year Roadmap', icon: Map },
  { to: '/planner', label: 'Weekly Planner', icon: CalendarDays },
  { to: '/skills', label: 'Skill Analysis', icon: BarChart3 },
  { to: '/progress', label: 'Progress & History', icon: TrendingUp },
  { to: '/projects-resources', label: 'Projects & Resources', icon: FolderGit2 },
  { to: '/dsa', label: 'DSA Tracker', icon: Code2 },
  { to: '/opportunities', label: 'Opportunities', icon: Rocket },
  { to: '/placements', label: 'Placement Prep', icon: Briefcase },
  { to: '/mentor', label: 'AI Mentor', icon: Bot },
  { to: '/admin', label: 'Admin Console', icon: ShieldCheck, adminOnly: true },
];

interface AppShellProps {
  title?: string;
  subtitle?: string;
  children: ReactNode;
}

export function AppShell({ title, subtitle, children }: AppShellProps) {
  const { user, profile, logout } = useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  const visibleItems = NAV_ITEMS.filter((item) => !item.adminOnly || user?.role === 'admin');

  const activeNav = visibleItems.find((item) => location.pathname.startsWith(item.to));
  const headerTitle = title ?? activeNav?.label ?? 'PathPilot';

  const handleLogout = async () => {
    await logout();
    navigate('/auth', { replace: true });
  };

  const sidebarContent = (
    <div className="flex h-full flex-col bg-white border-r border-slate-200">
      <div className="flex items-center justify-between px-5 py-4 border-b border-slate-200">
        <NavLink
          to="/"
          className="flex items-center gap-2.5 text-slate-900 font-semibold tracking-tight"
          onClick={() => setMobileMenuOpen(false)}
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-600 text-white shadow-xs">
            <Compass className="h-5 w-5" />
          </span>
          <div>
            <span className="block text-base leading-tight">PathPilot</span>
            <span className="block text-[11px] font-medium text-slate-500">B.Tech Career Mentor</span>
          </div>
        </NavLink>
        <button
          type="button"
          onClick={() => setMobileMenuOpen(false)}
          className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100 lg:hidden"
          aria-label="Close navigation menu"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      {profile && (
        <div className="mx-3 mt-4 rounded-xl border border-slate-200 bg-slate-50/80 p-3">
          <div className="flex items-center gap-2 text-xs font-medium text-slate-700">
            <GraduationCap className="h-4 w-4 text-indigo-600 shrink-0" />
            <span>
              Year {profile.academic_year} · Sem {profile.current_semester}
            </span>
          </div>
          {profile.target_career && (
            <p className="mt-1 text-xs text-slate-600 truncate" title={profile.target_career.name}>
              Goal: <span className="font-semibold text-slate-800">{profile.target_career.name}</span>
            </p>
          )}
          <p className="mt-0.5 text-[11px] text-slate-500">
            {profile.available_hours_per_week} hrs/week study budget
          </p>
        </div>
      )}

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1" aria-label="Main navigation">
        {visibleItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={() => setMobileMenuOpen(false)}
              className={({ isActive }) =>
                [
                  'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-indigo-50 text-indigo-700 border border-indigo-100'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900 border border-transparent',
                ].join(' ')
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span className="truncate">{item.label}</span>
            </NavLink>
          );
        })}

        <div className="pt-3 mt-3 border-t border-slate-200 space-y-1">
          <NavLink
            to="/profile"
            onClick={() => setMobileMenuOpen(false)}
            className={({ isActive }) =>
              [
                'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-indigo-50 text-indigo-700 border border-indigo-100'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900 border border-transparent',
              ].join(' ')
            }
          >
            <Settings className="h-4 w-4 shrink-0" />
            <span>Profile & Career Goal</span>
          </NavLink>
          <NavLink
            to="/onboarding"
            onClick={() => setMobileMenuOpen(false)}
            className={({ isActive }) =>
              [
                'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-100'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900 border border-transparent',
              ].join(' ')
            }
          >
            <UserCheck className="h-4 w-4 shrink-0" />
            <span>Diagnostic Assessment</span>
          </NavLink>
        </div>
      </nav>

      <div className="border-t border-slate-200 p-3">
        <div className="flex items-center justify-between gap-2 rounded-lg px-2 py-1.5">
          <div className="min-w-0">
            <p className="truncate text-sm font-medium text-slate-900">{user?.name}</p>
            <p className="truncate text-xs text-slate-500">{user?.email}</p>
          </div>
          <button
            type="button"
            onClick={() => void handleLogout()}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100 transition-colors cursor-pointer"
            title="Sign out"
          >
            <LogOut className="h-3.5 w-3.5" />
            <span>Logout</span>
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-slate-50 flex">
      {/* Desktop sidebar */}
      <aside className="hidden lg:block lg:w-64 lg:shrink-0 lg:sticky lg:top-0 lg:h-screen">
        {sidebarContent}
      </aside>

      {/* Mobile drawer overlay */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs"
            onClick={() => setMobileMenuOpen(false)}
            aria-hidden="true"
          />
          <div className="relative z-10 w-72 max-w-[85vw] h-full shadow-xl">{sidebarContent}</div>
        </div>
      )}

      {/* Main content area */}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="sticky top-0 z-30 bg-white/95 backdrop-blur-xs border-b border-slate-200 px-4 sm:px-6 lg:px-8 py-3.5">
          <div className="flex items-center justify-between gap-4">
            <div className="flex items-center gap-3 min-w-0">
              <button
                type="button"
                onClick={() => setMobileMenuOpen(true)}
                className="inline-flex items-center justify-center rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
                aria-label="Open navigation menu"
              >
                <Menu className="h-5 w-5" />
              </button>
              <div className="min-w-0">
                <h1 className="text-lg sm:text-xl font-semibold text-slate-900 truncate">
                  {headerTitle}
                </h1>
                {subtitle && <p className="text-xs sm:text-sm text-slate-500 truncate">{subtitle}</p>}
              </div>
            </div>

            <div className="hidden sm:flex items-center gap-2">
              {user?.role === 'admin' && (
                <span className="inline-flex items-center gap-1 rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-medium text-indigo-700 border border-indigo-200">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  Admin
                </span>
              )}
              {profile?.onboarding_completed && (
                <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-700 border border-emerald-200">
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
                  Onboarding Complete
                </span>
              )}
            </div>
          </div>
        </header>

        <main className="flex-1 px-4 sm:px-6 lg:px-8 py-6 max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
