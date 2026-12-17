import studentsJson from "./students.json";

export interface StudentRecord {
  usn: string;
  rollNo: number;
  name: string;
  email: string;
  labBatch: string;
  division: "A" | "B" | "C" | "D";
  year: 1 | 2 | 3 | 4;
  department: "CSE" | "ECE" | "MECH" | "CIVIL";
  semester: string;
}

export const ALL_STUDENTS: StudentRecord[] = studentsJson as unknown as StudentRecord[];
