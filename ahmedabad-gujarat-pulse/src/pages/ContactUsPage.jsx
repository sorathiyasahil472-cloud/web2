import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { CheckCircle2, Mail, MapPin, Phone } from 'lucide-react';

export default function ContactUsPage() {
  const [searchParams] = useSearchParams();
  const initialTopic =
    searchParams.get('topic') === 'advertise'
      ? 'Advertise With Us'
      : 'News Tip / Editorial';

  const [form, setForm] = useState({
    name: '',
    email: '',
    topic: initialTopic,
    message: '',
  });
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!form.name.trim() || !form.email.includes('@') || !form.message.trim()) {
      setError('Please complete your name, a valid email, and your message.');
      return;
    }
    setSubmitted(true);
    setError('');
    setForm({ name: '', email: '', topic: initialTopic, message: '' });
  };

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <div className="border-b-2 border-gray-900 pb-6">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-pulse-red">
          Newsroom &amp; Partnerships
        </p>
        <h1 className="mt-1 font-editorial text-3xl font-bold text-gray-950 sm:text-4xl">
          Contact Us
        </h1>
        <p className="mt-2 max-w-2xl text-sm text-gray-600">
          Share a civic news tip, submit a campus or cultural event, or reach our
          commercial desk to advertise across Ahmedabad and Gujarat.
        </p>
      </div>

      <div className="mt-8 grid grid-cols-1 gap-8 md:grid-cols-3">
        <div className="space-y-4 border border-gray-200 bg-pulse-paper p-6 text-sm">
          <div>
            <h2 className="font-editorial text-lg font-bold text-gray-950">
              Ahmedabad Newsroom
            </h2>
            <p className="mt-1 flex items-start gap-2 text-xs text-gray-600">
              <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-pulse-red" />
              <span>402, Heritage Square, Off CG Road, Navrangpura, Ahmedabad 380009</span>
            </p>
          </div>
          <div className="border-t border-gray-200 pt-4">
            <p className="flex items-center gap-2 text-xs text-gray-700">
              <Mail className="h-4 w-4 text-pulse-red" />
              <span>desk@ahmedabadpulse.in</span>
            </p>
            <p className="mt-2 flex items-center gap-2 text-xs text-gray-700">
              <Phone className="h-4 w-4 text-pulse-red" />
              <span>+91 79 4000 1820 (Mon–Sat)</span>
            </p>
          </div>
          <div className="border-t border-gray-200 pt-4 text-xs text-gray-600">
            <p className="font-bold text-gray-900">Advertising &amp; Events Desk</p>
            <p className="mt-1">partners@ahmedabadpulse.in</p>
          </div>
        </div>

        <form
          onSubmit={handleSubmit}
          className="space-y-4 border border-gray-200 bg-white p-6 md:col-span-2"
        >
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label
                htmlFor="contact-name"
                className="block text-xs font-bold uppercase tracking-wider text-gray-700"
              >
                Your Name
              </label>
              <input
                id="contact-name"
                type="text"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="mt-1.5 w-full border border-gray-300 px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
              />
            </div>

            <div>
              <label
                htmlFor="contact-email"
                className="block text-xs font-bold uppercase tracking-wider text-gray-700"
              >
                Email Address
              </label>
              <input
                id="contact-email"
                type="email"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                className="mt-1.5 w-full border border-gray-300 px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label
              htmlFor="contact-topic"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Inquiry Type
            </label>
            <select
              id="contact-topic"
              value={form.topic}
              onChange={(e) => setForm({ ...form, topic: e.target.value })}
              className="mt-1.5 w-full border border-gray-300 bg-white px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            >
              <option>News Tip / Editorial</option>
              <option>Submit an Event / Café</option>
              <option>Advertise With Us</option>
              <option>Corrections &amp; Feedback</option>
            </select>
          </div>

          <div>
            <label
              htmlFor="contact-message"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Message
            </label>
            <textarea
              id="contact-message"
              rows={5}
              value={form.message}
              onChange={(e) => setForm({ ...form, message: e.target.value })}
              placeholder="Write your note to our editors..."
              className="mt-1.5 w-full border border-gray-300 px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            />
          </div>

          {error && <p className="text-xs font-medium text-pulse-red">{error}</p>}

          {submitted && (
            <p className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-700">
              <CheckCircle2 className="h-4 w-4" />
              Message received (frontend demo). Our desk will respond shortly.
            </p>
          )}

          <div>
            <button
              type="submit"
              className="bg-gray-950 px-6 py-2.5 text-xs font-bold uppercase tracking-wider text-white transition-colors hover:bg-pulse-red"
            >
              Send Message
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
