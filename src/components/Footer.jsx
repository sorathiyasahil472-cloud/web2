import { Link } from 'react-router-dom';
import { FOOTER_COLUMNS } from '../data/navigation';

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="footer__grid">
          <div>
            <h2 className="footer__brand-title">THE DRIP VAULT</h2>
            <p className="footer__brand-copy">
              An international luxury streetwear, archival footwear, and fine
              horology marketplace uniting heritage fashion houses and iconic
              global labels.
            </p>
          </div>

          {FOOTER_COLUMNS.map((col) => (
            <div key={col.title}>
              <h3 className="footer__col-title">{col.title}</h3>
              <ul className="footer__list">
                {col.links.map((link) => (
                  <li key={link.to}>
                    <Link to={link.to} className="footer__link">
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        <div className="footer__bottom">
          <p>&copy; {new Date().getFullYear()} THE DRIP VAULT. All rights reserved.</p>
          <div className="footer__legal">
            <Link to="/brands">Authenticity Guarantee</Link>
            <Link to="/shop">Shipping &amp; Returns</Link>
            <Link to="/account">Client Concierge</Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
