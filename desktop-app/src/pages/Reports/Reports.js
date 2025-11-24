import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { 
  BarChart3, 
  Download, 
  Filter,
  Users,
  TrendingUp,
  Award,
  AlertTriangle
} from 'lucide-react';
import { 
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  Legend
} from 'recharts';
import ApiClient from '../../services/api';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

const Reports = () => {
  const [exams, setExams] = useState([]);
  const [classes, setClasses] = useState([]);
  const [selectedExam, setSelectedExam] = useState(null);
  const [selectedClass, setSelectedClass] = useState(null);
  const [examSummary, setExamSummary] = useState(null);
  const [questionAnalysis, setQuestionAnalysis] = useState([]);
  const [classPerformance, setClassPerformance] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadInitialData();
  }, []);

  useEffect(() => {
    if (selectedExam) {
      loadExamAnalysis(selectedExam);
    }
  }, [selectedExam]);

  useEffect(() => {
    if (selectedClass) {
      loadClassPerformance(selectedClass);
    }
  }, [selectedClass]);

  const loadInitialData = async () => {
    try {
      const [examsData, classesData] = await Promise.all([
        ApiClient.getExams(),
        ApiClient.getClasses()
      ]);
      setExams(examsData);
      setClasses(classesData);
      
      if (examsData.length > 0) {
        setSelectedExam(examsData[0].id);
      }
      if (classesData.length > 0) {
        setSelectedClass(classesData[0].id);
      }
    } catch (error) {
      console.error('Failed to load initial data:', error);
    }
  };

  const loadExamAnalysis = async (examId) => {
    try {
      setLoading(true);
      const [summary, analysis] = await Promise.all([
        ApiClient.getExamSummary(examId),
        ApiClient.getQuestionAnalysis(examId)
      ]);
      setExamSummary(summary);
      setQuestionAnalysis(analysis.question_analysis || []);
    } catch (error) {
      console.error('Failed to load exam analysis:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadClassPerformance = async (classId) => {
    try {
      const performance = await ApiClient.getClassPerformance(classId);
      setClassPerformance(performance);
    } catch (error) {
      console.error('Failed to load class performance:', error);
    }
  };

  const ExportButton = () => (
    <div className="flex space-x-2">
      <Button variant="outline" className="flex items-center">
        <Download className="w-4 h-4 mr-2" />
        Excel
      </Button>
      <Button variant="outline" className="flex items-center">
        <Download className="w-4 h-4 mr-2" />
        PDF
      </Button>
    </div>
  );

  const ScoreDistributionChart = () => {
    if (!examSummary?.score_distribution) return null;

    const data = Object.entries(examSummary.score_distribution).map(([range, count]) => ({
      range,
      count
    }));

    return (
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="range" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    );
  };

  const QuestionDifficultyChart = () => {
    if (questionAnalysis.length === 0) return null;

    const data = questionAnalysis.map(q => ({
      question: `Câu ${q.question_number}`,
      difficulty: q.difficulty_level,
      accuracy: q.accuracy_rate
    }));

    return (
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="question" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line 
            type="monotone" 
            dataKey="difficulty" 
            stroke="#ef4444" 
            name="Độ khó (%)"
            strokeWidth={2}
          />
          <Line 
            type="monotone" 
            dataKey="accuracy" 
            stroke="#10b981" 
            name="Tỉ lệ đúng (%)"
            strokeWidth={2}
          />
        </LineChart>
      </ResponsiveContainer>
    );
  };

  const StudentPerformanceChart = () => {
    if (!classPerformance?.student_performance) return null;

    const data = classPerformance.student_performance
      .sort((a, b) => b.average_score - a.average_score)
      .slice(0, 10); // Top 10 students

    return (
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="student_name" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="average_score" fill="#3b82f6" name="Điểm TB" radius={[4, 4, 0, 0]} />
          <Bar dataKey="pass_rate" fill="#10b981" name="Tỉ lệ đạt (%)" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    );
  };

  const DifficultyPieChart = () => {
    if (questionAnalysis.length === 0) return null;

    const difficultyLevels = {
      'Rất dễ': 0,
      'Dễ': 0,
      'Trung bình': 0,
      'Khó': 0,
      'Rất khó': 0
    };

    questionAnalysis.forEach(q => {
      if (q.difficulty_level < 20) difficultyLevels['Rất dễ']++;
      else if (q.difficulty_level < 40) difficultyLevels['Dễ']++;
      else if (q.difficulty_level < 60) difficultyLevels['Trung bình']++;
      else if (q.difficulty_level < 80) difficultyLevels['Khó']++;
      else difficultyLevels['Rất khó']++;
    });

    const data = Object.entries(difficultyLevels).map(([name, value]) => ({
      name,
      value
    }));

    return (
      <ResponsiveContainer width="100%" height={250}>
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            labelLine={false}
            label={({ name, percent }) => `${name} (${(percent * 100).toFixed(0)}%)`}
            outerRadius={80}
            fill="#8884d8"
            dataKey="value"
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip />
        </PieChart>
      </ResponsiveContainer>
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Báo Cáo & Phân Tích</h1>
        <ExportButton />
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="p-4">
          <div className="flex flex-wrap gap-4 items-center">
            <div className="flex items-center space-x-2">
              <Filter className="w-4 h-4 text-gray-500" />
              <span className="text-sm font-medium text-gray-700">Lọc theo:</span>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Đề thi
              </label>
              <select
                className="border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                value={selectedExam || ''}
                onChange={(e) => setSelectedExam(Number(e.target.value))}
              >
                <option value="">Chọn đề thi</option>
                {exams.map(exam => (
                  <option key={exam.id} value={exam.id}>
                    {exam.name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Lớp học
              </label>
              <select
                className="border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                value={selectedClass || ''}
                onChange={(e) => setSelectedClass(Number(e.target.value))}
              >
                <option value="">Chọn lớp</option>
                {classes.map(classItem => (
                  <option key={classItem.id} value={classItem.id}>
                    {classItem.name}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Exam Summary Stats */}
        {examSummary && (
          <Card>
            <CardHeader>
              <CardTitle>Tổng quan đề thi</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-4">
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <Users className="w-8 h-8 text-blue-600 mx-auto mb-2" />
                  <p className="text-2xl font-bold text-gray-900">{examSummary.statistics?.total_students || 0}</p>
                  <p className="text-sm text-gray-600">Tổng số bài</p>
                </div>
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <TrendingUp className="w-8 h-8 text-green-600 mx-auto mb-2" />
                  <p className="text-2xl font-bold text-gray-900">
                    {examSummary.statistics?.average_score?.toFixed(1) || '0.0'}
                  </p>
                  <p className="text-sm text-gray-600">Điểm trung bình</p>
                </div>
                <div className="text-center p-4 bg-yellow-50 rounded-lg">
                  <Award className="w-8 h-8 text-yellow-600 mx-auto mb-2" />
                  <p className="text-2xl font-bold text-gray-900">
                    {examSummary.statistics?.pass_rate?.toFixed(1) || '0.0'}%
                  </p>
                  <p className="text-sm text-gray-600">Tỉ lệ đạt</p>
                </div>
                <div className="text-center p-4 bg-red-50 rounded-lg">
                  <AlertTriangle className="w-8 h-8 text-red-600 mx-auto mb-2" />
                  <p className="text-2xl font-bold text-gray-900">
                    {examSummary.statistics?.max_score?.toFixed(1) || '0.0'}
                  </p>
                  <p className="text-sm text-gray-600">Điểm cao nhất</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Class Performance Stats */}
        {classPerformance && (
          <Card>
            <CardHeader>
              <CardTitle>Hiệu suất lớp học</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-4">
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <Users className="w-8 h-8 text-blue-600 mx-auto mb-2" />
                  <p className="text-2xl font-bold text-gray-900">{classPerformance.total_students}</p>
                  <p className="text-sm text-gray-600">Tổng học sinh</p>
                </div>
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <TrendingUp className="w-8 h-8 text-green-600 mx-auto mb-2" />
                  <p className="text-2xl font-bold text-gray-900">
                    {classPerformance.class_average_score?.toFixed(1)}
                  </p>
                  <p className="text-sm text-gray-600">Điểm TB lớp</p>
                </div>
                <div className="text-center p-4 bg-yellow-50 rounded-lg col-span-2">
                  <Award className="w-8 h-8 text-yellow-600 mx-auto mb-2" />
                  <p className="text-2xl font-bold text-gray-900">
                    {classPerformance.class_pass_rate?.toFixed(1)}%
                  </p>
                  <p className="text-sm text-gray-600">Tỉ lệ đạt trung bình</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Score Distribution */}
        {examSummary && (
          <Card>
            <CardHeader>
              <CardTitle>Phổ điểm</CardTitle>
            </CardHeader>
            <CardContent>
              <ScoreDistributionChart />
            </CardContent>
          </Card>
        )}

        {/* Question Difficulty */}
        {questionAnalysis.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>Phân tích độ khó câu hỏi</CardTitle>
            </CardHeader>
            <CardContent>
              <QuestionDifficultyChart />
            </CardContent>
          </Card>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Student Performance */}
        {classPerformance && (
          <Card>
            <CardHeader>
              <CardTitle>Top 10 học sinh</CardTitle>
            </CardHeader>
            <CardContent>
              <StudentPerformanceChart />
            </CardContent>
          </Card>
        )}

        {/* Difficulty Distribution */}
        {questionAnalysis.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>Phân bố độ khó</CardTitle>
            </CardHeader>
            <CardContent>
              <DifficultyPieChart />
            </CardContent>
          </Card>
        )}
      </div>

      {/* Question Analysis Table */}
      {questionAnalysis.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Phân tích chi tiết từng câu hỏi</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-200">
                    <th className="text-left py-3 px-4 font-semibold text-gray-900">Câu</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-900">Đáp án đúng</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-900">Số lượt làm</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-900">Số lượt đúng</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-900">Tỉ lệ đúng</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-900">Độ khó</th>
                  </tr>
                </thead>
                <tbody>
                  {questionAnalysis.map((question, index) => (
                    <tr key={question.question_number} className="border-b border-gray-100 hover:bg-gray-50">
                      <td className="py-3 px-4 font-medium text-gray-900">{question.question_number}</td>
                      <td className="py-3 px-4 text-gray-900">{question.correct_answer}</td>
                      <td className="py-3 px-4 text-gray-600">{question.total_attempts}</td>
                      <td className="py-3 px-4 text-gray-600">{question.correct_attempts}</td>
                      <td className="py-3 px-4">
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                          question.accuracy_rate >= 70 ? 'bg-green-100 text-green-800' :
                          question.accuracy_rate >= 50 ? 'bg-yellow-100 text-yellow-800' :
                          'bg-red-100 text-red-800'
                        }`}>
                          {question.accuracy_rate.toFixed(1)}%
                        </span>
                      </td>
                      <td className="py-3 px-4">
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                          question.difficulty_level < 40 ? 'bg-green-100 text-green-800' :
                          question.difficulty_level < 60 ? 'bg-yellow-100 text-yellow-800' :
                          'bg-red-100 text-red-800'
                        }`}>
                          {question.difficulty_level.toFixed(1)}%
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default Reports;