import { useEffect, useState } from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { ANNOUNCEMENTS } from '../data/navigation';

export default function AnnouncementBar() {
  const [index, setIndex] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setIndex((prev) => (prev + 1) % ANNOUNCEMENTS.length);
    }, 5500);
    return () => clearInterval(timer);
  }, []);

  const handlePrev = () => {
    setIndex((prev) => (prev - 1 + ANNOUNCEMENTS.length) % ANNOUNCEMENTS.length);
  };

  const handleNext = () => {
    setIndex((prev) => (prev + 1) % ANNOUNCEMENTS.length);
  };

  return (
    <div className="announcement-bar" role="region" aria-label="Vault announcements">
      <div className="container announcement-bar__inner">
        <button
          type="button"
          className="announcement-bar__nav"
          onClick={handlePrev}
          aria-label="Previous announcement"
        >
          <ChevronLeft size={14} />
        </button>
        <p className="announcement-bar__text">{ANNOUNCEMENTS[index]}</p>
        <button
          type="button"
          className="announcement-bar__nav"
          onClick={handleNext}
          aria-label="Next announcement"
        >
          <ChevronRight size={14} />
        </button>
      </div>
    </div>
  );
}
