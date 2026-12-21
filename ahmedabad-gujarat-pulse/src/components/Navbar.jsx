import { useState } from 'react';
import { Link, NavLink } from 'react-router-dom';
import { ChevronDown, ChevronRight } from 'lucide-react';
import { NAV_ITEMS } from '../data/navigation';
import { useLanguage } from '../context/LanguageContext';

export default function Navbar({ mobileOpen, onCloseMobile }) {
  const { t } = useLanguage();
  const [expandedMobileKey, setExpandedMobileKey] = useState(null);

  return (
    <nav
      aria-label="Primary sections"
      className="sticky top-0 z-30 border-b-2 border-gray-900 bg-white/95 backdrop-blur-sm"
    >
      {/* Desktop Horizontal Nav */}
      <div className="mx-auto hidden max-w-7xl items-center justify-between px-4 sm:px-6 lg:flex">
        <ul className="flex flex-wrap items-center gap-0.5">
          {NAV_ITEMS.map((item) => (
            <li key={item.key} className="group relative">
              <NavLink
                to={item.path}
                end={item.path === '/'}
                className={({ isActive }) =>
                  `inline-flex items-center gap-1 border-b-2 px-3 py-3 text-[13px] font-semibold tracking-tight transition-colors ${
                    isActive
                      ? 'border-pulse-red text-pulse-red'
                      : 'border-transparent text-gray-800 hover:border-gray-900 hover:text-gray-950'
                  }`
                }
              >
                <span>{t(item.labelKey)}</span>
                {item.children && (
                  <ChevronDown className="h-3.5 w-3.5 text-gray-400 transition-transform group-hover:rotate-180" />
                )}
              </NavLink>

              {item.children && (
                <div className="invisible absolute left-0 top-full z-40 w-60 border border-gray-200 bg-white py-1.5 opacity-0 shadow-lg transition-all duration-150 group-hover:visible group-hover:opacity-100">
                  {item.children.map((sub) => (
                    <Link
                      key={sub.path}
                      to={sub.path}
                      className="block px-4 py-2 text-xs font-medium text-gray-700 hover:bg-gray-50 hover:text-pulse-red"
                    >
                      {sub.label}
                    </Link>
                  ))}
                </div>
              )}
            </li>
          ))}
        </ul>
      </div>

      {/* Mobile Collapsible Nav */}
      {mobileOpen && (
        <div className="max-h-[75vh] overflow-y-auto border-t border-gray-200 bg-white px-4 py-3 lg:hidden">
          <ul className="divide-y divide-gray-100">
            {NAV_ITEMS.map((item) => {
              const isExpanded = expandedMobileKey === item.key;
              return (
                <li key={item.key} className="py-1">
                  <div className="flex items-center justify-between">
                    <NavLink
                      to={item.path}
                      end={item.path === '/'}
                      onClick={onCloseMobile}
                      className={({ isActive }) =>
                        `block flex-1 py-2 text-sm font-semibold ${
                          isActive ? 'text-pulse-red' : 'text-gray-900'
                        }`
                      }
                    >
                      {t(item.labelKey)}
                    </NavLink>
                    {item.children && (
                      <button
                        type="button"
                        onClick={() =>
                          setExpandedMobileKey(isExpanded ? null : item.key)
                        }
                        aria-label={`Toggle ${t(item.labelKey)} submenu`}
                        className="rounded p-1.5 text-gray-500 hover:bg-gray-100"
                      >
                        <ChevronRight
                          className={`h-4 w-4 transition-transform ${
                            isExpanded ? 'rotate-90' : ''
                          }`}
                        />
                      </button>
                    )}
                  </div>
                  {item.children && isExpanded && (
                    <div className="mb-2 ml-3 border-l-2 border-gray-200 pl-3">
                      {item.children.map((sub) => (
                        <Link
                          key={sub.path}
                          to={sub.path}
                          onClick={onCloseMobile}
                          className="block py-1.5 text-xs font-medium text-gray-600 hover:text-pulse-red"
                        >
                          {sub.label}
                        </Link>
                      ))}
                    </div>
                  )}
                </li>
              );
            })}
          </ul>
          <div className="mt-3 flex gap-2 border-t border-gray-200 pt-3">
            <Link
              to="/saved"
              onClick={onCloseMobile}
              className="flex-1 rounded border border-gray-300 py-2 text-center text-xs font-semibold text-gray-800"
            >
              {t('savedArticles')}
            </Link>
            <Link
              to="/register"
              onClick={onCloseMobile}
              className="flex-1 rounded bg-gray-950 py-2 text-center text-xs font-semibold text-white"
            >
              {t('signUp')}
            </Link>
          </div>
        </div>
      )}
    </nav>
  );
}
