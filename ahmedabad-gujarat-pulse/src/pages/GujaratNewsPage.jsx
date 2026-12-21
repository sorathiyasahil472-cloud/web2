import CategoryFeedPage from '../components/CategoryFeedPage';

export default function GujaratNewsPage() {
  return (
    <CategoryFeedPage
      kicker="Statewide Bureaus"
      title="Gujarat Regional Dispatches"
      description="Dedicated reporting from Surat, Vadodara, Rajkot, Gandhinagar, Bhavnagar, and Anand covering regional growth, municipal policy, and citizen stories."
      filterType="city"
      filterOptions={[
        { label: 'Surat', value: 'Surat' },
        { label: 'Vadodara', value: 'Vadodara' },
        { label: 'Rajkot', value: 'Rajkot' },
        { label: 'Gandhinagar', value: 'Gandhinagar' },
        { label: 'Bhavnagar', value: 'Bhavnagar' },
        { label: 'Anand', value: 'Anand' },
      ]}
    />
  );
}
