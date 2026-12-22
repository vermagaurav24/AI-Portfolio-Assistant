
import API from "./api";

export const getProfile = async () => {
  const response = await API.get("/portfolio/profile");
  return response.data;
};

export const getSkills = async () => {
  const response = await API.get("/portfolio/skills");
  return response.data;
};

export const getProjects = async () => {
  const response = await API.get("/portfolio/projects");
  return response.data;
};

export const getExperience = async () => {
  const response = await API.get("/portfolio/experience");
  return response.data;
};
