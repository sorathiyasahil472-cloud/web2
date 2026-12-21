import CategoryFeedPage from '../components/CategoryFeedPage';

export default function BusinessNewsPage() {
  return (
    <CategoryFeedPage
      kicker="Industry • Trade • Infrastructure"
      title="Gujarat Business & Economy"
      description="EV manufacturing in Vadodara, green steel at Bhavnagar Alang, diamond exports in Surat, dairy agri-tech, and SME industrial corridors."
      category="Business"
      filterType="subTopic"
      filterOptions={[
        { label: 'Manufacturing & EV', value: 'manufacturing' },
        { label: 'Maritime & Ports', value: 'maritime' },
      ]}
    />
  );
}
