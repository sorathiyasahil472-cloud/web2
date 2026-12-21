import CategoryFeedPage from '../components/CategoryFeedPage';

export default function TechnologyNewsPage() {
  return (
    <CategoryFeedPage
      kicker="Digital & DeepTech"
      title="Gujarat Technology Desk"
      description="Semiconductor cleanrooms in Sanand & Dholera, AI adoption across regional industries, GCC engineering hubs, and IT infrastructure."
      category="Technology"
      filterType="subTopic"
      filterOptions={[
        { label: 'Semiconductors & Dholera', value: 'semiconductors' },
        { label: 'AI & DeepTech', value: 'ai' },
        { label: 'IT & GCC Hubs', value: 'it' },
      ]}
    />
  );
}
