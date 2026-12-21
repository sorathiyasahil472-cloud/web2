import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { LanguageProvider } from './context/LanguageContext';
import { NewsProvider } from './context/NewsContext';
import MainLayout from './layouts/MainLayout';
import AboutUsPage from './pages/AboutUsPage';
import AhmedabadNewsPage from './pages/AhmedabadNewsPage';
import ArticleDetailsPage from './pages/ArticleDetailsPage';
import BusinessNewsPage from './pages/BusinessNewsPage';
import ContactUsPage from './pages/ContactUsPage';
import EducationPage from './pages/EducationPage';
import EventsPage from './pages/EventsPage';
import FoodCafesPage from './pages/FoodCafesPage';
import GujaratNewsPage from './pages/GujaratNewsPage';
import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import RegistrationPage from './pages/RegistrationPage';
import SavedArticlesPage from './pages/SavedArticlesPage';
import SearchResultsPage from './pages/SearchResultsPage';
import StartupNewsPage from './pages/StartupNewsPage';
import StudentLifePage from './pages/StudentLifePage';
import TechnologyNewsPage from './pages/TechnologyNewsPage';
import UserProfilePage from './pages/UserProfilePage';

export default function App() {
  return (
    <LanguageProvider>
      <AuthProvider>
        <NewsProvider>
          <BrowserRouter>
            <Routes>
              <Route element={<MainLayout />}>
                <Route path="/" element={<HomePage />} />
                <Route path="/ahmedabad" element={<AhmedabadNewsPage />} />
                <Route path="/gujarat" element={<GujaratNewsPage />} />
                <Route path="/technology" element={<TechnologyNewsPage />} />
                <Route path="/startups" element={<StartupNewsPage />} />
                <Route path="/events" element={<EventsPage />} />
                <Route path="/food-cafes" element={<FoodCafesPage />} />
                <Route path="/education" element={<EducationPage />} />
                <Route path="/student-life" element={<StudentLifePage />} />
                <Route path="/business" element={<BusinessNewsPage />} />
                <Route path="/article/:slug" element={<ArticleDetailsPage />} />
                <Route path="/search" element={<SearchResultsPage />} />
                <Route path="/login" element={<LoginPage />} />
                <Route path="/register" element={<RegistrationPage />} />
                <Route path="/profile" element={<UserProfilePage />} />
                <Route path="/saved" element={<SavedArticlesPage />} />
                <Route path="/about" element={<AboutUsPage />} />
                <Route path="/contact" element={<ContactUsPage />} />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Route>
            </Routes>
          </BrowserRouter>
        </NewsProvider>
      </AuthProvider>
    </LanguageProvider>
  );
}
