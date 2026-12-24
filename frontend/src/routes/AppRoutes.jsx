import { Navigate, Route, Routes } from 'react-router-dom';
import MainLayout from '../layouts/MainLayout';
import ProtectedRoute from '../components/auth/ProtectedRoute';
import Login from '../pages/Login';
import Register from '../pages/Register';
import ForgotPassword from '../pages/ForgotPassword';
import ResetPassword from '../pages/ResetPassword';
import Dashboard from '../pages/Dashboard';
import Documents from '../pages/Documents';
import DocumentDetails from '../pages/DocumentDetails';
import Collections from '../pages/Collections';
import Favorites from '../pages/Favorites';
import Archives from '../pages/Archives';
import Sources from '../pages/Sources';
import NotFound from '../pages/NotFound';

/** Table de routage : routes publiques (auth) et privees (layout protégé). */
export default function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/forgot-password" element={<ForgotPassword />} />
      <Route path="/reset-password" element={<ResetPassword />} />
      <Route
        element={
          <ProtectedRoute>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/documents" element={<Documents />} />
        <Route path="/documents/:id" element={<DocumentDetails />} />
        <Route path="/collections" element={<Collections />} />
        <Route path="/favorites" element={<Favorites />} />
        <Route path="/archives" element={<Archives />} />
        <Route path="/sources" element={<Sources />} />
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
