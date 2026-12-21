import CategoryFeedPage from '../components/CategoryFeedPage';

export default function StartupNewsPage() {
  return (
    <CategoryFeedPage
      kicker="Founders • Venture • Incubation"
      title="Gujarat Startup Ecosystem"
      description="Funding rounds, GIFT City fintech sandboxes, Prahladnagar SaaS builders, and campus incubators from IIMA CIIE to GUSEC."
      category="Startups"
      filterType="subTopic"
      filterOptions={[
        { label: 'GIFT City Fintech', value: 'fintech' },
        { label: 'B2B SaaS & AI', value: 'saas' },
      ]}
    />
  );
}
