import { Link } from 'react-router-dom';
import { Bookmark } from 'lucide-react';
import NewsCard from '../components/NewsCard';
import { useAuth } from '../context/AuthContext';
import { useNews } from '../context/NewsContext';

export default function SavedArticlesPage() {
  const { savedArticleIds } = useAuth();
  const { articles } = useNews();

  const savedArticles = articles.filter(
    (a) => savedArticleIds.includes(a.id) || savedArticleIds.includes(a.slug)
  );

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      <div className="border-b-2 border-gray-900 pb-6">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-pulse-red">
          Personal Reading List
        </p>
        <h1 className="mt-1 font-editorial text-3xl font-bold text-gray-950 sm:text-4xl">
          Saved Articles ({savedArticles.length})
        </h1>
        <p className="mt-2 text-sm text-gray-600">
          Bookmarked stories from Ahmedabad &amp; Gujarat Pulse are stored in
          your browser session and ready for FastAPI sync.
        </p>
      </div>

      {savedArticles.length > 0 ? (
        <div className="mt-8 grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {savedArticles.map((article) => (
            <NewsCard key={article.id} article={article} />
          ))}
        </div>
      ) : (
        <div className="mt-10 border border-gray-200 bg-gray-50 p-10 text-center">
          <Bookmark className="mx-auto h-8 w-8 text-gray-400" />
          <h2 className="mt-3 font-editorial text-2xl font-bold text-gray-950">
            No saved articles yet
          </h2>
          <p className="mt-2 text-sm text-gray-600">
            Tap the bookmark icon on any story to save it to your reading list.
          </p>
          <Link
            to="/"
            className="mt-5 inline-block bg-gray-950 px-5 py-2.5 text-xs font-bold uppercase tracking-wider text-white hover:bg-pulse-red"
          >
            Browse Front Page
          </Link>
        </div>
      )}
    </div>
  );
}
