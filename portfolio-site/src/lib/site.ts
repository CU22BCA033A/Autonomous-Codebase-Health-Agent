// Single source of truth for all site content.
// To turn this into your portfolio, edit the values in this file only.

export const site = {
  name: "Your Name",
  short: "YN",
  role: "Engineer · Builder · Consultant",
  tagline: "Engineering-led digital products, built end to end.",
  intro: "I design, build and ship",
  introRotating: ["web platforms", "cloud systems", "AI products", "secure software"],
  description:
    "A portfolio of engineering work across product, platform, data and security — built with an obsession for detail and delivery.",
  email: "hello@example.com",
  phone: "+00 00000 00000",
  location: "Your City, Country",
  url: "https://example.com",
  socials: [
    { label: "GitHub", href: "https://github.com/" },
    { label: "LinkedIn", href: "https://www.linkedin.com/" },
    { label: "X", href: "https://x.com/" },
  ],
  resumeHref: "#",
};

export const nav = [
  { label: "About", href: "/about" },
  { label: "Services", href: "/services", children: true },
  { label: "Work", href: "/work" },
  { label: "Insights", href: "/insights" },
];

export type Service = {
  slug: string;
  title: string;
  accent: string; // second word highlighted
  summary: string;
  motto: string[];
  icon: IconName;
  offerings: { title: string; body: string; items: string[] }[];
  difference: string[];
  faqs: { q: string; a: string }[];
};

export type IconName =
  | "code" | "cloud" | "shield" | "data" | "ai" | "design" | "rocket" | "users"
  | "chart" | "globe" | "cpu" | "heart" | "bank" | "cart" | "spark" | "layers";

export const services: Service[] = [
  {
    slug: "web-engineering",
    title: "Web",
    accent: "Engineering",
    summary:
      "High-performance web applications with obsessive attention to motion, accessibility and speed — from first sketch to production.",
    motto: ["Design.", "Build.", "Ship."],
    icon: "code",
    offerings: [
      { title: "Product Engineering", body: "Full-stack product builds with modern frameworks and a strong testing culture.", items: ["Next.js & React apps", "Design systems", "Performance budgets", "End-to-end testing"] },
      { title: "Interactive Experiences", body: "Motion-rich marketing sites and storytelling pages that stay fast.", items: ["GSAP & scroll storytelling", "WebGL accents", "Micro-interactions", "Reduced-motion fallbacks"] },
      { title: "Platform Modernisation", body: "Incremental migration of legacy front-ends without stopping delivery.", items: ["Strangler-fig migrations", "Monorepo setup", "CI/CD pipelines", "Observability"] },
    ],
    difference: ["Engineering-first, not template-first", "Accessibility built in from day one", "Measured performance, not guessed", "Clear documentation and handover"],
    faqs: [
      { q: "Which stack do you prefer?", a: "TypeScript, React/Next.js and Node for most products — but the problem decides the stack." },
      { q: "Do you work with existing teams?", a: "Yes. I often embed with in-house teams to unblock delivery and level up practices." },
    ],
  },
  {
    slug: "cloud-platforms",
    title: "Cloud",
    accent: "Platforms",
    summary:
      "Resilient, observable infrastructure that lets teams ship daily with confidence — automated, secure and cost-aware.",
    motto: ["Automate.", "Observe.", "Scale."],
    icon: "cloud",
    offerings: [
      { title: "Infrastructure as Code", body: "Reproducible environments defined, reviewed and versioned like software.", items: ["Terraform modules", "Kubernetes platforms", "GitOps workflows", "Secrets management"] },
      { title: "DevOps Enablement", body: "Pipelines and practices that shorten the path from commit to customer.", items: ["CI/CD design", "Release strategies", "Developer portals", "DORA metrics"] },
      { title: "Reliability", body: "SLOs, alerting and incident practice that keep systems calm under load.", items: ["SLO design", "Tracing & logging", "Chaos testing", "Cost optimisation"] },
    ],
    difference: ["Platform as a product mindset", "Security and compliance as code", "Cost visibility from day one", "Runbooks your team will actually use"],
    faqs: [
      { q: "Which clouds do you support?", a: "AWS, GCP and Azure, plus on-prem Kubernetes." },
      { q: "Can you audit an existing setup?", a: "Yes — a short assessment produces a prioritised, costed roadmap." },
    ],
  },
  {
    slug: "ai-data",
    title: "AI &",
    accent: "Data",
    summary:
      "Practical AI and data systems: pipelines, retrieval, agents and evaluation — built to be useful, measurable and safe.",
    motto: ["Collect.", "Model.", "Deliver."],
    icon: "ai",
    offerings: [
      { title: "LLM Applications", body: "Assistants, agents and retrieval systems grounded in your data.", items: ["RAG pipelines", "Agent tooling", "Evaluation harnesses", "Guardrails"] },
      { title: "Data Engineering", body: "Reliable pipelines from raw events to trusted dashboards.", items: ["Streaming & batch ETL", "Warehouse modelling", "Data quality checks", "Analytics dashboards"] },
      { title: "ML in Production", body: "Taking models out of notebooks and into monitored services.", items: ["Model serving", "Feature stores", "Drift monitoring", "Experiment tracking"] },
    ],
    difference: ["Evaluation before excitement", "Privacy-aware architecture", "Clear cost and latency trade-offs", "Production-grade from the first prototype"],
    faqs: [
      { q: "Which models do you use?", a: "Whichever fits — hosted frontier models, open-weight models, or classic ML when it is the better tool." },
      { q: "How do you measure quality?", a: "With task-specific evaluation sets and automated regression checks on every change." },
    ],
  },
  {
    slug: "security",
    title: "Application",
    accent: "Security",
    summary:
      "Security woven into the delivery lifecycle — threat modelling, secure code, and automated checks that never slow the team down.",
    motto: ["Secure.", "Detect.", "Respond."],
    icon: "shield",
    offerings: [
      { title: "Secure SDLC", body: "Security controls embedded in design, code review and pipelines.", items: ["Threat modelling", "SAST / DAST / SCA", "Secure code reviews", "Supply-chain hardening"] },
      { title: "Cloud Security", body: "Least-privilege, well-monitored cloud estates.", items: ["IAM reviews", "Posture management", "Network segmentation", "Audit logging"] },
      { title: "Incident Readiness", body: "Plans and drills so incidents are handled calmly.", items: ["Runbooks", "Tabletop exercises", "Detection engineering", "Post-incident reviews"] },
    ],
    difference: ["Developer-friendly security", "Risk-based prioritisation", "Automation over checklists", "Plain-language reporting"],
    faqs: [
      { q: "Do you do penetration tests?", a: "I run focused application assessments and help teams fix what is found." },
      { q: "Can security fit an agile cadence?", a: "Yes — the goal is guardrails in the pipeline, not gates at the end." },
    ],
  },
];

