import { Calendar, Coffee, GraduationCap, MapPin, Star } from 'lucide-react';
import { handleImageError } from '../utils/imageFallback';

export function EventCard({ event }) {
  return (
    <article className="group flex flex-col border border-gray-200 bg-white transition-shadow hover:shadow-md">
      <div className="relative overflow-hidden bg-gray-100">
        <img
          src={event.image}
          alt={event.title}
          onError={(e) => handleImageError(e, event.title, event.type)}
          className="aspect-[16/10] w-full object-cover transition-transform duration-300 group-hover:scale-[1.03]"
          loading="lazy"
        />
        <span className="absolute left-3 top-3 bg-pulse-red px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-white">
          {event.type}
        </span>
      </div>
      <div className="flex flex-1 flex-col justify-between p-4">
        <div>
          <div className="flex items-center gap-2 text-[11px] font-semibold text-gray-600">
            <Calendar className="h-3.5 w-3.5 text-pulse-red" />
            <span>{event.date}</span>
            <span>•</span>
            <span>{event.time}</span>
          </div>
          <h3 className="mt-2 font-editorial text-lg font-bold text-gray-950">
            {event.title}
          </h3>
          <p className="mt-1.5 text-xs leading-relaxed text-gray-600">
            {event.description}
          </p>
        </div>

        <div className="mt-4 border-t border-gray-100 pt-3 text-xs">
          <p className="flex items-center gap-1 font-medium text-gray-800">
            <MapPin className="h-3.5 w-3.5 shrink-0 text-pulse-red" />
            <span>{event.venue}</span>
          </p>
          <p className="mt-1 font-bold text-gray-950">{event.price}</p>
        </div>
      </div>
    </article>
  );
}

export function CafeCard({ cafe }) {
  return (
    <article className="group flex flex-col border border-gray-200 bg-white transition-shadow hover:shadow-md">
      <div className="relative overflow-hidden bg-gray-100">
        <img
          src={cafe.image}
          alt={cafe.name}
          onError={(e) => handleImageError(e, cafe.name, 'Food & Café')}
          className="aspect-[16/10] w-full object-cover transition-transform duration-300 group-hover:scale-[1.03]"
          loading="lazy"
        />
        <span className="absolute left-3 top-3 bg-gray-950/90 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-white">
          {cafe.badge}
        </span>
      </div>
      <div className="flex flex-1 flex-col justify-between p-4">
        <div>
          <div className="flex items-center justify-between text-xs">
            <span className="inline-flex items-center gap-1 font-semibold text-gray-600">
              <Coffee className="h-3.5 w-3.5 text-pulse-red" />
              {cafe.city}
            </span>
            <span className="inline-flex items-center gap-1 font-bold text-amber-700">
              <Star className="h-3.5 w-3.5 fill-amber-500 text-amber-500" />
              {cafe.rating}
            </span>
          </div>
          <h3 className="mt-2 font-editorial text-lg font-bold text-gray-950">
            {cafe.name}
          </h3>
          <p className="text-xs font-medium text-pulse-red">{cafe.neighborhood}</p>
          <p className="mt-2 text-xs leading-relaxed text-gray-600">{cafe.note}</p>
        </div>

        <div className="mt-4 flex items-center justify-between border-t border-gray-100 pt-3 text-xs">
          <span className="font-medium text-gray-700">{cafe.specialty}</span>
          <span className="shrink-0 font-bold text-gray-950">
            {cafe.priceForTwo} for two
          </span>
        </div>
      </div>
    </article>
  );
}

export function StudentUpdateCard({ item }) {
  return (
    <article className="flex flex-col justify-between border border-gray-200 bg-white p-4 transition-shadow hover:shadow-sm">
      <div>
        <div className="flex items-center justify-between gap-2">
          <span className="inline-flex items-center gap-1 bg-gray-100 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-gray-900">
            <GraduationCap className="h-3 w-3 text-pulse-red" />
            {item.tag}
          </span>
          <span className="text-[11px] font-semibold text-pulse-red">
            {item.deadline}
          </span>
        </div>
        <h3 className="mt-2.5 font-editorial text-base font-bold text-gray-950">
          {item.title}
        </h3>
        <p className="mt-1 text-xs font-medium text-gray-500">
          {item.institution} • {item.city}
        </p>
        <p className="mt-2 text-xs leading-relaxed text-gray-600">
          {item.summary}
        </p>
      </div>
    </article>
  );
}
