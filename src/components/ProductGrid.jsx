import ProductCard from './ProductCard';

export default function ProductGrid({ products = [], columns = 4 }) {
  return (
    <div
      className={`product-grid ${columns === 3 ? 'product-grid--3' : ''}`}
    >
      {products.map((product) => (
        <ProductCard key={product.id} product={product} />
      ))}
    </div>
  );
}
