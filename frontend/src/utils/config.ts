export const config = {
  appName: import.meta.env.VITE_APP_NAME ?? "StudyLoom",
  apiUrl: import.meta.env.VITE_API_URL ?? "http://localhost:8000",
  supabaseUrl: import.meta.env.VITE_SUPABASE_URL ?? "",
  supabaseAnonKey: import.meta.env.VITE_SUPABASE_ANON_KEY ?? "",
};
export const isSupabaseConfigured = Boolean(config.supabaseUrl && config.supabaseAnonKey);
