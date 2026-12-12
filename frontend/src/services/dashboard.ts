import { api } from "./api";
import type { DashboardData } from "../types";

export const getDashboard = () => api<DashboardData>("/dashboard");
export const deleteAccount = () => api<void>("/users/me", { method: "DELETE" });
