import { Navigate } from "react-router-dom";
import { isAuthenticated, getUser } from "../api";

// Allows ONLY admin (staff) users. Sends normal users to their challans page.
export default function RequireStaff({ children }) {
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  const user = getUser();
  if (!user?.is_staff) {
    return <Navigate to="/my-challans" replace />;
  }
  return children;
}