import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('cna_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && !window.location.pathname.includes('/login')) {
      localStorage.removeItem('cna_token');
      localStorage.removeItem('cna_user');
      // allow continuing in demo mode without aggressive redirect
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  login: async (credentials: { username: string; password: string }) => {
    const res = await api.post('/auth/login', credentials);
    return res.data;
  },
  logout: async () => {
    try {
      const res = await api.post('/auth/logout');
      return res.data;
    } catch (e) {
      return { success: true };
    }
  },
  getMe: async () => {
    const res = await api.get('/auth/me');
    return res.data;
  }
};

export const dashboardApi = {
  getDashboard: async () => {
    const res = await api.get('/dashboard');
    return res.data;
  }
};

export const personApi = {
  getPerson: async (id: string) => {
    const res = await api.get(`/person/${id}`);
    return res.data;
  },
  getNetwork: async (id: string, depth = 1) => {
    const res = await api.get(`/person/${id}/network`, { params: { depth } });
    return res.data;
  },
  getTimeline: async (id: string) => {
    const res = await api.get(`/person/${id}/timeline`);
    return res.data;
  },
  getRelationships: async (id: string) => {
    const res = await api.get(`/person/${id}/relationships`);
    return res.data;
  },
  getEvidence: async (id: string) => {
    const res = await api.get(`/person/${id}/evidence`);
    return res.data;
  },
  getAnalytics: async (id: string) => {
    const res = await api.get(`/person/${id}/analytics`);
    return res.data;
  }
};

export const entityApi = {
  getEntity: async (id: string) => {
    const res = await api.get(`/entities/${id}`);
    return res.data;
  }
};

export const networkApi = {
  getFullGraph: async (limit = 180) => {
    const res = await api.get('/network/full', { params: { limit } });
    return res.data;
  },
  getCommunities: async () => {
    const res = await api.get('/network/communities');
    return res.data;
  },
  getCommunityGraph: async (communityId: string) => {
    const res = await api.get(`/network/communities/${communityId}/graph`);
    return res.data;
  },
  getCentrality: async (params?: { entity_type?: string; ranked?: boolean; limit?: number }) => {
    const res = await api.get('/network/centrality', { params });
    return res.data;
  },
  getEntityCentrality: async (id: string) => {
    const res = await api.get(`/network/${id}/centrality`);
    return res.data;
  },
  getEntityCommunity: async (id: string) => {
    const res = await api.get(`/network/${id}/communities`);
    return res.data;
  },
  getShortestPath: async (source: string, target: string) => {
    const res = await api.get('/network/shortest-path', { params: { source, target } });
    return res.data;
  }
};

export const casesApi = {
  listCases: async () => {
    const res = await api.get('/cases');
    return res.data;
  },
  getCase: async (id: string) => {
    const res = await api.get(`/cases/${id}`);
    return res.data;
  }
};

export const alertsApi = {
  listAlerts: async (params?: {
    severity?: string;
    status?: string;
    entity_id?: string;
    case_id?: string;
    category?: string;
    alert_type?: string;
    search?: string;
    date_from?: string;
    date_to?: string;
  }) => {
    const res = await api.get('/alerts', { params });
    return res.data;
  },
  getAlert: async (id: string) => {
    const res = await api.get(`/alerts/${id}`);
    return res.data;
  },
  updateStatus: async (id: string, status: string) => {
    const res = await api.put(`/alerts/${id}/status`, { status });
    return res.data;
  },
  runDetection: async () => {
    const res = await api.post('/alerts/run-detection');
    return res.data;
  }
};

export const searchApi = {
  globalSearch: async (q: string) => {
    const res = await api.get('/search', { params: { q } });
    return res.data;
  }
};

export const aiApi = {
  query: async (payload: { question: string; entity_id?: string; case_id?: string }) => {
    const res = await api.post('/ai/query', payload);
    return res.data;
  }
};

export const reportsApi = {
  generateReport: async (payload: { entity_id?: string; case_id?: string; title?: string }) => {
    const res = await api.post('/reports', payload);
    return res.data;
  },
  exportPdf: async (payload: { entity_id?: string; case_id?: string; title?: string }) => {
    const res = await api.post('/reports/export-pdf', payload, { responseType: 'blob' });
    return res.data;
  }
};

export const ingestionApi = {
  uploadFile: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await api.post('/data/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return res.data;
  },
  commitData: async (payload: { filename: string; entities: any[]; relationships: any[] }) => {
    const res = await api.post('/data/commit', payload);
    return res.data;
  }
};

export const auditApi = {
  listLogs: async (params?: { action?: string; role?: string; limit?: number }) => {
    const res = await api.get('/audit-logs', { params });
    return res.data;
  }
};

export const evidenceApi = {
  getProvenance: async (id: string) => {
    const res = await api.get(`/evidence/${id}`);
    return res.data;
  },
  lookup: async (source: string, target: string, relationship?: string) => {
    const res = await api.get('/evidence/lookup', { params: { source, target, relationship } });
    return res.data;
  }
};

export const randomApi = {
  getRandomPerson: async (exclude?: string) => {
    const res = await api.get('/random/person', { params: { exclude } });
    return res.data;
  },
  getRandomCase: async (exclude?: string) => {
    const res = await api.get('/random/case', { params: { exclude } });
    return res.data;
  },
  getRandomCommunity: async (exclude?: string) => {
    const res = await api.get('/random/community', { params: { exclude } });
    return res.data;
  }
};

export default api;
