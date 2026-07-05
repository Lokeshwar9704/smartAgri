import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

interface User {
  username: string;
  email?: string;
  role: string;
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (token: string, username: string, role: string) => void;
  logout: () => void;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    // Check for cached credentials
    const cachedToken = localStorage.getItem('token');
    const cachedUsername = localStorage.getItem('username');
    const cachedRole = localStorage.getItem('role');

    if (cachedToken && cachedUsername && cachedRole) {
      setToken(cachedToken);
      setUser({ username: cachedUsername, role: cachedRole });
      
      // Verify token with backend /me profile fetch
      axios.get('http://localhost:8000/api/auth/me', {
        headers: { Authorization: `Bearer ${cachedToken}` }
      }).then(res => {
        setUser({
          username: res.data.username,
          role: res.data.role,
          email: res.data.email
        });
      }).catch(() => {
        // Token stale, clean up cached values
        logout();
      });
    }
    setLoading(false);
  }, []);

  const login = (newToken: string, username: string, role: string) => {
    localStorage.setItem('token', newToken);
    localStorage.setItem('username', username);
    localStorage.setItem('role', role);
    setToken(newToken);
    setUser({ username, role });
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    localStorage.removeItem('role');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be executed within an AuthProvider scope');
  }
  return context;
};
