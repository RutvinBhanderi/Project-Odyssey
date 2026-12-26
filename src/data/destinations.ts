export type Destination = {
  id: string;
  name: string;
  summary: string;
  /** "planned" has no section on the page yet. */
  status: "live" | "planned";
};

export const destinations: Destination[] = [
  { id: "mission-control", name: "Mission Control", summary: "Introduction", status: "live" },
  { id: "planet-origin", name: "Planet Origin", summary: "About", status: "live" },
  { id: "technology-station", name: "Technology Station", summary: "Skills", status: "live" },
  { id: "discovery-zone", name: "Discovery Zone", summary: "Projects", status: "live" },
  { id: "mission-archives", name: "Mission Archives", summary: "Experience", status: "live" },
  { id: "next-destination", name: "Next Destination", summary: "Contact", status: "live" },
];
