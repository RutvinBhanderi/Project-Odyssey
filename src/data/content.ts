export type Project = {
  id: string;
  name: string;
  summary: string;
  purpose: string;
  role: string;
  technologies: string;
  /** The technical work worth pointing out. */
  focus: string;
  outcome: string;
  /** Files in /public, with their real size in pixels. */
  images: { src: string; alt: string; width: number; height: number }[];
  /** Where to see it, e.g. { label: "Google Play", url: "https://..." }. */
  links: { label: string; url: string }[];
};

export type Job = {
  id: string;
  title: string;
  company: string;
  dates: string;
  responsibilities: string;
  contributions: string;
  achievements: string;
};

/**
 * All owner-supplied copy lives here. Anything in [SQUARE BRACKETS] is a
 * placeholder: it is highlighted on the page until it is replaced.
 */
export const content = {
  name: "Rutvin Bhanderi",
  title: "Software Engineer",
  tagline:
    "Exploring technologies. Building digital experiences. Turning ideas into reality.",
  about: {
    intro:
      "I'm a software engineer with around four years of experience building cross-platform apps in React Native, for payroll, healthcare, streaming and enterprise software.",
    background:
      "At Coditas in Pune since November 2024, and before that at Onnet Systems in Bangalore. I have a Bachelor of Engineering in Information Technology from LDRP Institute of Technology & Research.",
    building: "[WHAT YOU ENJOY BUILDING]",
    interests: "[INTERESTS RELATED TO YOUR WORK]",
  },
  /**
   * The groups come from the project brief. List only technologies with real
   * experience behind them. The order matches the shapes in Hologram.tsx.
   */
  skills: [
    {
      id: "development",
      name: "Development Core",
      technologies: "JavaScript, React, Next.js, Redux Toolkit, Zustand, TanStack Query",
      purpose: "Building app interfaces and managing the data behind them.",
      usage:
        "TanStack Query for sign-in and server data, Zustand where performance matters most, and Redux Toolkit for sign-in and user profiles.",
      projects: "Zeal, My Motive",
      outcomes: "Built a configurable carousel system for streaming content.",
    },
    {
      id: "mobile",
      name: "Mobile Systems",
      technologies: "React Native, Bluetooth Low Energy, native modules, Google Cast",
      purpose: "Cross-platform apps that work closely with the phone and other devices.",
      usage: "Controlling a therapy device over Bluetooth, casting video, and writing native iOS modules for QR codes.",
      projects: "My Motive, OTT Aggregation App, MetricStream",
      outcomes: "Led the upgrade of a large enterprise app from React Native 0.64 to 0.79.4.",
    },
    {
      id: "backend",
      name: "Backend Systems",
      technologies: "Firebase, Node.js, Bitrise",
      purpose: "Storing and syncing app data, and getting new versions released.",
      usage: "Firebase for real-time data storage and device sync, and Bitrise for automated builds and releases.",
      projects: "My Motive",
      outcomes: "Worked with DevOps on Bitrise pipelines that cut deployment time by 30%.",
    },
    {
      id: "ai",
      name: "AI Exploration",
      technologies: "Claude, Cursor",
      purpose: "Understanding large codebases faster.",
      usage: "Analysing code, tracing dependencies and judging what a breaking change would affect across several repositories.",
      projects: "MetricStream",
      outcomes: "Sped up the analysis behind a large React Native upgrade.",
    },
  ],
  /** The order matches the planets in src/three/worlds.ts: ocean world, ringed giant, desert world. */
  projects: [
    {
      id: "my-motive",
      name: "My Motive",
      summary: "Healthcare app that controls a knee therapy device",
      purpose: "Lets people adjust the intensity of their knee therapy in real time, from their phone.",
      role: "Worked on the features that talk to the device over Bluetooth Low Energy.",
      technologies: "React Native, Bluetooth Low Energy, Firebase, Zustand",
      focus: "Firebase stores data and syncs the device in real time. Zustand manages state where performance is critical.",
      outcome: "Published on Google Play.",
      images: [],
      links: [{ label: "Google Play", url: "https://play.google.com/store/apps/details?id=com.mymotive.mymotive" }],
    },
    {
      id: "ott",
      name: "OTT Aggregation App",
      summary: "Streaming app for iOS, built from scratch",
      purpose: "Brings streaming content together in one iOS app.",
      role: "Sole developer, responsible for building the app from scratch.",
      technologies: "React Native, native iOS modules, Google Cast",
      focus:
        "A custom media player, Google Cast, deep linking and a programme guide, plus native modules that encrypt and decrypt QR codes.",
      outcome: "Published on the App Store.",
      images: [],
      links: [{ label: "App Store", url: "https://apps.apple.com/au/app/pishow/id1660880597" }],
    },
    {
      id: "metricstream",
      name: "MetricStream",
      summary: "Major upgrade of a large enterprise app",
      purpose: "Moved an enterprise governance, risk and compliance app from React Native 0.64 to 0.79.4.",
      role: "Led the upgrade across a modular app split over several repositories.",
      technologies: "React Native, Metro, patch-package, Cursor, Claude",
      focus:
        "Resolved breaking changes and deprecated APIs between versions, and patched libraries that did not support newer React Native.",
      outcome: "The app stayed stable and compatible throughout the migration.",
      images: [],
      links: [],
    },
    {
      id: "zeal",
      name: "Zeal",
      summary: "Payroll app with debit card features",
      purpose: "Gives workers a payroll app with a debit card and paycard.",
      role: "Developed features and managed the sign-in flows.",
      technologies: "React Native, TanStack Query, Universal Links, Yarn workspaces",
      focus: "The paycard screen changes with the type of worker, inside a codebase shared by several packages.",
      outcome: "Published on Google Play.",
      images: [],
      links: [{ label: "Google Play", url: "https://play.google.com/store/apps/details?id=com.zeal.hirely" }],
    },
    {
      id: "skypro",
      name: "Skypro Selfcare",
      summary: "TV and subscription app for customers",
      purpose: "Lets customers watch free-to-air channels, manage subscriptions and get support.",
      role: "Developed the viewing, subscription and support features.",
      technologies: "React Native, Easebuzz",
      focus: "Integrated the Easebuzz payment gateway and an in-app wallet.",
      outcome: "Published on Google Play.",
      images: [],
      links: [{ label: "Google Play", url: "https://play.google.com/store/apps/details?id=com.onnet.skypro" }],
    },
  ] as Project[],
  /** Most recent first. The order matches the bays in blender/archive.py, nearest first. */
  jobs: [
    {
      id: "coditas",
      title: "Software Engineer",
      company: "Coditas, Pune",
      dates: "Nov 2024 to present",
      responsibilities: "React Native features and upgrades for payroll, healthcare and enterprise clients, tested on many devices with QA.",
      contributions:
        "Debit card and paycard features for Zeal, Bluetooth device control for My Motive, and the MetricStream upgrade from React Native 0.64 to 0.79.4.",
      achievements: "Worked with DevOps on Bitrise release pipelines that cut deployment time by 30%.",
    },
    {
      id: "onnet",
      title: "Software Engineer",
      company: "Onnet Systems, Bangalore",
      dates: "Jul 2022 to Nov 2024",
      responsibilities: "Streaming and customer apps in React Native, including sign-in, user profiles and secure API calls.",
      contributions: "An iOS streaming app from scratch as sole developer, and payments, wallet and viewing features for Skypro Selfcare.",
      achievements: "Published the streaming app on the App Store, and built a configurable carousel system for its content.",
    },
  ] as Job[],
  /** Links only work once these are real. Web addresses start with https:// */
  contact: {
    email: "rutvinbhanderi@gmail.com",
    linkedinUrl: "https://www.linkedin.com/in/rutvinbhanderi/",
    githubUrl: "https://github.com/RutvinBhanderi",
    /** Suggested in the project brief. */
    closing: ["The universe is full of possibilities.", "The next great discovery could be something we build together."],
  },
  /** Put the PDF in /public and set this to e.g. "/resume.pdf". */
  resumeUrl: null as string | null,
};

export const isPlaceholder = (value: string) => /^\[.*\]$/.test(value);
