
import { Menu, Code, BriefcaseBusiness } from "lucide-react";

function Navbar() {
  return (
    <nav className="navbar">
      <a href="#home" className="logo">
        Portfolio<span>.</span>
      </a>

      <div className="nav-links">
        <a href="#home">Home</a>
        <a href="#about">About</a>
        <a href="#skills">Skills</a>
        <a href="#projects">Projects</a>
        <a href="#contact">Contact</a>
        <a href="#experience">Experience</a>
      </div>

      <div className="nav-socials">
        <a href="https://github.com" target="_blank" rel="noreferrer">
          <Code size={20} />
        </a>

        <a href="https://linkedin.com" target="_blank" rel="noreferrer">
          <BriefcaseBusiness size={20} />
        </a>
      </div>

      <button className="mobile-menu" aria-label="Open menu">
        <Menu size={24} />
      </button>
    </nav>
  );
}

export default Navbar;
