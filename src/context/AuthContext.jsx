
import React, {
  createContext,
  useContext,
  useEffect,
  useState,
} from 'react';

import {
  signup as signupRequest,
  login as loginRequest,
  getCurrentUser,
} from '../api/auth';

import { updateProfile as updateProfileRequest } from '../api/auth';

import {
  saveToken,
  clearToken,
  getToken,
} from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Restore the session when the app reloads.
  useEffect(() => {
    let active = true;

    async function restoreSession() {
      if (!getToken()) {
        if (active) setLoading(false);
        return;
      }

      try {
        const currentUser = await getCurrentUser();

        if (active) {
          setUser(currentUser);
        }
      } catch {
        clearToken();

        if (active) {
          setUser(null);
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    restoreSession();

    return () => {
      active = false;
    };
  }, []);

  async function signIn(email, password) {
    const result = await loginRequest({ email, password });

    saveToken(result.access_token);

    try {
      const currentUser = await getCurrentUser();
      setUser(currentUser);
      return currentUser;
    } catch (error) {
      clearToken();
      setUser(null);
      throw error;
    }
  }

  async function signUp(fullName, email, password) {
    await signupRequest({
      full_name: fullName.trim() || null,
      email,
      password,
    });

    return signIn(email, password);
  }

  async function updateProfile(fullName) {
  const updatedUser = await updateProfileRequest({
    full_name: fullName.trim(),
  });

  setUser(updatedUser);

  return updatedUser;
}


  function signOut() {
    clearToken();
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        signIn,
        signUp,
        updateProfile,
        signOut,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error('useAuth must be used inside AuthProvider');
  }

  return context;
}
