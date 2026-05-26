import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000/api';

export const api = axios.create({
    baseURL: API_BASE_URL,
});

export const uploadFile = async (endpoint: string, file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post(endpoint, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    });
};

export const fetchRecords = async () => {
    const response = await api.get('/records/');
    return response.data;
};

// Mock function to simulate the automated Webhook POST
export const triggerNavanWebhook = async (payload: any) => {
    return api.post('/webhook/navan/', payload);
};