import axios, { AxiosInstance } from "axios";
import { AuthResponse, LoginRequest } from "@/types";

const API_BASE_URL = (import.meta as any).env?.VITE_API_BASE_URL || "http://localhost:8000";

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: `${API_BASE_URL}/api/v1`,
      headers: { "Content-Type": "application/json" },
    });

    this.client.interceptors.request.use((config) => {
      const token = localStorage.getItem("auro_token");
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    });

    this.client.interceptors.response.use(
      (res) => res,
      (err) => {
        if (err.response?.status === 401) {
          localStorage.removeItem("auro_token");
          window.location.href = "/login";
        }
        return Promise.reject(err);
      }
    );
  }

  setToken(token: string) {
    localStorage.setItem("auro_token", token);
    this.client.defaults.headers.Authorization = `Bearer ${token}`;
  }

  clearToken() {
    localStorage.removeItem("auro_token");
    delete this.client.defaults.headers.Authorization;
  }

  getToken() {
    return localStorage.getItem("auro_token");
  }

  isAuthenticated() {
    return !!this.getToken();
  }

  async login(data: LoginRequest): Promise<AuthResponse> {
    const res = await this.client.post("/auth/login", data);
    return res.data;
  }

  async register(data: any) {
    const res = await this.client.post("/auth/register", data);
    return res.data;
  }

  async getMe() {
    const res = await this.client.get("/auth/me");
    return res.data;
  }

  async getDepartments() {
    const res = await this.client.get("/departments/");
    return res.data;
  }

  async createDepartment(data: any) {
    const res = await this.client.post("/departments/", data);
    return res.data;
  }

  async updateDepartment(id: string, data: any) {
    const res = await this.client.put(`/departments/${id}`, data);
    return res.data;
  }

  async deleteDepartment(id: string) {
    await this.client.delete(`/departments/${id}`);
  }

  async getFaculty() {
    const res = await this.client.get("/faculty/");
    return res.data;
  }

  async createFaculty(data: any) {
    const res = await this.client.post("/faculty/", data);
    return res.data;
  }

  async updateFaculty(id: string, data: any) {
    const res = await this.client.put(`/faculty/${id}`, data);
    return res.data;
  }

  async deleteFaculty(id: string) {
    await this.client.delete(`/faculty/${id}`);
  }

  async getRooms() {
    const res = await this.client.get("/rooms/");
    return res.data;
  }

  async createRoom(data: any) {
    const res = await this.client.post("/rooms/", data);
    return res.data;
  }

  async updateRoom(id: string, data: any) {
    const res = await this.client.put(`/rooms/${id}`, data);
    return res.data;
  }

  async deleteRoom(id: string) {
    await this.client.delete(`/rooms/${id}`);
  }

  async getLaboratories() {
    const res = await this.client.get("/laboratories/");
    return res.data;
  }

  async createLaboratory(data: any) {
    const res = await this.client.post("/laboratories/", data);
    return res.data;
  }

  async updateLaboratory(id: string, data: any) {
    const res = await this.client.put(`/laboratories/${id}`, data);
    return res.data;
  }

  async deleteLaboratory(id: string) {
    await this.client.delete(`/laboratories/${id}`);
  }

  async getEquipment() {
    const res = await this.client.get("/equipment/");
    return res.data;
  }

  async createEquipment(data: any) {
    const res = await this.client.post("/equipment/", data);
    return res.data;
  }

  async updateEquipment(id: string, data: any) {
    const res = await this.client.put(`/equipment/${id}`, data);
    return res.data;
  }

  async deleteEquipment(id: string) {
    await this.client.delete(`/equipment/${id}`);
  }

  async getCourses() {
    const res = await this.client.get("/courses/");
    return res.data;
  }

  async createCourse(data: any) {
    const res = await this.client.post("/courses/", data);
    return res.data;
  }

  async updateCourse(id: string, data: any) {
    const res = await this.client.put(`/courses/${id}`, data);
    return res.data;
  }

  async deleteCourse(id: string) {
    await this.client.delete(`/courses/${id}`);
  }

  async getBatches() {
    const res = await this.client.get("/batches/");
    return res.data;
  }

  async createBatch(data: any) {
    const res = await this.client.post("/batches/", data);
    return res.data;
  }

  async updateBatch(id: string, data: any) {
    const res = await this.client.put(`/batches/${id}`, data);
    return res.data;
  }

  async deleteBatch(id: string) {
    await this.client.delete(`/batches/${id}`);
  }

  async getSchedules() {
    const res = await this.client.get("/schedules/");
    return res.data;
  }

  async getScheduleConflicts(scheduleId: string) {
    const res = await this.client.get(`/schedules/${scheduleId}/conflicts`);
    return res.data;
  }

  async generateSchedule(data: any) {
    const res = await this.client.post("/schedules/generate", data);
    return res.data;
  }

  async getSimulations() {
    const res = await this.client.get("/simulations/");
    return res.data;
  }

  async createSimulation(data: any) {
    const res = await this.client.post("/simulations/", data);
    return res.data;
  }

  async getSimulation(id: string) {
    const res = await this.client.get(`/simulations/${id}`);
    return res.data;
  }

  async approveSimulation(id: string) {
    const res = await this.client.post(`/approvals/${id}/approve`);
    return res.data;
  }

  async commitSimulation(id: string) {
    const res = await this.client.post(`/approvals/${id}/commit`);
    return res.data;
  }

  async getNotifications(params?: { department?: string; division?: string; role?: string }) {
    const res = await this.client.get("/notifications/", { params });
    return res.data;
  }

  async createNotification(data: any) {
    const res = await this.client.post("/notifications/", data);
    return res.data;
  }

  async markNotificationRead(id: string, isRead: boolean = true) {
    const res = await this.client.patch(`/notifications/${id}/read`, null, { params: { is_read: isRead } });
    return res.data;
  }

  async markAllNotificationsRead(params?: { department?: string; division?: string; role?: string }) {
    const res = await this.client.post("/notifications/mark-all-read", null, { params });
    return res.data;
  }

  async getAuditLogs() {
    const res = await this.client.get("/audit/");
    return res.data;
  }

  async getJob(id: string) {
    const res = await this.client.get(`/jobs/${id}`);
    return res.data;
  }

  async cancelJob(id: string) {
    const res = await this.client.post(`/jobs/${id}/cancel`);
    return res.data;
  }

  async getTimetables(params?: { department?: string; year?: string; division?: string; faculty?: string }) {
    try {
      const res = await this.client.get("/timetables/", { params });
      return res.data.entries || [];
    } catch {
      return import("@/data/allTimetables").then((m) => m.MASTER_TIMETABLES);
    }
  }

  async getCampusOverview() {
    const res = await this.client.get("/timetables/campus-overview");
    return res.data;
  }

  async getStudents(params?: { department?: string; year?: number; division?: string; search?: string; limit?: number; skip?: number }) {
    const res = await this.client.get("/students/", { params });
    return res.data;
  }

  async getBookings(params?: { department?: string; priority?: string; limit?: number }) {
    const res = await this.client.get("/bookings/", { params });
    return res.data;
  }

  async createBooking(data: any) {
    const res = await this.client.post("/bookings/", data);
    return res.data;
  }

  async deleteBooking(bookingId: string) {
    const res = await this.client.delete(`/bookings/${bookingId}`);
    return res.data;
  }

  async getHodReport(department: string) {
    const res = await this.client.get(`/bookings/hod-report/${department}`);
    return res.data;
  }

  async getCancelledClasses(params?: { department?: string; only_open?: boolean }) {
    const res = await this.client.get("/bookings/cancelled-classes", { params });
    return res.data;
  }

  async cancelScheduledClass(data: any) {
    const res = await this.client.post("/bookings/cancel-class", data);
    return res.data;
  }

  async restoreScheduledClass(cancelledId: string) {
    const res = await this.client.delete(`/bookings/restore-class/${cancelledId}`);
    return res.data;
  }

  async getAvailability(params: { date: string; time_slot: string; department?: string; faculty_name?: string }) {
    const res = await this.client.get("/bookings/availability", { params });
    return res.data;
  }
}

export const api = new ApiService();
export default api;