import axios, { AxiosInstance } from 'axios';

const api: AxiosInstance = axios.create({
  baseURL: 'http://localhost:5036/api', // Change to https://localhost:7008 if using HTTPS
  headers: {
    'Content-Type': 'application/json',
  },
});

export default api;