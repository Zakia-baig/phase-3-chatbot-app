import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

class TaskService {
  constructor() {
    this.baseURL = API_BASE_URL;
    this.axiosInstance = axios.create({
      baseURL: this.baseURL,
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json',
      }
    });
  }

  // Get all tasks for a user
  async getTasks(userId) {
    try {
      const response = await this.axiosInstance.get(`/api/${userId}/tasks`);
      return response.data;
    } catch (error) {
      console.error('Error fetching tasks:', error);
      throw error;
    }
  }

  // Add a new task
  async addTask(title, description = null, userId) {
    try {
      const response = await this.axiosInstance.post('/api/tasks', {
        title,
        description,
        user_id: userId
      });
      return response.data;
    } catch (error) {
      console.error('Error adding task:', error);
      throw error;
    }
  }

  // Update a task
  async updateTask(taskId, updates, userId) {
    try {
      const response = await this.axiosInstance.put(`/api/tasks/${taskId}`, {
        ...updates,
        user_id: userId
      });
      return response.data;
    } catch (error) {
      console.error('Error updating task:', error);
      throw error;
    }
  }

  // Toggle task completion status
  async toggleTask(taskId, userId) {
    try {
      const response = await this.axiosInstance.put(`/api/tasks/${taskId}/toggle`, {
        user_id: userId
      });
      return response.data;
    } catch (error) {
      console.error('Error toggling task:', error);
      throw error;
    }
  }

  // Delete a task
  async deleteTask(taskId, userId) {
    try {
      const response = await this.axiosInstance.delete(`/api/tasks/${taskId}`, {
        params: { user_id: userId }
      });
      return response.data;
    } catch (error) {
      console.error('Error deleting task:', error);
      throw error;
    }
  }

  // Search tasks
  async searchTasks(query, userId) {
    try {
      const response = await this.axiosInstance.get(`/api/${userId}/tasks/search`, {
        params: { q: query }
      });
      return response.data;
    } catch (error) {
      console.error('Error searching tasks:', error);
      throw error;
    }
  }
}

const taskService = new TaskService();
export default taskService;