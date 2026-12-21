import { Link } from 'react-router-dom';
import { handleImageError } from '../utils/imageFallback';

export default function CategoryCard({ category, count }) {
  return (
    <Link
      to={`/shop?category=${category.slug}`}
      className="category-card"
    >
      <img
        src={category.image}
        alt={category.name}
        className="category-card__img"
        loading="lazy"
        onError={(e) => handleImageError(e, category.name, 'COLLECTION')}
      />
      <div className="category-card__overlay">
        {typeof count === 'number' && (
          <span className="category-card__count">{count} Pieces</span>
        )}
        <h3 className="category-card__title">{category.name}</h3>
      </div>
    </Link>
  );
}
