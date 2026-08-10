import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import "./App.css";
import { I18nProvider } from "./lib/i18";
import Dashboard from "./pages/Dashboard";
import Discovery from "./pages/Discovery";
import Market from "./pages/Market";
import Chat from "./pages/Chat";
import Bookmarks from "./pages/Bookmarks";
import Settings from "./pages/Settings";
import ArticleDetail from "./pages/ArticalDetail";
import Login from "./pages/login";
import Register from "./pages/Register";
import ForgotPassword from "./pages/forgetPassword";
import ResetPassword from "./pages/ResetPassword";

function App() {
  return (
    <I18nProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Navigate to="/discovery" replace />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/discovery" element={<Discovery />} />
          <Route path="/market" element={<Market />} />
          <Route path="/chat" element={<Chat />} />
          <Route path="/bookmarks" element={<Bookmarks />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="/article/:id" element={<ArticleDetail />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />
          <Route path="/reset-password" element={<ResetPassword />} />
          <Route path="*" element={<Navigate to="/discovery" replace />} />
        </Routes>
      </BrowserRouter>
    </I18nProvider>
  );
}

export default App;
