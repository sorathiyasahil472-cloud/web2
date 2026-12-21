import CategoryFeedPage from '../components/CategoryFeedPage';
import { StudentUpdateCard } from '../components/LifestyleCards';
import SectionHeader from '../components/SectionHeader';
import { useNews } from '../context/NewsContext';

export default function EducationPage() {
  const { studentUpdates } = useNews();

  return (
    <CategoryFeedPage
      kicker="Universities • Research • Policy"
      title="Gujarat Education Desk"
      description="Coverage of CEPT, NID, IIM Ahmedabad, GTU, Gujarat University, admissions cycles, fellowships, and semiconductor skill partnerships."
      category="Education"
      extraSection={
        <section>
          <SectionHeader
            kicker="Academic Notices"
            title="Exam Timetables & Scholarship Alerts"
            viewAllTo="/student-life"
          />
          <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-4">
            {studentUpdates.map((item) => (
              <StudentUpdateCard key={item.id} item={item} />
            ))}
          </div>
        </section>
      }
    />
  );
}
