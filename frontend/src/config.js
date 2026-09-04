/**
 * RIPPLE frontend configuration (Week 1 deliverable).
 *
 * This is the ONLY file you should need to touch at the Week 4
 * integration checkpoint:
 *   1. Set USE_MOCK to false.
 *   2. Point API_BASE_URL at Teammate 3's node.
 *   3. Paste the shared admin secret into ADMIN_KEY.
 */
export const CONFIG = {
  /**
   * true  -> every API call is answered by src/api/mockApi.js (Weeks 1-3)
   * false -> every API call hits the real backend (Week 4 checkpoint)
   */
  USE_MOCK: false,

  /** Base URL from the API contract: http://<ripple-node-ip>/api/v1 */
  API_BASE_URL: "http://localhost:8000/api/v1",

  /** Shared secret sent as the X-Admin-Key header on /admin/* calls. */
  ADMIN_KEY: "change-me-before-deployment",

  /** Files per page in the browser. Contract pagination: ?limit=N&offset=N */
  PAGE_SIZE: 9,

  /**
   * RIPPLE only serves the Dept. of Computer Science, KNUST, so the
   * contract's `dept` field (still required on /files and /admin/fetch)
   * is always this fixed value - students never pick a department.
   */
  DEPT: "CS",

  /**
   * Year -> course list for the student dashboard, replacing the old
   * department picker (v1.1). Static for now - edit as the curriculum
   * changes. Courses that used to be listed as "I&II" are split into
   * two entries here, each with its own course code, since the
   * contract's `course_code` field only ever holds one code at a time.
   */
  YEARS: [
    {
      code: "1",
      name: "1st Year",
      courses: [
        { code: "CSM151", name: "Information Technology I" },
        { code: "CSM152", name: "Information Technology II" },
        { code: "CSM153", name: "Circuit Theory" },
        { code: "CSM157", name: "Introduction to Structured Program Design" },
        { code: "CSM158", name: "Programming with C++" },
        { code: "CSM165", name: "Discrete Mathematics for Computer Science I" },
        { code: "CSM166", name: "Discrete Mathematics for Computer Science II" },
        { code: "ECON151", name: "Elements of Economics I" },
        { code: "ECON152", name: "Elements of Economics II" },
        { code: "ENGL157", name: "Communication Skills I" },
        { code: "ENGL158", name: "Communication Skills II" },
        { code: "MATH161", name: "Introductory Pure Mathematics I" },
        { code: "MATH162", name: "Introductory Pure Mathematics II" },
        { code: "STAT166", name: "Probability and Statistics" },
      ],
    },
    {
      code: "2",
      name: "2nd Year",
      courses: [
        { code: "CSM251", name: "Introductory Electronics I" },
        { code: "CSM252", name: "Analogue and Digital Electronics" },
        { code: "CSM254", name: "Programming with Assembly Language" },
        { code: "CSM255", name: "Open Source Operating Systems" },
        { code: "CSM258", name: "Numerical Methods and Computation" },
        { code: "CSM259", name: "Database Concepts and Technologies I" },
        { code: "CSM260", name: "Database Concepts and Technologies II" },
        { code: "CSM264", name: "Programming with Visual Basic" },
        { code: "CSM265", name: "Ethical and Legal Implications of Computing" },
        { code: "CSM273", name: "Linear and Numerical Algebra" },
        { code: "CSM281", name: "Object Oriented Programming with Java" },
        { code: "CSM291", name: "System Analysis and Design I" },
        { code: "CSM292", name: "System Analysis and Design II" },
        { code: "ENGL263", name: "Literature in English I" },
        { code: "ENGL264", name: "Literature in English II" },
        // NB: the department's course list also names "Mobile
        // Applications" under CSM264 - the same code already used
        // above for "Programming with Visual Basic". Flagged for the
        // department to confirm; not duplicated here to avoid two
        // courses silently colliding on one code.
      ],
    },
    {
      code: "3",
      name: "3rd Year",
      courses: [
        { code: "ACF255", name: "Financial Accounting I" },
        { code: "ACF256", name: "Financial Accounting II" },
        { code: "CSM352", name: "Computer Architecture" },
        { code: "CSM353", name: "Survey of Programming Languages" },
        { code: "CSM354", name: "Computer Graphics" },
        { code: "CSM357", name: "Human Computer Interaction" },
        { code: "CSM358", name: "E-Commerce" },
        { code: "CSM374", name: "Real Time Embedded Systems" },
        { code: "CSM376", name: "Research Methods" },
        { code: "CSM387", name: "Data Structures I" },
        { code: "CSM388", name: "Data Structures II" },
        { code: "CSM393", name: "Operations Research I" },
        { code: "CSM394", name: "Operations Research II" },
        { code: "CSM395", name: "Introduction to Artificial Intelligence" },
        { code: "CSM399", name: "Web-Based Concepts and Development" },
      ],
    },
    {
      code: "4",
      name: "4th Year",
      courses: [
        { code: "CSM477", name: "Data Communications" },
        { code: "CSM478", name: "Computer Networks" },
        { code: "CSM481", name: "Information Systems" },
        { code: "CSM482", name: "Information Systems II" },
        { code: "CSM483", name: "Operating Systems" },
        { code: "CSM484", name: "Introduction to Compilers" },
        { code: "CSM489", name: "Project I" },
        { code: "CSM490", name: "Project II" },
        { code: "CSM491", name: "Graph Theory and its Application" },
        { code: "CSM494", name: "Computer Security" },
        { code: "CSM495", name: "Introduction to Software Engineering" },
        { code: "CSM498", name: "Expert Systems" },
        { code: "MGT471", name: "Principles of Management I" },
        { code: "MGT472", name: "Principles of Management II" },
      ],
    },
  ],
};

/** Which year (config code, e.g. "2") a course code belongs to, or null. */
export function yearForCourse(courseCode) {
  return CONFIG.YEARS.find((y) => y.courses.some((c) => c.code === courseCode)) ?? null;
}
