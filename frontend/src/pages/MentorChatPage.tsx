import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { MarkdownMessage } from '../components/MarkdownMessage';
import {
  AlertCircle,
  Bot,
  ExternalLink,
  Loader2,
  MessageSquarePlus,
  Send,
  ShieldCheck,
  Sparkles,
  Trash2,
  User as UserIcon,
} from 'lucide-react';
import { ApiError } from '../api/client';
import { mentorApi } from '../api/phase5';
import { AppShell } from '../components/AppShell';
import type {
  MentorGroundedRef,
  MentorMessage,
  MentorSession,
} from '../types/api';

const STARTER_PROMPTS = [
  'I am in my first year. What should I learn first?',
  'I know basic Python. What should I do next?',
  'How should I prepare for my first internship?',
  'Which projects should I build for a backend developer role?',
  'How should I prepare for technical interviews?',
];

function resolveInternalRoute(ref: MentorGroundedRef): string {
  if (ref.route) return ref.route;
  switch (ref.type) {
    case 'task':
    case 'roadmap_task':
      return '/roadmap';
    case 'skill':
    case 'skill_gap':
      return '/skills';
    case 'project':
    case 'resource':
    case 'learning_resource':
      return '/projects-resources';
    case 'dsa':
      return '/dsa';
    case 'opportunity':
      return '/opportunities';
    case 'company':
      return '/placements';
    default:
      return '/dashboard';
  }
}

