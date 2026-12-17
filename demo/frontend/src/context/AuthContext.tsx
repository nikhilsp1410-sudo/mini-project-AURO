import { createContext, useContext, useState, useEffect, ReactNode } from "react";
import { api } from "@/services/api";
import { User, AuthResponse } from "@/types";

interface AuthContextType {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (data: any) => Promise<void>;
  logout: () => void;
  fetchUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const demoAccounts: Record<string, { role: string; name: string; pass: string; department?: string; division?: string }> = {
    // Campus Administrator
    "admin@auro.edu": { role: "admin", name: "Dr. Praveen A. Ghorpade (Dean Academics)", pass: "admin123", department: "Academic Affairs" },
    
    // Heads of Department / Coordinators
    "hod.cse@auro.edu": { role: "coordinator", name: "Dr. Rajashri Khanai (HOD CSE)", pass: "admin123", department: "CSE" },
    "coordinator@auro.edu": { role: "coordinator", name: "Dr. Priyanka Gavade (Timetable Officer)", pass: "coord123", department: "CSE" },
    "hod.ece@auro.edu": { role: "coordinator", name: "Dr. Suresh R. Hebbar (HOD ECE)", pass: "ecehod123", department: "ECE" },
    "coordinator.ece@auro.edu": { role: "coordinator", name: "Prof. Nandini Kulkarni (Timetable Officer ECE)", pass: "ececoord123", department: "ECE" },
    "hod.mech@auro.edu": { role: "coordinator", name: "Dr. Anand V. Desai (HOD Mechanical)", pass: "mechhod123", department: "MECH" },
    "coordinator.mech@auro.edu": { role: "coordinator", name: "Dr. Kiran M. Patil (Timetable Officer MECH)", pass: "mechcoord123", department: "MECH" },
    "hod.civil@auro.edu": { role: "coordinator", name: "Dr. Meena S. Joshi (HOD Civil)", pass: "civilhod123", department: "CIVIL" },
    "coordinator.civil@auro.edu": { role: "coordinator", name: "Prof. Rohit S. Halemani (Timetable Officer Civil)", pass: "civilcoord123", department: "CIVIL" },
    
    // Faculty / Lecturers
    "salma@auro.edu": { role: "faculty", name: "Dr. Salma Shahapur (Assoc. Prof, DL)", pass: "faculty123", department: "CSE" },
    "amey@auro.edu": { role: "faculty", name: "Prof. Amey Muchandi (Asst. Prof, MCES)", pass: "faculty123", department: "CSE" },
    
    // Students
    "student.a@auro.edu": { role: "student", name: "Rohan Deshmukh (CSE Div A, Step Hall)", pass: "student123", department: "CSE", division: "A" },
    "student.d@auro.edu": { role: "student", name: "Pooja Hegde (CSE Div D AI, AI Room)", pass: "student123", department: "CSE", division: "D" },
  };

  useEffect(() => {
    const t = localStorage.getItem("auro_token");
    const cachedUser = localStorage.getItem("auro_user");
    if (t) {
      setToken(t);
      api.setToken(t);
      if (cachedUser) {
        try {
          setUser(JSON.parse(cachedUser));
        } catch {
          // ignore
        }
      }
      fetchUser().catch(() => {});
    }
    setIsLoading(false);
  }, []);

  const login = async (email: string, password: string) => {
    const res: AuthResponse = await api.login({ email: email.toLowerCase().trim(), password });
    setToken(res.access_token);
    api.setToken(res.access_token);
    await fetchUser();
  };

  const register = async (data: any) => {
    await api.register(data);
  };

  const fetchUser = async () => {
    try {
      const u = await api.getMe();
      setUser(u);
      localStorage.setItem("auro_user", JSON.stringify(u));
    } catch (err) {
      // Keep existing user if offline demo session
      const cached = localStorage.getItem("auro_user");
      if (cached) {
        try {
          setUser(JSON.parse(cached));
        } catch {
          // ignore
        }
      }
    }
  };

  const logout = () => {
    setUser(null);
    setToken(null);
    localStorage.removeItem("auro_token");
    localStorage.removeItem("auro_user");
    api.clearToken();
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: !!user,
        isLoading,
        login,
        register,
        logout,
        fetchUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};
