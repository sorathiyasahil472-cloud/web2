import { StudentUpdateCard } from '../components/LifestyleCards';
import NewsCard from '../components/NewsCard';
import SectionHeader from '../components/SectionHeader';
import { useNews } from '../context/NewsContext';

export default function StudentLifePage() {
  const { studentUpdates, articles } = useNews();
  const studentArticles = articles.filter((a) => a.category === 'Student Life');

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      <div className="border-b-2 border-gray-900 pb-6">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-pulse-red">
          Campus • Scholarships • PGs
        </p>
        <h1 className="mt-1 font-editorial text-3xl font-bold text-gray-950 sm:text-4xl">
          Student Life &amp; Campus Beat
        </h1>
        <p className="mt-2 max-w-2xl text-sm text-gray-600">
          Everything Gujarat students need: university exam alerts, MYSY/CMSS
          scholarships, Navrangpura &amp; Vastrapur PG guides, and campus startup
          grants.
        </p>
      </div>

      <section className="mt-8">
        <SectionHeader
          kicker="Bulletin Board"
          title="Active Deadlines & Campus Opportunities"
        />
        <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-4">
          {studentUpdates.map((item) => (
            <StudentUpdateCard key={item.id} item={item} />
          ))}
        </div>
      </section>

      {studentArticles.length > 0 && (
        <section className="mt-12">
          <SectionHeader
            kicker="Campus Guides"
            title="Student Reporting & Checklists"
          />
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {studentArticles.map((article) => (
              <NewsCard key={article.id} article={article} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
