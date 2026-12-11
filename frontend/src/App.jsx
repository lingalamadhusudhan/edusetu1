
import { useEffect, useState } from "react";
import {
  GraduationCap,
  ShieldCheck,
  Users,
  BookOpen,
  Landmark
} from "lucide-react";

import "./App.css";

const portals = [
  {
    name: "Admin",
    description: "Manage institutions and academic records",
    icon: ShieldCheck
  },
  {
    name: "Teacher",
    description: "Manage classes, attendance and learning",
    icon: BookOpen
  },
  {
    name: "Parent",
    description: "Track student progress and communicate",
    icon: Users
  },
  {
    name: "Student",
    description: "Access assignments, results and resources",
    icon: GraduationCap
  },
  {
    name: "Government",
    description: "Proposed education monitoring portal",
    icon: Landmark
  }
];

function App() {
  const [status, setStatus] = useState("Connecting...");

  useEffect(() => {
    fetch("http://127.0.0.1:8000/api/health")
      .then((response) => {
        if (!response.ok) {
          throw new Error("API unavailable");
        }
        return response.json();
      })
      .then((data) => setStatus(data.status))
      .catch(() => setStatus("Offline"));
  }, []);

  return (
    <main>
      <header>
        <h2>EduSetu</h2>
        <span>API: {status}</span>
      </header>

      <section className="hero">
        <GraduationCap size={65} />
        <h1>Welcome to EduSetu</h1>
        <p>
          Connecting Education. Empowering Futures.
        </p>
        <p>School | Intermediate | Degree</p>
      </section>

      <section className="portals">
        {portals.map(({ name, description, icon: Icon }) => (
          <article className="portal" key={name}>
            <Icon size={40} />
            <h2>{name} Portal</h2>
            <p>{description}</p>
            <button disabled>Coming Soon</button>
          </article>
        ))}
      </section>

      <footer>
        EduSetu — Independent Education Platform Prototype
      </footer>
    </main>
  );
}

export default App;
