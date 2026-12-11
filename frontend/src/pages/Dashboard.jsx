
import { useState } from "react";
import { useNavigate } from "react-router-dom";

import {
  GraduationCap,
  LogOut,
  LayoutDashboard
} from "lucide-react";

import { useAuth } from "../context/AuthContext";

const modules = {
  platform_admin: [
    "Institutions",
    "Districts",
    "User Management",
    "Security",
    "System Settings"
  ],

  institution_admin: [
    "Students",
    "Teachers",
    "Classes",
    "Attendance",
    "Academic Years",
    "Notices",
    "Reports"
  ],

  government_officer: [
    "District Reports",
    "Institution Statistics",
    "Enrollment Reports",
    "Attendance Analytics"
  ],

  teacher: [
    "My Classes",
    "Students",
    "Attendance",
    "Homework",
    "Subjects",
    "Syllabus",
    "Parent Messages",
    "Activities"
  ],

  parent: [
    "Student Profile",
    "Attendance",
    "Homework",
    "Exam Results",
    "Monthly Performance",
    "Notices",
    "Messages",
    "Calendar",
    "Parent Teacher Meetings",
    "Health Records"
  ],

  student: [
    "My Profile",
    "Attendance",
    "Assignments",
    "Results",
    "Calendar",
    "Study Materials"
  ]
};

export default function Dashboard() {
  const { user, logout } = useAuth();

  const navigate = useNavigate();
  const [error, setError] = useState("");

  async function handleLogout() {
    try {
      await logout();
      navigate("/login", { replace: true });
    } catch {
      setError(
        "Logout could not be completed. Please retry."
      );
    }
  }

  return (
    <div>
      <header className="brand-header">
        <GraduationCap size={32} />

        <h2>EduSetu</h2>

        <button
          className="logout-button"
          onClick={handleLogout}
        >
          <LogOut size={18} />
          Logout
        </button>
      </header>

      <main className="dashboard-main">
        <h1>Welcome, {user.full_name}</h1>

        <p>
          Role: {user.role.replaceAll("_", " ")}
        </p>

        {error && (
          <div role="alert" className="error">
            {error}
          </div>
        )}

        <div className="dashboard-grid">
          {modules[user.role]?.map((module) => (
            <article
              className="dashboard-card"
              key={module}
            >
              <LayoutDashboard
                size={30}
                color="#123b70"
              />

              <h3>{module}</h3>

              <p>Module under development</p>
            </article>
          ))}
        </div>
      </main>
    </div>
  );
}
