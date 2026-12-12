import { Link } from "react-router-dom";
import { FileUp, ListChecks, MessageSquare, RotateCcw } from "lucide-react";
import { Logo } from "../components/ui/Logo";

const steps = [
  { icon: FileUp, title: "Upload your slides", text: "Drop in a PDF or PowerPoint up to 10 MB." },
  { icon: ListChecks, title: "Take your quiz", text: "Single-choice, multiple-choice and true/false questions at the difficulty you pick." },
  { icon: MessageSquare, title: "Ask the tutor", text: "Chat about your slides and the answers you missed." },
  { icon: RotateCcw, title: "Retake and compare", text: "Every attempt is saved, so you can see what improved." },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <Logo />
        <div className="flex items-center gap-2">
          <Link to="/login" className="btn-secondary">Sign in</Link>
          <Link to="/register" className="btn-primary">Get started</Link>
        </div>
      </header>

      <section className="mx-auto grid max-w-6xl gap-12 px-6 py-16 lg:grid-cols-2 lg:py-24">
        <div>
          <h1 className="text-5xl font-medium leading-[1.08] text-brand-900 sm:text-6xl">
            Turn the slides you have into the quiz you need.
          </h1>
          <p className="mt-6 max-w-lg text-lg text-ink-soft">
            Upload a lecture presentation. Get a graded quiz with an explanation for every answer,
            then talk through anything you got wrong with a tutor that has read your slides.
          </p>
          <div className="mt-8 flex gap-3">
            <Link to="/register" className="btn-primary px-6 py-3">Upload a presentation</Link>
            <a href="#how" className="btn-secondary px-6 py-3">See how it works</a>
          </div>
        </div>

        {/* Memorable element: a sample question card the product actually produces */}
        <div className="card self-center p-6 lg:rotate-1" aria-hidden="true">
          <p className="text-sm text-ink-faint">Slide 7 · Multiple choice</p>
          <p className="mt-2 font-display text-xl">Which properties does a B-tree guarantee?</p>
          <ul className="mt-4 space-y-2 text-sm">
            {[["Balanced height", true], ["Sorted keys in every node", true], ["Constant-time insertion", false], ["Leaves at the same depth", true]].map(([t, ok]) => (
              <li key={String(t)} className={`rounded-lg border px-3 py-2 ${ok ? "border-brand-200 bg-brand-50 text-brand-800" : "border-paper-line text-ink-soft"}`}>{t}</li>
            ))}
          </ul>
          <p className="mt-4 text-sm text-ink-soft">Every explanation points back to the slide it came from.</p>
        </div>
      </section>

      <section id="how" className="border-t border-paper-line bg-paper-tint py-16">
        <div className="mx-auto max-w-6xl px-6">
          <h2 className="text-3xl font-medium">How it works</h2>
          <ol className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {steps.map(({ icon: Icon, title, text }) => (
              <li key={title} className="card p-5">
                <Icon className="text-brand-600" size={22} />
                <h3 className="mt-3 text-lg font-medium">{title}</h3>
                <p className="mt-1 text-sm text-ink-soft">{text}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <footer className="border-t border-paper-line px-6 py-8 text-center text-sm text-ink-faint">
        Built for the VEZILKA AI Hackathon.
      </footer>
    </div>
  );
}
