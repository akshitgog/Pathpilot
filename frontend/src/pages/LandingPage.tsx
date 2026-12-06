import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BookOpen,
  CalendarClock,
  CheckCircle2,
  Compass,
  GitBranch,
  GraduationCap,
  Layers,
  ShieldAlert,
  Sparkles,
  Target,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const HOW_IT_WORKS = [
  {
    step: '01',
    title: 'Assess Your Baseline',
    description:
      'Share your academic year, weekly study hours, and complete a quick diagnostic quiz—no pressure, even if you are starting from zero.',
    icon: Target,
    accent: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  },
  {
    step: '02',
    title: '8-Semester Roadmap',
    description:
      'Get a prerequisite-ordered 4-year plan tailored to your chosen tech role, ensuring fundamentals come before advanced topics.',
    icon: GitBranch,
    accent: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  },
  {
    step: '03',
    title: 'Weekly Study Plan',
    description:
      'Turn big semester goals into realistic weekly tasks fitted inside the hours you actually have alongside college classes.',
    icon: CalendarClock,
    accent: 'bg-sky-50 text-sky-700 border-sky-200',
  },
  {
    step: '04',
    title: 'Career & Placement Prep',
    description:
      'Track curated projects, structured DSA sheets, internship checklists, company hiring patterns, and ask an AI mentor when stuck.',
    icon: Sparkles,
    accent: 'bg-amber-50 text-amber-700 border-amber-200',
  },
];

const YEAR_BREAKDOWN = [
  {
    year: '1st Year (Sem 1–2)',
    phase: 'Foundation Building',
    points: [
      'Programming basics: variables, loops, functions, arrays',
      'Git, GitHub, and beginner problem-solving habits',
      'Explore tech domains before committing to one track',
      'Build your first small starter programming projects',
    ],
  },
  {
    year: '2nd Year (Sem 3–4)',
    phase: 'Technical Development',
    points: [
      'Object-oriented programming & structured Data Structures',
      'Core CS foundations: DBMS, OS, and Computer Networks',
      'Start web, backend, data, or cloud development',
      'Build practical projects and try beginner coding contests',
    ],
  },
  {
    year: '3rd Year (Sem 5–6)',
    phase: 'Industry Preparation',
    points: [
      'Strengthen DSA problem-solving across trees, graphs, and DP',
      'Ship portfolio-grade projects with clear documentation',
      'Prepare resumes, participate in hackathons, apply for internships',
      'Practice technical interviews and system fundamentals',
    ],
  },
  {
    year: '4th Year (Sem 7–8)',
    phase: 'Placement Readiness',
    points: [
      'Revise core CS subjects and project architecture talking points',
      'Practice company-style coding assessments & aptitude rounds',
      'Prepare for technical and HR interviews systematically',
      'Track target companies and close remaining skill gaps',
    ],
  },
];

