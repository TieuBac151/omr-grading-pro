import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

class ApiClient {
  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
    });
    
    this.setupInterceptors();
  }

  setupInterceptors() {
    // Request interceptor - add auth token
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('auth_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor - handle errors
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          localStorage.removeItem('auth_token');
          localStorage.removeItem('teacher_id');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  // Auth methods
  async login(email, password) {
    const response = await this.client.post('/auth/login', {
      email,
      password
    });
    
    if (response.data.access_token) {
      localStorage.setItem('auth_token', response.data.access_token);
      localStorage.setItem('teacher_id', response.data.teacher_id);
    }
    
    return response.data;
  }

  logout() {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('teacher_id');
  }

  // Teacher methods
  async getCurrentTeacher() {
    const response = await this.client.get('/teachers/me');
    return response.data;
  }

  // Class methods
  async getClasses() {
    const response = await this.client.get('/classes');
    return response.data;
  }

  async createClass(classData) {
    const response = await this.client.post('/classes', classData);
    return response.data;
  }

  async updateClass(classId, classData) {
    const response = await this.client.put(`/classes/${classId}`, classData);
    return response.data;
  }

  async deleteClass(classId) {
    const response = await this.client.delete(`/classes/${classId}`);
    return response.data;
  }

  // Student methods
  async getStudents(classId = null) {
    const params = classId ? { class_id: classId } : {};
    const response = await this.client.get('/students', { params });
    return response.data;
  }

  async createStudent(studentData) {
    const response = await this.client.post('/students', studentData);
    return response.data;
  }

  async importStudentsExcel(file, classId = null) {
    const formData = new FormData();
    formData.append('file', file);
    
    const params = classId ? { class_id: classId } : {};
    const response = await this.client.post('/students/import-excel', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      params
    });
    
    return response.data;
  }

  // Template methods
  async getTemplates(includePublic = false) {
    const response = await this.client.get('/templates', {
      params: { include_public: includePublic }
    });
    return response.data;
  }

  async getStandardTemplates() {
    const response = await this.client.get('/templates/standard');
    return response.data;
  }

  async createTemplate(templateData) {
    const response = await this.client.post('/templates', templateData);
    return response.data;
  }

  async createStandardTemplate(questionCount) {
    const response = await this.client.post(`/templates/standard/${questionCount}`);
    return response.data;
  }

  // Exam methods
  async getExams() {
    const response = await this.client.get('/exams');
    return response.data;
  }

  async createExam(examData) {
    const response = await this.client.post('/exams', examData);
    return response.data;
  }

  // Grading methods
  async gradeImages(files, examId = null) {
    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });
    
    const params = examId ? { exam_id: examId } : {};
    const response = await this.client.post('/grading/from-image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      params
    });
    
    return response.data;
  }

  async gradePDF(file, examId = null) {
    const formData = new FormData();
    formData.append('file', file);
    
    const params = examId ? { exam_id: examId } : {};
    const response = await this.client.post('/grading/from-pdf', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      params
    });
    
    return response.data;
  }

  async getGradingQueue() {
    const response = await this.client.get('/grading/queue');
    return response.data;
  }

  async getGradingStatus(taskId) {
    const response = await this.client.get(`/grading/queue/${taskId}`);
    return response.data;
  }

  // Report methods
  async getExamSummary(examId) {
    const response = await this.client.get(`/reports/exam/${examId}/summary`);
    return response.data;
  }

  async getQuestionAnalysis(examId) {
    const response = await this.client.get(`/reports/exam/${examId}/question-analysis`);
    return response.data;
  }

  async getClassPerformance(classId) {
    const response = await this.client.get(`/reports/class/${classId}/performance`);
    return response.data;
  }

  async getTeacherDashboard() {
    const response = await this.client.get('/reports/teacher/dashboard');
    return response.data;
  }
}

export default new ApiClient();