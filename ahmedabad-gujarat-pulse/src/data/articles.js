/**
 * Mock editorial articles dataset for Ahmedabad & Gujarat Pulse.
 * Designed to match future FastAPI /api/v1/articles response schema.
 */
export const ARTICLES = [
  {
    id: 'ahm-riverfront-phase3-metro-link',
    slug: 'ahmedabad-metro-phase-2-riverfront-east-west-interchange',
    category: 'Ahmedabad',
    subTopic: 'infrastructure',
    city: 'Ahmedabad',
    language: 'en',
    isBreaking: true,
    isFeaturedHero: true,
    heroRank: 1,
    publishedAt: '2026-12-18T07:30:00+05:30',
    updatedAt: '2026-12-18T11:15:00+05:30',
    readingTime: 5,
    author: {
      name: 'Meera Desai',
      role: 'Senior Civic Correspondent',
      desk: 'Ahmedabad Bureau',
    },
    image:
      'https://images.unsplash.com/photo-1587474260584-136574528ed5?auto=format&fit=crop&w=1200&q=80',
    imageCaption:
      'Morning commuters along the Sabarmati corridor as phase-wise transit integration accelerates across Ahmedabad.',
    tags: ['Metro Phase 2', 'Sabarmati Riverfront', 'AMC', 'Transit', 'Gandhinagar'],
    headline: {
      en: 'Sabarmati Riverfront Phase 3 & Metro Corridor Integration Cuts Motera–GIFT City Commute to 28 Minutes',
      gu: 'સાબરમતી રિવરફ્રન્ટ ફેઝ-3 અને મેટ્રો કોરિડોર જોડાણથી મોટેરા–ગિફ્ટ સિટીની મુસાફરી 28 મિનિટમાં',
      hinglish:
        'Sabarmati Riverfront Phase 3 aur Metro link se Motera–GIFT City commute sirf 28 minute ka hua',
    },
    summary: {
      en: 'GMRC and Ahmedabad Municipal Corporation unveil synchronized feeder buses, pedestrian skywalks, and unified smart-card ticketing linking Old City stations to Gandhinagar IT hubs.',
      gu: 'GMRC અને AMC દ્વારા ફીડર બસ, સ્કાયવોક અને યુનિફાઇડ સ્માર્ટ કાર્ડ ટિકિટિંગ શરૂ કરી જૂના શહેરને ગાંધીનગર સાથે જોડવામાં આવ્યું.',
      hinglish:
        'GMRC aur AMC ne feeder buses, pedestrian skywalks aur unified smart-card launch kiya jo Old City ko Gandhinagar se jodta hai.',
    },
    content: [
      'Commuters traveling daily between central Ahmedabad and the burgeoning financial district at GIFT City are set to save up to 40 minutes per trip following the rollout of synchronized Metro feeder routes and upgraded pedestrian interchanges along the Sabarmati Riverfront.',
      'Officials at the Gujarat Metro Rail Corporation (GMRC) confirmed that train frequency during peak morning (8:30 AM – 11:00 AM) and evening (5:30 PM – 8:30 PM) windows has been tightened to every nine minutes on the Motera–Sector 1–GIFT City stretch.',
      'Alongside rail capacity, the Ahmedabad Municipal Corporation (AMC) has introduced 24 electric mini-feeder buses operating from Old High Court, Paldi, and Vadaj stations directly into Navrangpura university zones and Prahladnagar office parks.',
      'Urban planners note that pairing the Riverfront Phase 3 promenade upgrades—featuring shaded cycling lanes and solar-lit crossings—with BRTS Janmarg smart cards marks one of the city’s most cohesive multi-modal transit pushes in a decade.',
      'Regular riders can link existing Janmarg cards at any Metro kiosk starting this week, with student concession passes valid across both networks.',
    ],
  },
  {
    id: 'gift-city-fintech-ai-hub',
    slug: 'gift-city-gandhinagar-ai-fintech-regulatory-sandbox-2026',
    category: 'Startups',
    subTopic: 'fintech',
    city: 'Gandhinagar',
    language: 'en',
    isBreaking: true,
    isFeaturedHero: true,
    heroRank: 2,
    publishedAt: '2026-12-18T06:45:00+05:30',
    updatedAt: '2026-12-18T10:00:00+05:30',
    readingTime: 4,
    author: {
      name: 'Rohan Parikh',
      role: 'Tech & Venture Editor',
      desk: 'Gandhinagar Desk',
    },
    image:
      'https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Commercial towers inside GIFT City IFSC zone where new AI compliance and cross-border fintech cohorts are based.',
    tags: ['GIFT City', 'Startups', 'Fintech', 'AI', 'Gandhinagar'],
    headline: {
      en: 'GIFT City Opens Fast-Track AI Fintech Sandbox for 35 Gujarat & Global Early-Stage Startups',
      gu: 'ગિફ્ટ સિટીએ ગુજરાત અને વૈશ્વિક 35 સ્ટાર્ટઅપ્સ માટે ફાસ્ટ-ટ્રેક AI ફિનટેક સેન્ડબોક્સ શરૂ કર્યું',
      hinglish:
        'GIFT City ne 35 Gujarat aur global startups ke liye fast-track AI Fintech Sandbox khola',
    },
    summary: {
      en: 'Selected cohorts gain cross-border treasury pilots, cloud GPU credits, and direct mentorship from IFSCA policy leads in Gandhinagar.',
      gu: 'પસંદગી પામેલા સ્ટાર્ટઅપ્સને ક્રોસ-બોર્ડર ટ્રેઝરી પાયલોટ, GPU ક્રેડિટ્સ અને IFSCA નિષ્ણાતોનું માર્ગદર્શન મળશે.',
      hinglish:
        'Selected startups ko cross-border treasury pilots, GPU credits aur IFSCA mentorship milegi.',
    },
    content: [
      'The International Financial Services Centres Authority (IFSCA) at GIFT City has announced its largest winter cohort yet, welcoming 35 early-stage fintech and RegTech startups building AI-driven credit underwriting and real-time trade settlement tools.',
      'Twelve of the shortlisted teams are founded by alumni from IIM Ahmedabad, DAIICT Gandhinagar, and SVNIT Surat—underscoring how Gujarat’s engineering campuses are feeding deeper enterprise software talent into the state.',
      'Founders accepted into the six-month sandbox receive subsidized co-working space near Tower Two, expedited licensing reviews, and access to compute clusters backed by local venture syndicates.',
    ],
  },
  {
    id: 'surat-diamond-bourse-ai-grading',
    slug: 'surat-diamond-bourse-automated-ai-grading-solar-campus',
    category: 'Gujarat',
    subTopic: 'Surat',
    city: 'Surat',
    language: 'en',
    isBreaking: false,
    isFeaturedHero: true,
    heroRank: 3,
    publishedAt: '2026-12-17T18:20:00+05:30',
    updatedAt: '2026-12-18T08:10:00+05:30',
    readingTime: 4,
    author: {
      name: 'Kajal Patel',
      role: 'South Gujarat Bureau Chief',
      desk: 'Surat Bureau',
    },
    image:
      'https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Precision optical scanning labs inside Surat’s expanding gem and industrial technology belt.',
    tags: ['Surat', 'Diamond Bourse', 'AI', 'Exports', 'Business'],
    headline: {
      en: 'Surat Exporters Adopt Indigenous AI Optical Grading Labs Inside Khajod Complex',
      gu: 'સુરતના નિકાસકારોએ ખજોદ કોમ્પ્લેક્સમાં સ્વદેશી AI ઓપ્ટિકલ ગ્રેડિંગ લેબ્સ અપનાવ્યા',
      hinglish:
        'Surat exporters ne Khajod complex mein indigenous AI optical grading labs shuru kiye',
    },
    summary: {
      en: 'Mid-sized polishing houses report 30% faster turnaround on export certification as Surat combines traditional craftsmanship with machine vision.',
      gu: 'મધ્યમ કદના યુનિટ્સમાં મશીન વિઝન ટેક્નોલોજીથી નિકાસ પ્રમાણપત્ર પ્રક્રિયામાં 30% ઝડપ નોંધાઈ.',
      hinglish:
        'Machine vision technology se Surat ke mid-sized polishing units mein certification 30% fast hua hai.',
    },
    content: [
      'Inside Surat’s Khajod commercial hub, a wave of domestic optical inspection startups is transforming how rough and polished stones are graded prior to international dispatch.',
      'By deploying multi-angle spectroscopy paired with neural defect mapping trained on millions of local cuts, smaller family-owned exporters can now generate buyer-verified grading reports in minutes rather than days.',
      'Trade associations in Varachha and Mahidharpura say shared lab access has also lowered certification costs for younger entrepreneurs entering the lab-grown export segment.',
    ],
  },
  {
    id: 'amc-sindhu-bhavan-urban-streetscape',
    slug: 'amc-sindhu-bhavan-road-pedestrian-plaza-parking-plan',
    category: 'Ahmedabad',
    subTopic: 'civic',
    city: 'Ahmedabad',
    language: 'gu',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-18T09:15:00+05:30',
    updatedAt: '2026-12-18T09:15:00+05:30',
    readingTime: 3,
    author: {
      name: 'Dhruv Trivedi',
      role: 'Urban Affairs Reporter',
      desk: 'Ahmedabad Bureau',
    },
    image:
      'https://images.unsplash.com/photo-1519501025264-65ba15a82390?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Evening café and retail stretch along Sindhu Bhavan Road in west Ahmedabad.',
    tags: ['Sindhu Bhavan Road', 'AMC', 'Parking', 'Ahmedabad', 'Civic'],
    headline: {
      en: 'AMC Approves Weekend Pedestrian-Only Zones & Multi-Level Smart Parking on Sindhu Bhavan Road',
      gu: 'AMC દ્વારા સિંધુ ભવન રોડ પર વીકએન્ડ પેડેસ્ટ્રિયન ઝોન અને મલ્ટિ-લેવલ સ્માર્ટ પાર્કિંગને મંજૂરી',
      hinglish:
        'AMC ne Sindhu Bhavan Road par weekend pedestrian zone aur smart parking approve kiya',
    },
    summary: {
      en: 'New evening traffic calming between Pakwan Cross Road and Taj Skyline aims to curb double-parking while supporting west Ahmedabad’s café economy.',
      gu: 'પકવાન ચાર રસ્તાથી તાજ સ્કાયલાઇન સુધી ટ્રાફિક નિયંત્રણ અને વોકેબલ પ્લાઝાથી નાગરિકોને રાહત મળશે.',
      hinglish:
        'Pakwan Cross Road se Taj Skyline tak evening pedestrian plaza aur app-based parking slots milenge.',
    },
    content: [
      'Responding to mounting weekend congestion along west Ahmedabad’s busiest dining corridor, the Ahmedabad Municipal Corporation Standing Committee cleared a ₹42-crore streetscape redesign for Sindhu Bhavan Road.',
      'Under the pilot, two service pockets will convert into vehicle-free evening plazas from Friday 7 PM to Sunday 11 PM, backed by two automated multi-level parking bays off Bodakdev.',
      'Shopkeepers and café owners welcomed the clarity around loading bays and EV two-wheeler charging stands integrated into the footpath design.',
    ],
  },
  {
    id: 'gujarat-semiconductor-dholera-talent',
    slug: 'dholera-sanand-semiconductor-fab-engineering-curriculum-gujarat',
    category: 'Technology',
    subTopic: 'semiconductors',
    city: 'Ahmedabad',
    language: 'en',
    isBreaking: true,
    isFeaturedHero: false,
    publishedAt: '2026-12-17T16:00:00+05:30',
    updatedAt: '2026-12-18T07:50:00+05:30',
    readingTime: 5,
    author: {
      name: 'Ananya Joshi',
      role: 'Industry & Tech Correspondent',
      desk: 'Ahmedabad–Sanand Desk',
    },
    image:
      'https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Cleanroom and wafer testing infrastructure expanding across the Sanand–Dholera industrial belt.',
    tags: ['Sanand', 'Dholera', 'Semiconductors', 'GTU', 'Technology'],
    headline: {
      en: 'Sanand & Dholera Chip Plants Partner With 14 Gujarat Engineering Colleges for Cleanroom Labs',
      gu: 'સાણંદ અને ધોલેરા ચિપ પ્લાન્ટ્સ ક્લીનરૂમ લેબ્સ માટે ગુજરાતની 14 એન્જિનિયરિંગ કોલેજો સાથે જોડાયા',
      hinglish:
        'Sanand aur Dholera chip plants ne 14 Gujarat engineering colleges ke saath cleanroom labs launch kiye',
    },
    summary: {
      en: 'New VLSI and OSAT apprenticeship tracks will train 4,500 Gujarat graduates locally before commercial wafer assembly ramps up in 2027.',
      gu: 'નવા VLSI અને OSAT તાલીમ કાર્યક્રમ હેઠળ 4,500 વિદ્યાર્થીઓને સ્થાનિક સ્તરે રોજગાર તૈયાર કરાશે.',
      hinglish:
        'VLSI aur OSAT tracks se 4,500 Gujarat students ko 2027 se pehle hands-on chip training milegi.',
    },
    content: [
      'As construction accelerates across semiconductor assembly and testing sites in Sanand GIDC and Dholera Special Investment Region (SIR), consortium partners have signed curriculum agreements with 14 Gujarat universities and polytechnics.',
      'Students enrolled in electronics, instrumentation, and materials science programs in Ahmedabad, Vadodara, Rajkot, and Surat will complete mandatory 16-week cleanroom simulations and reliability testing modules.',
      'Industry recruiters expect entry-level compensation for certified OSAT technicians and process engineers to rise sharply as supply-chain ancillaries establish regional offices.',
    ],
  },
  {
    id: 'vadodara-ev-aerospace-corridor',
    slug: 'vadodara-savli-halol-ev-components-aerospace-expansion',
    category: 'Business',
    subTopic: 'manufacturing',
    city: 'Vadodara',
    language: 'en',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-17T14:10:00+05:30',
    updatedAt: '2026-12-17T14:10:00+05:30',
    readingTime: 4,
    author: {
      name: 'Siddharth Mehta',
      role: 'Business & Economy Writer',
      desk: 'Vadodara Bureau',
    },
    image:
      'https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Precision CNC and composite assembly facilities operating in the Vadodara–Savli industrial zone.',
    tags: ['Vadodara', 'Savli', 'EV', 'Aerospace', 'Business'],
    headline: {
      en: 'Vadodara–Savli Belt Draws ₹2,800 Crore in New EV Powertrain & Precision Aerospace Orders',
      gu: 'વડોદરા–સાવલી બેલ્ટમાં EV પાવરટ્રેન અને એરોસ્પેસ ક્ષેત્રે ₹2,800 કરોડના નવા ઓર્ડર',
      hinglish:
        'Vadodara–Savli belt mein EV powertrain aur precision aerospace ke ₹2,800 crore ke naye orders aaye',
    },
    summary: {
      en: 'Mid-cap engineering suppliers in Makarpura and Savli GIDC pivot from legacy auto parts to high-margin battery enclosures and avionics harnesses.',
      gu: 'મકરપુરા અને સાવલી GIDC ના ઉદ્યોગો હવે બેટરી એન્ક્લોઝર અને એવિઓનિક્સ હાર્નેસ તરફ વળ્યા.',
      hinglish:
        'Makarpura aur Savli ke suppliers ab EV battery enclosures aur avionics components export kar rahe hain.',
    },
    content: [
      'Central Gujarat’s manufacturing backbone around Vadodara is experiencing a quiet structural upgrade as dozens of Tier-1 engineering firms secure multi-year export contracts for electric vehicle thermal modules and defence-grade subassemblies.',
      'According to regional chamber estimates, Savli and Waghodia estates added nearly 6,200 skilled shop-floor roles over the past 12 months, aided by collaborations with Maharaja Sayajirao University (MSU) engineering labs.',
    ],
  },
  {
    id: 'rajkot-smart-foundry-green-power',
    slug: 'rajkot-metoda-gidc-rooftop-solar-foundry-transition',
    category: 'Gujarat',
    subTopic: 'Rajkot',
    city: 'Rajkot',
    language: 'gu',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-16T19:00:00+05:30',
    updatedAt: '2026-12-16T19:00:00+05:30',
    readingTime: 3,
    author: {
      name: 'Harshil Jadeja',
      role: 'Saurashtra Correspondent',
      desk: 'Rajkot Bureau',
    },
    image:
      'https://images.unsplash.com/photo-1509391366360-2e959784a276?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Industrial rooftop solar arrays powering precision engineering units across Saurashtra.',
    tags: ['Rajkot', 'Saurashtra', 'Solar', 'MSME', 'Manufacturing'],
    headline: {
      en: 'Rajkot’s Metoda & Shapar MSMEs Cut Power Bills 38% With Shared Industrial Solar Microgrids',
      gu: 'રાજકોટના મેટોડા અને શાપરના MSME ઉદ્યોગોએ શેર્ડ સોલાર માઇક્રોગ્રીડથી વીજ બિલ 38% ઘટાડ્યું',
      hinglish:
        'Rajkot ke Metoda aur Shapar MSMEs ne shared solar microgrids se bijli bill 38% kam kiya',
    },
    summary: {
      en: 'Over 180 casting and machine-tool units in Saurashtra adopt group captive renewable energy to meet European carbon border norms.',
      gu: 'સૌરાષ્ટ્રના 180થી વધુ કાસ્ટિંગ યુનિટ્સે યુરોપિયન નિકાસ ધોરણો માટે ગ્રીન એનર્જી અપનાવી.',
      hinglish:
        '180 se zyada casting units ne European export norms meet karne ke liye green power adopt ki.',
    },
    content: [
      'Facing stricter carbon footprint disclosures from European agricultural and machinery buyers, engineering clusters in Rajkot’s Metoda and Shapar-Veraval estates have banded together to commission shared solar-plus-storage feeders.',
      'Cluster operators report average daytime energy cost reductions of 38%, helping family-run machine shops protect margins while qualifying for green supplier certifications.',
    ],
  },
  {
    id: 'gujarat-assembly-civic-infra-bill',
    slug: 'gandhinagar-urban-governance-stormwater-mobility-allocation',
    category: 'Politics',
    subTopic: 'policy',
    city: 'Gandhinagar',
    language: 'en',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-16T15:40:00+05:30',
    updatedAt: '2026-12-17T09:00:00+05:30',
    readingTime: 4,
    author: {
      name: 'Nidhi Vyas',
      role: 'Political & Policy Editor',
      desk: 'Gandhinagar Sachivalaya',
    },
    image:
      'https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Policy briefings from Gandhinagar outline multi-city drainage and electric bus grants for 2027.',
    tags: ['Politics', 'Gandhinagar', 'Urban Policy', 'Municipal', 'Budget'],
    headline: {
      en: 'Gujarat Urban Development Clears ₹6,400-Crore Climate Drainage & Electric Bus Package for 8 Cities',
      gu: 'ગુજરાત શહેરી વિકાસ વિભાગે 8 શહેરો માટે ₹6,400 કરોડના સ્ટોર્મવોટર અને ઇલેક્ટ્રિક બસ પેકેજને મંજૂરી આપી',
      hinglish:
        'Gujarat Urban Development ne 8 cities ke liye ₹6,400 crore ka drainage aur electric bus package clear kiya',
    },
    summary: {
      en: 'Ahmedabad, Surat, Vadodara, Rajkot, and Bhavnagar will receive ring-fenced grants for monsoon flood sensors and 900 zero-emission city buses.',
      gu: 'અમદાવાદ, સુરત, વડોદરા, રાજકોટ અને ભાવનગરને ચોમાસાના ફ્લડ સેન્સર અને 900 ઇ-બસ માટે ફંડ મળશે.',
      hinglish:
        'Ahmedabad, Surat, Vadodara, Rajkot aur Bhavnagar ko flood sensors aur 900 e-buses milengi.',
    },
    content: [
      'During an inter-departmental review in Gandhinagar, the Gujarat Urban Development Department approved targeted capital disbursements aimed at eliminating chronic monsoon waterlogging across eight municipal corporations.',
      'Key allocations fund automated pumping stations, sponge-park retention basins in western Ahmedabad and southern Surat, and joint procurement of 900 air-conditioned electric city buses.',
      'Opposition legislators welcomed the flood-resilience spend while pressing for monthly ward-level contractor audits ahead of pre-monsoon tenders.',
    ],
  },
  {
    id: 'ahmedabad-prahladnagar-saas-startup',
    slug: 'ahmedabad-prahladnagar-logistics-ai-startup-series-a',
    category: 'Startups',
    subTopic: 'saas',
    city: 'Ahmedabad',
    language: 'hinglish',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-16T11:30:00+05:30',
    updatedAt: '2026-12-16T11:30:00+05:30',
    readingTime: 4,
    author: {
      name: 'Rohan Parikh',
      role: 'Tech & Venture Editor',
      desk: 'Ahmedabad Startup Desk',
    },
    image:
      'https://images.unsplash.com/photo-1522071820081-009f0129c71c?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Engineering and product teams inside a Prahladnagar tech workspace in Ahmedabad.',
    tags: ['Startups', 'Prahladnagar', 'SaaS', 'Funding', 'Ahmedabad'],
    headline: {
      en: 'Prahladnagar SaaS Startup Kargoflow Raises $11M Series A to Automate Gujarat Port-to-Factory Freight',
      gu: 'પ્રહલાદનગરના SaaS સ્ટાર્ટઅપ કાર્ગોફ્લોએ પોર્ટ-ટુ-ફેક્ટરી ફ્રેઇટ માટે $11 મિલિયનનું ફંડિંગ મેળવ્યું',
      hinglish:
        'Prahladnagar ke SaaS startup Kargoflow ne Gujarat freight automation ke liye $11M Series A raise kiya',
    },
    summary: {
      en: 'Founded by former Nirma University graduates, the platform connects Mundra and Hazira container tracking directly to SME factory ERP dashboards.',
      gu: 'નિરમા યુનિવર્સિટીના ભૂતપૂર્વ વિદ્યાર્થીઓનું પ્લેટફોર્મ મુંદ્રા અને હજીરા પોર્ટને ફેક્ટરી ERP સાથે જોડે છે.',
      hinglish:
        'Nirma University alumni ka yeh platform Mundra aur Hazira ports ko SME factory ERP se jodta hai.',
    },
    content: [
      'A homegrown B2B logistics software venture headquartered off 100 Feet Road in Prahladnagar has closed an $11 million Series A round led by domestic institutional funds.',
      'Kargoflow helps textile, ceramic, and chemical exporters across Morbi, Ankleshwar, and Ahmedabad predict container dwell times at Mundra and Hazira ports, trimming detention penalties by an average of 22%.',
      'The company plans to hire 65 full-stack engineers, applied ML researchers, and customer success leads in Ahmedabad over the next two quarters.',
    ],
  },
  {
    id: 'sindhu-bhavan-specialty-coffee-wave',
    slug: 'ahmedabad-specialty-coffee-micro-roasteries-sindhu-bhavan-navrangpura',
    category: 'Food & Cafés',
    subTopic: 'cafes',
    city: 'Ahmedabad',
    language: 'hinglish',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-18T10:20:00+05:30',
    updatedAt: '2026-12-18T10:20:00+05:30',
    readingTime: 4,
    author: {
      name: 'Zoya Merchant',
      role: 'Culture & Food Critic',
      desk: 'Ahmedabad Lifestyle Desk',
    },
    image:
      'https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Pour-over bars and courtyard seating are drawing late-evening crowds across Navrangpura and SBR.',
    tags: ['Food & Cafés', 'Coffee', 'Sindhu Bhavan', 'Navrangpura', 'Ahmedabad'],
    headline: {
      en: 'Inside Ahmedabad’s New Micro-Roastery Boom: 7 Must-Visit Courtyard Cafés From Navrangpura to SBR',
      gu: 'અમદાવાદનો નવો માઇક્રો-રોસ્ટરી ટ્રેન્ડ: નવરંગપુરાથી SBR સુધીના 7 શ્રેષ્ઠ કોર્ટયાર્ડ કાફે',
      hinglish:
        'Ahmedabad ka naya micro-roastery boom: Navrangpura se SBR tak 7 best courtyard cafés',
    },
    summary: {
      en: 'Single-estate Chikmagalur pour-overs, artisanal khakhra-hummus plates, and quiet co-working corners redefine the city’s evening hangout map.',
      gu: 'સિંગલ-એસ્ટેટ કોફી, આર્ટિઝનલ નાસ્તા અને શાંત કો-વર્કિંગ કોર્નર્સ શહેરના યુવાનોમાં લોકપ્રિય બન્યા.',
      hinglish:
        'Single-estate pour-overs, fusion snacks aur peaceful co-working spaces ab city ki nayi pehchan hain.',
    },
    content: [
      'Ahmedabad’s café culture has evolved rapidly beyond sugary cold coffees into serious small-batch roasting, fermented sourdough menus, and architect-designed brick courtyards.',
      'Along lanes tucked behind CEPT University and off Sindhu Bhavan Road, baristas now serve manual AeroPress brews alongside local twists like masala-jaggery cold foam and millet galettes.',
      'We spent two weeks sampling espresso calibration, Wi-Fi reliability for remote workers, and late-night ambience across seven standout neighborhood spots.',
    ],
  },
  {
    id: 'manek-chowk-heritage-night-market-hygiene',
    slug: 'manek-chowk-heritage-food-walk-digital-qr-hygiene-upgrade',
    category: 'Food & Cafés',
    subTopic: 'street-food',
    city: 'Ahmedabad',
    language: 'en',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-15T21:10:00+05:30',
    updatedAt: '2026-12-15T21:10:00+05:30',
    readingTime: 3,
    author: {
      name: 'Zoya Merchant',
      role: 'Culture & Food Critic',
      desk: 'Old City Desk',
    },
    image:
      'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Evening culinary stalls preparing for late-night visitors in Ahmedabad’s historic walled city.',
    tags: ['Manek Chowk', 'Heritage', 'Street Food', 'Old City', 'Food & Cafés'],
    headline: {
      en: 'Manek Chowk Night Food Stalls Get Heritage-Style Carts, UPI Soundboxes & Cleanliness Ratings',
      gu: 'માણેક ચોકના રાત્રિ ફૂડ સ્ટોલ્સને હેરિટેજ કાર્ટ્સ, UPI સિસ્ટમ અને સ્વચ્છતા રેટિંગ્સ મળ્યા',
      hinglish:
        'Manek Chowk ke night food stalls ko heritage carts aur hygiene ratings mili',
    },
    summary: {
      en: 'Iconic pav bhaji, ghughra sandwich, and kulfi vendors collaborate with civic food inspectors to modernize waste sorting without losing old-city charm.',
      gu: 'પાઉંભાજી, સેન્ડવિચ અને કુલ્ફી વિક્રેતાઓએ જૂના શહેરની ઓળખ જાળવીને સ્વચ્છતા અપગ્રેડ અપનાવ્યું.',
      hinglish:
        'Iconic pav bhaji aur kulfi vendors ne old-city vibe rakhte hue cleanliness upgrade kiya.',
    },
    content: [
      'Every night after 9:30 PM, Ahmedabad’s historic bullion square transforms into one of India’s most famous open-air kitchens. This winter, 46 heritage stalls have adopted uniform stainless prep counters and QR-linked hygiene inspection badges.',
      'Visitors exploring the walled city can scan stall plaques for allergen info, filtered-water certification, and recommended heritage walking routes connecting Pol courtyards.',
    ],
  },
  {
    id: 'gtu-gu-winter-exam-scholarship-guide',
    slug: 'gtu-gujarat-university-winter-exam-timetable-mysy-scholarship-2026',
    category: 'Student Life',
    subTopic: 'exams',
    city: 'Ahmedabad',
    language: 'hinglish',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-18T08:00:00+05:30',
    updatedAt: '2026-12-18T11:30:00+05:30',
    readingTime: 4,
    author: {
      name: 'Pranav Solanki',
      role: 'Campus & Education Reporter',
      desk: 'University Desk',
    },
    image:
      'https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Students reviewing exam schedules and scholarship circulars across Navrangpura’s university belt.',
    tags: ['GTU', 'Gujarat University', 'Exams', 'MYSY', 'Student Life'],
    headline: {
      en: 'GTU & Gujarat University Release Winter Semester Schedules; MYSY Scholarship Renewal Window Extended',
      gu: 'GTU અને ગુજરાત યુનિવર્સિટીએ વિન્ટર સેમેસ્ટરનું ટાઇમટેબલ જાહેર કર્યું; MYSY શિષ્યવૃત્તિ રિન્યુઅલ મુદત વધી',
      hinglish:
        'GTU aur Gujarat University ke Winter Exam schedules out; MYSY scholarship deadline extend hui',
    },
    summary: {
      en: 'Check key hall-ticket download dates, revised practical assessment rules, and hostel verification checklists for first-year and final-year students.',
      gu: 'હોલ-ટિકિટ ડાઉનલોડ તારીખો, પ્રેક્ટિકલ નિયમો અને હોસ્ટેલ વેરિફિકેશન ચેકલિસ્ટ અહીં જુઓ.',
      hinglish:
        'Hall ticket dates, practical guidelines aur hostel verification checklist ek hi jagah dekho.',
    },
    content: [
      'Students across Ahmedabad, Gandhinagar, and affiliated colleges statewide have an extra 15 days to complete online renewal uploads under the Mukhyamantri Yuva Swavalamban Yojana (MYSY) portal.',
      'Meanwhile, Gujarat Technological University (GTU) and Gujarat University published finalized winter theory dates, incorporating a two-day gap between core engineering and commerce papers.',
      'Campus coordinators advise outstation students staying in Navrangpura, Vastrapur, and Chandkheda PGs to obtain updated bonafide and rent-receipt stamps before the portal closes.',
    ],
  },
  {
    id: 'education-cep-nid-design-ai-fellowship',
    slug: 'cept-nid-iima-joint-urban-design-ai-fellowship-ahmedabad',
    category: 'Education',
    subTopic: 'higher-education',
    city: 'Ahmedabad',
    language: 'en',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-17T10:15:00+05:30',
    updatedAt: '2026-12-17T10:15:00+05:30',
    readingTime: 3,
    author: {
      name: 'Pranav Solanki',
      role: 'Campus & Education Reporter',
      desk: 'Education Desk',
    },
    image:
      'https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Interdisciplinary studio sessions bringing urban planners, designers, and policy scholars together.',
    tags: ['CEPT', 'NID', 'IIMA', 'Education', 'Fellowship'],
    headline: {
      en: 'CEPT, NID & IIM Ahmedabad Launch Joint Urban Climate & Civic Design Studio for 2027 Cohort',
      gu: 'CEPT, NID અને IIM અમદાવાદે 2027 માટે સંયુક્ત અર્બન ક્લાઇમેટ અને સિવિક ડિઝાઇન સ્ટુડિયો શરૂ કર્યો',
      hinglish:
        'CEPT, NID aur IIM Ahmedabad ne 2027 ke liye joint Urban Climate & Civic Design Studio launch kiya',
    },
    summary: {
      en: 'Cross-campus fellows will tackle heat-island mitigation, transit signage, and low-cost cooling shelters across Gujarat towns.',
      gu: 'ફેલોઝ ગુજરાતના શહેરોમાં હીટ-આઇલેન્ડ ઘટાડા અને ટ્રાન્ઝિટ સાઇનેજ પ્રોજેક્ટ્સ પર કામ કરશે.',
      hinglish:
        'Students heat-island cooling shelters aur city transit design projects par kaam karenge.',
    },
    content: [
      'Three of Ahmedabad’s premier institutions—CEPT University, National Institute of Design (NID), and IIM Ahmedabad—are pooling faculty and studio labs for a 12-week cross-disciplinary civic fellowship.',
      'Applications are open to final-year postgraduate and doctoral candidates across Gujarat, with winning prototypes slated for live pilot deployment in Ahmedabad and Anand.',
    ],
  },
  {
    id: 'sabarmati-indie-music-craft-weekend',
    slug: 'sabarmati-riverfront-winter-indie-music-crafts-festival-ahmedabad',
    category: 'Events',
    subTopic: 'Music',
    city: 'Ahmedabad',
    language: 'en',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-18T09:45:00+05:30',
    updatedAt: '2026-12-18T09:45:00+05:30',
    readingTime: 3,
    author: {
      name: 'Kavya Bhatt',
      role: 'Arts & Events Editor',
      desk: 'Culture Desk',
    },
    image:
      'https://images.unsplash.com/photo-1501281668745-f7f57925c3b4?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Open-air evening concerts and artisan pop-ups along the Sabarmati Riverfront Event Centre.',
    tags: ['Events', 'Music', 'Riverfront', 'Weekend', 'Ahmedabad'],
    headline: {
      en: 'Winter Pulse Weekend: Indie Folk Bands, Kutch Craft Pop-Ups & Poetry Nights Take Over Riverfront',
      gu: 'વિન્ટર પલ્સ વીકએન્ડ: રિવરફ્રન્ટ ખાતે ઇન્ડી ફોક મ્યુઝિક, કચ્છ ક્રાફ્ટ અને પોએટ્રી નાઇટ્સની રમઝટ',
      hinglish:
        'Winter Pulse Weekend: Riverfront par indie bands, Kutch craft stalls aur poetry nights',
    },
    summary: {
      en: 'Three days of acoustic sets, Ajrakh block-print workshops, and sunset food stalls kick off Friday evening with free student entry passes.',
      gu: 'ત્રણ દિવસના ફેસ્ટિવલમાં અજરખ વર્કશોપ, એકોસ્ટિક બેન્ડ્સ અને વિદ્યાર્થીઓ માટે ખાસ એન્ટ્રી પાસ.',
      hinglish:
        'Teen din ke fest mein acoustic sets, Ajrakh workshops aur students ke liye free entry passes hain.',
    },
    content: [
      'Ahmedabad’s winter cultural calendar peaks this weekend as the Sabarmati Riverfront Event Centre hosts 18 regional indie acts, folk fusion ensembles from Bhuj, and over 40 artisan craft booths.',
      'Organizers have paired performances with shaded daytime workshops on natural indigo dyeing, clay pottery, and urban sketching.',
    ],
  },
  {
    id: 'anand-amul-agri-iot-dairy',
    slug: 'anand-kaira-dairy-cooperatives-iot-milk-quality-cold-chain',
    category: 'Gujarat',
    subTopic: 'Anand',
    city: 'Anand',
    language: 'en',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-15T13:20:00+05:30',
    updatedAt: '2026-12-15T13:20:00+05:30',
    readingTime: 3,
    author: {
      name: 'Siddharth Mehta',
      role: 'Business & Economy Writer',
      desk: 'Central Gujarat Bureau',
    },
    image:
      'https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Village milk collection cooperatives across Anand district adopting solar cold-chain telemetry.',
    tags: ['Anand', 'AgriTech', 'Dairy', 'Solar', 'Gujarat'],
    headline: {
      en: 'Anand Village Dairy Societies Roll Out Solar Cold-Chain IoT Sensors Across 600 Collection Centres',
      gu: 'આણંદની 600 ગામડાની દૂધ મંડળીઓમાં સોલાર કોલ્ડ-ચેઇન IoT સેન્સર્સનો પ્રારંભ',
      hinglish:
        'Anand ke 600 village milk centres par solar cold-chain IoT sensors lagaye gaye',
    },
    summary: {
      en: 'Real-time chilling telemetry cuts spoilage by half while giving women-led village societies instant digital fat-test payouts.',
      gu: 'લાઇવ ટેલિમેટ્રીથી બગાડ અડધો થયો અને મંડળીઓને ઝડપી ડિજિટલ ચૂકવણી મળી રહી છે.',
      hinglish:
        'Real-time chilling sensors se spoilage 50% kam hua aur digital payouts fast hue hain.',
    },
    content: [
      'Across Anand and Kheda districts, village milk collection societies are upgrading legacy chilling vats with low-power IoT temperature sensors and rooftop solar backup.',
      'Real-time alerts warn operators before power dips affect milk quality, safeguarding farmer incomes during peak summer and winter transit cycles.',
    ],
  },
  {
    id: 'bhavnagar-alang-green-ship-recycling',
    slug: 'bhavnagar-alang-green-steel-recycling-certifications-2026',
    category: 'Business',
    subTopic: 'maritime',
    city: 'Bhavnagar',
    language: 'en',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-14T16:40:00+05:30',
    updatedAt: '2026-12-14T16:40:00+05:30',
    readingTime: 4,
    author: {
      name: 'Harshil Jadeja',
      role: 'Saurashtra Correspondent',
      desk: 'Bhavnagar Bureau',
    },
    image:
      'https://images.unsplash.com/photo-1494412574643-ff11b0a5c1c3?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Modernized impermeable dry-dock yards along the Bhavnagar–Alang coastline.',
    tags: ['Bhavnagar', 'Alang', 'Green Steel', 'Maritime', 'Business'],
    headline: {
      en: 'Bhavnagar’s Alang Yards Cross 105 Hong Kong Convention-Compliant Green Ship-Recycling Plots',
      gu: 'ભાવનગરના અલંગ યાર્ડે 105 હોંગકોંગ કન્વેન્શન પ્રમાણિત ગ્રીન પ્લોટ્સનો આંકડો પાર કર્યો',
      hinglish:
        'Bhavnagar ke Alang yards mein 105 green ship-recycling plots Hong Kong Convention certified hue',
    },
    summary: {
      en: 'Zero-leakage concrete floors and circular steel re-rolling in Sihor position Saurashtra for European maritime dismantling contracts.',
      gu: 'સિહોર સ્ટીલ રી-રોલિંગ અને ઝીરો-લીકેજ ફ્લોરિંગથી યુરોપિયન કોન્ટ્રાક્ટ્સમાં વધારો થશે.',
      hinglish:
        'Zero-leakage yards aur circular steel processing se European shipping contracts mil rahe hain.',
    },
    content: [
      'Alang’s transformation into a globally audited circular-steel hub reached a new milestone this week as three additional yards completed Hong Kong Convention environmental upgrades.',
      'Recycled structural plates from Bhavnagar feed directly into Gujarat’s metro rail, highway, and industrial warehousing supply chains.',
    ],
  },
  {
    id: 'navrangpura-vastrapur-student-pg-guide',
    slug: 'ahmedabad-navrangpura-vastrapur-pg-hostel-rent-safety-checklist',
    category: 'Student Life',
    subTopic: 'accommodation',
    city: 'Ahmedabad',
    language: 'hinglish',
    isBreaking: false,
    isFeaturedHero: false,
    publishedAt: '2026-12-16T09:10:00+05:30',
    updatedAt: '2026-12-16T09:10:00+05:30',
    readingTime: 5,
    author: {
      name: 'Pranav Solanki',
      role: 'Campus & Education Reporter',
      desk: 'Student Pulse Desk',
    },
    image:
      'https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=1000&q=80',
    imageCaption:
      'Shared study lounges and student housing blocks near Ahmedabad’s university corridor.',
    tags: ['PG', 'Hostel', 'Navrangpura', 'Vastrapur', 'Student Life'],
    headline: {
      en: 'Ahmedabad Student Housing 2026: Rent Trends & Safety Checklist Across Navrangpura, Vastrapur & South Bopal',
      gu: 'અમદાવાદ સ્ટુડન્ટ હાઉસિંગ 2026: નવરંગપુરા, વસ્ત્રાપુર અને સાઉથ બોપલમાં PG ભાડા અને સેફ્ટી ગાઇડ',
      hinglish:
        'Ahmedabad Student Housing 2026: Navrangpura, Vastrapur aur South Bopal mein PG rents & safety guide',
    },
    summary: {
      en: 'Twin-sharing PG rents stabilize around ₹8,500–₹13,000 with Metro access; here is what students must verify before paying a deposit.',
      gu: 'મેટ્રો કનેક્ટિવિટી સાથે ટ્વિન-શેરિંગ PG ભાડાં ₹8,500–₹13,000 વચ્ચે; ડિપોઝિટ પહેલાં આ બાબતો ચકાસો.',
      hinglish:
        'Twin-sharing PG rent ₹8,500–₹13,000 ke aas-paas hai; deposit dene se pehle yeh checklist zaroor dekho.',
    },
    content: [
      'With spring semester internships and coaching batches starting in January, thousands of outstation students from Rajkot, Mehsana, Surat, and Kota are scouting accommodations in west Ahmedabad.',
      'Metro connectivity has pushed demand toward Vijay Cross Road, Thaltej, and Chandkheda, where verified co-living operators include home-style tiffins and high-speed fiber in monthly packages.',
      'Student unions recommend signing a clear 11-month agreement specifying notice periods, electricity sub-meter rates, and 24/7 warden support.',
    ],
  },
];

export function getLocalizedArticle(article, lang = 'en') {
  if (!article) return null;
  return {
    ...article,
    localizedHeadline: article.headline?.[lang] || article.headline?.en || '',
    localizedSummary: article.summary?.[lang] || article.summary?.en || '',
  };
}