export function LandingPage() {
  const { isAuthenticated, profile, user } = useAuth();

  const authenticatedDestination =
    user?.role === 'admin'
      ? '/admin'
      : profile?.onboarding_completed
        ? '/dashboard'
        : '/onboarding';

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col">
      {/* Top navigation */}
      <header className="sticky top-0 z-30 bg-white/95 backdrop-blur-xs border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2.5 font-semibold text-slate-900">
            <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-600 text-white">
              <Compass className="h-5 w-5" />
            </span>
            <span className="text-lg tracking-tight">PathPilot</span>
          </Link>

          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-600">
            <a href="#how-it-works" className="hover:text-slate-900 transition-colors">
              How It Works
            </a>
            <a href="#four-year-plan" className="hover:text-slate-900 transition-colors">
              1st–4th Year Guide
            </a>
            <a href="#transparency" className="hover:text-slate-900 transition-colors">
              Guided Approach
            </a>
          </nav>

          <div className="flex items-center gap-2.5">
            {isAuthenticated ? (
              <Link
                to={authenticatedDestination}
                className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 transition-colors"
              >
                <span>
                  {profile?.onboarding_completed || user?.role === 'admin'
                    ? 'Open App'
                    : 'Continue Onboarding'}
                </span>
                <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link
                  to="/auth"
                  className="rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 transition-colors"
                >
                  Sign In
                </Link>
                <Link
                  to="/auth?mode=register"
                  className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 transition-colors"
                >
                  <span>Get Started</span>
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main className="flex-1">
        {/* Hero */}
        <section className="bg-white border-b border-slate-200">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-20 grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
            <div className="lg:col-span-7 space-y-6">
              <div className="inline-flex items-center gap-2 rounded-full bg-indigo-50 border border-indigo-200 px-3 py-1 text-xs font-semibold text-indigo-700">
                <GraduationCap className="h-3.5 w-3.5" />
                Built for 1st–4th Year B.Tech & CS Students
              </div>

              <h1 className="text-3xl sm:text-5xl font-bold tracking-tight text-slate-900 leading-[1.12]">
                Stop guessing what to learn next in college.
              </h1>

              <p className="text-base sm:text-lg text-slate-600 leading-relaxed max-w-2xl">
                PathPilot turns scattered tutorials and generic roadmaps into a clear, semester-by-semester learning plan—personalized to your academic year, current coding skills, target tech career, and weekly study hours.
              </p>

              <div className="flex flex-wrap items-center gap-3 pt-1">
                <Link
                  to={isAuthenticated ? authenticatedDestination : '/auth?mode=register'}
                  className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700 transition-colors shadow-xs"
                >
                  <span>{isAuthenticated ? 'Continue Your Plan' : 'Build My Roadmap'}</span>
                  <ArrowRight className="h-4 w-4" />
                </Link>
                {!isAuthenticated && (
                  <Link
                    to="/auth"
                    className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-5 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50 transition-colors"
                  >
                    Already have an account? Sign In
                  </Link>
                )}
              </div>

              <div className="pt-2 flex flex-wrap gap-x-6 gap-y-2 text-xs font-medium text-slate-500">
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                  Prerequisite-ordered tasks
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                  Clear “Why recommended?” explanations
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                  Realistic weekly hour budgets
                </span>
              </div>
            </div>

            {/* Structured preview card */}
            <div className="lg:col-span-5">
              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5 shadow-sm space-y-4">
                <div className="flex items-center justify-between border-b border-slate-200 pb-3">
                  <div>
                    <p className="text-xs font-medium text-slate-500">Sample Student Journey</p>
                    <p className="text-sm font-semibold text-slate-900">
                      Year 1 → Software Development Engineer
                    </p>
                  </div>
                  <span className="rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 text-xs font-medium text-emerald-700">
                    10 hrs/week
                  </span>
                </div>

                <div className="space-y-2.5">
                  <div className="rounded-xl border border-emerald-200 bg-white p-3.5">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold text-emerald-700">Step 1 · Completed</span>
                      <span className="text-slate-500">Sem 1</span>
                    </div>
                    <p className="mt-1 text-sm font-medium text-slate-900">
                      Programming Fundamentals (Loops, Functions, Arrays)
                    </p>
                    <p className="mt-0.5 text-xs text-slate-500">
                      Unlocks: Intro to Data Structures & Git Basics
                    </p>
                  </div>

                  <div className="rounded-xl border border-indigo-200 bg-white p-3.5">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold text-indigo-700">Step 2 · Next Action</span>
                      <span className="text-slate-500">6 hrs est.</span>
                    </div>
                    <p className="mt-1 text-sm font-medium text-slate-900">
                      Arrays, Strings & Time Complexity Basics
                    </p>
                    <p className="mt-0.5 text-xs text-slate-500">
                      Why: Closes a 40% skill gap before Trees & Graphs
                    </p>
                  </div>

                  <div className="rounded-xl border border-slate-200 bg-white/70 p-3.5">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-medium text-slate-500">Step 3 · Locked by Prerequisite</span>
                      <span className="text-slate-400">Sem 3–4</span>
                    </div>
                    <p className="mt-1 text-sm font-medium text-slate-700">
                      REST APIs, DBMS & Portfolio Web Project
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* How it works */}
        <section id="how-it-works" className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-16">
          <div className="max-w-2xl">
            <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
              How PathPilot Works
            </p>
            <h2 className="mt-2 text-2xl sm:text-3xl font-bold text-slate-900">
              Four structured steps from orientation to placement prep
            </h2>
            <p className="mt-2 text-sm sm:text-base text-slate-600">
              Every recommendation shows what to do, why it matters for your target role, and which prerequisites come first.
            </p>
          </div>

          <div className="mt-8 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {HOW_IT_WORKS.map((item) => {
              const Icon = item.icon;
              return (
                <div
                  key={item.step}
                  className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs flex flex-col"
                >
                  <div className="flex items-center justify-between">
                    <span
                      className={`inline-flex h-10 w-10 items-center justify-center rounded-xl border ${item.accent}`}
                    >
                      <Icon className="h-5 w-5" />
                    </span>
                    <span className="text-xs font-mono font-semibold text-slate-400">
                      STEP {item.step}
                    </span>
                  </div>
                  <h3 className="mt-4 text-base font-semibold text-slate-900">{item.title}</h3>
                  <p className="mt-2 text-sm text-slate-600 leading-relaxed">{item.description}</p>
                </div>
              );
            })}
          </div>
        </section>

        {/* 4-Year B.Tech Journey */}
        <section id="four-year-plan" className="bg-white border-y border-slate-200">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-16">
            <div className="flex flex-col md:flex-row md:items-end md:justify-between gap-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-emerald-600">
                  Semester-Aware Progression
                </p>
                <h2 className="mt-2 text-2xl sm:text-3xl font-bold text-slate-900">
                  Designed for 1st through 4th year students
                </h2>
                <p className="mt-2 text-sm sm:text-base text-slate-600 max-w-2xl">
                  Whether you are writing your first loop in Semester 1 or catching up for placements in Semester 7, your roadmap starts from where you are today.
                </p>
              </div>
              <Link
                to={isAuthenticated ? authenticatedDestination : '/auth?mode=register'}
                className="inline-flex items-center gap-1.5 text-sm font-semibold text-indigo-600 hover:text-indigo-700"
              >
                <span>Personalize your 8 semesters</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>

            <div className="mt-8 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
              {YEAR_BREAKDOWN.map((card) => (
                <div
                  key={card.year}
                  className="rounded-2xl border border-slate-200 bg-slate-50/60 p-5 flex flex-col"
                >
                  <span className="text-xs font-semibold text-indigo-600">{card.year}</span>
                  <h3 className="mt-1 text-base font-semibold text-slate-900">{card.phase}</h3>
                  <ul className="mt-4 space-y-2.5 text-sm text-slate-600">
                    {card.points.map((pt) => (
                      <li key={pt} className="flex items-start gap-2">
                        <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-indigo-500 shrink-0" />
                        <span>{pt}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Transparency & Explainability */}
        <section id="transparency" className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
            <div className="flex items-start gap-4">
              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-slate-100 text-slate-700 shrink-0">
                <BookOpen className="h-5 w-5" />
              </div>
              <div>
                <h3 className="text-base font-semibold text-slate-900">
                  Honest, Explainable Academic Guidance
                </h3>
                <p className="mt-1 text-sm text-slate-600 max-w-2xl leading-relaxed">
                  PathPilot separates verified skill assessments from self-reported topics, distinguishes core career requirements from optional recommendations, and labels external opportunities and company hiring patterns clearly as approximate or subject to change.
                </p>
              </div>
            </div>
            <div className="flex items-center gap-2 text-xs text-slate-500 shrink-0 bg-slate-50 border border-slate-200 rounded-xl px-3.5 py-2.5">
              <ShieldAlert className="h-4 w-4 text-amber-600 shrink-0" />
              <span>Guidance platform — never fake job guarantees</span>
            </div>
          </div>
        </section>
      </main>

      <footer className="border-t border-slate-200 bg-white">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
          <div className="flex items-center gap-2">
            <Layers className="h-4 w-4 text-indigo-600" />
            <span>PathPilot — Adaptive B.Tech Career & Learning Mentorship Platform</span>
          </div>
          <div className="flex items-center gap-4">
            <Link to="/auth" className="hover:text-slate-800">
              Sign In
            </Link>
            <Link to="/auth?mode=register" className="hover:text-slate-800">
              Register
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