export const industries: { label: string; icon: IconName }[] = [
  { label: "Fintech", icon: "bank" },
  { label: "SaaS", icon: "layers" },
  { label: "E-commerce", icon: "cart" },
  { label: "Healthcare", icon: "heart" },
  { label: "Media", icon: "spark" },
  { label: "Startups", icon: "rocket" },
  { label: "Public Sector", icon: "globe" },
  { label: "Deep Tech", icon: "cpu" },
];

export const stats = [
  { value: 40, suffix: "+", label: "Projects shipped" },
  { value: 8, suffix: "+", label: "Years building" },
  { value: 99.9, suffix: "%", label: "Uptime delivered", decimals: 1 },
  { value: 25, suffix: "+", label: "Happy clients" },
  { value: 12, suffix: "", label: "Open-source repos" },
  { value: 100, suffix: "%", label: "Repeat engagements" },
  { value: 5, suffix: "", label: "Countries served" },
  { value: 3, suffix: "x", label: "Avg. speed-up" },
];

export const stack = [
  "TypeScript", "React", "Next.js", "Node.js", "Python", "Go", "PostgreSQL", "Redis",
  "Kubernetes", "Terraform", "AWS", "GCP", "Docker", "GSAP", "WebGL", "LangChain",
];

export type Project = {
  slug: string;
  title: string;
  category: string;
  client: string;
  industry: string;
  year: string;
  summary: string;
  challenge: string;
  approach: string[];
  outcomes: { value: string; label: string }[];
  stack: string[];
  hue: number; // used to tint the generated cover art
};

export const projects: Project[] = [
  {
    slug: "realtime-payments-platform",
    title: "Real-time Payments Platform",
    category: "Cloud & Engineering",
    client: "Confidential Fintech",
    industry: "Fintech",
    year: "2026",
    summary: "Rebuilt a batch settlement system as an event-driven platform processing payments in real time.",
    challenge: "Nightly batch jobs delayed settlements by up to 24 hours and failed silently under peak load.",
    approach: ["Designed an event-sourced ledger on Kafka and PostgreSQL", "Introduced idempotent consumers and exactly-once semantics", "Built SLO dashboards and on-call runbooks", "Migrated traffic gradually behind feature flags"],
    outcomes: [{ value: "<2s", label: "Settlement latency" }, { value: "0", label: "Lost transactions" }, { value: "4x", label: "Peak throughput" }],
    stack: ["Go", "Kafka", "PostgreSQL", "Kubernetes", "Grafana"],
    hue: 250,
  },
  {
    slug: "devsecops-pipeline",
    title: "DevSecOps Pipeline Transformation",
    category: "Security",
    client: "Enterprise Software Team",
    industry: "SaaS",
    year: "2025",
    summary: "Embedded automated security checks into 60+ repositories without slowing releases.",
    challenge: "Security reviews happened at the end of each release, creating weeks of rework.",
    approach: ["Standardised CI templates with SAST, SCA and secret scanning", "Risk-scored findings routed to owning teams", "Developer training and secure-coding champions", "Dashboards for vulnerability age and fix rates"],
    outcomes: [{ value: "-70%", label: "Critical vulns" }, { value: "60+", label: "Repos onboarded" }, { value: "2x", label: "Release frequency" }],
    stack: ["GitLab CI", "Semgrep", "Trivy", "OPA", "Terraform"],
    hue: 200,
  },
  {
    slug: "ai-support-assistant",
    title: "AI Support Assistant",
    category: "AI & Data",
    client: "Consumer Marketplace",
    industry: "E-commerce",
    year: "2025",
    summary: "A retrieval-grounded assistant that resolves common support tickets with cited answers.",
    challenge: "Support volume tripled in a year while answer quality was inconsistent across agents.",
    approach: ["Indexed help centre and policy docs with hybrid search", "Built an evaluation set from 2,000 real tickets", "Added guardrails and human hand-off", "Shipped behind an A/B test with quality monitoring"],
    outcomes: [{ value: "38%", label: "Tickets auto-resolved" }, { value: "4.7/5", label: "CSAT" }, { value: "-45%", label: "First response time" }],
    stack: ["Python", "pgvector", "FastAPI", "Next.js", "LLM APIs"],
    hue: 290,
  },
  {
    slug: "immersive-brand-site",
    title: "Immersive Brand Website",
    category: "Web Engineering",
    client: "Creative Studio",
    industry: "Media",
    year: "2024",
    summary: "A motion-heavy marketing site with WebGL accents that still scores 95+ on Lighthouse.",
    challenge: "The previous site looked great but took 9 seconds to become interactive on mobile.",
    approach: ["Rebuilt on Next.js with route-level code splitting", "Moved effects to GPU-friendly transforms and shaders", "Lazy-loaded heavy scenes on intent", "Respected prefers-reduced-motion throughout"],
    outcomes: [{ value: "96", label: "Lighthouse score" }, { value: "1.4s", label: "Time to interactive" }, { value: "+60%", label: "Session length" }],
    stack: ["Next.js", "GSAP", "OGL", "Tailwind", "Vercel"],
    hue: 170,
  },
];

