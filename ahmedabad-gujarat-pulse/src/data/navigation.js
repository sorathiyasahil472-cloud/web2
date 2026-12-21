export const NAV_ITEMS = [
  { key: 'home', path: '/', labelKey: 'nav.home' },
  {
    key: 'ahmedabad',
    path: '/ahmedabad',
    labelKey: 'nav.ahmedabad',
    children: [
      { label: 'AMC & Civic Governance', path: '/ahmedabad?topic=civic' },
      { label: 'Roads, Metro & Infrastructure', path: '/ahmedabad?topic=infrastructure' },
      { label: 'Local Business & Markets', path: '/ahmedabad?topic=business' },
      { label: 'Neighborhood & Community', path: '/ahmedabad?topic=community' },
    ],
  },
  {
    key: 'gujarat',
    path: '/gujarat',
    labelKey: 'nav.gujarat',
    children: [
      { label: 'Surat Bureau', path: '/gujarat?city=Surat' },
      { label: 'Vadodara Bureau', path: '/gujarat?city=Vadodara' },
      { label: 'Rajkot Bureau', path: '/gujarat?city=Rajkot' },
      { label: 'Gandhinagar & GIFT City', path: '/gujarat?city=Gandhinagar' },
      { label: 'Bhavnagar & Anand', path: '/gujarat?city=Bhavnagar' },
    ],
  },
  { key: 'politics', path: '/search?category=Politics', labelKey: 'nav.politics' },
  {
    key: 'technology',
    path: '/technology',
    labelKey: 'nav.technology',
    children: [
      { label: 'AI & DeepTech', path: '/technology?topic=ai' },
      { label: 'IT & GCC Hubs', path: '/technology?topic=it' },
      { label: 'Semiconductors & Dholera', path: '/technology?topic=semiconductors' },
    ],
  },
  { key: 'startups', path: '/startups', labelKey: 'nav.startups' },
  { key: 'education', path: '/education', labelKey: 'nav.education' },
  {
    key: 'events',
    path: '/events',
    labelKey: 'nav.events',
    children: [
      { label: 'Live Music & Concerts', path: '/events?type=Music' },
      { label: 'College Fests & Cultural', path: '/events?type=Cultural' },
      { label: 'Workshops & Exhibitions', path: '/events?type=Workshop' },
    ],
  },
  { key: 'foodCafes', path: '/food-cafes', labelKey: 'nav.foodCafes' },
  { key: 'studentLife', path: '/student-life', labelKey: 'nav.studentLife' },
  { key: 'business', path: '/business', labelKey: 'nav.business' },
];

export const GUJARAT_CITIES = [
  'Ahmedabad',
  'Surat',
  'Vadodara',
  'Rajkot',
  'Gandhinagar',
  'Bhavnagar',
  'Anand',
  'Jamnagar',
];

export const ARTICLE_CATEGORIES = [
  'Ahmedabad',
  'Gujarat',
  'Politics',
  'Technology',
  'Startups',
  'Education',
  'Events',
  'Food & Cafés',
  'Student Life',
  'Business',
];
