"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { Award, BookOpen, CheckCircle2, Info } from "lucide-react";
import { CommandShell } from "@/components/layout/CommandShell";
import { useApp } from "@/context/AppContext";
import { apiRequest } from "@/lib/api";

interface QuizQ {
  id: string;
  question_en: string;
  question_ta: string;
  options_en: string[];
  options_ta: string[];
}

interface EduModule {
  id: string;
  slug: string;
  category: string;
  difficulty: string;
  title_en: string;
  title_ta: string;
  summary_en: string;
  summary_ta: string;
  content_en: { sections: { heading: string; body: string }[]; labeled_example: string };
  content_ta: { sections: { heading: string; body: string }[]; labeled_example: string };
  estimated_minutes: number;
  progress: { status: string; progress_percent: number };
  questions: QuizQ[];
}

export default function AwarenessCenterPage() {
  const { user, language } = useApp();
  const [modules, setModules] = useState<EduModule[]>([]);
  const [score, setScore] = useState(0);
  const [disclaimer, setDisclaimer] = useState("");
  const [levelFilter, setLevelFilter] = useState("all");
  const [selectedSlug, setSelectedSlug] = useState<string | null>(null);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [quizResult, setQuizResult] = useState<{
    score_percent: number;
    passed: boolean;
    awareness_score: number;
    review: { is_correct: boolean; explanation_en: string; explanation_ta: string }[];
  } | null>(null);
  const [quizErr, setQuizErr] = useState<string | null>(null);

  const load = useCallback(() => {
    apiRequest<{ awareness_score: number; awareness_disclaimer: string; modules: EduModule[] }>("/education")
      .then((d) => {
        setModules(d.modules);
        setScore(d.awareness_score);
        setDisclaimer(d.awareness_disclaimer);
        setSelectedSlug((prev) => prev || d.modules[0]?.slug || null);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const isTamil = language === "ta";
  const visibleModules = modules.filter((m) => levelFilter === "all" || m.difficulty === levelFilter);
  const activeMod = modules.find((m) => m.slug === selectedSlug) || visibleModules[0];

  const handleSubmitQuiz = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeMod) return;
    setQuizErr(null);
    const ordered = activeMod.questions.map((_, i) => answers[i] ?? -1);
    if (ordered.some((v) => v < 0)) {
      setQuizErr("Please select an option for every question.");
      return;
    }
    try {
      const res = await apiRequest<typeof quizResult>(`/education/${activeMod.slug}/quiz`, {
        method: "POST",
        body: JSON.stringify({ answers: ordered }),
      });
      setQuizResult(res);
      if (res) setScore(res.awareness_score);
      load();
    } catch (err) {
      setQuizErr(err instanceof Error ? err.message : "Could not submit quiz.");
    }
  };

  return (
    <CommandShell
      title="Security Awareness Center"
      subtitle="Bilingual (English & Tamil) interactive scam defense lessons across beginner, intermediate, and advanced levels."
    >
      {/* Score & Disclaimer */}
      <div className="scamnex-card rounded-2xl p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-start gap-3">
          <Award className="w-8 h-8 text-[#20C997] shrink-0" />
          <div>
            <p className="text-sm font-bold">
              Digital Safety Awareness Progress: <span className="font-mono text-[#20C997]">{score}%</span>
            </p>
            <p className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-1 mt-0.5">
              <Info className="w-3.5 h-3.5 text-[#16D9F5] shrink-0" />
              <span>{disclaimer || "Educational progress measure only, not a guarantee of cybersecurity."}</span>
            </p>
          </div>
        </div>
        <div className="flex flex-wrap gap-2 text-xs">
          {["all", "beginner", "intermediate", "advanced"].map((lvl) => (
            <button
              key={lvl}
              type="button"
              onClick={() => setLevelFilter(lvl)}
              className={`px-3 py-1.5 rounded-lg capitalize font-semibold border ${
                levelFilter === lvl ? "bg-[#16D9F5] text-[#07111F] border-[#16D9F5]" : "scamnex-elevated"
              }`}
            >
              {lvl}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-4 space-y-2.5">
          {visibleModules.map((m) => (
            <button
              key={m.id}
              type="button"
              onClick={() => {
                setSelectedSlug(m.slug);
                setAnswers({});
                setQuizResult(null);
                setQuizErr(null);
              }}
              className={`w-full text-left p-4 rounded-2xl border transition-colors ${
                activeMod?.slug === m.slug ? "bg-[#16D9F5]/10 border-[#16D9F5]" : "scamnex-card hover:border-[#4F8CFF]"
              }`}
            >
              <div className="flex items-center justify-between gap-2 text-[10px] font-mono uppercase">
                <span className="text-[#4F8CFF] font-bold">{m.difficulty}</span>
                {m.progress.status === "completed" && (
                  <span className="inline-flex items-center gap-1 text-[#20C997] font-bold">
                    <CheckCircle2 className="w-3.5 h-3.5" /> Done
                  </span>
                )}
              </div>
              <p className="text-sm font-bold mt-1">{isTamil ? m.title_ta : m.title_en}</p>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                {isTamil ? m.summary_ta : m.summary_en}
              </p>
            </button>
          ))}
        </div>

        <div className="lg:col-span-8">
          {activeMod && (
            <div className="scamnex-card rounded-2xl p-6 space-y-6">
              <div>
                <span className="text-xs font-mono uppercase text-[#16D9F5]">
                  {activeMod.category} • {activeMod.difficulty} • {activeMod.estimated_minutes} min
                </span>
                <h2 className="text-2xl font-bold mt-1">
                  {isTamil ? activeMod.title_ta : activeMod.title_en}
                </h2>
              </div>

              <div className="space-y-4">
                {(isTamil ? activeMod.content_ta : activeMod.content_en).sections.map((sec, idx) => (
                  <div key={idx} className="scamnex-elevated rounded-xl p-4 space-y-1.5">
                    <h3 className="text-sm font-bold flex items-center gap-2">
                      <BookOpen className="w-4 h-4 text-[#16D9F5]" />
                      {sec.heading}
                    </h3>
                    <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed">{sec.body}</p>
                  </div>
                ))}

                <div className="rounded-xl p-4 bg-[#FFB84D]/10 border border-[#FFB84D]/35 text-xs">
                  <p className="font-bold text-[#FFB84D] mb-1">Realistic Labeled Example</p>
                  <p className="text-slate-700 dark:text-slate-200">
                    {(isTamil ? activeMod.content_ta : activeMod.content_en).labeled_example}
                  </p>
                </div>
              </div>

              {/* Interactive Quiz */}
              <div className="pt-4 border-t border-slate-200 dark:border-[#1A2E4B] space-y-4">
                <h3 className="text-base font-bold">Knowledge Check Quiz</h3>
                {!user ? (
                  <div className="scamnex-elevated rounded-xl p-4 text-xs flex items-center justify-between gap-3">
                    <span>Sign in to save quiz results and update your Digital Safety Awareness Score.</span>
                    <Link href="/auth/login" className="px-3 py-1.5 rounded-lg bg-[#16D9F5] text-[#07111F] font-bold shrink-0">
                      Sign In
                    </Link>
                  </div>
                ) : (
                  <form onSubmit={handleSubmitQuiz} className="space-y-4">
                    {activeMod.questions.map((q, qIdx) => (
                      <div key={q.id} className="scamnex-elevated rounded-xl p-4 space-y-2.5">
                        <p className="text-sm font-semibold">
                          {qIdx + 1}. {isTamil ? q.question_ta : q.question_en}
                        </p>
                        <div className="space-y-1.5">
                          {(isTamil ? q.options_ta : q.options_en).map((opt, oIdx) => (
                            <label key={oIdx} className="flex items-start gap-2.5 text-xs cursor-pointer p-2 rounded-lg hover:bg-white/50 dark:hover:bg-[#07111F]">
                              <input
                                type="radio"
                                name={`q-${q.id}`}
                                checked={answers[qIdx] === oIdx}
                                onChange={() => setAnswers((p) => ({ ...p, [qIdx]: oIdx }))}
                                className="mt-0.5"
                              />
                              <span>{opt}</span>
                            </label>
                          ))}
                        </div>
                        {quizResult?.review[qIdx] && (
                          <p
                            className={`text-xs pt-1 font-medium ${
                              quizResult.review[qIdx].is_correct ? "text-[#20C997]" : "text-[#FFB84D]"
                            }`}
                          >
                            {quizResult.review[qIdx].is_correct ? "Correct: " : "Explanation: "}
                            {isTamil ? quizResult.review[qIdx].explanation_ta : quizResult.review[qIdx].explanation_en}
                          </p>
                        )}
                      </div>
                    ))}
                    {quizErr && <p className="text-xs text-[#FF5263]">{quizErr}</p>}
                    {quizResult && (
                      <div className="rounded-xl p-3 bg-[#20C997]/15 border border-[#20C997]/35 text-xs font-bold text-[#20C997]">
                        Quiz Score: {quizResult.score_percent}% ({quizResult.passed ? "Passed — Module Completed!" : "Review explanations & try again"})
                      </div>
                    )}
                    <button
                      type="submit"
                      className="px-5 py-2.5 rounded-xl font-bold text-xs bg-[#16D9F5] text-[#07111F]"
                    >
                      Submit Quiz Answers
                    </button>
                  </form>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </CommandShell>
  );
}