export const timeline = [
  { year: "2019", title: "Foundations", points: ["Started building for the web professionally", "First production apps for local businesses"] },
  { year: "2021", title: "Going Deeper", points: ["Moved into platform and cloud engineering", "Led my first team of five engineers", "Open-sourced internal tooling"] },
  { year: "2024", title: "Independent Practice", points: ["Launched an independent consulting practice", "Delivered across fintech, SaaS and media", "Expanded into AI and data systems"] },
  { year: "Beyond", title: "The Next Phase", points: ["Building products of my own", "Mentoring the next generation of engineers", "Writing and speaking about what I learn"] },
];

export const values = [
  { title: "Engineering thinking solves modern problems", body: "Systems thinking, automation and rigour — not just slides and frameworks.", icon: "cpu" as IconName },
  { title: "Practitioners build trust", body: "I only recommend what I have built, operated and debugged myself.", icon: "users" as IconName },
  { title: "Multidisciplinary by default", body: "Product, platform, data and security decisions are made together, not in silos.", icon: "layers" as IconName },
  { title: "Execution earns trust", body: "Measured outcomes and honest reporting over polished narratives.", icon: "chart" as IconName },
];

export const testimonials = [
  { quote: "Delivered a platform rebuild on time and left the team stronger than before. Rare combination of depth and pragmatism.", name: "Client Name", role: "CTO, Fintech Company" },
  { quote: "Turned a vague idea into a shipped product in eight weeks, with documentation our team actually reads.", name: "Client Name", role: "Founder, SaaS Startup" },
  { quote: "Security went from a release blocker to something our developers barely notice — in the best way.", name: "Client Name", role: "Head of Engineering" },
  { quote: "The site we launched together is still the fastest and most-talked-about thing we have shipped.", name: "Client Name", role: "Creative Director, Studio" },
];

export const insights = [
  { slug: "motion-without-jank", title: "Motion without jank: animating at 60fps on mid-range phones", tag: "Web", date: "2026-10-02", read: "7 min", body: "Transforms and opacity only, avoid layout thrash, measure on real devices, and always ship a reduced-motion path." },
  { slug: "evals-before-prompts", title: "Evals before prompts: shipping LLM features you can trust", tag: "AI", date: "2026-08-14", read: "9 min", body: "Start with a labelled evaluation set from real usage. Every prompt change is a regression test away from confidence." },
  { slug: "platform-as-product", title: "Treating your internal platform as a product", tag: "Cloud", date: "2026-05-21", read: "6 min", body: "Internal developers are customers. Roadmaps, docs and feedback loops matter as much as the infrastructure." },
  { slug: "security-guardrails", title: "Guardrails, not gates: security that scales with delivery", tag: "Security", date: "2026-02-09", read: "8 min", body: "Move checks left into the pipeline, risk-score findings, and route them to the people who can fix them." },
];

export const faqs = [
  { q: "Are you available for new projects?", a: "Yes — I take on a small number of engagements each quarter. Get in touch with a short description of what you need." },
  { q: "Do you work remotely?", a: "Yes, with clients across time zones. I am happy to travel for kick-offs and workshops." },
  { q: "What does a typical engagement look like?", a: "A short discovery phase, a clear plan with milestones, then weekly demos until launch and handover." },
  { q: "Can you join an existing team?", a: "Absolutely. Many engagements are embedded, working alongside in-house engineers." },
];
