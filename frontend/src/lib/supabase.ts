import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL || 'https://ztrfwyrxtnzlpdjwzeen.supabase.co';
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY || 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inp0cmZ3eXJ4dG56bHBkand6ZWVuIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjcxMTc4NjMsImV4cCI6MjA4MjY5Mzg2M30.7ytz1zrnRBtfragtUUi-6U6IIUO_XqwMJgStQjF0Iow';

export const supabase = createClient(supabaseUrl, supabaseAnonKey);
