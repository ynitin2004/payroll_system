import { useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import type { User, Session } from '@supabase/supabase-js';
import { supabase } from '@/lib/supabase';
import { AuthContext } from './authTypes';

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider = ({ children }: AuthProviderProps) => {
  const [user, setUser] = useState<User | null>(null);
  const [session, setSession] = useState<Session | null>(null);
  const [loading, setLoading] = useState(true);
  const [connectionError, setConnectionError] = useState<string | null>(null);

  useEffect(() => {
    // Get initial session with error handling
    supabase.auth.getSession()
      .then(({ data: { session }, error }) => {
        if (error) {
          console.warn('Auth session error:', error.message);
          setConnectionError('Unable to connect to authentication service. Running in offline mode.');
        }
        setSession(session);
        setUser(session?.user ?? null);
        setLoading(false);
      })
      .catch((err) => {
        console.warn('Supabase connection error:', err.message);
        setConnectionError('Unable to connect to Supabase. Please check your connection or create a new project.');
        setLoading(false);
      });

    // Listen for auth changes
    const { data: { subscription } } = supabase.auth.onAuthStateChange(
      async (event, session) => {
        setSession(session);
        setUser(session?.user ?? null);
        setLoading(false);
        setConnectionError(null); // Clear error on successful auth

        if (event === 'SIGNED_IN') {
          // Optional: Update user profile in database
          if (session?.user) {
            try {
              const { error } = await supabase
                .from('profiles')
                .upsert({
                  id: session.user.id,
                  email: session.user.email,
                  full_name: session.user.user_metadata?.full_name,
                  company_name: session.user.user_metadata?.company_name,
                  updated_at: new Date().toISOString(),
                })
                .select();
              
              if (error) {
                console.error('Error updating profile:', error);
              }
            } catch (err) {
              console.warn('Profile update failed:', err);
            }
          }
        }
      }
    );

    return () => {
      subscription.unsubscribe();
    };
  }, []);

  const signIn = async (email: string, password: string) => {
    try {
      const { error } = await supabase.auth.signInWithPassword({
        email,
        password,
      });
      if (error) {
        // Provide user-friendly error messages
        let message = error.message;
        if (error.message.includes('fetch')) {
          message = 'Unable to connect to server. Please check your internet connection.';
        } else if (error.message.includes('Invalid login credentials')) {
          message = 'Invalid email or password. Please check your credentials or sign up if you don\'t have an account.';
        } else if (error.message.includes('Email not confirmed')) {
          message = 'Please verify your email before logging in. Check your inbox for the confirmation link.';
        } else if (error.message.includes('Invalid email')) {
          message = 'Please enter a valid email address.';
        }
        return { error: { ...error, message } };
      }
      return { error };
    } catch (err: any) {
      return { error: { message: 'Connection failed. Please try again later.' } };
    }
  };

  const signUp = async (
    email: string,
    password: string,
    metadata?: { full_name?: string; company_name?: string }
  ) => {
    try {
      const { data, error } = await supabase.auth.signUp({
        email,
        password,
        options: {
          data: metadata,
        },
      });
      
      if (error) {
        let message = error.message;
        if (error.message.includes('fetch')) {
          message = 'Unable to connect to server. Please check your internet connection.';
        } else if (error.message.includes('already registered')) {
          message = 'This email is already registered. Try logging in instead.';
        }
        return { error: { ...error, message }, needsEmailConfirmation: false };
      }
      
      // Check if email confirmation is required
      // If user is created but no session, email confirmation is needed
      const needsEmailConfirmation = data.user && !data.session;
      
      return { error: null, needsEmailConfirmation };
    } catch (err: any) {
      return { error: { message: 'Connection failed. Please try again later.' }, needsEmailConfirmation: false };
    }
  };

  const signOut = async () => {
    try {
      const { error } = await supabase.auth.signOut();
      if (error) {
        console.error('Sign out error:', error);
      }
    } catch (err) {
      console.warn('Sign out failed:', err);
    }
    // Clear local state immediately regardless of error
    setUser(null);
    setSession(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        session,
        loading,
        signIn,
        signUp,
        signOut,
        connectionError,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};
