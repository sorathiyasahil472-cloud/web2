import { CafeCard } from '../components/LifestyleCards';
import NewsCard from '../components/NewsCard';
import SectionHeader from '../components/SectionHeader';
import { useNews } from '../context/NewsContext';

export default function FoodCafesPage() {
  const { cafes, articles } = useNews();
  const foodArticles = articles.filter((a) => a.category === 'Food & Cafés');

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      <div className="border-b-2 border-gray-900 pb-6">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-pulse-red">
          Culinary Beat • SBR • Old City
        </p>
        <h1 className="mt-1 font-editorial text-3xl font-bold text-gray-950 sm:text-4xl">
          Food &amp; Café Guide
        </h1>
        <p className="mt-2 max-w-2xl text-sm text-gray-600">
          Curated café openings, specialty coffee roasteries, late-night street
          food discoveries, and neighborhood dining picks across Ahmedabad and
          Surat.
        </p>
      </div>

      <section className="mt-8">
        <SectionHeader
          kicker="Verified Spots"
          title="Recommended Cafés & Local Classics"
        />
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-4">
          {cafes.map((cafe) => (
            <CafeCard key={cafe.id} cafe={cafe} />
          ))}
        </div>
      </section>

      {foodArticles.length > 0 && (
        <section className="mt-12">
          <SectionHeader
            kicker="Reviews & Features"
            title="Food Culture Reporting"
          />
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {foodArticles.map((article) => (
              <NewsCard key={article.id} article={article} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
