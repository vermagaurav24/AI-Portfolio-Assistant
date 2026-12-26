import Chatbot from "../components/Chatbot";
import { useEffect, useState } from "react";
import {
  ArrowRight,
  Code,
  BriefcaseBusiness,
  ExternalLink,
  Download,
} from "lucide-react";

import {
  getProfile,
  getSkills,
  getProjects,
  getExperience,
} from "../services/portfolioService";

function Home() {
  const [profile, setProfile] = useState(null);
  const [skills, setSkills] = useState([]);
  const [projects, setProjects] = useState([]);
  const [experience, setExperience] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

const loadPortfolio = async () => {
  setLoading(true);
  setError("");

  try {
    const [profileData, skillsData, projectsData, experienceData] =
      await Promise.all([
        getProfile(),
        getSkills(),
        getProjects(),
        getExperience(),
      ]);

    setProfile(profileData);
    setSkills(skillsData.skills || []);
    setProjects(projectsData.projects || []);
    setExperience(experienceData.experience || []);
  } catch (err) {
    setError("Unable to connect to the portfolio server. Please try again.");
  } finally {
    setLoading(false);
  }
};

useEffect(() => {
  loadPortfolio();
}, []);

  // if (loading) return <p className="loading">Loading portfolio...</p>;

  // if (error) return <p className="error">{error}</p>;

  return (
    <main>
      <section id="home" className="hero section">
        <div className="hero-content">
          {loading && (
            <p className="loading">Connecting to portfolio...</p>
          )}

          {error && (
            <div className="error">
              <p>{error}</p>
              <button onClick={loadPortfolio}>Try Again</button>
            </div>
          )}
          <p className="eyebrow">HELLO, I'M</p>

          <h1>
            {profile?.name}
            <span>{profile?.role}</span>
          </h1>

          <p className="hero-description">
            {profile?.summary}
          </p>

          <div className="hero-actions">
            <a href="#projects" className="btn btn-primary">
                Explore My Work <ArrowRight size={18} />
            </a>

            <a
                href={`${import.meta.env.VITE_API_URL}/resume/download`}
                className="btn btn-secondary"
            >
                Download Resume <Download size={18} />
            </a>
          </div>

          <p className="hero-location">
            {profile?.location}
          </p>
        </div>

        <div className="hero-chat">
            <Chatbot />
        </div>
      </section>

      <section id="about" className="section">
        <p className="eyebrow">GET TO KNOW ME</p>
        <h2>About Me</h2>
        <p>{profile?.summary}</p>
      </section>

      <section id="skills" className="section">
        <p className="eyebrow">WHAT I WORK WITH</p>
        <h2>Technical Skills</h2>

        <div className="skills-grid">
          {skills.map((skill, index) => (
            <div className="skill-card" key={`${skill}-${index}`}>
              <Code size={20} />
              <span>{skill}</span>
            </div>
          ))}
        </div>
      </section>

      <section id="projects" className="section">
        <p className="eyebrow">MY RECENT WORK</p>
        <h2>Featured Projects</h2>

        <div className="projects-grid">
          {projects.map((project, index) => (
            <article className="project-card" key={project.id || index}>
              <h3>{project.title}</h3>
              <p>{project.description}</p>

              {project.technologies?.length > 0 && (
                <div className="project-tech">
                  {project.technologies.map((tech, techIndex) => (
                    <span key={techIndex}>{tech}</span>
                  ))}
                </div>
              )}

              {project.link && (
                <a href={project.link} target="_blank" rel="noreferrer">
                  View Project <ExternalLink size={16} />
                </a>
              )}
            </article>
          ))}
        </div>
      </section>

      <section id="experience" className="section">
        <p className="eyebrow">MY JOURNEY</p>
        <h2>Experience</h2>

        {experience.map((item, index) => (
          <article className="experience-card" key={index}>
            <h3>{item.position}</h3>
            <p>{item.company}</p>
            <p>{item.duration}</p>
            <p>{item.description}</p>
          </article>
        ))}
      </section>

      <section id="contact" className="section">
        <p className="eyebrow">LET'S CONNECT</p>
        <h2>Have a project in mind?</h2>
        <p>I'd love to hear from you.</p>
      </section>
    </main>
  );
}

export default Home;
