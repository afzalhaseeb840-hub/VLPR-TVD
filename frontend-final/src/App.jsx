import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./Components/Layout";
import RequireStaff from "./Components/RequireStaff";

// Public pages
import Home from "./Pages/Home";
import About from "./Pages/About";
import Contact from "./Pages/Contact";
import Login from "./Pages/Login";
import CheckChallan from "./Pages/CheckChallan";

// User page
import MyChallans from "./Pages/MyChallans";

// Admin pages (these wrap themselves in AdminLayout)
import Dashboard from "./Pages/Dashboard";
import LiveMonitoring from "./Pages/LiveMonitoring";
import ViolationDetection from "./Pages/ViolationDetection";
import ViolationRecords from "./Pages/ViolationRecords";
import EvidenceManagement from "./Pages/EvidenceManagement";

function App() {
  return (
    <Routes>
      {/* Public routes (top-navbar Layout) */}
      <Route path="/" element={<Layout><Home /></Layout>} />
      <Route path="/about" element={<Layout><About /></Layout>} />
      <Route path="/contact" element={<Layout><Contact /></Layout>} />
      <Route path="/login" element={<Layout><Login /></Layout>} />
      <Route path="/check-challan" element={<Layout><CheckChallan /></Layout>} />

      {/* Normal user dashboard (guards itself) */}
      <Route path="/my-challans" element={<MyChallans />} />

      {/* Admin routes (staff only) */}
      <Route path="/dashboard" element={<RequireStaff><Dashboard /></RequireStaff>} />
      <Route path="/live-monitoring" element={<RequireStaff><LiveMonitoring /></RequireStaff>} />
      <Route path="/violation-detection" element={<RequireStaff><ViolationDetection /></RequireStaff>} />
      <Route path="/violation-records" element={<RequireStaff><ViolationRecords /></RequireStaff>} />
      <Route path="/evidence" element={<RequireStaff><EvidenceManagement /></RequireStaff>} />

      {/* Legacy redirects */}
      <Route path="/register" element={<Navigate to="/login" replace />} />
      <Route path="/webcam" element={<Navigate to="/violation-detection" replace />} />
      <Route path="/violations" element={<Navigate to="/violation-records" replace />} />

      {/* 404 fallback */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;