import { useState } from "react";
import { API_URL } from "../api";
import { Mail, MapPin, Phone, Send, CheckCircle2 } from "lucide-react";

// 👇 edit these three to your real details
const CONTACT_EMAIL = "iiiiaaali186@gmail.com";
const CONTACT_LOCATION = "University of Gujrat, Punjab";
const CONTACT_PHONE = "+92 300 0000000";

export default function Contact() {
  const [form, setForm] = useState({ name: "", email: "", message: "" });
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const res = await fetch(`${API_URL}/contact/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || `Failed (HTTP ${res.status})`);
      }
      setSent(true);
    } catch (err) {
      setError(err.message || "Failed to send message");
    } finally {
      setSubmitting(false);
    }
  };

  const update = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const inputCls =
    "w-full rounded-lg bg-white/5 border border-white/10 px-4 py-3 text-sm text-white placeholder-slate-400 focus:outline-none focus:border-fuchsia-400/60 focus:ring-2 focus:ring-fuchsia-500/20 transition";

  return (
    <section className="relative overflow-hidden bg-gradient-to-b from-slate-950 via-[#161333] to-slate-950">
      <div className="pointer-events-none absolute top-10 left-1/4 w-[400px] h-[400px] bg-blue-600/20 rounded-full blur-[150px]" />
      <div className="pointer-events-none absolute bottom-10 right-1/4 w-[400px] h-[400px] bg-fuchsia-600/20 rounded-full blur-[150px]" />

      <div className="relative mx-auto max-w-6xl px-6 py-20 fade-in">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-extrabold text-white">Get in Touch</h1>
          <p className="mt-3 text-slate-400">Questions about the system, a demo, or deployment? We'd love to hear from you.</p>
        </div>

        <div className="grid gap-8 md:grid-cols-2 items-start">
          {/* LEFT: glass info card */}
          <div className="rounded-[1.25rem] border border-white/10 bg-white/5 backdrop-blur-md p-8 shadow-xl">
            <h2 className="text-3xl font-extrabold text-white">Get in Touch</h2>
            <p className="mt-3 text-sm leading-relaxed text-slate-300">
              We're here to discuss your project and bring traffic-intelligence ideas to life.
              Reach out and our team will get back to you.
            </p>

            <div className="mt-8 space-y-5 text-sm">
              <div className="flex items-center gap-3 text-slate-200">
                <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-white/10 text-blue-300"><Mail className="h-4 w-4" /></span>
                {CONTACT_EMAIL}
              </div>
              <div className="flex items-center gap-3 text-slate-200">
                <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-white/10 text-fuchsia-300"><MapPin className="h-4 w-4" /></span>
                {CONTACT_LOCATION}
              </div>
              <div className="flex items-center gap-3 text-slate-200">
                <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-white/10 text-violet-300"><Phone className="h-4 w-4" /></span>
                {CONTACT_PHONE}
              </div>
            </div>
          </div>

          {/* RIGHT: form with animated flash border */}
          <div className="flash-border shadow-2xl">
            <div className="flash-border-inner p-8">
              {sent ? (
                <div className="flex items-start gap-2 rounded-lg bg-green-500/10 border border-green-400/30 p-4 text-sm text-green-300">
                  <CheckCircle2 className="h-5 w-5 shrink-0" />
                  <span>Thanks, your message has been sent. A confirmation email is on its way, and we'll get back to you shortly.</span>
                </div>
              ) : (
                <form onSubmit={submit} className="space-y-4">
                  <input required value={form.name} onChange={update("name")} placeholder="Your Name *" className={inputCls} />
                  <input required type="email" value={form.email} onChange={update("email")} placeholder="Email Address *" className={inputCls} />
                  <textarea required rows={5} value={form.message} onChange={update("message")} placeholder="Write your message..." className={inputCls} />
                  {error && (
                    <div className="text-sm text-red-300 bg-red-500/10 border border-red-400/30 rounded px-3 py-2">{error}</div>
                  )}
                  <button
                    type="submit"
                    disabled={submitting}
                    className="flex w-full items-center justify-center gap-2 rounded-full bg-gradient-to-r from-blue-500 via-violet-500 to-fuchsia-500 py-3 font-semibold text-white shadow-lg shadow-fuchsia-500/30 hover:opacity-95 transition disabled:opacity-60"
                  >
                    <Send className="h-4 w-4" /> {submitting ? "Sending..." : "Send Message"}
                  </button>
                </form>
              )}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}