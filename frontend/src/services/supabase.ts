import { createClient } from "@supabase/supabase-js";
import { config } from "../utils/config";

// Placeholder URL keeps the app rendering when env vars are missing;
// the auth pages show a clear configuration message in that case.
export const supabase = createClient(
  config.supabaseUrl || "http://localhost:54321",
  config.supabaseAnonKey || "missing-anon-key"
);