export function MentorChatPage() {
  const [sessions, setSessions] = useState<MentorSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<MentorMessage[]>([]);
  const [loadingSessions, setLoadingSessions] = useState(true);
  const [loadingMessages, setLoadingMessages] = useState(false);
  const [sending, setSending] = useState(false);
  const [creatingSession, setCreatingSession] = useState(false);
  const [deletingSessionId, setDeletingSessionId] = useState<string | null>(null);
  const [draft, setDraft] = useState('');
  const [error, setError] = useState<string | null>(null);

  const bottomRef = useRef<HTMLDivElement | null>(null);

  const loadSessions = useCallback(async () => {
    setError(null);
    try {
      const res = await mentorApi.listSessions();
      setSessions(res.items);
      setActiveSessionId((prev) => prev || res.items[0]?.id || null);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load mentor sessions.');
    } finally {
      setLoadingSessions(false);
    }
  }, []);

  useEffect(() => {
    void loadSessions();
  }, [loadSessions]);

  const loadMessages = useCallback(async (sessionId: string) => {
    setLoadingMessages(true);
    setError(null);
    try {
      const res = await mentorApi.getMessages(sessionId);
      setMessages(res.messages);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load conversation.');
    } finally {
      setLoadingMessages(false);
    }
  }, []);

  useEffect(() => {
    if (activeSessionId) {
      void loadMessages(activeSessionId);
    } else {
      setMessages([]);
    }
  }, [activeSessionId, loadMessages]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const handleCreateSession = async (title?: string): Promise<MentorSession | null> => {
    setCreatingSession(true);
    setError(null);
    try {
      const session = await mentorApi.createSession(title);
      setSessions((prev) => [session, ...prev]);
      setActiveSessionId(session.id);
      setMessages([]);
      return session;
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to create chat session.');
      return null;
    } finally {
      setCreatingSession(false);
    }
  };

  const handleDeleteSession = async (sessionId: string) => {
    setDeletingSessionId(sessionId);
    setError(null);
    try {
      await mentorApi.deleteSession(sessionId);
      setSessions((prev) => {
        const remaining = prev.filter((item) => item.id !== sessionId);
        if (activeSessionId === sessionId) {
          setActiveSessionId(remaining[0]?.id ?? null);
          setMessages([]);
        }
        return remaining;
      });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to delete chat session.');
    } finally {
      setDeletingSessionId(null);
    }
  };

  const sendPrompt = async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || sending) return;

    setError(null);
    setSending(true);
    setDraft('');

    try {
      let targetSessionId = activeSessionId;
      if (!targetSessionId) {
        const created = await handleCreateSession(trimmed.slice(0, 60));
        if (!created) {
          setDraft(trimmed);
          setSending(false);
          return;
        }
        targetSessionId = created.id;
      }

      const res = await mentorApi.sendMessage(targetSessionId, trimmed);
      setMessages((prev) => [...prev, res.user_message, res.assistant_message]);

      // Refresh session list ordering/titles silently
      mentorApi
        .listSessions()
        .then((list) => setSessions(list.items))
        .catch(() => {});
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Failed to send message.');
      setDraft(trimmed);
    } finally {
      setSending(false);
    }
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    void sendPrompt(draft);
  };

  return (
    <AppShell
      title="AI Career & Learning Mentor"
      subtitle="Context-aware guidance grounded in your semester, skill gaps, and roadmap"
    >
      <div className="space-y-4">
        {/* Privacy & Accuracy Notice */}
        <div className="rounded-xl border border-slate-200 bg-white px-4 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs text-slate-600 shadow-xs">
          <div className="flex items-start sm:items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5 sm:mt-0" />
            <span>
              <strong>PII-Stripped & Grounded:</strong> Only your academic stage, career goal,
              skill gaps, and unlocked tasks are shared—never your name, email, or college.
            </span>
          </div>
          <span className="text-[11px] text-slate-500 shrink-0">
            Unverified company details are approximate
          </span>
        </div>

        {error && (
          <div className="flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 p-3.5 text-sm text-rose-800">
            <AlertCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-600" />
            <span>{error}</span>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
          {/* Session Sidebar */}
          <aside className="lg:col-span-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-xs flex flex-col gap-3 max-h-[70vh]">
            <button
              type="button"
              disabled={creatingSession}
              onClick={() => void handleCreateSession()}
              className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-3.5 py-2.5 text-xs sm:text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60 cursor-pointer"
            >
              {creatingSession ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <MessageSquarePlus className="h-4 w-4" />
              )}
              <span>New Chat Session</span>
            </button>

            <div className="flex-1 overflow-y-auto space-y-1.5 pr-1">
              {loadingSessions ? (
                <div className="py-8 flex justify-center text-slate-400">
                  <Loader2 className="h-5 w-5 animate-spin" />
                </div>
              ) : sessions.length === 0 ? (
                <p className="py-6 text-center text-xs text-slate-500">
                  No chats yet. Pick a starter prompt or ask a question!
                </p>
              ) : (
                sessions.map((s) => {
                  const isActive = s.id === activeSessionId;
                  const isDeleting = deletingSessionId === s.id;
                  return (
                    <div
                      key={s.id}
                      className={`group flex items-center gap-1 rounded-xl border pr-1.5 transition-colors ${
                        isActive
                          ? 'border-indigo-200 bg-indigo-50/80 text-indigo-900'
                          : 'border-transparent hover:bg-slate-50 text-slate-700'
                      }`}
                    >
                      <button
                        type="button"
                        onClick={() => setActiveSessionId(s.id)}
                        className="min-w-0 flex-1 px-3 py-2.5 text-left cursor-pointer"
                      >
                        <p className="text-xs font-semibold truncate">{s.title || 'Mentor Chat'}</p>
                        <p className="mt-0.5 text-[10px] text-slate-400">
                          {new Date(s.updated_at).toLocaleDateString()}
                        </p>
                      </button>
                      <button
                        type="button"
                        disabled={isDeleting}
                        aria-label={`Delete ${s.title || 'Mentor Chat'}`}
                        title="Delete chat"
                        onClick={() => void handleDeleteSession(s.id)}
                        className="shrink-0 rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600 disabled:opacity-50 cursor-pointer"
                      >
                        {isDeleting ? (
                          <Loader2 className="h-3.5 w-3.5 animate-spin" />
                        ) : (
                          <Trash2 className="h-3.5 w-3.5" />
                        )}
                      </button>
                    </div>
                  );
                })
              )}
            </div>
          </aside>

          {/* Chat Thread */}
          <section className="lg:col-span-9 rounded-2xl border border-slate-200 bg-white shadow-xs flex flex-col min-h-[65vh] max-h-[75vh]">
            <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4">
              {loadingMessages ? (
                <div className="h-full flex items-center justify-center gap-2 text-sm text-slate-500">
                  <Loader2 className="h-5 w-5 animate-spin text-indigo-600" />
                  <span>Loading messages...</span>
                </div>
              ) : messages.length === 0 ? (
                <div className="py-8 max-w-2xl mx-auto text-center space-y-5">
                  <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600 border border-indigo-100">
                    <Bot className="h-6 w-6" />
                  </div>
                  <div>
                    <h2 className="text-lg font-bold text-slate-900">
                      Ask your PathPilot Mentor anything
                    </h2>
                    <p className="mt-1 text-sm text-slate-600">
                      Answers automatically adapt to your current semester, top skill gaps, and
                      unlocked roadmap tasks—even offline via deterministic fallback.
                    </p>
                  </div>

                  <div className="space-y-2 text-left">
                    <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 text-center">
                      Try a suggested question
                    </p>
                    <div className="flex flex-wrap justify-center gap-2">
                      {STARTER_PROMPTS.map((prompt) => (
                        <button
                          key={prompt}
                          type="button"
                          disabled={sending}
                          onClick={() => void sendPrompt(prompt)}
                          className="rounded-xl border border-slate-200 bg-slate-50/80 px-3.5 py-2 text-xs font-medium text-slate-700 hover:border-indigo-300 hover:bg-indigo-50/60 hover:text-indigo-800 transition-colors cursor-pointer text-left"
                        >
                          {prompt}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              ) : (
                messages.map((msg) => {
                  const isUser = msg.sender === 'user';
                  const isFallback = msg.mode === 'deterministic_fallback';

                  return (
                    <div
                      key={msg.id}
                      className={`flex gap-3 ${isUser ? 'justify-end' : 'justify-start'}`}
                    >
                      {!isUser && (
                        <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-indigo-600 text-white mt-0.5">
                          <Bot className="h-4 w-4" />
                        </span>
                      )}

                      <div
                        className={`max-w-[85%] rounded-2xl px-4 py-3 space-y-2.5 ${
                          isUser
                            ? 'bg-indigo-600 text-white'
                            : 'bg-slate-50 border border-slate-200 text-slate-800'
                        }`}
                      >
                        {!isUser && (
                          <div className="flex flex-wrap items-center gap-2">
                            <span
                              className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[10px] font-semibold ${
                                isFallback
                                  ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
                                  : 'bg-indigo-50 border-indigo-200 text-indigo-700'
                              }`}
                            >
                              <Sparkles className="h-3 w-3" />
                              {isFallback ? 'Offline Grounded Mode' : 'Cloud AI Mentor'}
                            </span>
                          </div>
                        )}

                        {isUser ? (
                          <div className="text-sm leading-relaxed whitespace-pre-wrap">
                            {msg.content}
                          </div>
                        ) : (
                          <MarkdownMessage content={msg.content} />
                        )}

                        {!isUser && msg.grounded_refs && msg.grounded_refs.length > 0 && (
                          <div className="pt-2 border-t border-slate-200/80 flex flex-wrap items-center gap-1.5">
                            <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-400 mr-1">
                              Grounded Refs:
                            </span>
                            {msg.grounded_refs.map((ref, idx) => {
                              const label =
                                ref.title ?? ref.label ?? ref.type ?? `Ref ${idx + 1}`;
                              if (ref.url) {
                                return (
                                  <a
                                    key={`${label}-${idx}`}
                                    href={ref.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="inline-flex items-center gap-1 rounded-md bg-white border border-slate-200 px-2 py-0.5 text-[11px] font-medium text-indigo-700 hover:bg-indigo-50"
                                  >
                                    <span>{label}</span>
                                    <ExternalLink className="h-2.5 w-2.5" />
                                  </a>
                                );
                              }
                              return (
                                <Link
                                  key={`${label}-${idx}`}
                                  to={resolveInternalRoute(ref)}
                                  className="inline-flex items-center gap-1 rounded-md bg-white border border-slate-200 px-2 py-0.5 text-[11px] font-medium text-indigo-700 hover:bg-indigo-50"
                                >
                                  <span>{label}</span>
                                </Link>
                              );
                            })}
                          </div>
                        )}
                      </div>

                      {isUser && (
                        <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-slate-200 text-slate-700 mt-0.5">
                          <UserIcon className="h-4 w-4" />
                        </span>
                      )}
                    </div>
                  );
                })
              )}

              {sending && (
                <div className="flex items-center gap-2.5 text-xs text-slate-500">
                  <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
                    <Loader2 className="h-4 w-4 animate-spin" />
                  </span>
                  <span>PathPilot Mentor is thinking...</span>
                </div>
              )}

              <div ref={bottomRef} />
            </div>

            {/* Quick Starter Chips when chat already started */}
            {messages.length > 0 && (
              <div className="px-4 py-2 border-t border-slate-100 bg-slate-50/60 flex items-center gap-2 overflow-x-auto">
                <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-400 shrink-0">
                  Quick prompts:
                </span>
                {STARTER_PROMPTS.slice(0, 3).map((p) => (
                  <button
                    key={p}
                    type="button"
                    disabled={sending}
                    onClick={() => void sendPrompt(p)}
                    className="shrink-0 rounded-full border border-slate-200 bg-white px-2.5 py-1 text-[11px] text-slate-600 hover:border-indigo-300 hover:text-indigo-700 cursor-pointer"
                  >
                    {p}
                  </button>
                ))}
              </div>
            )}

            {/* Composer */}
            <form
              onSubmit={handleSubmit}
              className="p-3 sm:p-4 border-t border-slate-200 bg-white rounded-b-2xl flex items-center gap-2.5"
            >
              <input
                type="text"
                aria-label="Ask your AI mentor a question"
                value={draft}
                onChange={(e) => setDraft(e.target.value)}
                disabled={sending}
                placeholder="Ask about your roadmap, DSA, internships, or next project..."
                className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
              />
              <button
                type="submit"
                disabled={sending || !draft.trim()}
                className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60 transition-colors cursor-pointer shrink-0"
              >
                {sending ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Send className="h-4 w-4" />
                )}
                <span className="hidden sm:inline">Send</span>
              </button>
            </form>
          </section>
        </div>
      </div>
    </AppShell>
  );
}
