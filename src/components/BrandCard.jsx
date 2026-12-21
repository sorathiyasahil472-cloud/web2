import { Link } from 'react-router-dom';
import { ArrowUpRight } from 'lucide-react';
import { handleImageError } from '../utils/imageFallback';

export default function BrandCard({ brand, productCount }) {
  return (
    <Link to={`/brands/${brand.slug}`} className="brand-card">
      <div className="brand-card__media">
        <img
          src={brand.cardImage}
          alt={brand.name}
          className="brand-card__img"
          loading="lazy"
          onError={(e) => handleImageError(e, brand.name, brand.origin)}
        />
        <span className="brand-card__monogram">{brand.monogram}</span>
      </div>
      <div className="brand-card__body">
        <span className="brand-card__origin">
          {brand.origin} • Est. {brand.founded}
        </span>
        <h3 className="brand-card__name">{brand.name}</h3>
        <p className="brand-card__tagline">{brand.tagline}</p>
        <div className="brand-card__footer">
          <span>
            {typeof productCount === 'number'
              ? `${productCount} Archive Pieces`
              : 'Explore House'}
          </span>
          <ArrowUpRight size={14} />
        </div>
      </div>
    </Link>
  );
}
