export function formatTime(slot: string) {
  return slot;
}

export function getDayLabel(day: string) {
  const labels: Record<string, string> = {
    Mon: "Monday", Tue: "Tuesday", Wed: "Wednesday", Thu: "Thursday", Fri: "Friday", Sat: "Saturday",
  };
  return labels[day] || day;
}

export function truncate(text: string, len: number = 30) {
  return text.length > len ? text.slice(0, len) + "..." : text;
}

export function roleLabel(role: string) {
  const labels: Record<string, string> = {
    admin: "Administrator",
    coordinator: "Department Coordinator",
    faculty: "Faculty Member",
    student: "Student",
  };
  return labels[role] || role;
}