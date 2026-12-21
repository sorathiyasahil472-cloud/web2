import { Link } from 'react-router-dom';
import { Instagram, Linkedin, Mail, MapPin, Twitter, Youtube } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';

export default function Footer() {
  const { t } = useLanguage();

  return (
    <footer className="border-t-4 border-gray-950 bg-gray-950 text-gray-300">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6">
        <div className="grid grid-cols-1 gap-8 md:grid-cols-2 lg:grid-cols-4">
          {/* Brand Column */}
          <div>
            <div className="flex items-center gap-2">
              <span className="inline-block h-2.5 w-2.5 rounded-full bg-pulse-red" />
              <span className="text-[11px] font-bold uppercase tracking-widest text-red-400">
                Gujarat Edition
              </span>
            </div>
            <h2 className="mt-1 font-editorial text-2xl font-bold text-white">
              {t('brandName')}
            </h2>
            <p className="mt-3 text-xs leading-relaxed text-gray-400">
              {t('brandTagline')}. Covering civic decisions, startup ecosystems,
              campuses, and cultural life across Ahmedabad and Gujarat.
            </p>
            <div className="mt-4 flex items-center gap-2 text-xs text-gray-400">
              <MapPin className="h-3.5 w-3.5 text-red-400" />
              <span>Navrangpura, Ahmedabad 380009</span>
            </div>
            <div className="mt-5 flex items-center gap-3">
              <a
                href="#twitter"
                aria-label="X / Twitter"
                onClick={(e) => e.preventDefault()}
                className="rounded border border-gray-800 p-2 text-gray-400 transition-colors hover:border-gray-600 hover:text-white"
              >
                <Twitter className="h-4 w-4" />
              </a>
              <a
                href="#instagram"
                aria-label="Instagram"
                onClick={(e) => e.preventDefault()}
                className="rounded border border-gray-800 p-2 text-gray-400 transition-colors hover:border-gray-600 hover:text-white"
              >
                <Instagram className="h-4 w-4" />
              </a>
              <a
                href="#youtube"
                aria-label="YouTube"
                onClick={(e) => e.preventDefault()}
                className="rounded border border-gray-800 p-2 text-gray-400 transition-colors hover:border-gray-600 hover:text-white"
              >
                <Youtube className="h-4 w-4" />
              </a>
              <a
                href="#linkedin"
                aria-label="LinkedIn"
                onClick={(e) => e.preventDefault()}
                className="rounded border border-gray-800 p-2 text-gray-400 transition-colors hover:border-gray-600 hover:text-white"
              >
                <Linkedin className="h-4 w-4" />
              </a>
            </div>
          </div>

          {/* News Desks */}
          <div>
            <h3 className="font-sans text-xs font-bold uppercase tracking-wider text-white">
              {t('footer.categoriesTitle')}
            </h3>
            <ul className="mt-4 space-y-2 text-xs">
              <li>
                <Link to="/ahmedabad" className="hover:text-white">
                  {t('nav.ahmedabad')}
                </Link>
              </li>
              <li>
                <Link to="/gujarat" className="hover:text-white">
                  {t('nav.gujarat')}
                </Link>
              </li>
              <li>
                <Link to="/technology" className="hover:text-white">
                  {t('nav.technology')}
                </Link>
              </li>
              <li>
                <Link to="/startups" className="hover:text-white">
                  {t('nav.startups')}
                </Link>
              </li>
              <li>
                <Link to="/events" className="hover:text-white">
                  {t('nav.events')}
                </Link>
              </li>
              <li>
                <Link to="/food-cafes" className="hover:text-white">
                  {t('nav.foodCafes')}
                </Link>
              </li>
              <li>
                <Link to="/student-life" className="hover:text-white">
                  {t('nav.studentLife')}
                </Link>
              </li>
              <li>
                <Link to="/business" className="hover:text-white">
                  {t('nav.business')}
                </Link>
              </li>
            </ul>
          </div>

          {/* Gujarat Bureaus */}
          <div>
            <h3 className="font-sans text-xs font-bold uppercase tracking-wider text-white">
              {t('footer.citiesTitle')}
            </h3>
            <ul className="mt-4 space-y-2 text-xs">
              {['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Gandhinagar', 'Bhavnagar', 'Anand'].map(
                (city) => (
                  <li key={city}>
                    <Link
                      to={`/search?city=${encodeURIComponent(city)}`}
                      className="hover:text-white"
                    >
                      {city} Desk
                    </Link>
                  </li>
                )
              )}
            </ul>
          </div>

          {/* Publication */}
          <div>
            <h3 className="font-sans text-xs font-bold uppercase tracking-wider text-white">
              {t('footer.companyTitle')}
            </h3>
            <ul className="mt-4 space-y-2 text-xs">
              <li>
                <Link to="/about" className="hover:text-white">
                  {t('footer.about')}
                </Link>
              </li>
              <li>
                <Link to="/contact" className="hover:text-white">
                  {t('footer.contact')}
                </Link>
              </li>
              <li>
                <Link to="/contact?topic=advertise" className="hover:text-white">
                  {t('footer.advertise')}
                </Link>
              </li>
              <li>
                <Link to="/about#privacy" className="hover:text-white">
                  {t('footer.privacy')}
                </Link>
              </li>
              <li>
                <Link to="/about#terms" className="hover:text-white">
                  {t('footer.terms')}
                </Link>
              </li>
            </ul>
            <div className="mt-5 rounded border border-gray-800 bg-gray-900 p-3 text-xs">
              <div className="flex items-center gap-1.5 font-semibold text-white">
                <Mail className="h-3.5 w-3.5 text-red-400" />
                <span>Newsroom Tips</span>
              </div>
              <p className="mt-1 text-gray-400">desk@ahmedabadpulse.in</p>
            </div>
          </div>
        </div>

        <div className="mt-10 flex flex-col items-start justify-between gap-3 border-t border-gray-800 pt-6 text-xs text-gray-500 sm:flex-row sm:items-center">
          <p>© {new Date().getFullYear()} {t('footer.copyright')}</p>
          <p>Frontend Demo Build • FastAPI Integration Ready</p>
        </div>
      </div>
    </footer>
  );
}
