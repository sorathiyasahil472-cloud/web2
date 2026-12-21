import { Link } from 'react-router-dom';
import { Award, Building2, Globe, ShieldCheck } from 'lucide-react';

export default function AboutUsPage() {
  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <div className="border-b-2 border-gray-900 pb-6">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-pulse-red">
          Editorial Charter
        </p>
        <h1 className="mt-1 font-editorial text-3xl font-bold text-gray-950 sm:text-4xl">
          About Ahmedabad &amp; Gujarat Pulse
        </h1>
        <p className="mt-3 max-w-3xl text-base leading-relaxed text-gray-600">
          Ahmedabad &amp; Gujarat Pulse is a modern, hyper-local digital
          publication built to chronicle the civic decisions, industrial shifts,
          startup builders, campus life, and culinary culture shaping Gujarat.
        </p>
      </div>

      <div className="mt-8 grid grid-cols-1 gap-6 md:grid-cols-2">
        <div className="border border-gray-200 p-5">
          <Building2 className="h-5 w-5 text-pulse-red" />
          <h2 className="mt-3 font-editorial text-xl font-bold text-gray-950">
            Hyper-Local Bureaus
          </h2>
          <p className="mt-2 text-sm leading-relaxed text-gray-600">
            From AMC ward budgets and BRTS/Metro integration in Ahmedabad to
            diamond exports in Surat, EV corridors in Vadodara, and MSMEs in
            Rajkot, our reporting stays close to the ground.
          </p>
        </div>

        <div className="border border-gray-200 p-5">
          <Globe className="h-5 w-5 text-pulse-red" />
          <h2 className="mt-3 font-editorial text-xl font-bold text-gray-950">
            Three-Edition Accessibility
          </h2>
          <p className="mt-2 text-sm leading-relaxed text-gray-600">
            Every reader deserves clear local reporting in their preferred voice.
            Our platform supports instant switching across English, Gujarati, and
            conversational Hinglish editions.
          </p>
        </div>

        <div className="border border-gray-200 p-5">
          <Award className="h-5 w-5 text-pulse-red" />
          <h2 className="mt-3 font-editorial text-xl font-bold text-gray-950">
            Editorial Independence
          </h2>
          <p className="mt-2 text-sm leading-relaxed text-gray-600">
            Newsroom coverage is separated strictly from sponsorships and partner
            announcements. Demo utility widgets are always transparently labeled.
          </p>
        </div>

        <div className="border border-gray-200 p-5">
          <ShieldCheck className="h-5 w-5 text-pulse-red" />
          <h2 className="mt-3 font-editorial text-xl font-bold text-gray-950">
            Verification Standards
          </h2>
          <p className="mt-2 text-sm leading-relaxed text-gray-600">
            Every civic circular, exam timetable, and policy story carries
            transparent publication and update timestamps.
          </p>
        </div>
      </div>

      <section id="privacy" className="mt-12 border-t border-gray-200 pt-8">
        <h2 className="font-editorial text-2xl font-bold text-gray-950">
          Privacy Policy
        </h2>
        <p className="mt-2 text-sm leading-relaxed text-gray-600">
          In this frontend preview, language preferences, newsletter test
          submissions, and bookmarked stories remain stored locally in your
          browser (`localStorage`) without external tracking.
        </p>
      </section>

      <section id="terms" className="mt-8 border-t border-gray-200 pt-8">
        <h2 className="font-editorial text-2xl font-bold text-gray-950">
          Terms &amp; Conditions
        </h2>
        <p className="mt-2 text-sm leading-relaxed text-gray-600">
          All sample headlines, civic traffic/weather widgets, and event
          schedules shown in this build are editorial placeholder data prepared
          for future FastAPI backend integration.
        </p>
      </section>

      <div className="mt-10">
        <Link
          to="/contact"
          className="inline-block bg-gray-950 px-5 py-2.5 text-xs font-bold uppercase tracking-wider text-white hover:bg-pulse-red"
        >
          Contact the Newsroom →
        </Link>
      </div>
    </div>
  );
}
