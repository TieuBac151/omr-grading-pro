import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { 
  Users, 
  FileCheck, 
  TrendingUp, 
  Clock,
  Plus,
  Download
} from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import ApiClient from '../../services/api';
import { Link } from 'react-router-dom';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444'];

const Dashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [recentExams, setRecentExams] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const [dashboardResponse, examsResponse] = await Promise.all([
        ApiClient.getTeacherDashboard(),
        ApiClient.getExams()
      ]);
      
      setDashboardData(dashboardResponse);
      setRecentExams(examsResponse.slice(0, 5));
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const StatCard = ({ icon: Icon, title, value, subtitle, trend }) => (
    <Card>
      <CardContent className="p-6">
        <div className="flex items-center">
          <div className="mr-4 p-3 bg-blue-50 rounded-lg">
            <Icon className="h-6 w-6 text-blue-600" />
          </div>
          <div className="flex-1">
            <p className="text-sm font-medium text-gray-600">{title}</p>
            <div className="flex items-baseline">
              <p className="text-2xl font-bold text-gray-900">{value}</p>
              {trend && (
                <span className={`ml-2 text-sm ${trend > 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {trend > 0 ? '↑' : '↓'} {Math.abs(trend)}%
                </span>
              )}
            </div>
            {subtitle && <p className="text-sm text-gray-500 mt-1">{subtitle}</p>}
          </div>
        </div>
      </CardContent>
    </Card>
  );

  const ScoreDistributionChart = () => {
    if (!dashboardData?.recent_exams?.[0]?.score_distribution) {
      return (
        <div className="flex items-center justify-center h-64 text-gray-500">
          Chưa có dữ liệu phân phối điểm
        </div>
      );
    }

    const data = Object.entries(dashboardData.recent_exams[0].score_distribution).map(([range, count]) => ({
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

  const ClassPerformanceChart = () => {
    // Mock data - in real app, this would come from API
    const data = [
      { name: '10A1', average: 7.8, passRate: 85 },
      { name: '10A2', average: 8.2, passRate: 92 },
      { name: '11B1', average: 6.9, passRate: 78 },
      { name: '11B2', average: 7.5, passRate: 82 },
    ];

    return (
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="name" />
          <YAxis yAxisId="left" />
          <YAxis yAxisId="right" orientation="right" />
          <Tooltip />
          <Bar yAxisId="left" dataKey="average" fill="#3b82f6" name="Điểm TB" radius={[4, 4, 0, 0]} />
          <Bar yAxisId="right" dataKey="passRate" fill="#10b981" name="Tỉ lệ đạt (%)" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    );
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[...Array(4)].map((_, i) => (
            <Card key={i}>
              <CardContent className="p-6">
                <div className="animate-pulse">
                  <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                  <div className="h-8 bg-gray-200 rounded w-1/2"></div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1">
            Chào mừng trở lại, {dashboardData?.teacher_name || 'Giáo viên'}!
          </p>
        </div>
        <div className="flex space-x-3">
          <Button variant="outline" className="flex items-center">
            <Download className="w-4 h-4 mr-2" />
            Export
          </Button>
          <Button asChild>
            <Link to="/grading" className="flex items-center">
              <Plus className="w-4 h-4 mr-2" />
              Chấm Bài Mới
            </Link>
          </Button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard 
          icon={Users} 
          title="Lớp học" 
          value={dashboardData?.statistics?.class_count || 0}
        />
        <StatCard 
          icon={Users} 
          title="Học sinh" 
          value={dashboardData?.statistics?.student_count || 0}
        />
        <StatCard 
          icon={FileCheck} 
          title="Bài đã chấm" 
          value={dashboardData?.statistics?.graded_papers || 0}
        />
        <StatCard 
          icon={TrendingUp} 
          title="Đề thi" 
          value={dashboardData?.statistics?.exam_count || 0}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Exams */}
        <Card>
          <CardHeader>
            <CardTitle>Đề thi gần đây</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {recentExams.length > 0 ? recentExams.map((exam, index) => (
                <div key={exam.id} className="flex justify-between items-center p-3 border rounded-lg hover:bg-gray-50 transition-colors">
                  <div className="flex-1">
                    <p className="font-semibold text-gray-900">{exam.name}</p>
                    <p className="text-sm text-gray-600">
                      {new Date(exam.exam_date).toLocaleDateString('vi-VN')} • {exam.duration_minutes} phút
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="font-semibold text-gray-900">
                      {exam.max_score ? `${exam.max_score}/10` : 'Chưa chấm'}
                    </p>
                    <p className="text-sm text-gray-600">
                      {exam.class_names?.length || 0} lớp
                    </p>
                  </div>
                </div>
              )) : (
                <div className="text-center py-8 text-gray-500">
                  <FileCheck className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                  <p>Chưa có đề thi nào</p>
                  <Button asChild className="mt-3">
                    <Link to="/exams">Tạo đề thi đầu tiên</Link>
                  </Button>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle>Thao tác nhanh</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-4">
              <Button asChild variant="outline" className="h-16 flex-col">
                <Link to="/grading">
                  <FileCheck className="w-5 h-5 mb-1" />
                  Chấm Bài
                </Link>
              </Button>
              <Button asChild variant="outline" className="h-16 flex-col">
                <Link to="/templates">
                  <SquarePen className="w-5 h-5 mb-1" />
                  Tạo Template
                </Link>
              </Button>
              <Button asChild variant="outline" className="h-16 flex-col">
                <Link to="/classes">
                  <Users className="w-5 h-5 mb-1" />
                  Quản Lý Lớp
                </Link>
              </Button>
              <Button asChild variant="outline" className="h-16 flex-col">
                <Link to="/reports">
                  <BarChart3 className="w-5 h-5 mb-1" />
                  Xem Báo Cáo
                </Link>
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Score Distribution */}
        <Card>
          <CardHeader>
            <CardTitle>Phổ điểm gần đây</CardTitle>
          </CardHeader>
          <CardContent>
            <ScoreDistributionChart />
          </CardContent>
        </Card>

        {/* Class Performance */}
        <Card>
          <CardHeader>
            <CardTitle>Hiệu suất lớp học</CardTitle>
          </CardHeader>
          <CardContent>
            <ClassPerformanceChart />
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Dashboard;