import CategoryFeedPage from '../components/CategoryFeedPage';
import CivicWidgets from '../components/CivicWidgets';
import { useNews } from '../context/NewsContext';

export default function AhmedabadNewsPage() {
  const { civicWidgets } = useNews();

  return (
    <CategoryFeedPage
      kicker="Ahmedabad City Desk"
      title="Ahmedabad News & Civic Pulse"
      description="Comprehensive coverage of Ahmedabad Municipal Corporation decisions, Metro & BRTS corridors, West & Old City infrastructure, local commerce, and neighborhood life."
      category="Ahmedabad"
      filterType="subTopic"
      filterOptions={[
        { label: 'AMC & Civic Governance', value: 'civic' },
        { label: 'Roads, Metro & Infra', value: 'infrastructure' },
        { label: 'Local Business', value: 'business' },
        { label: 'Community', value: 'community' },
      ]}
      extraSection={<CivicWidgets data={civicWidgets} />}
    />
  );
}
