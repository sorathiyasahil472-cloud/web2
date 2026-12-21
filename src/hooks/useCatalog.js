import { useContext } from 'react';
import { CatalogContext } from '../context/CatalogContext';

export function useCatalog() {
  const ctx = useContext(CatalogContext);
  if (!ctx) throw new Error('useCatalog must be used inside CatalogProvider');
  return ctx;
}
