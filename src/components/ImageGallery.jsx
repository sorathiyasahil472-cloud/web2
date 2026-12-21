import { useEffect, useState } from 'react';
import { handleImageError } from '../utils/imageFallback';

export default function ImageGallery({ images = [], alt = 'Product', brand = 'THE DRIP VAULT' }) {
  const [selectedIndex, setSelectedIndex] = useState(0);

  useEffect(() => {
    setSelectedIndex(0);
  }, [images]);

  const activeImage = images[selectedIndex] || images[0] || '';

  return (
    <div className="image-gallery">
      <div className="image-gallery__thumbs" role="list">
        {images.map((src, idx) => (
          <button
            key={`${src}-${idx}`}
            type="button"
            className={`image-gallery__thumb-btn ${
              idx === selectedIndex ? 'image-gallery__thumb-btn--active' : ''
            }`}
            onClick={() => setSelectedIndex(idx)}
            aria-label={`View image ${idx + 1}`}
          >
            <img
              src={src}
              alt={`${alt} view ${idx + 1}`}
              onError={(e) => handleImageError(e, brand, alt)}
            />
          </button>
        ))}
      </div>

      <div className="image-gallery__main">
        <img
          src={activeImage}
          alt={alt}
          onError={(e) => handleImageError(e, brand, alt)}
        />
      </div>
    </div>
  );
}
