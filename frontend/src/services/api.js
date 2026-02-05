import axios from 'axios';

class ApiClient {
  constructor(baseURL) {
    this.client = axios.create({
      baseURL: baseURL || process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        // Add any request modifications here
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => {
        return response;
      },
      (error) => {
        console.error('API Error:', error);
        return Promise.reject(error);
      }
    );
  }

  // Method to send chat message
  async sendChatMessage(userId, message, conversationId) {
    try {
      const response = await this.client.post(`/api/${userId}/chat`, {
        message,
        conversation_id: conversationId
      });

      return response.data;
    } catch (error) {
      throw new Error(`Failed to send message: ${error.response?.data?.detail || error.message}`);
    }
  }

  // Health check method
  async healthCheck() {
    try {
      const response = await this.client.get('/');
      return response.data;
    } catch (error) {
      throw new Error(`Health check failed: ${error.message}`);
    }
  }
}

// Create a singleton instance
const apiClient = new ApiClient();

export default apiClient;