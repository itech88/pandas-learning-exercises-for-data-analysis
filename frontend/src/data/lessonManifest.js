// Static lesson manifest — used by Sidebar without an API call.
// Mirrors the lesson IDs and titles in backend/content/lessons.py.

export const TRACKS = [
  {
    id: "foundations",
    label: "Foundations",
    color: "#3fb950",
    lessons: [
      { id: "dataframe-anatomy",   order: 1,  title: "DataFrame Anatomy" },
      { id: "loading-data",        order: 2,  title: "Loading Data from Files" },
      { id: "loc-access",          order: 3,  title: "Accessing Rows with .loc" },
      { id: "iloc-access",         order: 4,  title: "Accessing Rows with .iloc" },
      { id: "setting-values",      order: 5,  title: "Setting Values & .at / .iat" },
      { id: "sorting",             order: 6,  title: "Sorting DataFrames" },
    ],
  },
  {
    id: "intermediate",
    label: "Intermediate",
    color: "#f78166",
    lessons: [
      { id: "boolean-filtering",       order: 7,  title: "Boolean Filtering" },
      { id: "string-filtering",        order: 8,  title: "String Filtering" },
      { id: "query-api",               order: 9,  title: "The Query API" },
      { id: "adding-removing-columns", order: 10, title: "Adding & Removing Columns" },
      { id: "string-operations",       order: 11, title: "String Operations" },
      { id: "datetime-operations",     order: 12, title: "Datetime Operations" },
      { id: "apply-lambda",            order: 13, title: "Apply & Lambda Functions" },
    ],
  },
  {
    id: "advanced",
    label: "Advanced",
    color: "#d2a8ff",
    lessons: [
      { id: "merge-join",           order: 14, title: "Merging DataFrames (Joins)" },
      { id: "concat",               order: 15, title: "Concatenating DataFrames" },
      { id: "complex-merge",        order: 16, title: "Multi-table Merge" },
      { id: "null-handling",        order: 17, title: "Handling Null Values" },
      { id: "aggregation",          order: 18, title: "Value Counts & Aggregation" },
      { id: "groupby",              order: 19, title: "GroupBy Operations" },
      { id: "pivot-tables",         order: 20, title: "Pivot Tables" },
      { id: "datetime-groupby",     order: 21, title: "Datetime + GroupBy" },
      { id: "window-functions",     order: 22, title: "Window Functions" },
      { id: "pyarrow-backend",      order: 23, title: "PyArrow Backend" },
      { id: "advanced-pivot-tables",order: 24, title: "Advanced Pivot Tables" },
    ],
  },
]

export const ALL_LESSONS = TRACKS.flatMap(t => t.lessons)

export function getNextLesson(currentId) {
  const idx = ALL_LESSONS.findIndex(l => l.id === currentId)
  return idx >= 0 && idx < ALL_LESSONS.length - 1 ? ALL_LESSONS[idx + 1] : null
}
